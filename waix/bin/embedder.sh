#!/data/data/com.termux/files/usr/bin/bash
# 06/12 GROK: embedder para la búsqueda por sentido (embeddinggemma-300M Q8). Uso: embedder.sh [hilos] [segundos_de_vida] [--no-repack]
# Se llama «llama-embed» (argv[0]) para que el watchdog del modelo de chat no lo confunda con llama-server; sale solo (timeout). Núcleos 0-6.
exec taskset -c 0-6 timeout "${2:-900}" bash -c "exec -a llama-embed $HOME/waix/opt/llama-b9590-dotprod/llama-server -m $HOME/waix/models/embed/embeddinggemma-300M-Q8_0.gguf --embeddings --port 8091 --host 127.0.0.1 -c 512 -b 512 -ub 512 -np 1 -t ${1:-2} --no-webui ${3:-}"
