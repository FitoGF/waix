# bash_exacto — Bash exacto: separadores y mayúsculas
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (2/2 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir test de regresión automático (bats) y soporte para arrays asociativos en `unir.sh` (compatibilidad bash 4+ / zsh).
- Componentes: `unir.sh`, `test_unir.bats` (nuevo), `.github/workflows/bash.yml` (existente o nuevo).
- Pasos para el modelo local de 0,5B:
  1. Crear `test_unir.bats`: `@test "une args" { run bash unir.sh a b; [ "$output" = "a, b" ] }`, `@test "mayus -M" { run bash unir.sh -M a b; [ "$output" = "A, B" ] }`, `@test "vacio" { run bash unir.sh; [ "$output" = "" ] }`.
  2. Modificar `unir.sh`: detectar `declare -A` support (`bash -c 'declare -A x' 2>/dev/null`); si sí, función `unir_assoc` que une `clave=valor`; mantener POSIX para resto.
  3. Añadir test `@test "assoc" { run bash unir.sh -A clave1=uno clave2=dos; [ "$output" = "clave1=uno, clave2=dos" ] }` (solo si bash 4+).
  4. En workflow: instalar `bats` (apt-get), correr `bats test_unir.bats` en `ubuntu-latest` y `macos-latest`.
  5. Documentar en `README.md` uso de `-A`.
- Pruebas:
  - `bats test_unir.bats` → 3-4 pass.
  - `bash unir.sh -M hola` → "HOLA".
  - `bash unir.sh -A x=1 y=2` → "x=1, y=2" (bash 4+).
  - Workflow verde en Linux y macOS.
- Criterio de terminado: Badge "bash tests passing" en repo; FitoGF ve en app (Proyectos → bash_exacto) "Tests OK".
- Riesgos y cómo evitarlos: `bats` no en Termux → solo CI; `declare -A` falla en bash 3 → `try` en script; sin dependencias externas.

