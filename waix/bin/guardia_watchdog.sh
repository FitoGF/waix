#!/data/data/com.termux/files/usr/bin/sh
# 07/12 GROK (mentoria 12h): guardia del vigilante. El watchdog se murio sin aviso el 07/12 06:13 (posible cierre de Android).
# Lo corre termux-job-scheduler cada 15 min: si watchdog.sh no esta vivo lo relanza igual que boot.sh. Quitar: termux-job-scheduler --cancel --job-id 1207
P=$(cat ~/waix/work/watchdog.pid 2>/dev/null)
if [ -n "$P" ] && kill -0 "$P" 2>/dev/null && tr '\0' ' ' < /proc/$P/cmdline 2>/dev/null | grep -q 'watchdog.sh'; then exit 0; fi
echo "[$(date)] guardia: watchdog no estaba vivo, lo relanzo" >> ~/waix/work/watchdog.log
setsid nohup sh ~/waix/bin/watchdog.sh >/dev/null 2>&1 </dev/null &
