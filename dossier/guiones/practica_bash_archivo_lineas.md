# practica_bash_archivo_lineas — Práctica (bash): crear un archivo con líneas y contarlas
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (2/2 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir test de robustez (archivos vacíos, sin newline final, espacios) y script de auto-corrección.
- Componentes: `lineas.sh`, `mayus.sh`, `bash`, `wc`, `printf`, `tr`.
- Pasos para el modelo local de 0,5B:
  1. En `lineas.sh`, usar `printf 'tren\\nluna\\nmar\\n' > f.txt` y `wc -l < f.txt` (sin `cat`).
  2. Añadir `test_lineas.sh`: casos: normal, vacío, sin newline final, espacios al final → `wc -l` correcto.
  3. En `mayus.sh`, `printf 'NUBE GATO SOL\\n'` (un solo printf).
  4. Crear `corregir_bash.py`: detecta `echo ... | tr` en scripts y sugiere `printf`.
  5. Documentar en `BASH_LINEAS.md` patrón correcto.
- Pruebas:
  - `bash lineas.sh` → imprime `3`.
  - `test_lineas.sh` → 4/4 pass.
  - `bash mayus.sh` → `NUBE GATO SOL`.
  - `corregir_bash.py` en `lineas.sh` viejo → detecta patrón malo.
- Criterio de terminado: `waix bash-practica-lineas` ejecuta tests; FitoGF ve en app (Herramientas → Bash) "Práctica líneas" con botón "Ejecutar" y "Corregir".
- Riesgos y cómo evitarlos: `wc -l` cuenta newlines → `printf` asegura newline final; `tr` innecesario → eliminar.

