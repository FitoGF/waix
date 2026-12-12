# deslizar_para_citar — Deslizar un mensaje para citarlo al escribir
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir cita múltiple (arrastrar varios mensajes), previsualización en burbuja y accesibilidad (teclado: Shift+Click).
- Componentes: `citar.js`, `index_app.html` (chat), `waix-api.py` (si necesita endpoint).
- Pasos para el modelo local de 0,5B:
  1. En `citar.js`: `activarMultiCita(contenedor, alCitar)`: `touchstart`/`mousedown` en mensaje → modo selección; `touchmove`/`mousemove` añade/quita clase `seleccionado`; `touchend`/`mouseup` → `alCitar(lista_textos)`.
  2. Añadir `previsualizar_cita(textos) -> string`: une con `\n> `; limita a 500 chars + "...".
  3. En `index_app.html`: `citaActual` pasa a array `citasActuales[]`; `citarMensaje` empuja; `enviar` incluye todas; tecla `Shift` + click → toggle selección (desktop).
  4. Estilo CSS: `.mensaje.seleccionado { background: #2a2; }`; `#citaBox` muestra chips removibles por cita.
  5. Accesibilidad: `role="listbox"`, `aria-selected`, foco visible.
- Pruebas:
  - `activarMultiCita` con 3 mensajes → `alCitar` recibe array 3 strings.
  - `previsualizar_cita` largo → truncado.
  - Shift+click en desktop → selecciona múltiples.
  - Chips en `#citaBox` → click X elimina esa cita.
- Criterio de terminado: FitoGF en app mantiene pulsado mensaje → modo selección; toca varios → chips en caja de texto; envía con todas las citas; accesible por teclado.
- Riesgos y cómo evitarlos: Touch y mouse unificados → `pointer events` (compatibilidad); sin librerías extra; CSS en `<style>` inline en `index_app.html`.

