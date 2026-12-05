"""
Personal Behavioral Biometrics Enrollment & Calibration Tool
Captures an authorized user's real SSH/terminal typing cadence on Linux,
builds realistic genuine (Class 0, including natural thinking pauses) vs.
impostor/attacker (Class 1) windows using the exact production FeatureExtractor,
and trains a personalized PyTorch LSTM checkpoint.

Usage (on Ubuntu VM):
    venv/bin/python3 scripts/enroll_user.py --user ardaozcan
"""

import os
import sys
import json
import time
import shutil
import argparse
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

# Allow running directly as `python3 scripts/enroll_user.py`
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.feature_extraction.extractor import SessionBuffer
from src.models.lstm_detector import KeystrokeLSTMDetector

PROMPTS = [
    "ls -la /var/log",
    "whoami && hostname",
    "git status --short",
    "ps aux | grep python",
    "cat /etc/os-release",
    "df -h && free -m",
    "ip addr show",
    "sudo systemctl status ssh",
    "tail -n 20 /var/log/syslog",
    "cd ~/Insider_Deneme && pwd",
]


def capture_command_timings(prompt_text: str) -> list:
    """
    Captures per-keystroke flight times (ms) in non-canonical terminal mode (Linux).
    """
    import termios
    import tty

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    flights = []
    typed_chars = []
    last_ts = None

    print(f"\n  Komut: \033[1;36m{prompt_text}\033[0m")
    sys.stdout.write("  Yazın: ")
    sys.stdout.flush()

    try:
        tty.setcbreak(fd)
        while True:
            ch = sys.stdin.read(1)
            now_ms = time.monotonic() * 1000.0

            if ch in ("\n", "\r"):
                sys.stdout.write("\n")
                sys.stdout.flush()
                break
            if ch == "\x03":  # Ctrl+C
                raise KeyboardInterrupt
            if ch in ("\x7f", "\b"):  # Backspace
                if typed_chars:
                    typed_chars.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
                last_ts = now_ms
                continue

            typed_chars.append(ch)
            sys.stdout.write(ch)
            sys.stdout.flush()

            if last_ts is not None:
                flight_ms = max(1.0, now_ms - last_ts)
                flights.append(round(flight_ms, 2))
            last_ts = now_ms
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    return flights


def flights_to_feature_matrix(flights_ms: list, window_size: int = 30, min_keys: int = 8) -> np.ndarray:
    """
    Feeds a sequence of flight times through the EXACT production SessionBuffer
    so training features match live orchestrator features 100%.
    """
    buf = SessionBuffer(window_size=window_size)
    ts = 1000.0
    for f in flights_ms:
        ts += float(f)
        buf.append(flight_time_ms=float(f), dwell_time_ms=75.0, timestamp_ms=ts)
    feat = buf.extract_features(min_keys=min_keys)
    return feat


def load_other_real_human_profiles(data_dir: str, exclude_user: str) -> list:
    """
    Loads real recorded flight times from OTHER enrolled humans (`data/enrollment_*.json`)
    so multi-user VPS enrollments learn real human-vs-human impostor discrimination.
    """
    other_flights = []
    if not os.path.isdir(data_dir):
        return other_flights
    for fname in sorted(os.listdir(data_dir)):
        if fname.startswith("enrollment_") and fname.endswith(".json"):
            uname = fname[len("enrollment_"):-len(".json")]
            if uname == exclude_user:
                continue
            try:
                with open(os.path.join(data_dir, fname), "r", encoding="utf-8") as f:
                    fl = [v for v in json.load(f).get("flights_ms", []) if 20.0 <= v <= 1800.0]
                if len(fl) >= 20:
                    other_flights.append((uname, np.array(fl, dtype=np.float32)))
            except Exception:
                continue
    return other_flights


