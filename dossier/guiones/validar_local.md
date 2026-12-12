# validar_local — Validar en local antes de la nube (Swift estático, C++ con g++/clang++)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir validación Rust (`rustc --emit=metadata -o /dev/null`) y test matrix 3 lenguajes × 5 casos.
- Componentes: `valida_swift.py`, `valida_cpp.sh`, `decidir.js`, `antes_nube.py` (existentes), `valida_rust.sh` (nuevo), `test_validar.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `valida_rust.sh`: `rustc --edition 2021 --emit=metadata -o /dev/null "$1" 2>/dev/null && echo ok || echo fail`.
  2. `actualizar_decidir.js`: añade caso `"rust"` → llama `valida_rust.sh`.
  3. `test_matrix() -> bool`: 15 archivos (5 ok, 5 error sintaxis, 5 error tipos por lang) → salida esperada cada uno.
  4. `test_antes_nube() -> bool`: `subir(archivo_ok, valida_x, nube_mock)` → "nube"; `subir(archivo_fail, ...)` → "corregir".
  5. `benchmark() -> float`: 15 validaciones mide total ms.
- Pruebas: matrix 15/15; `antes_nube` correcto; bench <2 s (rustc más lento).
- Criterio de terminado: Backstage "✅ Validar local" botón "🧪 Matrix 15" → "15/15 OK"; muestra tiempos por lenguaje.
- Riesgos y cómo evitarlos: RAM — rustc usa ~100 MB temporal; lanzar solo en test, no en producción; batería — bench opcional; sin internet — local (rustc instalado en Termux).

