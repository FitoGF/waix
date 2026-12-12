#!/data/data/com.termux/files/usr/bin/bash
ROOT="${WAIX_ROOT:-$HOME/waix}"
echo "WAIX BODY STATUS"
echo "network: $(cat "$ROOT/cache/network.state" 2>/dev/null || echo unknown)"
echo "rates_cache: $(ls -la "$ROOT/cache/rates.txt" 2>/dev/null || echo missing)"
echo "model: $(ls -lh "$ROOT/models/"*.gguf 2>/dev/null | awk '{print $5,$9}' || echo missing)"
echo "llama-cli: $(command -v "$ROOT/llama.cpp/build/bin/llama-cli" 2>/dev/null || ls "$ROOT/llama.cpp/build/bin/llama-cli" 2>/dev/null || echo missing)"
echo "queue: $(ls "$ROOT/queue" 2>/dev/null | wc -l) items"
free -h | head -2
