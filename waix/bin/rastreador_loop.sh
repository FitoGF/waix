#!/data/data/com.termux/files/usr/bin/bash
# Rastreador de uso de Waix: actualiza cada 10 min (GROK 12/12/2026)
while true; do nice -n 19 python3 ~/waix/bin/rastreador_uso.py >/dev/null 2>&1; sleep 600; done
