# bioguilds — BioGuilds: juego HTML5 (Hogar, mapa, combate, captura)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (14/14 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir sistema de misiones diarias, guardado en IndexedDB (más capacidad que localStorage) y modo offline-first con Service Worker.
- Componentes: `index.html`, `game.js`, `hogar.js`, `mapa.js`, `combate.js`, `captura.js`, `guardar.js`, `sw.js` (nuevo), `db.js` (nuevo, IndexedDB wrapper).
- Pasos para el modelo local de 0,5B:
  1. Crear `db.js`: `abrir() -> promise(IDBDatabase)`, `guardar(clave, valor)`, `cargar(clave) -> promise`, `listar() -> promise[]`; usa `idb` pattern simple (sin librería).
  2. Modificar `guardar.js`: usa `db.guardar('partida', estado)`; `cargarPartida` usa `db.cargar`.
  3. Crear `misiones.js`: `generar_diarias() -> list[dict]` (3 misiones: "alimentar 3 veces", "ganar 2 combates", "explorar 5 tiles"); `verificar_misiones(estado) -> list[completadas]`.
  4. Crear `sw.js`: cachea `index.html`, `game.js`, `*.js`, `*.png`; `fetch` event → cache first, luego network; `activate` limpia caches viejos.
  5. En `index.html`: registrar `sw.js`; botón "Misiones" muestra panel con progreso; recompensas (exp, items) al completar.
- Pruebas:
  - `db.abrir()` → resolve con DB; `guardar`/`cargar` roundtrip.
  - `generar_diarias()` → 3 misiones con campos `tipo, objetivo, progreso, recompensa`.
  - `verificar_misiones` con estado mock → marca completadas.
  - `sw.js` en Chrome DevTools → cache hit en reload offline.
  - Juego funciona sin red tras primera carga.
- Criterio de terminado: FitoGF abre juego en app (WebView) → "Funciona offline" badge; panel "Misiones" diario con recompensas; partida persiste tras cerrar app.
- Riesgos y cómo evitarlos: IndexedDB async → `await` en todo; SW scope `/work/bioguilds/`; cache <50 MB; `localStorage` fallback si IndexedDB falla (privado Safari).

