#!/bin/sh

# Configuración de watchdog.sh para la tarea "ahorro_bateria"
# Si existe ~/.waix/ahorro.json con on: true, no lance reposo.py y revise el cuerpo cada 3600 s en vez de 600.

AHORRO="$HOME/.waix/ahorro.json"
AHORRO_ON=false
if [ -f "$AHORRO" ] && grep -q '"on": true' "$AHORRO"; then
    AHORRO_ON=true
fi

# Salud del cuerpo cada 10 min (solo lectura)
CU=$W/cuerpo.last
INTERVALO=600
if [ "$AHORRO_ON" = true ]; then
    INTERVALO=3600
fi
if [ ! -f "$CU" ] || [ $(( $(date +%s) - $(stat -c %Y "$CU") )) -gt $INTERVALO ]; then
    touch "$CU"
    python ~/waix/bin/cuerpo.py vigilar >/dev/null 2>&1 &
fi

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

# Entrenamiento en reposo (reposo.py chequea inactividad)
# Si ahorro_bateria está activo, no lanzar reposo.py
if [ "$AHORRO_ON" != true ]; then
    if [ ! -f "$HOME/waix/work/reposo.pid" ] || ! kill -0 "$(cat $HOME/waix/work/reposo.pid 2>/dev/null)" 2>/dev/null; then
        setsid nohup python "$HOME/waix/bin/reposo.py" >> "$HOME/waix/work/reposo.log" 2>&1 < /dev/null &
        echo $! > "$HOME/waix/work/reposo.pid"
        echo "[$(date)] reposo.py iniciado" >> ~/waix/work/watchdog.log
    fi
fi
