/**
 * keystroke_collector.c
 *
 * Low-level transparent SSH PTY sensor module for Autonomous Insider Threat Defense.
 *
 * Modes:
 *   --silent / --pty (Production SSH Hook Mode):
 *       Spawns a real interactive shell (/bin/bash) inside a POSIX pseudo-terminal
 *       via forkpty(). All user commands, colors, tab-completion, nano/vim, and
 *       window resizes (SIGWINCH) work 100% natively while inter-keystroke flight
 *       times (CLOCK_MONOTONIC) stream asynchronously over AF_UNIX SOCK_DGRAM to
 *       the autonomous defense daemon.
 *       - Uses PR_SET_PDEATHSIG(SIGKILL) so terminating the collector PID instantly
 *         terminates the wrapped bash shell and closes the compromised SSH session.
 *       - Masks key_code to 0 whenever slave PTY ECHO is disabled (e.g., sudo password
 *         prompts) to protect credential privacy.
 *       - Supports live autonomous RATE_LIMIT feedback via signals:
 *         SIGUSR1 enables a 250ms per-keystroke TTY tarpit delay;
 *         SIGUSR2 clears the delay immediately when rhythm returns to normal.
 *       - Reports privilege context (`is_root`) for real RL state evaluation.
 *
 *   --debug (Interactive Diagnostic Mode):
 *       Prints per-keystroke flight times directly to stdout without spawning a shell.
 */

#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <fcntl.h>
#include <time.h>
#include <signal.h>
#include <pty.h>
#include <termios.h>
#include <sys/types.h>
#include <sys/ioctl.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <sys/prctl.h>

#define SOCKET_PATH "/var/run/insider_sensor.sock"
#define PAYLOAD_SIZE 512
#define IO_BUF_SIZE 4096

static struct termios orig_termios;
static int termios_modified = 0;
static volatile sig_atomic_t g_winch_pending = 0;
static volatile sig_atomic_t g_terminate_req = 0;
static volatile sig_atomic_t g_throttle_ms = 0;
static pid_t g_child_pid = -1;

#define RATE_LIMIT_DELAY_MS 250

static long long get_current_time_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)(ts.tv_sec) * 1000LL + (ts.tv_nsec / 1000000LL);
}

static void reset_terminal_mode(void) {
    if (termios_modified) {
        tcsetattr(STDIN_FILENO, TCSAFLUSH, &orig_termios);
        termios_modified = 0;
    }
}

static void handle_winch(int sig) {
    (void)sig;
    g_winch_pending = 1;
}

static void handle_term(int sig) {
    (void)sig;
    g_terminate_req = 1;
    if (g_child_pid > 0) {
        kill(g_child_pid, SIGKILL);
    }
}

static void handle_rate_limit_on(int sig) {
    (void)sig;
    g_throttle_ms = RATE_LIMIT_DELAY_MS;
}

static void handle_rate_limit_off(int sig) {
    (void)sig;
    g_throttle_ms = 0;
}

static void sleep_ms_interruptible(int ms) {
    if (ms <= 0) {
        return;
    }
    struct timespec req;
    req.tv_sec = ms / 1000;
    req.tv_nsec = (long)(ms % 1000) * 1000000L;
    (void)nanosleep(&req, NULL);
}

static int open_telemetry_socket(struct sockaddr_un *addr, const char *sock_path) {
    int sock = socket(AF_UNIX, SOCK_DGRAM, 0);
    if (sock < 0) {
        return -1;
    }
    int flags = fcntl(sock, F_GETFL, 0);
    if (flags >= 0) {
        fcntl(sock, F_SETFL, flags | O_NONBLOCK);
    }
    memset(addr, 0, sizeof(*addr));
    addr->sun_family = AF_UNIX;
    strncpy(addr->sun_path, sock_path ? sock_path : SOCKET_PATH, sizeof(addr->sun_path) - 1);
    return sock;
}

static void send_telemetry(int sock, const struct sockaddr_un *addr,
                           const char *user, const char *session_id,
                           const char *src_ip, long long timestamp_ms,
                           long long flight_time_ms, int key_code, int is_root) {
    if (sock < 0) {
        return;
    }
    char payload[PAYLOAD_SIZE];
    int len = snprintf(
        payload, sizeof(payload),
        "{\"user\":\"%s\",\"session_id\":\"%s\",\"src_ip\":\"%s\","
        "\"timestamp_ms\":%lld,\"flight_time_ms\":%lld,\"key_code\":%d,\"is_root\":%d}\n",
        user, session_id, src_ip, timestamp_ms, flight_time_ms, key_code, is_root
    );
    if (len > 0 && len < (int)sizeof(payload)) {
        (void)sendto(sock, payload, (size_t)len, MSG_DONTWAIT,
                     (const struct sockaddr *)addr, sizeof(*addr));
    }
}

