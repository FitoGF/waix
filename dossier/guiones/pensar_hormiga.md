# pensar_hormiga — Pensar como hormiga
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (5/5 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir caché de `buscar` por `claves` y test de reutilización de rastro.
- Componentes: `hormiga.py`, `diccionario.json`, `errores.json`, `rastro.json`.
- Pasos para el modelo local de 0,5B:
  1. En `hormiga.py`, `_cache_buscar = {}` en `buscar(cl, ...)`: clave = `tuple(cl) + (dic, errs)`.
  2. Añadir `reutilizar_rastro(tipo, ruta='rastro.json') -> list`: top-5 `claves` más usadas para `tipo`.
  3. Crear `test_hormiga.py`: error repetido 5 veces → `buscar` usa caché 4 veces (contador).
  4. En `pensar`, ordena `claves` por `reutilizar_rastro` antes de `buscar`.
  5. Añadir `limpiar_rastro(dias=30)` en `watchdog.sh`.
- Pruebas:
  - `buscar(('modulonotfound',), ...)` dos veces → segunda usa caché (contador `hits`).
  - `reutilizar_rastro('import')` → lista ordenada.
  - `test_hormiga.py` → `hits == 4`.
  - `limpiar_rastro` → entradas viejas borradas.
- Criterio de terminado: `waix hormiga-stats` muestra hits/misses; FitoGF ve en app (Consejo → Hormiga) "Caché: X% hit rate" y botón "Limpiar rastro".
- Riesgos y cómo evitarlos: Caché crece → max 200 entradas (LRU); `rastro.json` corrupto → `try/except` + backup.

