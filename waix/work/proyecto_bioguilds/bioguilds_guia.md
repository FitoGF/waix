# Guía BioGuilds (para Waix)

Objetivo: un juego 2D en HTML5 + JavaScript con `<canvas>`, sin dependencias, sin CDN ni Firebase. Un archivo por paso en `~/waix/work/bioguilds/`. Se ve en http://127.0.0.1:8787/work/bioguilds/index.html.

Reglas: no instales nada; archivos chicos (menos de 150 líneas); funciones globales simples (sin `import`/módulos) para que los scripts se vean entre sí; `game.js` va al final.

## Paso 1: index.html con canvas — `index.html`

- Objetivo: Crea index.html: <meta name=viewport>, un <canvas id="juego"> que ocupe la pantalla y los <script src> en este orden: hogar.js, guardar.js, mapa.js, encuentro.js, combate.js, captura.js y game.js al final. Sin CDN.
- Pistas: `<canvas id="juego">`, `<meta name="viewport" content="width=device-width, initial-scale=1">`, CSS `margin:0` y canvas a pantalla completa.
- Cómo se verifica: grep de los elementos clave (ver `check` en bioguilds.json).

## Paso 2: Bucle de juego — `game.js`

- Objetivo: Crea game.js: obtiene el canvas #juego y ctx = getContext('2d'); ajusta tamaño a la ventana; variable global escena ('hogar'|'mapa'|'combate'); function bucle(t) limpia y dibuja según escena (llama dibujarHogar/dibujarMapa/dibujarCombate solo si typeof === 'function') y se vuelve a pedir con requestAnimationFrame(bucle).
- Pistas: `canvas.getContext('2d')`, `ctx.clearRect`, `requestAnimationFrame(bucle)`, `window.innerWidth`.
- Cómo se verifica: `node --check archivo.js` + grep de funciones clave.

## Paso 3: Escena Hogar: 3 barras y botones — `hogar.js`

- Objetivo: Crea hogar.js: objeto companero {nombre, hambre, energia, afecto} (0-100); funciones alimentar(), descansar(), jugar() que suben su barra (tope 100); dibujarHogar(ctx) dibuja 3 barras con fillRect y 3 botones; tocarHogar(x,y) detecta qué botón se tocó. No uses el DOM fuera de las funciones de dibujo.
- Pistas: `companero = {nombre:'Brotito', hambre:70, energia:70, afecto:70}`, `Math.min(100, ...)`, `ctx.fillRect` para la barra (ancho proporcional al valor), `ctx.fillText` para las etiquetas.
- Cómo se verifica: node ejecuta hogar.js en un vm y comprueba que alimentar/descansar/jugar suben las barras.

## Paso 4: Guardado en localStorage — `guardar.js`

- Objetivo: Crea guardar.js: guardarPartida() guarda {companero, jugador, equipo} con localStorage.setItem('bioguilds', JSON.stringify(...)); cargarPartida() lo lee con getItem + JSON.parse y tolera que no exista (try/catch).
- Pistas: `localStorage.setItem/getItem`, `JSON.stringify/parse`, `try { } catch (e) { }`. Llama `cargarPartida()` al iniciar en game.js.
- Cómo se verifica: `node --check archivo.js` + grep de funciones clave.

## Paso 5: Mapa de tiles con movimiento táctil — `mapa.js`

- Objetivo: Crea mapa.js: const TILE (p. ej. 32); mapa = array de filas con 0 suelo, 1 muro, 2 hierba; jugador {x,y}; dibujarMapa(ctx) pinta cada tile y al jugador; moverJugador(dx,dy) no atraviesa muros; addEventListener('touchstart') decide la dirección según dónde se tocó respecto del jugador.
- Pistas: `mapa[fila][col]`, `ctx.fillStyle` por tipo de tile, `canvas.addEventListener('touchstart', e => ...)`, `e.touches[0].clientX`, `e.preventDefault()`.
- Cómo se verifica: `node --check archivo.js` + grep de funciones clave.

## Paso 6: Encuentro con un compañero salvaje — `encuentro.js`

- Objetivo: Crea encuentro.js: lista SALVAJES con 3 criaturas {nombre, vida, ataque}; revisarEncuentro() se llama tras moverse: si el jugador está en hierba y Math.random() < 0.2 llama iniciarEncuentro(), que copia una criatura al azar en salvaje y pone escena = 'combate'.
- Pistas: `SALVAJES[Math.floor(Math.random()*SALVAJES.length)]`, copia con `{...obj}` o `Object.assign({}, obj)`; llama `revisarEncuentro()` dentro de `moverJugador`.
- Cómo se verifica: `node --check archivo.js` + grep de funciones clave.

## Paso 7: Combate por turnos simple — `combate.js`

- Objetivo: Crea combate.js: dibujarCombate(ctx) muestra companero y salvaje con su vida y botones Atacar/Capturar/Huir; atacar(): tu compañero resta vida al salvaje; si sigue vivo, turno del salvaje que te resta vida; si una vida llega a 0 termina y vuelve escena = 'mapa'.
- Pistas: `turno = 'jugador' | 'salvaje'`, `Math.max(0, vida - ataque)`, un mensaje de texto con el resultado del turno.
- Cómo se verifica: `node --check archivo.js` + grep de funciones clave.

## Paso 8: Captura — `captura.js`

- Objetivo: Crea captura.js: array equipo; intentarCaptura(): probabilidad mayor cuanto menos vida le queda al salvaje (p. ej. 1 - vida/vidaMax); si sale bien, push a equipo, guardarPartida() y escena = 'mapa'; si falla, el salvaje ataca (turno).
- Pistas: `vidaMax` en el salvaje, `Math.random() < prob`, `equipo.push({...salvaje})`, `guardarPartida()`.
- Cómo se verifica: `node --check archivo.js` + grep de funciones clave.


## Paso 9: integrar y probar
- Carpeta de trabajo: ~/waix/work/proyecto_bioguilds (ahí están los 7 scripts).
- test_juego.js arma un `sandbox` con lo mínimo (document, canvas, ctx con métodos vacíos, localStorage, requestAnimationFrame) y ejecuta los 7 archivos con `vm` en el mismo contexto, en el orden de index.html.
- Si sale «X is not defined»: revisa si falta el objeto delante (p. ej. el canvas) o si el archivo que lo define carga después.
- Ojo con funciones repetidas entre archivos: la última que carga gana.
- Busca en el diccionario: «is not defined», «orden de scripts», «canvas getContext».


## Paso 9 (pista directa 05/11 20:00)
1. Archivo: `~/waix/work/proyecto_bioguilds/test_juego.js`.
2. Solo `require('fs')` y `require('vm')`.
3. Stubs: window, document, canvas.getContext, addEventListener, localStorage, requestAnimationFrame.
4. Orden literal: hogar.js → guardar.js → mapa.js → encuentro.js → combate.js → captura.js → game.js.
5. Por cada uno: `fs.readFileSync(nombre, 'utf8')` + `vm.runInContext(codigo, sandbox)`.
6. No dejes el archivo vacío ni con `[…]`: tu `.ultimo_aprobado` no es un respaldo sano.


## Paso 9 (pista 05/11 escalón 8)
- En `test_juego.js` solo va código.
- Toda explicación en español: `// ...` o `/* ... */`, nunca prosa suelta (SyntaxError).


## Paso 9 (pista escalón 9)
- Si el paso te queda grande: `dividir_paso` — propón tú los subpasos en JSON e implementa uno por uno.
