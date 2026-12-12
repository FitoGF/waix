#!/bin/sh
# 14/11 OK FitoGF (opt): un solo backup a la vez; tps más bajo; 403 → fail del día
set -e

LOCK="$HOME/waix/work/backup.lock"
RUNNING="$HOME/waix/work/backup.running"
TODAY=$(date +'%F')
OK_FILE="$HOME/waix/work/backup-$TODAY.ok"
FAIL_FILE="$HOME/waix/work/backup-$TODAY.fail"

if [ -f "$OK_FILE" ] || [ -f "$FAIL_FILE" ]; then
    echo "Backup del día ya cerrado ($OK_FILE / $FAIL_FILE); salgo."
    exit 0
fi

# flock si existe; si no, lock por PID
if command -v flock >/dev/null 2>&1; then
    exec 9>"$LOCK"
    if ! flock -n 9; then
        echo "Otro backup tiene el flock; salgo."
        exit 0
    fi
else
    if [ -f "$RUNNING" ]; then
        old=$(cat "$RUNNING" 2>/dev/null || echo "")
        if [ -n "$old" ] && kill -0 "$old" 2>/dev/null; then
            echo "Backup PID $old sigue vivo; salgo."
            exit 0
        fi
    fi
fi

# si ya hay rclone de Waix backup, no duplicar
if pgrep -f 'rclone sync .*/waix gdrive:Waix/backup_actual' >/dev/null 2>&1; then
    echo "rclone de backup_actual ya corre; salgo."
    exit 0
fi

echo $$ > "$RUNNING"
trap 'rm -f "$RUNNING"' EXIT INT TERM

if ! rclone listremotes | grep -q '^gdrive:'; then
    echo "Error: remoto gdrive: no configurado." >&2
    exit 1
fi

FECHA=$(date +'%Y%m%d-%H%M')
DEST="gdrive:Waix/backup_actual"
ARCH="gdrive:Waix/backups/$FECHA"
# tps más conservador (antes 8 → 2) para no quemar cuota
RC="--fast-list --tpslimit 2 --tpslimit-burst 2 --transfers 1 --checkers 2 --retries 2 --low-level-retries 3 $DRY"
TMP_DIR="$HOME/waix/work/backup_$FECHA"
mkdir -p "$TMP_DIR"

echo "Iniciando backup a $DEST (reemplazados en $ARCH)..."

mark_fail() {
    echo "$(date -Is) FAIL: $*" >> "$FAIL_FILE"
    echo "Backup marcado FAIL del día: $*" >&2
}

# 1. Listado de modelos
ls -l "$HOME/waix/models" > "$TMP_DIR/modelos.txt"
if ! rclone copy "$TMP_DIR/modelos.txt" "$DEST" $RC 2>"$TMP_DIR/err1.txt"; then
    if grep -q 'RATE_LIMIT_EXCEEDED\|rateLimitExceeded\|403' "$TMP_DIR/err1.txt" 2>/dev/null; then
        mark_fail "403/rate limit en copy modelos"
        cat "$TMP_DIR/err1.txt" >&2
        rm -rf "$TMP_DIR"
        exit 3
    fi
    cat "$TMP_DIR/err1.txt" >&2
    rm -rf "$TMP_DIR"
    exit 1
fi
rm -rf "$TMP_DIR"

# 2. ~/waix
if ! rclone sync "$HOME/waix" "$DEST/waix" $RC --backup-dir "$ARCH/waix"     --exclude "models/*.gguf*" --exclude "work/**" --exclude "logs/**"     --exclude "backups/**" --exclude "sandbox/**" --exclude "apk-src/**"     --exclude "**/__pycache__/**" --exclude "*.bak*" --exclude "*.log"     --exclude "*roto*" --exclude "cache/**" --stats 3s --stats-one-line --stats-log-level NOTICE 2>"$HOME/waix/work/backup_err_waix.txt"; then
    if grep -q 'RATE_LIMIT_EXCEEDED\|rateLimitExceeded\|Error 403' "$HOME/waix/work/backup_err_waix.txt" 2>/dev/null; then
        mark_fail "403/rate limit en sync waix"
        exit 3
    fi
    grep -v "NOTICE: .*ETA" "$HOME/waix/work/backup_err_waix.txt" >&2
    exit 1
fi

# 3. ~/.waix selectivo
rclone copy "$HOME/.waix" "$DEST/dot_waix" $RC     --include "lecciones.md"     --include "casos.jsonl"     --include "memoria.md" || true

# 4. apk-src sin builds
if [ -d "$HOME/waix/apk-src" ]; then
    rclone sync "$HOME/waix/apk-src" "$DEST/apk-src" $RC --backup-dir "$ARCH/apk-src"         --exclude "**/build/**" --exclude "**/.gradle/**" || true
fi

touch "$OK_FILE"
echo "Backup completado con éxito en $DEST"
