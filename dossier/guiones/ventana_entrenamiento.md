# ventana_entrenamiento — Ventana de entrenamiento
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (10/10 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir paginación (50 items/página) y filtro texto en pestaña "✅ Tareas"; test de render 200 tareas.
- Componentes: `ventana.py`, `ventana.html`, `ventana.js`, `waix-api.py`, `index.html` (copias), `test_ventana.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `paginar(lista: list, pagina: int, tam=50) -> list`: slice `(pagina-1)*tam : pagina*tam`.
  2. `filtrar_texto(lista: list, query: str) -> list`: `[x for x in lista if query.lower() in str(x).lower()]`.
  3. `api_tareas_paginado(pagina, query) -> dict`: usa `tareas()` → filtrar → paginar → `{items, total, pagina}`.
  4. `ventana.js`: añade input `#filtroTareas` y botones `◀ ▶`; `cargarVentana` usa `/api/tareas?pagina=1&q=`.
  5. `test_render_200() -> bool`: genera 200 tareas dummy → `api_tareas_paginado(1,'')` 50 items; `pagina=4` últimos 50; filtro "urgente" reduce.
- Pruebas: paginación y filtro correctos en 200 items.
- Criterio de terminado: Backstage "✅ Tareas" muestra input filtro, paginación, 200 tareas dummy cargan <1 s.
- Riesgos y cómo evitarlos: RAM — 200 tareas ~200 KB; batería — render <500 ms; sin internet — local.

