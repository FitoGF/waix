# motor_estudio — Motor de estudio (juguete)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (5/5 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir benchmark de tokens/s comparado con `llama-server` y test de determinismo.
- Componentes: `motor.py`, `llama-server` (para comparación), `vocab.json` (si existe).
- Pasos para el modelo local de 0,5B:
  1. En `motor.py`, añadir `benchmark(n=1000) -> dict`: `{'tokens_s': float, 'latencia_ms': float}` usando `tokens_per_s`.
  2. Añadir `test_determinismo() -> bool`: misma semilla → misma generación 10 veces.
  3. Crear `comparar_llama.py`: pide a `llama-server` 100 tokens, mide, compara con `motor.py` (solo bigramas).
  4. Añadir `guardar_metricas(ruta='motor_metricas.json')` con timestamp y resultados.
  5. Documentar en `MOTOR_BENCHMARK.md` limitaciones (juguete, no reemplaza).
- Pruebas:
  - `benchmark(100)` → `tokens_s > 0`.
  - `test_determinismo()` → `True`.
  - `comparar_llama.py` → imprime ratio (motor/llama).
  - `guardar_metricas` → archivo JSON válido.
- Criterio de terminado: `waix motor-bench` muestra tokens/s; FitoGF ve en app (Herramientas → Motor) botón "Benchmark" y gráfico histórico.
- Riesgos y cómo evitarlos: CPU 100% → `benchmark` usa `nice -n 10`; `llama-server` apagado → `comparar_llama` salta test.

