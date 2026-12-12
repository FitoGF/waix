# interfaz_de_la_app_waix_buscador_en_el_h — 
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Buscador en el historial del chat: filtrar mensajes por palabra, resaltar *todas* las coincidencias y saltar al mensaje.  
**Componentes**: `plan.md` (3+ pasos), `buscador.py` (núcleo: índice invertido + búsqueda), `buscador.js` (UI WebView: input, lista resultados, scroll), `test_buscar.py`, `test_buscar.js`, `historial_chat.json` (lista `{'id':int,'texto':str,'role':str}`).  
**Pasos para modelo 0,5B**:
1. `construir_indice(mensajes: list[dict]) -> dict[str, list[int]]`: Índice invertido: palabra_minúscula → lista de índices ordenados donde aparece. Soporta actualización incremental (añadir mensaje nuevo).
2. `buscar(indice: dict, query: str) -> list[int]`: Tokeniza `query` (split espacios), intersección de listas del índice (AND), devuelve IDs ordenados.
3. `resaltar(texto: str, query: str) -> str`: Escapa HTML previo, envuelve *cada* ocurrencia (case-insensitive) de cada token en `<mark>…</mark>`.
**Pruebas**:
- Índice: `[{'id':0,'texto':'Hola mundo'},{'id':1,'texto':'mundo cruel'}]` → `{'hola':[0],'mundo':[0,1],'cruel':[1]}`.
- `buscar(indice, 'mundo')` → `[0,1]`; `buscar(indice, 'hola mundo')` → `[0]`.
- `resaltar('Hola mundo cruel', 'mundo')` → `'Hola <mark>mundo</mark> cruel'`.
**Criterio de terminado**: 3 funciones pasan tests; `buscador.js` integrado en `index.html` (barra superior `<input id="buscarHistorial">`, contenedor `#resultados`); FitoGF escribe «piano», ve mensajes filtrados con amarillo, pulsa uno → chat scrollea a ese mensaje.
**Cómo lo usa FitoGF**: En pantalla Chat, toca barra de búsqueda, escribe término, ve lista de resultados con snippet resaltado, toca uno y salta al mensaje exacto.

### Coincidencias
Todas piden búsqueda case-insensitive, resaltado visual, salto al mensaje, límite de historial para RAM (300-500), offline, sin modelo en runtime.

### Diferencias y recomendación
- **muse-ember**: Búsqueda lineal (`buscar_mensajes` recorre lista), `resaltar` solo *primera* coincidencia, paginación `siguiente_resultado`.  
- **nemotron-3.5**: Lineal (`solucion.py`), `plan.md` + `prueba.py` con `assert`, límite 300.  
- **nemotron-ultra**: **Recomendado**. Índice invertido (O(1) búsqueda), `resaltar` *todas* las ocurrencias, `buscador.js` completo (input + lista + scroll), actualización incremental.  
**Por qué**: El índice invertido escala sin consumir RAM extra y es instantáneo en móvil; resaltar todas las coincidencias es UX estándar; JS listo para integrar evita reescritura.

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Buscador en el historial del chat: escribir una palabra, ver mensajes coincidentes resaltados y saltar a ellos.
- Componentes: historial JSON ya guardado por el servidor local de la app, `buscador.js` nuevo, campo de búsqueda en `index.html`, núcleo en Python solo para pruebas del modelo 0,5B.
- Pasos para el modelo local de 0,5B:
  1. `buscar_mensajes(mensajes:list[str], texto:str)->list[int]`: índices donde `texto.lower()` está en el mensaje; texto vacío → `[]`.
  2. `resaltar(mensaje:str, texto:str)->str`: envolver la primera coincidencia sin distinguir mayúsculas con `<mark>...</mark>`.
  3. `siguiente_resultado(actual:int, resultados:list[int])->int|None`: siguiente índice mayor que `actual`, o el primero si no hay; vacío → `None`.
- Pruebas: `buscar_mensajes(['Hola','hola Waix','chau'],'HOLA')==[0,1]`; `resaltar('Hola Waix','waix')=='Hola <mark>Waix</mark>'`; `siguiente_resultado(1,[0,1,3])==3`.
- Criterio de terminado: 3/3 pasos OK y en la app, pantalla de chat con campo «Buscar», contador `1/N`, botones anterior/siguiente, resaltado y desplazamiento al mensaje. Falta todo el código real: hoy solo hay plantilla `plan.md/solucion.py/prueba.py`; conectar vía servidor local sin llamar al modelo.
- Riesgos y cómo evitarlos: limitar búsqueda a los últimos 500 mensajes para no saturar RAM; sin internet; no usar Chromium ni el modelo para esta tarea.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Buscador en el historial del chat: escribir una palabra y ver los mensajes que la contienen, resaltados, y saltar a ese mensaje.
- **Componentes:** Historial de chat de Waix (lista de mensajes), `plan.md`, `solucion.py`, `prueba.py`.
- **Pasos para el modelo local de 0,5B:**
  1. Escribir `plan.md`: parte el pedido en al menos 3 pasos chicos y concretos (lista con `-`), cada uno verificable.
  2. Escribir `solucion.py` con el núcleo del primer paso de tu plan (que compile y tenga una función).
  3. Escribir `prueba.py` que importe `solucion` y verifique con `assert` lo que hace, imprimiendo `OK`.
