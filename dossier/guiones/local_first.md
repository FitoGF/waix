# local_first — Resolver yo primero
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (3/3 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir métricas de uso local vs nube y test de regresión para `hook.py`.
- Componentes: `localizar.md`, `localfirst.py`, `hook.py`, `agent()` en `proyectos.py` o `waix-api.py`.
- Pasos para el modelo local de 0,5B:
  1. En `localfirst.py`, añadir `registrar_uso(local=True/False) -> None`: append a `~/waix/work/local_first_metricas.jsonl` con `{'ts': now, 'local': bool}`.
  2. Modificar `hook.py` para llamar `registrar_uso(local=True)` antes de `local_chat` y `registrar_uso(local=False)` antes de `colmena`.
  3. Crear `test_local_first.py`: mock `agent()` con 5 pedidos locales y 3 nube, verifica métricas.
  4. Añadir `reporte_local_first.py` con `resumen(dias=7) -> dict`: `% local`, `total_pedidos`, `ultima_nube`.
  5. En `watchdog.sh`, ejecutar `reporte_local_first.py` diario y avisar si `% local < 80%`.
- Pruebas:
  - `es_local_first('crea archivo.py')` → `True`.
  - `hook.py` en `agent()` → métricas se escriben.
  - `test_local_first.py` → conteos correctos.
  - `resumen(7)` → claves esperadas.
- Criterio de terminado: `waix local-first-stats` muestra % local; FitoGF ve en app (Consejo → Local-first) gráfico semanal y alerta si baja de 80%.
- Riesgos y cómo evitarlos: I/O métricas → batch cada 10 writes; `hook.py` roto → test unitario obligatorio en CI.

