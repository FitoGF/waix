#!/data/data/com.termux/files/usr/bin/bash
# Abre WhatsApp con las tasas cacheadas (intent SEND). Falta JID para envío sin selector.
F=~/waix/cache/rates.txt; [ -s ~/waix/cache/wa-msg-mayores.txt ] && F=~/waix/cache/wa-msg-mayores.txt
am start -a android.intent.action.SEND -t text/plain -p com.whatsapp --es android.intent.extra.TEXT "$(cat "$F")" >/dev/null
