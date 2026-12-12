# practica_py_sandbox_doble_check — Práctica difícil (Python): dos chequeos y salida exacta
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Reforzar `max_seguro` con validación de tipos y prueba de estrés (listas 10⁴ elementos) sin romper el check actual.
- Componentes: `max_seguro.py` (existente), `test_max_seguro.py` (nuevo), `bench_max.py` (nuevo, opcional).
- Pasos para el modelo local de 0,5B:
  1. `validar_entrada(xs) -> bool`: True si `xs` es list y todos `isinstance(x, int)`.
  2. `max_seguro(xs) -> int|None`: si no `validar_entrada` → raise `TypeError`; si vacía → None; sino `max(xs)`.
  3. `test_tipos() -> bool`: pasa lista con str, float, None → espera `TypeError` en cada caso.
  4. `test_vacia_y_un_elemento() -> bool`: `[] → None`, `[5] → 5`.
  5. `bench_opcional() -> float`: mide tiempo con `time.perf_counter` en lista 10⁴ ints; imprime ms.
- Pruebas: `test_tipos` y `test_vacia_y_un_elemento` deben pasar; `bench_opcional` <50 ms en Pixel.
- Criterio de terminado: Botón "🔢 Max seguro" en Backstage ejecuta `max_seguro([3,1,4])` y muestra "4" en toast; botón "⚡ Bench" muestra tiempo.
- Riesgos y cómo evitarlos: RAM — lista 10⁴ ints ≈ 0,8 MB; batería — bench opcional y rápido; sin internet — todo local.

