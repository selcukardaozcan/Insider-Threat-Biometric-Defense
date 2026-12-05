#!/bin/bash
# /etc/profile.d/insider_defense_hook.sh
# Transparently wraps SSH sessions in the forkpty C keystroke sensor for ALL Linux users.

if [ -n "$SSH_CLIENT" ] || [ -n "$SSH_TTY" ]; then
    SENSOR_BIN=""
    for candidate in \
        "/usr/local/libexec/insider-defense/keystroke_collector" \
        "/opt/insider-defense/bin/keystroke_collector" \
        "/opt/insider_defense/bin/keystroke_collector" \
        "$HOME/Insider_Deneme/src/sensor/keystroke_collector"
    do
        if [ -x "$candidate" ]; then
            SENSOR_BIN="$candidate"
            break
        fi
    done

    if [ -n "$SENSOR_BIN" ] && [ -S "/var/run/insider_sensor.sock" ]; then
        if [ -z "$INSIDER_SENSOR_ACTIVE" ]; then
            export INSIDER_SENSOR_ACTIVE=1
            exec "$SENSOR_BIN" --silent
        fi
    fi
fi
