# Manual: deslizar_para_citar

Proyecto activo (chat app). Workdir: `~/waix/work/deslizar_para_citar/`.
Se edita la **COPIA** `index_app.html` — nunca `~/waix/www/index.html` sin OK.

## API (citar.js)

- `esSwipe(dx, dy, umbral=60)` → horizontal si `abs(dx)>=umbral` y `abs(dy)<abs(dx)/2`
- `textoCita(texto, max=120)` → normaliza y recorta con `…`
- `armarMensaje(cita, texto)` → prefijo `[Respondiendo a: «…»]` si hay cita
- `activarSwipe(el, alCitar)` → touchstart/move/end + `translateX` ±80 + `changedTouches`

## Paso 4 (conectar)

1. `citaActual = ''`
2. `function citarMensaje(t)` → `citaActual = textoCita(t)` y muestra `#citaBox`
3. Dentro de `add(...)` tras crear `d`: `activarSwipe(d, citarMensaje)`
4. Al enviar: `armarMensaje(citaActual, texto)` luego `citaActual=''` y ocultar `citaBox`
5. Conservar **Bóveda** y **Backstage**

## Anti-fallo

- Primer carácter del guardado: código (`<` / `f`), **nunca** `{` (plan JSON).
- No reescribir el HTML entero: parchear / agregar.
