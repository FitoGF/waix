# prioridad_pendientes — Pendientes primero
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir métricas de acierto (precision@1) y persistencia de log de elecciones en JSONL rotado (max 1000 líneas).
- Componentes: `prioridad.py` (existente), `metricas_prioridad.py` (nuevo), `log_prioridad.jsonl` (existente, rotar).
- Pasos para el modelo local de 0,5B:
  1. `rotar_log(ruta: str, max_lineas=1000) -> None`: lee todo, deja últimas `max_lineas`, sobrescribe.
  2. `registrar(ev, eleccion) -> None`: añade línea JSON `{t, eleccion, n_pendientes}` y llama `rotar_log`.
  3. `precision_at_1(log_ruta: str, ventana=50) -> float`: cuenta aciertos (elección == 'urgente' y había urgentes) / min(ventana, len).
  4. `test_rotacion() -> bool`: escribe 1500 líneas → archivo tiene 1000.
  4. `test_metrica() -> bool`: log sintético 100 entradas → precision calculable.
  5. `endpoint_metricas() -> dict`: `{"precision_50": x, "total_registros": n}` para Backstage.
- Pruebas: rotación y métrica correctas en sintéticos.
- Criterio de terminado: Pestaña "📊 Prioridad" en Backstage muestra precision@50 y botón "🔄 Rotar log" funciona.
- Riesgos y cómo evitarlos: RAM — log 1000 líneas ≈ 200 KB; batería — rotación solo al escribir; sin internet — local.

