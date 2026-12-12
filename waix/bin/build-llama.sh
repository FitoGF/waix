#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
ls -lh ~/waix/models/*.gguf
pkg install -y git cmake clang make
mkdir -p ~/waix
if [[ ! -d ~/waix/llama.cpp/.git ]]; then
  git clone --depth 1 https://github.com/ggerganov/llama.cpp.git ~/waix/llama.cpp
fi
cd ~/waix/llama.cpp
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
ls -lh build/bin/llama-* 2>/dev/null || ls -lh build/bin/ | head
echo BUILD_OK
