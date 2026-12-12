# juego_ajedrez — Ajedrez digital
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (1/2 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Fase 1 – Reglas base probables (tablero inicial, movimientos de caballo). Fase 2 – UI jugable (tablero, turnos, capturas, ícono/captura validados por `acabado_apps`).  
**Componentes**: `ajedrez.py`, `test_ajedrez.py`, futuro `ajedrez_apk`.  
**Pasos para modelo 0,5B**:
1. `tablero_inicial() -> list[str]`: 8 strings: `['rnbqkbnr','pppppppp','........','........','........','........','PPPPPPPP','RNBQKBNR']`.
2. `movs_caballo(f: int, c: int) -> list[tuple[int,int]]`: 8 deltas `(±2,±1),(±1,±2)`, filtra 0-7, ordena por fila luego columna.
**Pruebas**:
- `tablero_inicial()[0]=='rnbqkbnr'` y `[6]=='PPPPPPPP'`.
- `movs_caballo(0,0)==[(1,2),(2,1)]`.
- `movs_caballo(3,3)==[(1,2),(1,4),(2,1),(2,5),(4,1),(4,5),(5,2),(5,4)]` (ordenado).
**Criterio de terminado**: Tests pasan; botón **«Jugar ajedrez»** en app (pantalla *Juegos*) lanza `ajedrez_apk` (fase 2 con ícono y captura validados por `acabado_apps`).
**Cómo lo usa FitoGF**: Abre app → Juegos → «Jugar ajedrez» → tablero interactivo.

### Coincidencias
Mismas 2 funciones, misma representación de tablero (lista de 8 strings), mismos tests de esquina (0,0) y centro (3,3), misma dependencia de `acabado_apps` para fase 2.

### Diferencias y recomendación
- **muse-ember**: Paso 2 atascado 96 intentos, sugiere dar lista de desplazamientos como pista.  
- **nemotron-3.5**: Separa en `tablero.py`/`reglas.py`.  
- **nemotron-ultra**: **Recomendado**. Archivo único `ajedrez.py` (más simple para 0,5B), orden determinista de movimientos (fila, columna), test explícito de `(3,3)` que valida el orden.  
**Por qué**: Archivo único reduce complejidad de imports; orden fijo evita flakiness en tests; pista de deltas `[(2,1),(2,-1),...]` desbloquea los 96 intentos.

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Fase 1: reglas básicas de ajedrez probables en código; fase 2: tablero jugable en la app.
- Componentes: `ajedrez.py` con tablero `list[str]` 8×8, servidor local y WebView de la app para la fase 2, `acabado_apps` como puerta de calidad.
- Pasos para el modelo local de 0,5B:
  1. `tablero_inicial()->list[str]`: filas `'rnbqkbnr','pppppppp','........'×4,'PPPPPPPP','RNBQKBNR'`.
  2. `movs_caballo(f:int,c:int)->list[tuple]`: probar los 8 desplazamientos `(±1,±2),(±2,±1)`, filtrar 0–7 y ordenar.
- Pruebas: `tablero_inicial()[0]=='rnbqkbnr'` y `[6]=='PPPPPPPP'`; `movs_caballo(0,0)==[(1,2),(2,1)]`; `movs_caballo(3,3)` devuelve 8 casillas ordenadas; `movs_caballo(7,7)==[(5,6),(6,5)]`.
- Criterio de terminado: 2/2 pasos OK y, desde la app, «Juegos → Ajedrez» abre el tablero, toca un caballo y muestra sus saltos. Falta la fase 2: dibujo del tablero, turnos, captura de piezas, ícono propio y captura revisada con `acabado_apps`; paso 2 atascado con 96 intentos, dar la lista de desplazamientos como pista.
- Riesgos y cómo evitarlos: sin motor de ajedrez pesado ni dependencias; solo Python estándar; offline; batería solo durante la partida.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Base de ajedrez digital: reglas de movimiento, especialmente el caballo, sobre tablero 8x8, para luego añadir dibujo y captura.
- **Componentes:** Representación de tablero como `list[str]`, módulos de movimiento de ajedrez de Waix.
- **Pasos para el modelo local de 0,5B:**
  1. `tablero_inicial()->list[str]`: 8 filas de posición inicial: fila 0 `'rnbqkbnr'`, fila 1 `'pppppppp'`, filas 2-5 `'........'`, fila 6 `'PPPPPPPP'`, fila 7 `'RNBQKBNR'`.
  2. `movs_caballo(f:int,c:int)->list`: casillas (fila,col) a donde salta un caballo desde (f,c), dentro del tablero 0-7, ordenadas por fila luego columna.
- **Pruebas:** `tablero_inicial()` devuelve lista de 8 strings de 8 chars. `movs_caballo(0,0)` → `[(2,1),(1,2)]` (dentro de tablero). `movs_caballo(7,7)` → `[(5,6),(6,5)]`. Asserts en `prueba.py` local.
- **Criterio de terminado:** FitoGF usa estas funciones para validar reglas antes de dibujar tablero; después de aprobado, pasa a `acabado_apps` para ícono, captura y pantalla.
- **Riesgos y cómo evitarlos:** Funciones puras, sin estado global. Validar que `f,c` estén en 0-7 antes de calcular; si fuera fuera, devolver lista vacía. Sin dependencias, offline-first.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual 1/2; falta `movs_caballo` completado y probado, luego pasar a fase 2 (tablero dibujado, ícono propio, captura revisada con `acabado_apps`).

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Reglas básicas de ajedrez en código probables, luego UI con ícono propio.
- Componentes: `tablero.py`, `reglas.py`, tests, WebView tablero, `acabado_apps` para ícono y captura.
- Pasos para el modelo local de 0,5B:
  1. `tablero_inicial()->list[str]`: 8 filas de 8 caracteres: `'rnbqkbnr'`, `'pppppppp'`, 4× `'........'`, `'PPPPPPPP'`, `'RNBQKBNR'`.
  2. `movs_caballo(f:int,c:int)->list`: casillas `(f+df,c+dc)` dentro de 0-7 con saltos de caballo, ordenadas.
- Pruebas: `tablero_inicial()[0]=='rnbqkbnr'`; `movs_caballo(0,0)==[(1,2),(2,1)]`; `len(movs_caballo(4,4))==8`.
- Criterio de terminado: Menú Juegos → Ajedrez; FitoGF ve tablero con ícono propio, puede mover el caballo validado por reglas y la captura pasa `acabado_apps`.
- Riesgos y cómo evitarlos: motor de reglas en Python puro ligero; UI gráfica después; sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Implementar reglas básicas de ajedrez (tablero inicial, movimientos de caballo) probables con tests unitarios.
- **Componentes**: `ajedrez.py` (funciones), `test_ajedrez.py`, futuro `ajedrez_apk` (UI, ícono, captura).
- **Pasos para el modelo local de 0,5B**:
  1. `tablero_inicial() -> list[str]`: Devuelve lista de 8 strings: fila 0 `'rnbqkbnr'`, fila 1 `'pppppppp'`, filas 2-5 `'........'`, fila 6 `'PPPPPPPP'`, fila 7 `'RNBQKBNR'`.
  2. `movs_caballo(f: int, c: int) -> list[tuple[int,int]]`: 8 saltos `(±2,±1)` y `(±1,±2)`, filtra 0-7, ordena por fila luego columna.
- **Pruebas**:
  - `tablero_inicial`: Longitud 8, filas correctas.
  - `movs_caballo(3,3)` → `[(1,2),(1,4),(2,1),(2,5),(4,1),(4,5),(5,2),(5,4)]`.
- **Criterio de terminado**: Tests pasan; FitoGF usa botón **"Jugar ajedrez"** en app (pantalla *Juegos*) → lanza `ajedrez_apk` (compilado tras fase 2 con ícono y captura validados por `acabado_apps`).
- **Riesgos y mitigación**: Funciones puras, sin estado → RAM mínima. Offline: solo lógica. Batería: sin bucles.

---

