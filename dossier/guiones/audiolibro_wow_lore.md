# audiolibro_wow_lore — Audiolibro: World of Warcraft (Lore)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (5/5 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir índice interactivo (capítulos clicables) y control de velocidad de narración (0.5x–2x) en la app.
- Componentes: `narrar.py`, `capitulo_*.md`, `index.html` (nuevo para app), `voz.py` (Edge TTS), app WebView.
- Pasos para el modelo local de 0,5B:
  1. Crear `indice.json`: `[{'cap':1,'titulo':'Titanes...','archivo':'capitulo_01.md'},...]` generado por script.
  2. Modificar `narrar.py`: añadir `generar_indice() -> list[dict]` que lee `capitulo_*.md` y extrae primer `# `.
  3. Crear `player.html`: `<audio id="a" controls>`, `<select id="vel">` (0.5,1,1.5,2), JS `fetch('/api/audiolibro/cap/<n>')` → blob → `audio.src`; `audio.playbackRate = vel.value`.
  4. En `waix-api.py` (copia): ruta `GET /api/audiolibro/cap/<int:n>` → lee `.md`, `limpiar`, `voz.sintetizar` → devuelve `audio/wav`.
  5. En `index_app.html`: botón "Audiolibro WoW" abre `player.html` en iframe/modal.
- Pruebas:
  - `generar_indice()` → 6 entradas con claves correctas.
  - `/api/audiolibro/cap/1` devuelve WAV válido (header RIFF).
  - `player.html` cambia velocidad sin recargar.
  - Botón en app abre player.
- Criterio de terminado: FitoGF abre "Audiolibro WoW" en app, elige capítulo, ajusta velocidad, escucha offline; progreso guardado en `localStorage`.
- Riesgos y cómo evitarlos: WAV pesados → sintetizar bajo demanda (streaming chunked); `voz.py` ya usa Edge TTS offline; limpiar markdown antes de TTS; cachear últimos 3 capítulos en `/tmp`.