- **Pruebas:** `prueba.py` con `assert solucion(buscar, historial) == esperado` y salida `OK`. Casos: buscar "IA" en historial pequeño → lista de índices donde aparece.
- **Criterio de terminado:** FitoGF ejecuta `prueba.py` desde Termux; si todos los `assert` pasan, el módulo de búsqueda se integra en la app como pantalla de filtrado de historial.
- **Riesgos y cómo evitarlos:** Cargar todo el historial en memoria puede consumir RAM; la función de búsqueda debe iterar sin crear copias grandes. Sin internet, usa datos locales. Mantener cada paso <30 líneas.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual 0/3; falta escribir `plan.md`, luego `solucion.py` y `prueba.py`. Conectar resultado a la app como nuevo menú "Buscar en historial".

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Buscador en el historial del chat: escribir una palabra, ver mensajes que la contienen resaltados y saltar a ese mensaje.
- Componentes: `plan.md`, `solucion.py`, `prueba.py`, `historial_chat.json`, WebView con input de búsqueda.
- Pasos para el modelo local de 0,5B:
  1. `plan.md`: lista con al menos 3 pasos verificables (indexar historial, buscar/resaltar, saltar al mensaje).
  2. `solucion.py`: `buscar(historial:list[str], palabra:str)->list[int]` devuelve índices de mensajes que contienen la palabra (case-insensitive).
  3. `prueba.py`: importa `solucion` y verifica con `assert` casos conocidos, imprimiendo `OK`.
- Pruebas: `historial=['hola mundo','adiós mundo','otro']`; `buscar(historial,'mundo')` → `[0,1]`; `buscar(historial,'xyz')` → `[]`.
- Criterio de terminado: Pantalla de la app con campo de búsqueda; al escribir «mundo» se listan mensajes con `<mark>mundo</mark>` y al tocar uno salta a ese mensaje del chat.
- Riesgos y cómo evitarlos: historial grande consume RAM; limitar a últimos 300 mensajes; sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Añadir buscador en el historial del chat (filtrar mensajes por palabra, resaltar coincidencias, saltar al mensaje).
- **Componentes**: `plan.md` (3+ pasos), `buscador.py` (núcleo: índice invertido + búsqueda), `buscador.js` (UI WebView: input, lista resultados, scroll), `test_buscar.py`, `test_buscar.js`.
- **Pasos para el modelo local de 0,5B**:
  1. `construir_indice(mensajes: list[dict]) -> dict[str, list[int]]`: Recibe lista de `{'id':int,'texto':str,'role':str}`; devuelve diccionario palabra_minúscula → lista de índices (ordenados) donde aparece.
  2. `buscar(indice: dict, query: str) -> list[int]`: Tokeniza query (split espacios), intersecta listas de índices del índice, devuelve IDs ordenados.
  3. `resaltar(texto: str, query: str) -> str`: Envuelve cada ocurrencia (case-insensitive) en `<mark>…</mark>`, escapa HTML previo.
- **Pruebas**:
  - `construir_indice`: `[{'id':0,'texto':'Hola mundo'},{'id':1,'texto':'mundo cruel'}]` → `{'hola':[0],'mundo':[0,1],'cruel':[1]}`.
  - `buscar`: índice anterior, query `'mundo'` → `[0,1]`; query `'hola mundo'` → `[0]`.
  - `resaltar`: `'Hola mundo'`, `'mundo'` → `'Hola <mark>mundo</mark>'`.
- **Criterio de terminado**: 3 funciones pasan tests; `buscador.js` integrado en `index.html` (barra superior `<input id="buscarHistorial">`, contenedor `#resultados`); FitoGF escribe "piano", ve mensajes filtrados con amarillo, pulsa uno → chat scrollea a ese mensaje.
- **Riesgos y mitigación**: Historial grande (RAM) → índice incremental (actualiza al añadir mensaje). Offline: todo en JS/Python local. Batería: búsqueda solo al pulsar Enter.

---

