# juego_domino — Dominó digital
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (2/7 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Motor completo de dominó (fichas, reparto, colocación con giro, jugadas válidas, ganador, partida automática).  
**Componentes**: `domino.py` (7 funciones), `test_domino.py`, futuro `domino_apk`.  
**Pasos para modelo 0,5B** (1-2 ya hechas: `fichas()`, `puede_jugar()`):
3. `repartir(fichas, jugadores, por_jugador=7) -> list[list[tuple]]`: Mano `i` = `fichas[i*por_jugador:(i+1)*por_jugador]`.
4. `colocar(mesa, ficha, lado) -> list|None`: `lado` `'izq'`/`'der'`. Mesa vacía → `[ficha]`. Izq: si `ficha[1]==mesa[0][0]` → `[ficha]+mesa`; elif `ficha[0]==mesa[0][0]` → `[(ficha[1],ficha[0])]+mesa` (gira). Der: análogo con `mesa[-1][1]`. No encaja → `None`.
5. `jugadas(mano, mesa) -> list[tuple[tuple,str]]`: Para cada ficha en mano, prueba `colocar` izq y der; devuelve `(ficha,lado)` válidas en orden de mano y `'izq'` antes `'der'`.
6. `ganador(manos, bloqueado) -> int`: Si alguna mano vacía → índice. Si `bloqueado` → índice de menor suma de puntos (`a+b`). Si no → `-1`.
7. `partida(manos) -> int`: Simula turnos (máx 200). Jugador actual elige primera de `jugadas`, `coloca`, pasa turno. Si no hay jugadas → `pass_count++`; si `pass_count==2` (dos pases seguidos) → `bloqueado=True`. Devuelve `ganador(manos, bloqueado)`.
**Pruebas**: Cada función con casos de borde (mesa vacía, giro, bloqueo, victoria).
**Criterio de terminado**: 7 tests pasan; botón **«Jugar dominó»** lanza `domino_apk` (fase 2).
**Cómo lo usa FitoGF**: App → Juegos → «Jugar dominó» → reparte, toca ficha jugable, ve mesa actualizada.

### Coincidencias
7 funciones idénticas, 28 fichas `(a,b) 0≤a≤b≤6`, reparto por slices, `partida` automática para test de integración.

### Diferencias y recomendación
- **muse-ember**: `colocar` **sin giro**; `ganador` bloqueado → «menos puntos/fichas» ambiguo; `partida` solo primera jugada válida.  
- **nemotron-3.5**: `colocar` **sin giro**; `ganador` bloqueado → `-1`; `partida` solo jugador 0.  
- **nemotron-ultra**: **Recomendado**. `colocar` **con giro** (regla real), `ganador` bloqueado → menor suma puntos, `partida` multi-jugador real con límite 200 turnos y detección de 2 pases seguidos.  
**Por qué**: El giro es esencial en dominó; simulación multi-jugador valida lógica completa; límites evitan bucles infinitos y gasto de batería.

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Juego de dominó completo a nivel de reglas: repartir, colocar, jugadas válidas, ganador y partida automática.
- Componentes: `domino.py` puro, servidor local/WebView para la pantalla de juego, `acabado_apps` para fase 2.
- Pasos para el modelo local de 0,5B:
  1. `fichas()->list[tuple]`: 28 pares `(a,b)` con `0<=a<=b<=6`, ordenados.
  2. `puede_jugar(ficha:tuple, extremo:int)->bool`: True si `extremo` está en la ficha.
  3. `repartir(fichas:list, jugadores:int, por_jugador:int=7)->list`: mano `i` = `fichas[i*por_jugador:(i+1)*por_jugador]`.
  4. `colocar(mesa:list, ficha:tuple, lado:str)->list|None`: mesa vacía acepta; si no coincide con el extremo de ese lado → `None`; si no, nueva lista sin mutar la original.
  5. `jugadas(mano:list, mesa:list)->list`: pares `(ficha,lado)` jugables, en orden de la mano y lado `'izq'` antes que `'der'`.
  6. `ganador(manos:list, bloqueado:bool)->int`: índice sin fichas; si bloqueado, el de menos puntos/fichas según la regla fijada en la pista.
  7. `partida(manos:list)->int`: simular turnos jugando la primera jugada válida, con tope de iteraciones, y devolver el ganador.
- Pruebas: `len(fichas())==28`, `fichas()[0]==(0,0)`, `fichas()[-1]==(6,6)`; `puede_jugar((2,5),5)==True`; `repartir` con 2 jugadores da 7 y 7; `colocar([],(1,2),'izq')==[(1,2)]`; colocar incompatible → `None`; `partida` termina y devuelve 0 o 1.
- Criterio de terminado: 7/7 pasos OK y, desde la app, «Juegos → Dominó» permite repartir, tocar una ficha jugable y ver la mesa. Falta la fase 2 de dibujo, ícono y captura con `acabado_apps`; hoy solo hay reglas.
- Riesgos y cómo evitarlos: tope de iteraciones en `partida` para evitar bucles infinitos y gasto de batería; sin dependencias; offline.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Base de domino digital: 28 fichas, reparto, reglas de colocación y juego.
- **Componentes:** Motor de juego de Waix, diccionario de fichas.
- **Pasos para el modelo local de 0,5B:**
  1. `fichas()->list[tuple]`: las 28 fichas `(a,b)` con `0≤a≤b≤6`, ordenadas: `(0,0),(0,1)...(6,6)`.
  2. `puede_jugar(ficha:tuple, extremo:int)->bool`: True si algún lado de la ficha coincide con el número del extremo de la mesa.
  3. `colocar(mesa:list, ficha:tuple, lado:str)->list|None`: la mesa es la fila de fichas de izquierda a derecha. Mesa vacía: devuelve `[ficha]`. Lado `'izq'` prepend, `'der'` append. Si inválido, devuelve `None`.
  4. `jugadas(mano:list, mesa:list)->list`: lista de pares `(ficha, lado)` que se pueden jugar, en orden de la mano y, para cada ficha, ambos lados si válidos.
  5. `ganador(manos:list, bloqueado:bool)->int`: si un jugador ya no tiene fichas, devuelve su índice. Si no, y `bloqueado` es True, devuelve -1. Si no, continúa lógica de turno.
  6. `partida(manos:list)->int`: juega una partida automática y devuelve el índice del ganador. Empieza el jugador 0 con la mesa vacía.
  7. `repartir(fichas:list, jugadores:int, por_jugador:int=7)->list`: devuelve una lista con la mano de cada jugador; el jugador i recibe `fichas[i*por_jugador:(i+1)*por_jugador]`.
- **Pruebas:** `fichas()` tiene 28 tuplas, ordenadas. `puede_jugar((0,3), 3)` → True. `colocar([], (0,1), 'izq')` → `[(0,1)]`. `partida` simula partida corta y devuelve ganador.
- **Criterio de terminado:** FitoGF ejecuta `partida` con 4 jugadores; si devuelve índice correcto, base de domino está lista. Luego revisar acabado con `acabado_apps`.
- **Riesgos y cómo evitarlos:** Lógica de turns y bloqueo debe ser robusta; probar partidas cortas. Todas funciones sin efecto lateral, offline.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual 2/7 (repartir ya definido); falta rehacer pasos 3-7 según nota de GROK: "2 reglas no son un juego". Conectar a app como nuevo proyecto de juegos.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Reglas de dominó: fichas, jugadas válidas, colocar, ganador y partida automática.
- Componentes: `domino.py`, tests, 28 fichas, WebView mesa y manos.
- Pasos para el modelo local de 0,5B:
  1. `fichas()->list[tuple]`: 28 pares `(a,b)` con `0<=a<=b<=6`, ordenados.
  2. `puede_jugar(ficha:tuple, extremo:int)->bool`: `True` si algún lado de la ficha coincide con el extremo.
  3. `repartir(fichas:list, jugadores:int, por_jugador:int=7)->list`: mano `i` recibe `fichas[i*por_jugador:(i+1)*por_jugador]`.
  4. `colocar(mesa:list, ficha:tuple, lado:str)->list|None`: mesa vacía acepta cualquier ficha; lado válido solo si coincide extremo (sin rotar en este paso).
  5. `jugadas(mano:list, mesa:list)->list`: pares `(ficha, lado)` válidos en orden de mano.
  6. `ganador(manos:list, bloqueado:bool)->int`: índice de mano vacía; si bloqueado y ninguna vacía, `-1`.
  7. `partida(manos:list)->int`: simula turno del jugador 0 y devuelve índice del ganador.
- Pruebas: `len(fichas())==28`; `puede_jugar((3,5),3)` → `True`; `repartir(fichas(),4)` → 4 listas de 7; `colocar([],(3,5),'izq')` → `[(3,5)]`.
- Criterio de terminado: App Dominó con manos y mesa; ícono propio; FitoGF ejecuta una partida automática y ve al ganador.
- Riesgos y cómo evitarlos: rotación de fichas y bloqueo simplificados; sin IA pesada; sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Motor completo de dominó (fichas, reparto, colocación, jugadas, ganador, partida automática).
- **Componentes**: `domino.py` (7 funciones), `test_domino.py`, futuro `domino_apk`.
- **Pasos para el modelo local de 0,5B** (pasos 1-2 ya hechos):
  3. `repartir(fichas: list, jugadores: int, por_jugador: int=7) -> list[list[tuple]]`: Devuelve lista de manos, jugador `i` recibe `fichas[i*por_jugador:(i+1)*por_jugador]`.
  4. `colocar(mesa: list, ficha: tuple, lado: str) -> list|None`: `lado` `'izq'` o `'der'`. Mesa vacía → `[ficha]`. Si `lado=='izq'` y `ficha[1]==mesa[0][0]` → `[ficha]+mesa`; si `ficha[0]==mesa[0][0]` → `[(ficha[1],ficha[0])]+mesa` (gira). Análogo derecha. Si no encaja → `None`.
  5. `jugadas(mano: list, mesa: list) -> list[tuple[tuple,str]]`: Para cada ficha en mano, prueba `colocar` en ambos lados; devuelve lista de `(ficha, lado)` que funcionan, orden mano y lado `'izq'` antes `'der'`.
  6. `ganador(manos: list, bloqueado: bool) -> int`: Si alguna mano vacía → índice. Si `bloqueado` → índice de mano con menor suma de puntos (suma `a+b`).
  7. `partida(manos: list) -> int`: Simula turno a turno: jugador actual elige primera jugada de `jugadas(mano, mesa)`, `coloca`, pasa turno. Si no hay jugadas → `bloqueado=True` si dos pases seguidos. Devuelve `ganador(manos, bloqueado)`.
- **Pruebas**: Cada función con casos de borde (mesa vacía, giro, bloqueo).
- **Criterio de terminado**: 7 tests pasan; botón **"Jugar dominó"** lanza `domino_apk` (fase 2).
- **Riesgos y mitigación**: `partida` puede bucles infinitos → límite 200 turnos. RAM: listas pequeñas (28 fichas).

---

