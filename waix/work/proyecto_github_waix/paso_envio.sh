#!/bin/sh
# paso_envio.sh

LLAVE_PUB="$HOME/.ssh/id_ed25519_github.pub"
ARCHIVO_DESTINO="$HOME/waix/work/github_llave.txt"
LOG_ENVIOS="$HOME/waix/work/envios_github.log"
SCRIPT_TELEGRAM="$HOME/waix/bin/telegram.py"

# Verificar existencia de la llave pública
if [ ! -f "$LLAVE_PUB" ]; then
    echo "No se encontró la llave pública en $LLAVE_PUB"
    exit 1
fi

# Copiar la llave pública al archivo de trabajo
cp "$LLAVE_PUB" "$ARCHIVO_DESTINO"
if [ $? -ne 0 ]; then
    echo "Error al copiar la llave pública"
    exit 1
fi

# Leer el contenido de la llave para el mensaje
CONTENIDO_LLAVE=$(cat "$ARCHIVO_DESTINO")

# Construir el mensaje para Telegram
MENSAJE="Hola! Acá está tu llave pública SSH para GitHub:

$CONTENIDO_LLAVE

Por favor, pegala en: https://github.com/settings/ssh/new

Saludos, Waix"

# Enviar el mensaje vía Telegram
python "$SCRIPT_TELEGRAM" --enviar "$MENSAJE"

# Verificar si el envío fue exitoso
if [ $? -eq 0 ]; then
    # Agregar registro al log con fecha
    FECHA_ACTUAL=$(date "+%Y-%m-%d %H:%M:%S")
    echo "$FECHA_ACTUAL - Envío de llave SSH a GitHub completado" >> "$LOG_ENVIOS"
    echo "Envío exitoso y registrado en el log."
else
    echo "Error al enviar el mensaje por Telegram."
    exit 1
fi
