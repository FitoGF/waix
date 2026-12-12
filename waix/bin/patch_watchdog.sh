#!/data/data/com.termux/files/usr/bin/bash
with open('/data/data/com.termux/files/home/waix/bin/watchdog.sh', 'r') as f:
    content = f.read()

backup_block = '''    # Backup diario
    TODAY=$(date +'%F')
    OK_FILE="$HOME/waix/work/backup-$TODAY.ok"
    if [ ! -f "$OK_FILE" ] && rclone listremotes 2>/dev/null | grep -q '^gdrive:'; then
        if sh "$HOME/waix/bin/drive-backup.sh" >> "$HOME/waix/work/backup.log" 2>&1; then
            touch "$OK_FILE"
            echo "[$TODAY] Backup diario completado con éxito" >> "$HOME/waix/work/watchdog.log"
        fi
    fi

'''

if 'backup-$TODAY.ok' not in content:
    content = content.replace('while true;', 'while true;\ndo\n' + backup_block)

with open('/data/data/com.termux/files/home/waix/bin/watchdog.sh', 'w') as f:
    f.write(content)
print('watchdog.sh parcheado')
