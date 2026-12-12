#!/data/data/com.termux/files/usr/bin/sh
# Sube canal.md y memoria_compartida.md a Drive (gdrive:Waix/Consejo/) apenas cambian (pedido FitoGF 22/11 14:58)
# 25/11 (GROK, autonomia): tambien sube los adjuntos recientes (capturas) a gdrive:Waix/Consejo/adjuntos/ (solo copia, nunca borra; <=2 dias, <=15 MB)
echo $$ > ~/waix/work/sincro_consejo.pid
D=~/.waix/equipo; ULT=""
while true; do
  M="$(stat -c %Y $D/canal.md $D/memoria_compartida.md $D/adjuntos 2>/dev/null | tr '\n' ' ')"
  if [ "$M" != "$ULT" ]; then
    rclone copy $D/canal.md gdrive:Waix/Consejo/ >/dev/null 2>&1 && rclone copy $D/memoria_compartida.md gdrive:Waix/Consejo/ >/dev/null 2>&1 && ULT="$M"
    rclone copy $D/adjuntos gdrive:Waix/Consejo/adjuntos --max-age 2d --max-size 15M --exclude "live_*" --include "*.png" --include "*.jpg" --include "*.jpeg" --include "*.webp" --include "*.pdf" --include "*.txt" --timeout 60s >/dev/null 2>&1
  fi
  sleep 15
done
