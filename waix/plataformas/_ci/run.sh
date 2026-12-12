#!/usr/bin/env bash
# Corre las pruebas de cada subcarpeta de plataformas/. Convención por archivo:
#   X.cpp  → compila (g++/clang++/cl) y compara con X.esperado.txt
#   X.sh   → bash en todos los SO; X.zsh → zsh (macOS); X.swift → swift (macOS); X.ps1 → job PowerShell (Windows)
os="$1"; fallos=0; cd "$(dirname "$0")/.."
cmp_out() { # nombre salida esperado_file
  if [ -f "$3" ] && [ "$(printf '%s' "$2" | tr -d '\r')" != "$(tr -d '\r' < "$3")" ]; then echo "FALLO $1: $(printf '%s' "$2" | head -c 300)"; fallos=$((fallos+1)); else echo "OK $1"; fi; }
for d in */; do d="${d%/}"; [ "$d" = "_ci" ] && continue; [ -n "$CARPETA" ] && [ "$d" != "$CARPETA" ] && continue
  echo "== $d ($os)"; f0=$fallos
  for f in "$d"/*.cpp; do [ -e "$f" ] || continue; b="${f%.cpp}"
    for cc in g++ clang++; do command -v $cc >/dev/null || continue
      if $cc -std=c++17 -O1 -Wall -o "$b.$cc.exe" "$f" 2> err.txt; then cmp_out "$f [$cc]" "$("./$b.$cc.exe" 2>&1)" "$b.esperado.txt"; else echo "FALLO compilar $f [$cc]: $(head -c 400 err.txt)"; fallos=$((fallos+1)); fi; done
    if [ "$os" = "Windows" ] && command -v cl >/dev/null; then
      if MSYS2_ARG_CONV_EXCL='*' cl /nologo /EHsc /std:c++17 "$f" /Fe:"$b.msvc.exe" > err.txt 2>&1; then cmp_out "$f [msvc]" "$("./$b.msvc.exe" 2>&1)" "$b.esperado.txt"; else echo "FALLO compilar $f [msvc]: $(tail -c 400 err.txt)"; fallos=$((fallos+1)); fi; fi
  done
  for f in "$d"/*.sh; do [ -e "$f" ] || continue; cmp_out "$f [bash]" "$(bash "$f" 2>&1)" "${f%.sh}.esperado.txt"; done
  if [ "$os" = "macOS" ]; then
    for f in "$d"/*.zsh; do [ -e "$f" ] || continue; cmp_out "$f [zsh]" "$(zsh "$f" 2>&1)" "${f%.zsh}.esperado.txt"; done
    for f in "$d"/*.swift; do [ -e "$f" ] || continue; cmp_out "$f [swift]" "$(swift "$f" 2>&1)" "${f%.swift}.esperado.txt"; done
  fi
  [ $fallos -gt $f0 ] && malas="$malas $d"
done
echo "RESUMEN $os fallos=$fallos${malas:+ carpetas:$malas}"; [ $fallos -eq 0 ]