def build_training_dataset(real_flights: list, samples_per_class: int = 1200,
                           window_size: int = 30, min_keys: int = 8,
                           other_humans: list = None):
    """
    Constructs balanced Class 0 (authorized user) and Class 1 (real other humans + impostors/bots) tensors.
    """
    other_humans = other_humans or []
    # Filter natural in-command flights (< 2000ms) to learn the user's true typing cadence
    core_flights = np.array([f for f in real_flights if 20.0 <= f <= 1800.0], dtype=np.float32)
    if len(core_flights) < 20:
        raise ValueError("Yeterli tuş vuruşu toplanamadı (en az 20 geçerli tuş aralığı gerekir).")

    user_mean = float(np.mean(core_flights))
    user_std = float(np.std(core_flights))
    user_median = float(np.median(core_flights))
    print(f"\n[*] Kişisel Profil İstatistiği -> Ortalama: {user_mean:.1f} ms | Medyan: {user_median:.1f} ms | Std: {user_std:.1f} ms | Toplam Tuş: {len(core_flights)}")

    X_list = []
    y_list = []

    # --- CLASS 0: Authorized User (Real sliding windows + jittered bootstrap + thinking pauses) ---
    # 1. Exact real windows from enrollment session (including partial 8..30 key buffers!)
    for start in range(0, max(1, len(real_flights) - min_keys)):
        for length in (8, 12, 18, 24, 30):
            seg = real_flights[start:start + length]
            if len(seg) >= min_keys:
                feat = flights_to_feature_matrix(seg, window_size=window_size, min_keys=min_keys)
                if feat is not None:
                    X_list.append(feat)
                    y_list.append([0.0])

    # 2. Augmented authorized windows (including realistic 1-pause thinking moments!)
    while len(X_list) < samples_per_class:
        seq_len = int(np.random.randint(min_keys, window_size + 1))
        sampled = np.random.choice(core_flights, size=seq_len, replace=True)
        # Mild natural human variation (+/- 10%)
        jitter = np.random.normal(1.0, 0.10, size=seq_len)
        seq = np.clip(sampled * jitter, 25.0, 1800.0).tolist()

        # In 30% of genuine samples, inject 1 realistic human thinking pause (2.5s - 10s)
        if np.random.rand() < 0.30 and seq_len >= 8:
            pause_idx = int(np.random.randint(2, seq_len - 1))
            seq[pause_idx] = float(np.random.uniform(2500.0, 10000.0))

        feat = flights_to_feature_matrix(seq, window_size=window_size, min_keys=min_keys)
        if feat is not None:
            X_list.append(feat)
            y_list.append([0.0])

    # Trim if real windows already exceeded samples_per_class
    X_pos = X_list[:samples_per_class]
    y_pos = y_list[:samples_per_class]

    # --- CLASS 1: Impostors / Insider Threats (Real other humans + 4 diverse threat profiles) ---
    X_neg = []
    y_neg = []
    if other_humans:
        names = [u for u, _ in other_humans]
        print(f"[+] Gerçek insan çapraz eğitimi aktif! Diğer kullanıcı profilleri (Class 1): {', '.join(names)}")

    for i in range(samples_per_class):
        seq_len = int(np.random.randint(min_keys, window_size + 1))

        # If other real human profiles exist on this server/VPS, devote 35% of Class 1 to them
        if other_humans and (i % 10 < 4):
            _, imp_arr = other_humans[i % len(other_humans)]
            sampled = np.random.choice(imp_arr, size=seq_len, replace=True)
            jitter = np.random.normal(1.0, 0.08, size=seq_len)
            seq = np.clip(sampled * jitter, 20.0, 1800.0).tolist()
        else:
            attack_type = i % 4
            if attack_type == 0:
                # Type A: Automated script / copy-paste / robotic super-fast bursts (5 - 42 ms)
                seq = np.random.uniform(5.0, 42.0, size=seq_len).tolist()
            elif attack_type == 1:
                # Type B: Slow / hesitant unfamiliar attacker
                seq = np.clip(np.random.normal(loc=max(520.0, user_mean * 2.8), scale=160.0, size=seq_len), 320.0, 1800.0).tolist()
            elif attack_type == 2:
                # Type C: Erratic bursty attacker (alternating ultra-fast & long erratic stalls)
                seq = []
                for _ in range(seq_len):
                    if np.random.rand() < 0.5:
                        seq.append(float(np.random.uniform(10.0, 48.0)))
                    else:
                        seq.append(float(np.random.uniform(550.0, 1500.0)))
            else:
                # Type D: Different-speed human impostor (significantly faster or slower than authorized user)
                if np.random.rand() < 0.5 and user_mean > 110.0:
                    seq = np.clip(np.random.normal(loc=user_mean * 0.38, scale=12.0, size=seq_len), 15.0, 90.0).tolist()
                else:
                    seq = np.clip(np.random.normal(loc=max(420.0, user_mean * 2.2), scale=90.0, size=seq_len), 280.0, 1400.0).tolist()

        feat = flights_to_feature_matrix(seq, window_size=window_size, min_keys=min_keys)
        if feat is not None:
            X_neg.append(feat)
            y_neg.append([1.0])

    X = np.array(X_pos + X_neg, dtype=np.float32)
    y = np.array(y_pos + y_neg, dtype=np.float32)

    idx = np.random.permutation(len(X))
    return X[idx], y[idx], core_flights


