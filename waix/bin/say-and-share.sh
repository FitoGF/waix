#!/bin/bash
# Brain → body: Edge Jorge TTS → Pixel → Android share sheet (WhatsApp)
set -euo pipefail
TEXT=${1:?texto}
LABEL=${2:-}
SSH=(ssh -i /home/box/.ssh/id_ed25519_waix -o IdentitiesOnly=yes -o ConnectTimeout=12 -p 8022 u0_aXXX@100.x.x.x)
SCP=(scp -i /home/box/.ssh/id_ed25519_waix -o IdentitiesOnly=yes -P 8022)
VOICE=$(cat /workspace/waix-voices/DEFAULT_VOICE 2>/dev/null || echo es-MX-JorgeNeural)
OUT=/workspace/waix-voices/last-say.mp3
/workspace/waix-pixel/bin/gen-tts.sh "$TEXT" "$OUT" "$VOICE" "-8%"
REMOTE_DIR=/storage/emulated/0/Download/waix-out
REMOTE_FILE=$REMOTE_DIR/waix-$(date +%s).mp3
CACHE=/data/data/com.termux/files/home/waix/cache/audio/last.mp3
"${SSH[@]}" "mkdir -p $REMOTE_DIR ~/waix/cache/audio"
"${SCP[@]}" "$OUT" "u0_aXXX@100.x.x.x:$CACHE"
# also copy to Downloads for share
"${SSH[@]}" "cp -f $CACHE $REMOTE_FILE && termux-share -a send -c audio/mpeg $REMOTE_FILE"
if [[ -n "$LABEL" ]]; then
  echo "LABEL:$LABEL"
fi
echo "SHARED:$REMOTE_FILE"
echo "VOICE:$VOICE"
