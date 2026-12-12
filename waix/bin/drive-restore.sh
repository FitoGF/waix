#!/bin/sh
set -e

if ! rclone listremotes | grep -q '^gdrive:'; then
    echo "Error: el remoto 'gdrive:' no está configurado en rclone." >&2
    exit 1
fi

if [ -z "$1" ]; then
    echo "Backups disponibles en gdrive:Waix/backups/:
" 
    rclone lsf gdrive:Waix/backups/
    echo "
Uso: drive-restore.sh <FECHA> (ej. 20261026-1200)"
    exit 0
fi

FECHA="$1"
SRC="gdrive:Waix/backups/$FECHA"
DEST="$HOME/waix-restore/$FECHA"

if ! rclone lsf "$SRC" >/dev/null 2>&1; then
    echo "Error: No se encontró el backup con fecha $FECHA en $SRC" >&2
    exit 1
fi

echo "Restaurando desde $SRC hacia $DEST (sin sobrescribir directamente)..."
mkdir -p "$DEST"
rclone copy "$SRC" "$DEST"
echo "Restauración de prueba completada en $DEST"