def train_personalized_model(X: np.ndarray, y: np.ndarray, core_flights: np.ndarray,
                             save_path: str, username: str = "ardaozcan",
                             set_default: bool = False,
                             epochs: int = 20, batch_size: int = 32, lr: float = 0.0015):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[*] Kişiselleştirilmiş LSTM Eğitimi Başlıyor (Device: {device}, Toplam Örnek: {len(X)})...")

    split = int(0.8 * len(X))
    X_train, X_val = torch.tensor(X[:split]), torch.tensor(X[split:])
    y_train, y_val = torch.tensor(y[:split]), torch.tensor(y[split:])

    train_loader = DataLoader(TensorDataset(X_train, y_train), batch_size=batch_size, shuffle=True)

    model = KeystrokeLSTMDetector().to(device)
    criterion = nn.BCELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for bx, by in train_loader:
            bx, by = bx.to(device), by.to(device)
            optimizer.zero_grad()
            loss = criterion(model(bx), by)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        if epoch % 5 == 0 or epoch == epochs:
            print(f"    Epoch [{epoch:2d}/{epochs}] - Loss: {total_loss / len(train_loader):.4f}")

    # Validation metrics
    model.eval()
    with torch.no_grad():
        val_probs = model(X_val.to(device)).cpu().numpy().ravel()
        val_true = y_val.numpy().ravel()
        val_preds = (val_probs >= 0.5).astype(np.float32)

        acc = float(np.mean(val_preds == val_true))
        tp = float(np.sum((val_preds == 1) & (val_true == 1)))
        tn = float(np.sum((val_preds == 0) & (val_true == 0)))
        fp = float(np.sum((val_preds == 1) & (val_true == 0)))
        fn = float(np.sum((val_preds == 0) & (val_true == 1)))
        tpr = tp / max(tp + fn, 1.0)
        fpr = fp / max(fp + tn, 1.0)

        try:
            from sklearn.metrics import roc_auc_score
            auc = roc_auc_score(val_true, val_probs)
            print(f"\n[+] Doğrulama Sonuçları -> Accuracy: {acc*100:.2f}% | ROC-AUC: {auc:.4f} | TPR: {tpr*100:.2f}% | FPR: {fpr*100:.2f}%")
        except Exception:
            print(f"\n[+] Doğrulama Sonuçları -> Accuracy: {acc*100:.2f}% | TPR: {tpr*100:.2f}% | FPR: {fpr*100:.2f}%")

    # Backup original CMU checkpoint once
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    backup_path = os.path.join(os.path.dirname(save_path), "lstm_cmu_backup.pt")
    if os.path.exists(save_path) and not os.path.exists(backup_path):
        shutil.copy2(save_path, backup_path)
        print(f"[*] Orijinal CMU modeli yedeklendi: {backup_path}")

    torch.save(model.state_dict(), save_path)
    print(f"[+] Kişiselleştirilmiş model kaydedildi: {save_path}")

    # Export per-user Edge NumPy profile (`checkpoints/profiles/<user>.npz`) for instant hot-reload
    try:
        from scripts.export_edge_models import export_edge_bundle
        profiles_dir = os.path.join(BASE_DIR, "checkpoints", "profiles")
        os.makedirs(profiles_dir, exist_ok=True)
        safe_user = "".join(c for c in username if c.isalnum() or c in ("_", "-", "."))
        user_npz = os.path.join(profiles_dir, f"{safe_user}.npz")
        export_edge_bundle(lstm_ckpt=save_path, out_path=user_npz)
        print(f"[+] Çok kullanıcılı profil hazır (daemon otomatik sıcak-yükler): {user_npz}")

        default_npz = os.path.join(BASE_DIR, "checkpoints", "edge_models.npz")
        if set_default or not os.path.exists(default_npz):
            shutil.copy2(user_npz, default_npz)
            print(f"[+] Varsayılan Edge modeli güncellendi: {default_npz}")
    except Exception as e:
        print(f"[!] Edge bundle export atlandı: {e}")

    # Instant sanity check on 3 scenarios
    normal_sample = np.random.choice(core_flights, size=15, replace=True).tolist()
    pause_sample = normal_sample.copy()
    pause_sample[6] = 8500.0  # 8.5s thinking pause
    bot_sample = np.random.uniform(12.0, 32.0, size=15).tolist()
    slow_impostor = np.random.uniform(550.0, 950.0, size=15).tolist()

    r_norm = model.predict_risk(flights_to_feature_matrix(normal_sample), device=str(device))
    r_pause = model.predict_risk(flights_to_feature_matrix(pause_sample), device=str(device))
    r_bot = model.predict_risk(flights_to_feature_matrix(bot_sample), device=str(device))
    r_slow = model.predict_risk(flights_to_feature_matrix(slow_impostor), device=str(device))

    print("\n=== ANLIK DOĞRULAMA TESTİ ===")
    print(f"  1) Yetkili Kullanıcı (Normal Yazım)           -> Risk: {r_norm:.3f} (Hedef: < 0.25 -> ALLOW)")
    print(f"  2) Yetkili Kullanıcı (+8.5 sn Düşünme Molası) -> Risk: {r_pause:.3f} (Hedef: < 0.35 -> ALLOW)")
    print(f"  3) Bot / Copy-Paste Saldırganı (12-32 ms)     -> Risk: {r_bot:.3f} (Hedef: > 0.85 -> TERMINATE)")
    print(f"  4) Yabancı / Tereddütlü Saldırgan (550-950ms) -> Risk: {r_slow:.3f} (Hedef: > 0.85 -> TERMINATE)")


