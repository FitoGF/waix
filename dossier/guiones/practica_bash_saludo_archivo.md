# practica_bash_saludo_archivo — Práctica (bash): crear saludo.txt y mostrar su contenido
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir test de idempotencia (ejecutar 2 veces = mismo resultado) y verificación de encoding UTF-8.
- Componentes: `saludo.sh`, `bash`, `cat`, `file`.
- Pasos para el modelo local de 0,5B:
  1. En `saludo.sh`, `printf 'Hola Waix\\n' > saludo.txt && cat saludo.txt`.
  2. Crear `test_saludo.sh`: ejecuta 3 veces, `diff` salidas, `file -bi saludo.txt` → `text/plain; charset=utf-8`.
  3. Añadir `saludo_seguro.sh`: `set -euo pipefail`, `tmp=$(mktemp)`, `printf ... > "$tmp" && mv "$tmp" saludo.txt`.
  4. Documentar en `BASH_SALUDO.md` atomic write.
- Pruebas:
  - `bash saludo.sh` → `Hola Waix`.
  - `test_saludo.sh` → pass.
  - `saludo_seguro.sh` → archivo atómico.
- Criterio de terminado: `waix bash-practica-saludo` pasa; FitoGF ve en app (Herramientas → Bash) "Práctica saludo" con botón "Ejecutar seguro".
- Riesgos y cómo evitarlos: Escritura parcial → `mv` atómico; encoding → `printf` usa bytes literales.

