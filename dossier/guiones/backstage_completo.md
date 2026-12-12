# backstage_completo — Backstage completo
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (5/5 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir filtros por tipo, búsqueda textual y exportar JSONL de eventos visibles.
- Componentes: `eventos_bg.py`, `sesion_eventos.py`, `mezclar.py`, `waix-api.py` (copia), `index.html` (Backstage panel).
- Pasos para el modelo local de 0,5B:
  1. En `mezclar.py`: añadir `filtrar(eventos, tipo=None, texto=None, desde=None, hasta=None) -> list` aplica filtros en cadena.
  2. En `waix-api.py` (copia): `GET /api/events?tipo=entrenamiento&texto=fallo&desde=123` → usa `mezclar.filtrar`.
  3. En `index.html`: inputs "Filtrar tipo (select)", "Buscar texto", "Desde/hasta (datetime-local)"; botón "Aplicar" recarga tabla via fetch.
  4. Añadir botón "Exportar JSONL": `fetch` con mismos params → `blob` → `a.download='eventos_<timestamp>.jsonl'`.
  5. Añadir `eventos_bg.py`: `rotar_logs(max_mb=10)` → si `eventos_bg.jsonl` > max, mueve a `eventos_bg_<fecha>.jsonl` y vacía.
- Pruebas:
  - `filtrar` con lista mock → respeta todos los filtros combinados.
  - API con params → devuelve solo coincidentes.
  - UI: escribir "error" → tabla muestra solo eventos con "error".
  - Exportar → archivo descargado con líneas JSON válidas.
  - `rotar_logs` con archivo 15 MB → crea rotado, original <1 MB.
- Criterio de terminado: FitoGF en Backstage filtra, busca, exporta; rotación automática cada 10 MB (check en `cron.py`).
- Riesgos y cómo evitarlos: JSONL grande → streaming en export (no cargar todo en RAM); `rotar_logs` atómico (rename); índices en memoria → no, filtrar línea a línea.

