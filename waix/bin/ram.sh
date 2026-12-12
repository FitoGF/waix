#!/bin/bash
MODE="$1"

if [ "$MODE" = "info" ]; then
    echo "=== FREE -M ==="
    free -m
    echo "=== TOP 10 RSS TERMUX ==="
    ps -eo rss,pid,comm --sort=-rss | head -n 11
    if command -v dumpsys >/dev/null 2>&1; then
        echo "=== DUMPSYS MEMINFO RESUMIDO ==="
        dumpsys meminfo | head -n 30
    fi
elif [ "$MODE" = "liberar" ]; then
    LAST_FILE="$HOME/waix/work/llm.last"
    PAUSED_FILE="$HOME/waix/work/llm.paused"
    
    # Guardar pausa
    touch "$PAUSED_FILE"
    
    SHOULD_KILL=0
    if [ -f "$LAST_FILE" ]; then
        LAST_TS=$(cut -d. -f1 "$LAST_FILE")
        NOW=$(date +%s)
        DIFF=$((NOW - LAST_TS))
        if [ $DIFF -ge 600 ]; then
            SHOULD_KILL=1
        fi
    else
        SHOULD_KILL=1
    fi
    
    if [ $SHOULD_KILL -eq 1 ]; then
        PID=$(python -c "import sys; sys.path.insert(0, '$HOME/waix/bin'); import local_llm as L; print(L._pid_llm() or '')")  # ram 10/11b: en Termux pgrep -x no lo ve (comm=linker64)
        if [ -n "$PID" ]; then
            echo "Llama-server inactivo por +10 min. Deteniendo PID $PID..."
            kill "$PID"
        else
            echo "Llama-server no está corriendo."
        fi
    else
        echo "Llama-server se usó recientemente (<10 min). No se detiene."
        rm -f "$PAUSED_FILE"
    fi
elif [ "$MODE" = "cargar" ]; then
    rm -f $HOME/waix/work/llm.paused; python "$HOME/waix/bin/local_llm.py" --subir && echo "Modelo local cargado (bajo demanda; se descarga tras 10 min sin pedidos)."
elif [ "$MODE" = "apps" ]; then
    echo "=== APPS DISPONIBLES / PACKAGE LIST ==="
    pm list packages -3 | sed 's/package://'
    echo "Usa 'am start -a android.settings.APPLICATION_DETAILS_SETTINGS -d package:PKG' para ver ficha."
else
    echo "Uso: ram.sh {info|liberar|cargar|apps}"
fi
