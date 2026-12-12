# progreso_backstage — Progreso en Backstage
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (6/6 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir filtro por estado (activo/pausa/hecho) y exportar CSV desde Backstage.
- Componentes: `progreso.py`, `estado_chat.py` (existentes), `waix-api.py`, `index.html` (copias), `export_progreso.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `filtrar(proyectos: list, estado: str) -> list`: list comprehension `p['estado']==estado`.
  2. `a_csv(proyectos: list) -> str`: cabecera + filas `slug,estado,paso,ultimo` con `csv.writer` en `StringIO`.
  3. `endpoint_export() -> Response`: `text/csv` attachment `progreso.csv`.
  4. `test_filtro_csv() -> bool`: 3 proyectos mixtos → filtro 'activo' 1 fila; CSV tiene 2 líneas (cabecera+dato).
  5. `ui_boton_export() -> str`: snippet HTML `<button id="expProg">📥 CSV</button>` + fetch.
- Pruebas: filtro y CSV correctos en 3 casos.
- Criterio de terminado: Backstage muestra select "Estado" y botón "📥 CSV" descarga archivo válido.
- Riesgos y cómo evitarlos: RAM — CSV en memoria <50 KB; batería — export <0,1 s; sin internet — local.

