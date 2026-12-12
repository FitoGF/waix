#!/data/data/com.termux/files/usr/bin/bash
# Interactive / one-shot Waix offline chat
set -euo pipefail
ROOT="${WAIX_ROOT:-$HOME/waix}"
CLI="$ROOT/llama.cpp/build/bin/llama-cli"
MODEL="$ROOT/models/qwen2.5-3b-instruct-q4_k_m.gguf"
SYS="$ROOT/prompts/waix-system.txt"
PROMPT="${*:-}"
if [[ ! -x "$CLI" ]]; then
  echo "llama-cli missing at $CLI" >&2
  exit 1
fi
if [[ ! -f "$MODEL" ]]; then
  echo "model missing at $MODEL" >&2
  exit 1
fi
SYS_TEXT=$(cat "$SYS" 2>/dev/null || echo "Eres Waix. Responde breve en español.")
# Keep context small for Pixel 3 RAM
ARGS=(-m "$MODEL" -c 512 -n 96 -t 4 --temp 0.7 --no-display-prompt)
if [[ -n "$PROMPT" ]]; then
  FULL="System: $SYS_TEXT

User: $PROMPT
Assistant:"
  exec "$CLI" "${ARGS[@]}" -p "$FULL"
else
  # interactive: prepend system via -p empty then chat mode if supported
  echo "Waix offline. Escribe /exit para salir."
  exec "$CLI" "${ARGS[@]}" -p "System: $SYS_TEXT

User: Presentate en una frase.
Assistant:"
fi