static ssize_t write_all(int fd, const unsigned char *buf, ssize_t len) {
    ssize_t total = 0;
    while (total < len) {
        ssize_t w = write(fd, buf + total, (size_t)(len - total));
        if (w < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        total += w;
    }
    return total;
}

static int run_transparent_pty(const char *user, const char *session_id, const char *src_ip) {
    struct winsize ws;
    memset(&ws, 0, sizeof(ws));
    int has_tty = (isatty(STDIN_FILENO) && tcgetattr(STDIN_FILENO, &orig_termios) == 0);
    if (has_tty) {
        (void)ioctl(STDIN_FILENO, TIOCGWINSZ, &ws);
    }

    int master_fd = -1;
    pid_t pid = forkpty(&master_fd, NULL, has_tty ? &orig_termios : NULL, has_tty ? &ws : NULL);
    if (pid < 0) {
        perror("[-] forkpty failed");
        return 1;
    }

    if (pid == 0) {
        /* Child process: become the user's real interactive shell */
        pid_t expected_ppid = getppid();
        prctl(PR_SET_PDEATHSIG, SIGKILL);
        if (getppid() != expected_ppid || getppid() == 1) {
            _exit(1);
        }
        setenv("INSIDER_SENSOR_ACTIVE", "1", 1);

        const char *shell = getenv("SHELL");
        if (!shell || shell[0] == '\0') {
            shell = "/bin/bash";
        }
        execl(shell, shell, "-i", (char *)NULL);
        _exit(127);
    }

    /* Parent process: transparent PTY proxy + non-blocking keystroke telemetry */
    g_child_pid = pid;

    if (has_tty) {
        struct termios raw = orig_termios;
        cfmakeraw(&raw);
        if (tcsetattr(STDIN_FILENO, TCSANOW, &raw) == 0) {
            termios_modified = 1;
            atexit(reset_terminal_mode);
        }
    }

    struct sigaction sa_winch;
    memset(&sa_winch, 0, sizeof(sa_winch));
    sa_winch.sa_handler = handle_winch;
    sigaction(SIGWINCH, &sa_winch, NULL);

    struct sigaction sa_term;
    memset(&sa_term, 0, sizeof(sa_term));
    sa_term.sa_handler = handle_term;
    sigaction(SIGTERM, &sa_term, NULL);
    sigaction(SIGHUP, &sa_term, NULL);

    struct sigaction sa_usr1;
    memset(&sa_usr1, 0, sizeof(sa_usr1));
    sa_usr1.sa_handler = handle_rate_limit_on;
    sigaction(SIGUSR1, &sa_usr1, NULL);

    struct sigaction sa_usr2;
    memset(&sa_usr2, 0, sizeof(sa_usr2));
    sa_usr2.sa_handler = handle_rate_limit_off;
    sigaction(SIGUSR2, &sa_usr2, NULL);

    int is_root = (geteuid() == 0) ? 1 : 0;

    struct sockaddr_un sock_addr;
    int sock = open_telemetry_socket(&sock_addr, SOCKET_PATH);

    long long last_press_ms = 0;
    unsigned char buf[IO_BUF_SIZE];

    while (!g_terminate_req) {
        if (g_winch_pending) {
            g_winch_pending = 0;
            if (has_tty && ioctl(STDIN_FILENO, TIOCGWINSZ, &ws) == 0) {
                (void)ioctl(master_fd, TIOCSWINSZ, &ws);
            }
        }

        fd_set rfds;
        FD_ZERO(&rfds);
        FD_SET(STDIN_FILENO, &rfds);
        FD_SET(master_fd, &rfds);
        int maxfd = (master_fd > STDIN_FILENO) ? master_fd : STDIN_FILENO;

        int ready = select(maxfd + 1, &rfds, NULL, NULL, NULL);
        if (ready < 0) {
            if (errno == EINTR) continue;
            break;
        }

        /* 1. User SSH input -> Timestamp immediately, apply active RATE_LIMIT tarpit, forward to bash */
        if (FD_ISSET(STDIN_FILENO, &rfds)) {
            ssize_t n = read(STDIN_FILENO, buf, sizeof(buf));
            if (n < 0) {
                if (errno == EINTR) continue;
                break;
            }
            if (n == 0) {
                break;
            }

            long long read_ts_ms = get_current_time_ms();

            /* Physical RATE_LIMIT enforcement (SIGUSR1 activates 250ms TTY tarpit) */
            int delay_ms = (int)g_throttle_ms;
            if (delay_ms > 0) {
                sleep_ms_interruptible(delay_ms);
            }

            if (write_all(master_fd, buf, n) < 0) {
                break;
            }

            /* Check if slave PTY has ECHO off (e.g. password prompt) -> mask key_code */
            int echo_enabled = 1;
            struct termios slave_t;
            if (tcgetattr(master_fd, &slave_t) == 0) {
                echo_enabled = (slave_t.c_lflag & ECHO) ? 1 : 0;
            }

            /* Collapse ANSI escape sequences (Arrow keys, Home/End/PgUp) into 1 keystroke */
            if (n > 1 && buf[0] == 0x1b) {
                long long flight = (last_press_ms == 0) ? 0 : (read_ts_ms - last_press_ms);
                last_press_ms = read_ts_ms;
                send_telemetry(sock, &sock_addr, user, session_id, src_ip, read_ts_ms, flight, 0, is_root);
            } else {
                for (ssize_t i = 0; i < n; i++) {
                    long long now_ms = read_ts_ms;
                    long long flight = (last_press_ms == 0) ? 0 : (now_ms - last_press_ms);
                    last_press_ms = now_ms;
                    int key_code = echo_enabled ? (int)buf[i] : 0;
                    send_telemetry(sock, &sock_addr, user, session_id, src_ip, now_ms, flight, key_code, is_root);
                }
            }
        }

        /* 2. Bash output -> Forward transparently to user SSH terminal */
        if (FD_ISSET(master_fd, &rfds)) {
            ssize_t n = read(master_fd, buf, sizeof(buf));
            if (n < 0) {
                if (errno == EINTR) continue;
                break;
            }
            if (n == 0) {
                break;
            }
            if (write_all(STDOUT_FILENO, buf, n) < 0) {
                break;
            }
        }
    }

    if (sock >= 0) {
        close(sock);
    }
    close(master_fd);
    reset_terminal_mode();

    int status = 0;
    if (g_child_pid > 0) {
        (void)waitpid(g_child_pid, &status, 0);
    }
    return WIFEXITED(status) ? WEXITSTATUS(status) : 0;
}

static int run_debug_mode(const char *user, const char *session_id, const char *src_ip) {
    printf("[*] Insider Threat Keystroke Collector initialized (DEBUG MODE).\n");
    printf("[+] Monitoring keystrokes for user: %s (IP: %s, Session: %s)\n", user, src_ip, session_id);
    printf("[+] Diagnostic mode active. Start typing (Press Ctrl+C to quit):\n\n");

    if (tcgetattr(STDIN_FILENO, &orig_termios) == 0) {
        struct termios raw = orig_termios;
        raw.c_lflag &= ~(ICANON);
        raw.c_cc[VMIN] = 1;
        raw.c_cc[VTIME] = 0;
        if (tcsetattr(STDIN_FILENO, TCSAFLUSH, &raw) == 0) {
            termios_modified = 1;
            atexit(reset_terminal_mode);
        }
    }

    struct sockaddr_un sock_addr;
    int sock = open_telemetry_socket(&sock_addr, SOCKET_PATH);
    long long last_press_ms = 0;
    int ch;

    int is_root = (geteuid() == 0) ? 1 : 0;
    while ((ch = getchar()) != EOF) {
        long long now_ms = get_current_time_ms();
        long long flight = (last_press_ms == 0) ? 0 : (now_ms - last_press_ms);
        last_press_ms = now_ms;

        if (ch == 10 || ch == 13) {
            printf("\n[Sensor] <ENTER> (flight: %lld ms) -> telemetry sent\n", flight);
        } else {
            printf("[Sensor] '%c' (flight: %lld ms) -> telemetry sent\n", (ch >= 32 && ch <= 126) ? ch : '?', flight);
        }
        fflush(stdout);
        send_telemetry(sock, &sock_addr, user, session_id, src_ip, now_ms, flight, ch, is_root);
    }

    if (sock >= 0) close(sock);
    reset_terminal_mode();
    return 0;
}

int main(int argc, char *argv[]) {
    int pty_mode = 0;
    int debug_mode = 0;

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--silent") == 0 || strcmp(argv[i], "-s") == 0 || strcmp(argv[i], "--pty") == 0) {
            pty_mode = 1;
        } else if (strcmp(argv[i], "--debug") == 0 || strcmp(argv[i], "-d") == 0) {
            debug_mode = 1;
        }
    }

    /* Default to transparent PTY mode unless --debug is explicitly requested */
    if (!debug_mode) {
        pty_mode = 1;
    }

    const char *user = getenv("USER");
    if (!user) user = "unknown";

    const char *ssh_client = getenv("SSH_CLIENT");
    char src_ip[46] = "127.0.0.1";
    if (ssh_client) {
        sscanf(ssh_client, "%45s", src_ip);
    }

    char session_id[64];
    snprintf(session_id, sizeof(session_id), "sess_%s_%d", user, getpid());

    if (pty_mode) {
        return run_transparent_pty(user, session_id, src_ip);
    }
    return run_debug_mode(user, session_id, src_ip);
}
