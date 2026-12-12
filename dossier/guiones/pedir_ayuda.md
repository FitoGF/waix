# pedir_ayuda — Pedir ayuda
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir deduplicación de pedidos por hash de error y test de integración con `proyectos.py`.
- Componentes: `pedir_ayuda.py`, `proyectos.py`, `ruta_jsonl` (`~/waix/work/pedidos_ayuda.jsonl`), Telegram bot.
- Pasos para el modelo local de 0,5B:
  1. En `pedir_ayuda.py`, `armar_pedido` añade `hash_error = sha256(error.encode()).hexdigest()[:16]`.
  2. `pedir` verifica `hash_error` en `ruta_jsonl` (últimos 100) antes de escribir.
  3. Añadir `estadisticas() -> dict`: `{'total': n, 'unicos': m, 'ultimo': ts}`.
  4. Crear `test_pedir_ayuda.py`: simula 3 fallos iguales → solo 1 pedido en JSONL.
  5. En `proyectos.py`, `intento()` llama `cuando_pedir` con `paso['racha']` y `error`.
- Pruebas:
  - `armar_pedido(..., error='FileNotFound')` → incluye `hash_error`.
  - `pedir` con mismo `hash_error` dos veces → segunda no escribe.
  - `estadisticas()` → claves correctas.
  - `test_pedir_ayuda.py` → 1 entrada en JSONL tras 3 fallos idénticos.
- Criterio de terminado: `waix ayuda-stats` muestra stats; FitoGF recibe Telegram "Waix pidió ayuda: [resumen]" solo la primera vez por error único.
- Riesgos y cómo evitarlos: JSONL grande → rotar cada 500 líneas; Telegram falla → `enviar` reintenta 3 veces, loguea en `pedidos_ayuda_fallidos.jsonl`.

