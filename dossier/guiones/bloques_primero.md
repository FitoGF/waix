# bloques_primero — Bloques primero: armar el código con bloques antes de escribir a mano
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (5/5 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir editor visual de bloques (drag-drop) en app que genera `plano.json` y sincroniza con `caja_bloques.json`.
- Componentes: `plano.json`, `armar.py`, `programa_final.py`, `bloque_nuevo.json`, `plano_final.json`, `caja_bloques.json`, `practica_bloques.py`, app WebView.
- Pasos para el modelo local de 0,5B:
  1. Crear `editor_bloques.html`: `<div id="paleta">` (bloques de `caja_bloques.json`), `<div id="lienzo">` (drop zone), JS `Sortable` (local, 20 KB) para drag-drop; botón "Generar plano" → `plano.json` descarga.
  2. Crear `sync_caja.py`: `actualizar_caja(nuevo_bloque) -> bool` valida esquema (nombre, entrada, salida, código, test) y hace `append` atómico a `caja_bloques.json`.
  3. En `practica_bloques.py`: añadir `ejercicio_diario() -> dict` elige bloque aleatorio, pide implementar función faltante (test dado), verifica con `check`; si pasa, `sync_caja.actualizar_caja`.
  4. En `waix-api.py` (copia): `POST /api/bloques/guardar` recibe `plano.json` → guarda en `~/.waix/proyectos/<slug>/plano.json`.
  5. En `index_app.html`: pestaña "Bloques" carga `editor_bloques.html` en iframe; botón "Practicar hoy" llama `practica_bloques.ejercicio_diario`.
- Pruebas:
  - `editor_bloques.html` drag-drop → `plano.json` válido (array de nombres existentes en caja).
  - `sync_caja` rechaza bloque sin test; acepta válido → `caja_bloques.json` crece.
  - `ejercicio_diario` devuelve `{bloque, test_codigo, esperado}`.
  - API guarda plano; app lo lista.
- Criterio de terminado: FitoGF en app "Bloques" arrastra bloques, genera plano, guarda; "Practicar hoy" le da ejercicio, lo resuelve, bloque nuevo aparece en paleta.
- Riesgos y cómo evitarlos: `Sortable` local (no CDN) → copiar `sortable.min.js` a `www/`; `caja_bloques.json` lock → `fcntl` o archivo `.lock`; iframe mismo origen → sin CORS.

