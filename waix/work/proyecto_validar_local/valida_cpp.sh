#!/bin/sh
if [ ! -f "$1" ]; then
    echo "error"
    exit 0
fi

if command -v g++ >/dev/null 2>&1; then
    compiler=g++
elif command -v clang++ >/dev/null 2>&1; then
    compiler=clang++
else
    echo "error"
    exit 0
fi

if $compiler -std=c++17 -fsyntax-only "$1" 2>/dev/null; then
    echo "ok"
else
    echo "error"
fi
