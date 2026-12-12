#!/data/data/com.termux/files/usr/bin/bash
# uso: safe-restart.sh <backupdir>  — reinicia API; si no responde en 15s, restaura backup
D="$1"; sleep 1
bash ~/waix/bin/restart-api.sh >/dev/null 2>&1
for i in $(seq 15); do curl -s -m2 127.0.0.1:8787/api/status >/dev/null && { echo "$(date) ok $D" >> ~/waix/logs/self.log; exit 0; }; sleep 1; done
P=$(cat "$D/PATH"); cp "$D/$(basename "$P")" "$P"
echo "$(date) ROLLBACK $D" >> ~/waix/logs/self.log
bash ~/waix/bin/restart-api.sh >/dev/null 2>&1
