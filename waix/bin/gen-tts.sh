#!/bin/bash
set -euo pipefail
TEXT=${1:-Hola, soy Waix.}
OUT=${2:-/workspace/waix-tts.mp3}
VOICE=${3:-$(cat /workspace/waix-voices/DEFAULT_VOICE 2>/dev/null || echo es-MX-JorgeNeural)}
RATE=${4:--8%}
/workspace/.venv-tts/bin/python - <<PY
import asyncio, edge_tts
async def main():
  await edge_tts.Communicate("""$TEXT""", "$VOICE", rate="$RATE").save("$OUT")
asyncio.run(main())
PY
echo "$OUT"
