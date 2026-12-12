#!/data/data/com.termux/files/usr/bin/bash
# 25/11 (GROK): ya no usa pgrep -f. Mata solo PID exactos de waix-api.py (pidfile o lectura exacta de /proc/<pid>/cmdline).
mkdir -p ~/waix/work
PF=~/waix/work/waix-api.pid
PIDS=""
for d in /proc/[0-9]*; do
  p=${d#/proc/}
  [ "$p" = "$$" ] && continue
  c=$(tr '\0' ' ' < "$d/cmdline" 2>/dev/null)
  case "$c" in
    "python "*"/bin/waix-api.py"|"python "*"/bin/waix-api.py ") PIDS="$PIDS $p";;
  esac
done
for p in $PIDS; do kill "$p" 2>/dev/null; done
sleep 1
setsid nohup python ~/waix/bin/waix-api.py > ~/waix/logs/api.log 2>&1 </dev/null &
echo $! > "$PF"
sleep 3; curl -s -m3 127.0.0.1:8787/api/status | head -c 60; echo
