#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
sshd -p 8022 2>/dev/null || true
termux-wake-lock 2>/dev/null || true
pkill -f 'radar-wa-loop.sh' 2>/dev/null || true
nohup "$HOME/waix/bin/radar-wa-loop.sh" >/dev/null 2>&1 &
echo "body-up: sshd + radar"
pgrep -af 'sshd|radar-wa' || true
