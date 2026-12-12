#!/bin/bash
PIDFILE=~/waix/work/watchdog.pid
if [ -f "$PIDFILE" ]; then
    OLD_PID=$(cat "$PIDFILE")
    if kill -0 "$OLD_PID" 2>/dev/null; then
        exit 0
    fi
fi
echo $$ > "$PIDFILE"

FAIL_COUNT=0

while true;
do
    # Backup diario (14/11 OK FitoGF opt: no solapar; respetar .fail del día; lock por PID vivo)
    TODAY=$(date +'%F')
    OK_FILE="$HOME/waix/work/backup-$TODAY.ok"
    FAIL_FILE="$HOME/waix/work/backup-$TODAY.fail"
    if [ ! -f "$OK_FILE" ] && [ ! -f "$FAIL_FILE" ] && rclone listremotes 2>/dev/null | grep -q '^gdrive:'; then
        BLOCK="$HOME/waix/work/backup.running"
        LIVE=0
        if [ -f "$BLOCK" ]; then
            BPID=$(cat "$BLOCK" 2>/dev/null || true)
            if [ -n "$BPID" ] && kill -0 "$BPID" 2>/dev/null; then LIVE=1; fi
            if pgrep -f 'rclone sync .*/waix gdrive:Waix/backup_actual' >/dev/null 2>&1; then LIVE=1; fi
        elif pgrep -f 'rclone sync .*/waix gdrive:Waix/backup_actual' >/dev/null 2>&1; then
            LIVE=1
        fi
        if [ "$LIVE" -eq 0 ]; then
            ( sh "$HOME/waix/bin/drive-backup.sh" >> "$HOME/waix/work/backup.log" 2>&1 ) &
        fi
    fi

    MODEL="$HOME/waix/models/qwen0.5.gguf"
    CTX="2048"
    if [ -f "$HOME/waix/models/qwen-coder1.5.gguf.off" ]; then
        # Está apagado
        true
    fi

    # memoria modular 10/11 (OK usuario 17:23): «solo sube a RAM lo que se usa». llama-server lo levanta el cliente que lo
    # necesita (local_llm.subir: lock + /health) y aquí se descarga tras 10 min sin pedidos aunque reposo corra.
    # (Antes: pgrep -x llama-server nunca lo encontraba en Termux, comm=linker64, y además reposo lo marcaba «ocupado».)
    W=$HOME/waix/work
    if [ ! -f "$W/llm.fijo" ]; then
        RLL=$(python "$HOME/waix/bin/local_llm.py" --descargar-inactivo 600 2>&1 | tail -1)
        case "$RLL" in descargado*) echo "[$(date)] $RLL" >> $W/watchdog.log;; esac
    fi

    # 13/11 OK FitoGF: aviso Tailscale caído (tailscale_vivo)
    if [ -f "$HOME/waix/bin/tailscale_vivo.py" ]; then
        TV=$(python "$HOME/waix/bin/tailscale_vivo.py" 2>/dev/null | tail -1)
        case "$TV" in ok|caido1|reabrir|nada|guardar|enviar) echo "[$(date)] tailscale_vivo=$TV" >> $W/watchdog.log;; esac
    fi

    # 03/11 (OK usuario 17:32): busy con el mismo detail >30 min → reinicio la API (restart-api.sh)
    BJ2=$(curl -s -m5 http://127.0.0.1:8787/api/busy 2>/dev/null)
    if echo "$BJ2" | grep -q '"busy": *true'; then
        DET=$(echo "$BJ2" | sed -n 's/.*"detail": *"\([^"]*\)".*/\1/p' | cksum | cut -d" " -f1)
        if [ "$(cut -d" " -f1 "$W/busy.since" 2>/dev/null)" != "$DET" ]; then echo "$DET $(date +%s)" > "$W/busy.since"
        elif [ $(( $(date +%s) - $(cut -d" " -f2 "$W/busy.since") )) -gt 1800 ]; then
            echo "[$(date)] busy trabado >30 min con el mismo detalle: reinicio waix-api" >> $W/watchdog.log
            rm -f "$W/busy.since"; sh ~/waix/bin/restart-api.sh
        fi
    else rm -f "$W/busy.since"; fi
    if ! curl -s -m5 http://127.0.0.1:8787/api/busy >/dev/null 2>&1; then
        echo "[$(date)] /api/busy failed. Restarting waix-api..." >> ~/waix/work/watchdog.log
        sh ~/waix/bin/restart-api.sh
    fi

    # Salud del cuerpo cada 10 min (solo lectura)
    # ahorro_bateria 02/11 (OK usuario): con ~/.waix/ahorro.json {"on": true} no lanza reposo y revisa el cuerpo cada 3600 s
    AHORRO_ON=0; grep -q '"on": *true' "$HOME/.waix/ahorro.json" 2>/dev/null && AHORRO_ON=1
    CUI=600; [ "$AHORRO_ON" = 1 ] && CUI=3600
    CU=$W/cuerpo.last
    if [ ! -f "$CU" ] || [ $(( $(date +%s) - $(stat -c %Y "$CU") )) -gt $CUI ]; then touch "$CU"; python ~/waix/bin/cuerpo.py vigilar >/dev/null 2>&1 & fi
    # Telegram (solo si hay token)
    if [ -f "$HOME/.waix/telegram.json" ] && ! kill -0 "$(cat $HOME/waix/work/telegram.pid 2>/dev/null)" 2>/dev/null; then
        setsid nohup python "$HOME/waix/bin/telegram.py" >> "$HOME/waix/work/telegram.log" 2>&1 < /dev/null &
        echo $! > "$HOME/waix/work/telegram.pid"
        echo "[$(date)] telegram.py iniciado" >> ~/waix/work/watchdog.log


    fi
    # 27/11 grok-bot: vigilante de mensajes (WhatsApp/Telegram) siempre vivo
    if ! kill -0 "$(cat $HOME/waix/work/vigilante_mensajes.pid 2>/dev/null)" 2>/dev/null; then
        setsid nohup python "$HOME/waix/bin/vigilante_mensajes.py" >> "$HOME/waix/work/vigilante_mensajes.log" 2>&1 < /dev/null &
        echo $! > "$HOME/waix/work/vigilante_mensajes.pid"
        echo "[$(date)] vigilante_mensajes.py iniciado" >> ~/waix/work/watchdog.log
    fi

    # Entrenamiento nocturno 3:00 (entrenar.py chequea Wi-Fi y bateria) y resumen a la manana
    H=$(date +%H); EDONE="$HOME/waix/work/entreno-$(date +%F).ok"
    if [ "$H" = "03" ] && [ ! -f "$EDONE" ]; then
        if python "$HOME/waix/bin/entrenar.py" --n 5 >> "$HOME/waix/work/entrenar.log" 2>&1; then
            tail -1 "$HOME/waix/work/entrenar.log" | grep -q "omitido" || touch "$EDONE"
        fi
    fi
    # Entrenamiento en reposo (reposo.py chequea inactividad 20 min, bateria, red, RAM, lock y cuotas)
    RTICK="$HOME/waix/work/reposo.tick"
    if [ "$H" != "03" ] && [ "$AHORRO_ON" = 0 ] && { [ ! -f "$RTICK" ] || [ $(( $(date +%s) - $(stat -c %Y "$RTICK") )) -ge 120 ]; }; then
        touch "$RTICK"
        RPID=$(cat "$HOME/waix/work/reposo.pid" 2>/dev/null)
        if [ -z "$RPID" ] || ! kill -0 "$RPID" 2>/dev/null; then
            setsid nohup taskset -c 0-6 python "$HOME/waix/bin/reposo.py" >> "$HOME/waix/work/entrenar.log" 2>&1 < /dev/null &
            echo $! > "$HOME/waix/work/reposo.pid"
        fi
    fi
    # 05/12 (GROK, OK FitoGF 13:39): reconectar depuración inalámbrica si se cayó (adb_reconectar.sh tiene candado)
    ATICK="$HOME/waix/work/adb_reconectar.tick"
    if [ ! -f "$ATICK" ] || [ $(( $(date +%s) - $(stat -c %Y "$ATICK") )) -ge 300 ]; then
        touch "$ATICK"
        ( timeout 90 sh "$HOME/waix/bin/adb_reconectar.sh" >> "$HOME/waix/work/adb_reconectar.log" 2>&1 < /dev/null & )
    fi
    # 05/12 (GROK, OK FitoGF): nutridor. Con internet baja conocimiento de las IAs gratis para cuando no haya red.
    # nutrir.py revisa solo: internet, batería >30 % o cargando, chat libre, intervalo (90 min) y tope diario (40 llamadas). Se apaga con ~/waix/work/nutrir.off
    NTICK="$HOME/waix/work/nutrir.tick"
    if [ "$AHORRO_ON" = 0 ] && { [ ! -f "$NTICK" ] || [ $(( $(date +%s) - $(stat -c %Y "$NTICK") )) -ge 300 ]; }; then
        touch "$NTICK"
        ( timeout 900 python "$HOME/waix/bin/nutrir.py" --si-toca >> "$HOME/waix/work/nutrir.log" 2>&1 < /dev/null & )
    fi
    RDONE="$HOME/waix/work/resumen-$(date +%F).ok"
    if [ "$H" -ge 8 ] 2>/dev/null && [ ! -f "$RDONE" ]; then
        touch "$RDONE"; python "$HOME/waix/bin/entrenar.py" --resumen >> "$HOME/waix/work/entrenar.log" 2>&1
    elif false; then
        python "$HOME/waix/bin/entrenar.py" --resumen >> "$HOME/waix/work/entrenar.log" 2>&1
    fi

    # 05/12 (GROK, pedido FitoGF 12:41): monitor de subidas/descargas para la barra de progreso de la app. Se apaga con ~/waix/work/transferencias.off
    TPID=$(cat "$HOME/waix/work/transferencias.pid" 2>/dev/null)
    if [ ! -f "$HOME/waix/work/transferencias.off" ] && { [ -z "$TPID" ] || ! kill -0 "$TPID" 2>/dev/null; }; then
        setsid nohup python "$HOME/waix/bin/transferencias.py" >> "$HOME/waix/work/transferencias.log" 2>&1 < /dev/null &
    fi

    sleep 60
done
