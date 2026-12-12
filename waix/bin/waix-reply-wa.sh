#!/bin/bash
# Prepare a WA reply without typing: Edge Jorge audio + clipboard text + termux-share sheet
set -euo pipefail
TEXT=${1:?texto de respuesta}
MODE=${2:-both}  # audio|text|both
SSH=(ssh -i /home/box/.ssh/id_ed25519_waix -o IdentitiesOnly=yes -o ConnectTimeout=12 -p 8022 u0_aXXX@100.x.x.x)
SCP=(scp -i /home/box/.ssh/id_ed25519_waix -o IdentitiesOnly=yes -P 8022)
VOICE=$(cat /workspace/waix-voices/DEFAULT_VOICE 2>/dev/null || echo es-MX-JorgeNeural)
OUT=/workspace/waix-voices/last-reply.mp3
CACHE=/data/data/com.termux/files/home/waix/cache/audio/last.mp3
REMOTE_DIR=/storage/emulated/0/Download/waix-out

# Always put text on Pixel clipboard for long-press paste (never type via AnyDesk)
"${SSH[@]}" "termux-clipboard-set $(printf %q "$TEXT")"

if [[ "$MODE" == "text" ]]; then
  echo "CLIPBOARD_SET"
  echo "NEXT: AnyDesk → WhatsApp chat → long-press paste → send. No typing."
  exit 0
fi

/workspace/waix-pixel/bin/gen-tts.sh "$TEXT" "$OUT" "$VOICE" "-8%"
"${SSH[@]}" "mkdir -p $REMOTE_DIR ~/waix/cache/audio"
"${SCP[@]}" "$OUT" "u0_aXXX@100.x.x.x:$CACHE"
REMOTE_FILE=$REMOTE_DIR/waix-reply-$(date +%s).mp3
"${SSH[@]}" "cp -f $CACHE $REMOTE_FILE && termux-share -a send -c audio/mpeg $REMOTE_FILE"
echo "SHARED:$REMOTE_FILE"
echo "CLIPBOARD_SET"
echo "NEXT: share sheet → WhatsApp → contact. Optional paste label from clipboard. Never type key-by-key. Never Drive."
