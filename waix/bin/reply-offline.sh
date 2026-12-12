#!/data/data/com.termux/files/usr/bin/bash
ROOT="${WAIX_ROOT:-$HOME/waix}"
RATES="$ROOT/cache/rates.txt"
MSG="Waix cuerpo local online; cerebro en la nube offline o sin red. Te respondo con full power al volver."
if [[ -f "$RATES" ]]; then
  MSG="$MSG
Últimas tasas cacheadas:
$(cat "$RATES")"
fi
printf '%s\n' "$MSG"
