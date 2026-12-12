#!/data/data/com.termux/files/usr/bin/bash
# Waix body boot — runs on unlock via Termux:Boot. No cloud required.
set -uo pipefail
ROOT="${WAIX_ROOT:-$HOME/waix}"
mkdir -p "$ROOT/logs" "$ROOT/cache" "$HOME/.termux/boot"
LOG="$ROOT/logs/boot.log"
echo "$(date -Is) boot start" >> "$LOG"

# wake lock so Termux isn't killed as hard
termux-wake-lock 2>/dev/null || true

# SSH nerve (optional for cloud) — body still works if this fails
if ! pgrep -x sshd >/dev/null 2>&1; then
  sshd -p 8022 >>"$LOG" 2>&1 || echo "$(date -Is) sshd fail" >>"$LOG"
else
  echo "$(date -Is) sshd already up" >>"$LOG"
fi

# Local WA radar loop — THIS is the phone brain for day-to-day
if ! pgrep -f 'radar-wa-loop.sh' >/dev/null 2>&1; then
  nohup "$ROOT/bin/radar-wa-loop.sh" >>"$ROOT/logs/radar-wa.log" 2>&1 &
  echo "$(date -Is) radar-wa-loop started pid=$!" >>"$LOG"
else
  echo "$(date -Is) radar already running" >>"$LOG"
fi

# heartbeat network state
[[ -x "$ROOT/bin/heartbeat.sh" ]] && "$ROOT/bin/heartbeat.sh" >>"$LOG" 2>&1 || true

echo "$(date -Is) boot done" >>"$LOG"
termux-toast -s "Waix cuerpo online" 2>/dev/null || true
