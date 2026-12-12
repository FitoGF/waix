# Clase: no pisar un archivo bueno

## Regla
Antes de reescribir un `.py`, **prueba lo que ya está**. Si la prueba pasa, no lo toques.

## Pasos (EN prompt for Waix)
1. Run the project check on the current file.
2. If it prints OK → stop. Do not write a new version.
3. If it fails → change only the broken part; never `from historial import ...` inside `historial.py`.
4. Keep a backup: copy to `archivo.bak` before any rewrite.

## Ejercicio corto (EN)
Write a function `debe_reescribir(ok: bool) -> bool` that returns False when ok is True (file already good), and True only when ok is False. Print `R=` + the boolean for ok=True.

Pista 1: if the check passed, rewriting is the bug.
Pista 2: `return not ok`.
Sin solución larga.
