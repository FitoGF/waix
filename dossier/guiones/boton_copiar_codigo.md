# boton_copiar_codigo — Botón Copiar en burbujas con código
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (2/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Añadir botón «Copiar» en cada burbuja de código del chat WebView, copiar al portapapeles y mostrar toast «Copiado».  
**Componentes**: `copiar_codigo.js` (3 funciones), `index.html` (inyecta `<script src="copiar_codigo.js"></script>`), `style.css` (`.code-wrap`, `.btnCopiar`), `test_copiar.js` (Node + JSDOM).  
**Pasos para modelo 0,5B**:
1. `conBotonCopiar(html: str) -> str`: Recibe `<pre><code>…</code></pre>`, devuelve `<div class="code-wrap"><button class="btnCopiar">Copiar</button><pre><code>…</code></pre></div>`.
2. `textoACopiar(codeHtml: str) -> str`: Extrae `innerText` del `<code>` (o del `html` si no hay etiqueta), decodifica entidades HTML (`&lt;`→`<`, `&gt;`→`>`, `&amp;`→`&`, `&quot;`→`"`), devuelve texto plano.
3. `copiar(texto: str, avisar: Function) -> void`: `try { await navigator.clipboard.writeText(texto); avisar('Copiado'); } catch { /* fallback */ const ta=document.createElement('textarea'); ta.value=texto; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove(); avisar('Copiado'); }`.
**Pruebas (JSDOM)**:
- `conBotonCopiar` genera estructura con `code-wrap` y `btnCopiar`.
- `textoACopiar('<code>a&lt;b</code>')` → `'a<b'`.
- `copiar` con mock `clipboard.writeText` resuelto → `avisar('Copiado')`; rechazado → fallback ejecuta `execCommand` y `avisar('Copiado')`.
**Criterio de terminado**: Tests pasan; GROK inyecta script en `index.html`; FitoGF abre chat, pide código, ve botón, pulsa → toast «Copiado» y texto en portapapeles.
**Cómo lo usa FitoGF**: En cualquier respuesta con bloques de código, toca «Copiar» y pega directo en Termux o editor.

### Coincidencias
Tres funciones idénticas (`conBotonCopiar`, `textoACopiar`, `copiar`), misma estrategia Clipboard API + fallback `textarea`/`execCommand`, mismo objetivo UX (botón por burbuja, toast «Copiado»), pruebas en Node/JSDOM.

### Diferencias y recomendación
- **muse-ember**: Concatena botón al final del HTML (`html + '<button>'`); `textoACopiar` con `replace` manual; paso 3 atascado 468 intentos, pide `try/catch` simple.  
- **nemotron-3.5**: Inserta botón *tras* el bloque; fallback solo avisa «Error».  
- **nemotron-ultra**: **Recomendado**. Envuelve en `div.code-wrap` (CSS limpio), extrae `innerText` (más robusto que regex), `async/await` con `try/catch` completo y *siempre* avisa «Copiado» (éxito o fallback), incluye `style.css`, especifica inyección por GROK.  
**Por qué**: Estructura `code-wrap` permite posicionar el botón con CSS sin romper el layout; `innerText` maneja anidamiento HTML real; `try/catch` único resuelve el bloqueo de 468 intentos.

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Botón «Copiar» en burbujas del chat que contienen código, para pegar el texto en Termux o un editor.
- Componentes: `copiar_codigo.js` en la app WebView, `index.html` donde se arman los bloques de código, pruebas con `node` y `navigator.clipboard` simulado.
- Pasos para el modelo local de 0,5B:
  1. `conBotonCopiar(html:str)->str`: devolver el mismo `html` + `'<button class="btnCopiar">Copiar</button>'`.
  2. `textoACopiar(codeHtml:str)->str`: reemplazar `&lt; &gt; &amp; &quot;` por `< > & "` y quitar etiquetas HTML.
  3. `copiar(texto:str, avisar:function)`: si hay `navigator.clipboard`, `writeText(texto).then(()=>avisar('Copiado'))`; si falla, respaldo con `textarea` temporal + `execCommand('copy')` y avisar igual.
- Pruebas: `conBotonCopiar('<pre>x</pre>')` contiene `btnCopiar`; `textoACopiar('a&lt;b')=='a<b'`; con clipboard simulado OK → `avisar('Copiado')`; sin clipboard → usa respaldo y avisa.
- Criterio de terminado: 3/3 pasos OK en `node` y FitoGF ve el botón en cada bloque de código del chat en la app y pega el contenido. Falta engancharlo en `index.html` y probar en WebView Android, donde el clipboard puede fallar sin foco; paso 3 atascado con 468 intentos, simplificar con try/catch.
- Riesgos y cómo evitarlos: JS chico, sin dependencias; no requiere internet ni modelo local; probar el respaldo porque WebView puede bloquear el clipboard.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Agregar botón «Copiar» en las burbujas de código del chat, con copia al portapapeles y aviso al usuario.
- **Componentes:** `copiar_codigo.js`, bloques de código HTML de la chat de Waix, API `navigator.clipboard` (fallback si no existe).
- **Pasos para el modelo local de 0,5B:**
  1. `conBotonCopiar(html):return html` pero con `'<button class="btnCopiar">Copiar</button>'` insertado después de cada bloque `<code>`.
  2. `textoACopiar(codeHtml):convierte` el HTML escapado de un bloque de código en texto plano legible (quitar etiquetas, decodificar entidades).
  3. `copiar(texto,avisar):` si existe `navigator.clipboard`, llama `navigator.clipboard.writeText(texto)` y cuando termina llama `avisar('Copiado')`; si falla o no hay clipboard, llama `avisar('Falló')`.
- **Pruebas:** Entrada HTML con bloque de código → salida con botón insertado. `textoACopiar('<code>hola</code>')` → `'hola'`. `copiar('hola', lambda: print('ok'))` → ejecuta aviso después de delay simulado.
- **Criterio de terminado:** GROK los engancha en las burbujas del chat (donde `index.html` arma los bloques de código) con copia de respaldo; FitoGF ve el botón funcional y el aviso al copiar.
- **Riesgos y cómo evitarlos:** Si `navigator.clipboard` no está disponible (some browsers/emuladores), la función 3 cae al aviso de fallo. Todo en cliente, sin red. Ligero, <10 líneas cada una.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual `copiar_codigo.js` tiene 468 intentos; falta terminar las tres funciones y probarlas con Node antes de integrar en la burbuja del chat de Waix.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Agregar botón «Copiar» en burbujas de código del chat WebView.
- Componentes: `copiar_codigo.js`, `index.html` (burbujas del chat), `navigator.clipboard`, callback `avisar`.
- Pasos para el modelo local de 0,5B:
  1. `conBotonCopiar(html:str)->str`: devuelve el mismo HTML insertando `<button class="btnCopiar">Copiar</button>` tras cada bloque de código.
  2. `textoACopiar(codeHtml:str)->str`: quita etiquetas HTML y descapa entidades (`&lt;` → `<`).
  3. `copiar(texto:str, avisar:func)->None`: si existe `navigator.clipboard`, llama `writeText(texto).then(()=>avisar('Copiado'))`; en fallo, `avisar('Error')`.
- Pruebas: `conBotonCopiar('<pre>x</pre>')` contiene `btnCopiar`; `textoACopiar('<code>hola &lt;mundo&gt;</code>')` → `'hola <mundo>'`; `copiar('prueba', cb)` con mock llama `cb('Copiado')`.
- Criterio de terminado: En el chat WebView, una burbuja con código muestra el botón Copiar; al tocarlo aparece el aviso «Copiado» y el texto queda en el portapapeles.
- Riesgos y cómo evitarlos: WebView antiguo sin Clipboard API → fallback con `textarea` oculto; no usar Selenium (apaga modelo local por RAM).

## Propuesta de nemotron-ultra
- **Objetivo**: Añadir botón "Copiar" en cada burbuja de código del chat WebView, copiar al portapapeles y mostrar toast "Copiado".
- **Componentes**: `copiar_codigo.js` (3 funciones), `index.html` (inyecta script), `style.css` (clase `.btnCopiar`), test `test_copiar.js` (Node.js + JSDOM).
- **Pasos para el modelo local de 0,5B**:
  1. `conBotonCopiar(html: str) -> str`: Recibe HTML de un bloque `<pre><code>…</code></pre>`, devuelve el mismo HTML envuelto en `<div class="code-wrap">` + `<button class="btnCopiar">Copiar</button>` antes del `<pre>`.
  2. `textoACopiar(codeHtml: str) -> str`: Extrae el texto interno del `<code>` (decodifica entidades HTML `&lt;` → `<`, `&amp;` → `&`, etc.), devuelve texto plano.
  3. `copiar(texto: str, avisar: Function) -> void`: Si `navigator.clipboard` existe, `await navigator.clipboard.writeText(texto)` y `avisar('Copiado')`; si falla o no existe, `textarea` fallback + `document.execCommand('copy')` y `avisar('Copiado')`.
- **Pruebas** (Node + JSDOM):
  - `conBotonCopiar`: Entrada `<pre><code>hola</code></pre>` → salida contiene `<button class="btnCopiar">Copiar</button>` y el `<pre>` original.
  - `textoACopiar`: Entrada `<code>a&lt;b</code>` → `'a<b'`.
  - `copiar`: Mock `navigator.clipboard.writeText` resuelve → `avisar` llamado con `'Copiado'`; rechaza → fallback ejecuta y `avisar` llamado.
- **Criterio de terminado**: Tests pasan; GROK inyecta `copiar_codigo.js` en `index.html` (línea `<script src="copiar_codigo.js"></script>`); FitoGF abre chat, pide código, ve botón, pulsa → toast "Copiado" y texto en portapapeles.
- **Riesgos y mitigación**: WebView antiguo sin `navigator.clipboard` → fallback `textarea`. RAM: JS <1 KB, sin librerías. Batería: evento `click` único, sin listeners globales.

---

