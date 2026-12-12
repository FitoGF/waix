#!/data/data/com.termux/files/usr/bin/bash
# turno_gemini.sh 11/11 (OK usuario 14:55): turno autónomo de gemini-waix-1 a las 10, 13, 16 y 22 (lo lanza reposo.py).
# Cambio del usuario 15:45: Gemini actúa como MENTOR (yolo) con prohibiciones duras en gemini_politica.toml y GEMINI.md;
# tope 20 min; todo queda en ~/waix/work/gemini_turnos.log. Uso: turno_gemini.sh [--forzar] (prueba manual)
W="$HOME/waix/work"; LOG="$W/gemini_turnos.log"; B="$HOME/waix/bin"; EQ="$HOME/.waix/equipo"
mkdir -p "$W"
log() { echo "[$(date '+%F %T')] $*" >> "$LOG"; }
FORZAR=0; [ "${1:-}" = "--forzar" ] && FORZAR=1
SLOT="$(date +%F)-$(date +%H)"; [ "$FORZAR" = 1 ] && SLOT="manual-$(date +%F-%H%M)"
OK="$W/gemini_turno-$SLOT.ok"
# Pausa (p. ej. la API pidió pago, 402): no corre hasta que el dueño la quite (mantenimiento la puede mover a la papelera).
if [ -f "$W/gemini_pausa" ]; then log "slot $SLOT omitido: en pausa ($(head -c 200 "$W/gemini_pausa"))"; exit 0; fi
[ -f "$OK" ] && { log "slot $SLOT ya hecho"; exit 0; }
LOCK="$W/gemini_turno.lock"
if [ -f "$LOCK" ] && kill -0 "$(cat "$LOCK" 2>/dev/null)" 2>/dev/null; then log "otro turno en curso (PID $(cat "$LOCK")), salgo"; exit 0; fi
echo $$ > "$LOCK"; trap 'rm -f "$LOCK"' EXIT
RAM=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
if [ "${RAM:-0}" -lt 300 ]; then log "slot $SLOT omitido: RAM disponible ${RAM} MB < 300"; exit 0; fi
# Clave: Gemini CLI la guarda en su propio almacén (~/.gemini) al elegir «Use Gemini API Key»; si además está
# exportada en ~/.bashrc, se toma SOLO esa línea, sin mostrarla.
if [ -z "${GEMINI_API_KEY:-}" ] && grep -q '^export GEMINI_API_KEY=' "$HOME/.bashrc" 2>/dev/null; then
  eval "$(grep -m1 '^export GEMINI_API_KEY=' "$HOME/.bashrc")"
fi
N=$(( $(cat "$W/gemini_turno-$(date +%F)-$(date +%H).intentos" 2>/dev/null || echo 0) + 1 ))
[ "$FORZAR" = 0 ] && echo "$N" > "$W/gemini_turno-$(date +%F)-$(date +%H).intentos"
log "slot $SLOT inicio (intento $N, RAM ${RAM} MB)"
cd "$EQ" || exit 1
python "$B/turno_gemini.py" --slot "$SLOT" >> "$LOG" 2>&1; RC=$?
if [ "$RC" = 0 ]; then touch "$OK"; log "slot $SLOT fin ok"
elif [ "$FORZAR" = 0 ] && [ "$N" -ge 3 ]; then touch "$OK"; log "slot $SLOT fin con error rc=$RC (3 intentos, no reintento)"
else log "slot $SLOT fin con error rc=$RC"; fi
exit $RC
