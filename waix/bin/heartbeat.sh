#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
ROOT="${WAIX_ROOT:-$HOME/waix}"
mkdir -p "$ROOT/cache" "$ROOT/queue" "$ROOT/logs"
STATE="$ROOT/cache/network.state"
LOG="$ROOT/logs/heartbeat.log"
ts() { date -Is; }
online=0
if ping -c1 -W2 1.1.1.1 >/dev/null 2>&1 || ping -c1 -W2 8.8.8.8 >/dev/null 2>&1; then
  online=1
fi
# also note Tailscale peer if any
if command -v tailscale >/dev/null 2>&1; then
  if tailscale status 2>/dev/null | grep -q cursor; then
    online=1
  fi
fi
if [[ "$online" -eq 1 ]]; then
  echo online > "$STATE"
  echo "$(ts) online" >> "$LOG"
else
  echo offline > "$STATE"
  echo "$(ts) offline" >> "$LOG"
fi
cat "$STATE"
