#!/bin/sh
set -e

if ! rclone listremotes | grep -q '^gdrive:'; then
    echo "Error: el remoto 'gdrive:' no está configurado en rclone." >&2
    exit 1
fi

echo "Creando carpeta remota herramientas..."
rclone mkdir "gdrive:Waix/herramientas"

if [ -d "$HOME/waix/bin" ]; then
    echo "Copiando scripts de bin/ a gdrive:Waix/herramientas/..."
    rclone copy "$HOME/waix/bin" "gdrive:Waix/herramientas"
fi

echo "Herramientas respaldadas en gdrive:Waix/herramientas con éxito."