def main():
    parser = argparse.ArgumentParser(description="Enroll authorized user keystroke profile & calibrate LSTM")
    parser.add_argument("--user", default=os.environ.get("USER", "ardaozcan"), help="Authorized username")
    parser.add_argument("--epochs", type=int, default=20, help="Training epochs")
    parser.add_argument("--save", default="", help="Optional PyTorch checkpoint save path")
    parser.add_argument("--set-default", action="store_true", help="Also set this user's profile as default edge_models.npz")
    parser.add_argument("--from-file", default="", help="Reuse previously recorded enrollment JSON file")
    args = parser.parse_args()

    safe_user = "".join(c for c in args.user if c.isalnum() or c in ("_", "-", "."))
    save_path = args.save or os.path.join(BASE_DIR, "checkpoints", "profiles", f"{safe_user}.pt")
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    data_dir = os.path.join(BASE_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)
    profile_path = os.path.join(data_dir, f"enrollment_{args.user}.json")

    if args.from_file and os.path.exists(args.from_file):
        with open(args.from_file, "r", encoding="utf-8") as f:
            payload = json.load(f)
        real_flights = payload["flights_ms"]
        print(f"[+] Kayıtlı profil yüklendi: {args.from_file} ({len(real_flights)} tuş)")
    else:
        print("===============================================================")
        print(f"  KİŞİSEL KLAVYE BİYOMETRİ PROFİL KAYDI (Kullanıcı: {args.user})")
        print("===============================================================")
        print("  Aşağıdaki 10 Linux komutunu KENDİ DOĞAL HIZINIZLA yazıp Enter'a basın.")
        print("  (Hızlı olmaya çalışmayın; günlük SSH kullanır gibi rahat yazın.)")

        real_flights = []
        for idx, cmd in enumerate(PROMPTS, 1):
            print(f"\n[{idx}/{len(PROMPTS)}]")
            flights = capture_command_timings(cmd)
            real_flights.extend(flights)

        with open(profile_path, "w", encoding="utf-8") as f:
            json.dump({"user": args.user, "timestamp": time.time(), "flights_ms": real_flights}, f, indent=2)
        print(f"\n[+] Ham profil verisi kaydedildi: {profile_path}")

    other_humans = load_other_real_human_profiles(data_dir, exclude_user=safe_user)
    X, y, core_flights = build_training_dataset(real_flights, other_humans=other_humans)
    train_personalized_model(
        X, y, core_flights,
        save_path=save_path,
        username=safe_user,
        set_default=args.set_default,
        epochs=args.epochs,
    )


if __name__ == "__main__":
    main()
