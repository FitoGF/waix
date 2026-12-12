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
    # Backup diario
    TODAY=$(date +'%F')
    OK_FILE="$HOME/waix/work/backup-$TODAY.ok"
    if [ ! -f "$OK_FILE" ] && rclone listremotes 2>/dev/null | grep -q '^gdrive:'; then
        BLOCK="$HOME/waix/work/backup.running"
        if [ ! -f "$BLOCK" ] || [ $(( $(date +%s) - $(stat -c %Y "$BLOCK") )) -ge 10800 ]; then
            touch "$BLOCK"
            ( if sh "$HOME/waix/bin/drive-backup.sh" >> "$HOME/waix/work/backup.log" 2>&1; then
                touch "$OK_FILE"; echo "[$TODAY] Backup diario completado con éxito" >> "$HOME/waix/work/watchdog.log"
              fi; rm -f "$BLOCK" ) &
        fi
    fi

    MODEL="$HOME/waix/models/qwen0.5.gguf"
    CTX="2048"
    if [ -f "$HOME/waix/models/qwen-coder1.5.gguf.off" ]; then
        # Está apagado
        true
    fi

    # Modelo local bajo demanda: solo sin internet o si se pidio (ram.sh cargar)
    W=$HOME/waix/work
    ONLINE=0; curl -s -m5 -o /dev/null https://www.google.com/generate_204 && ONLINE=1
    LPID=$(pgrep -x llama-server | head -1)
    IDLE=99999; [ -f "$W/llm.last" ] && IDLE=$(( $(date +%s) - $(cut -d. -f1 "$W/llm.last") ))
    if [ -f "$W/llm.wanted" ] && [ $(( $(date +%s) - $(stat -c %Y "$W/llm.wanted") )) -gt 600 ] && [ $IDLE -gt 600 ]; then rm -f "$W/llm.wanted"; fi
    WANT=0; [ "$ONLINE" = 0 ] && WANT=1; [ -f "$W/llm.wanted" ] && WANT=1
    if [ "$WANT" = 0 ]; then
        if [ -n "$LPID" ] && [ $IDLE -gt 600 ]; then echo "[$(date)] Online e inactivo: descargo llama-server $LPID" >> $W/watchdog.log; kill "$LPID"; fi
    elif [ -f "$W/llm.paused" ] && [ "$ONLINE" = 1 ]; then
        true
elif ! curl -s -m5 http://127.0.0.1:8080/health >/dev/null 2>&1; then
        echo "[$(date)] /health failed. Restarting llama-server with model $MODEL..." >> ~/waix/work/watchdog.log
        FAIL_COUNT=$((FAIL_COUNT+1))
        if [ $FAIL_COUNT -ge 2 ]; then
            MODEL="$HOME/waix/models/qwen0.5.gguf"
            CTX="2048"
            echo "[$(date)] Fallback a qwen0.5.gguf por fallos consecutivos" >> ~/waix/work/watchdog.log
        fi

        setsid nohup llama-server -m "$MODEL" --host 127.0.0.1 --port 8080 -c "$CTX" -t 4 >~/waix/work/llm.log 2>&1 &
        sleep 10
    else
        FAIL_COUNT=0
    fi

    if ! curl -s -m5 http://127.0.0.1:8787/api/busy >/dev/null 2>&1; then
        echo "[$(date)] /api/busy failed. Restarting waix-api..." >> ~/waix/work/watchdog.log
        sh ~/waix/bin/restart-api.sh
    fi

    # Salud del cuerpo cada 10 min (solo lectura)
    CU=$W/cuerpo.last
AH="";grep -q '"on": *true' $HOME/waix/work/ahorro.json 2>/dev/null&&AH=1
    if [ ! -f "$CU" ] || [ $(( $(date +%s) - $(stat -c %Y "$CU") )) -gt 600 ]; then touch "$CU"; [ -z "$AH" ]&&python ~/waix/bin/cuerpo.py vigilar >/dev/null 2>&1 & fi
    # Telegram (solo si hay token)
    if [ -f "$HOME/.waix/telegram.json" ] && ! kill -0 "$(cat $HOME/waix/work/telegram.pid 2>/dev/null)" 2>/dev/null; then
        setsid nohup python "$HOME/waix/bin/telegram.py" >> "$HOME/waix/work/telegram.log" 2>&1 < /dev/null &
        echo $! > "$HOME/waix/work/telegram.pid"
        echo "[$(date)] telegram.py iniciado" >> ~/waix/work/watchdog.log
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
    if [ "$H" != "03" ] && { [ ! -f "$RTICK" ] || [ $(( $(date +%s) - $(stat -c %Y "$RTICK") )) -ge 120 ]; }; then
        touch "$RTICK"
        RPID=$(cat "$HOME/waix/work/reposo.pid" 2>/dev/null)
        if [ -z "$AH" ]&&{ [ -z "$RPID" ]||! kill -0 "$RPID" 2>/dev/null;};then
            setsid nohup python "$HOME/waix/bin/reposo.py" >> "$HOME/waix/work/entrenar.log" 2>&1 < /dev/null &
            echo $! > "$HOME/waix/work/reposo.pid"
        fi
    fi
    RDONE="$HOME/waix/work/resumen-$(date +%F).ok"
    if [ "$H" -ge 8 ] 2>/dev/null && [ ! -f "$RDONE" ]; then
        touch "$RDONE"; python "$HOME/waix/bin/entrenar.py" --resumen >> "$HOME/waix/work/entrenar.log" 2>&1
    elif false; then
        python "$HOME/waix/bin/entrenar.py" --resumen >> "$HOME/waix/work/entrenar.log" 2>&1
    fi

    sleep $([ -n "$AH" ]&&echo 3600||echo 60)
done
