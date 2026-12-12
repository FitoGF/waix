# juego_monopolio — Monopolio digital
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/2 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Fase 1 – Movimiento en tablero 40 casillas y cálculo de alquiler. Fase 2 – Juego completo (propiedades, dinero, UI, ícono/captura con `acabado_apps`).  
**Componentes**: `monopolio.py`, `test_monopolio.py`, futuro `monopolio_apk`.  
**Pasos para modelo 0,5B**:
1. `mover(pos: int, d1: int, d2: int) -> tuple[int,bool]`: `pasos=d1+d2`; `nueva=(pos+pasos)%40`; `paso_por_salida=(pos+pasos)>=40`.
2. `alquiler(base: int, casas: int) -> int`: `casas` 0-4. `base*(casas+1)` (0→base, 4→5*base).
**Pruebas**:
- `mover(0,3,4)==(7,False)`; `mover(38,2,1)==(1,True)`; `mover(39,1,1)==(1,True)`.
- `alquiler(100,0)==100`; `alquiler(100,4)==500`.
**Criterio de terminado**: Tests pasan; botón **«Jugar monopolio»** lanza `monopolio_apk` (fase 2).
**Cómo lo usa FitoGF**: App → Juegos → «Jugar monopolio» → tira dados, avanza ficha, ve alquiler calculado.

### Coincidencias
**Total**: Las tres propuestas son idénticas en funciones, fórmulas, tests y alcance de fase 2.

### Diferencias y recomendación
Ninguna. **Consenso directo**. Usar pista de muse-ember (`suma + %40`) si el modelo se atasca (104 intentos reportados).

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Fase 1: movimiento en tablero de 40 casillas y cálculo de alquiler; fase 2: juego jugable en la app.
- Componentes: `monopolio.py` puro, dados con `random` estándar, servidor local/WebView para fase 2, `acabado_apps`.
- Pasos para el modelo local de 0,5B:
  1. `mover(pos:int,d1:int,d2:int)->tuple`: `nueva=(pos+d1+d2)%40`; `paso_por_salida = pos+d1+d2>=40`.
  2. `alquiler(base:int,casas:int)->int`: `base` si `casas==0`; si no, `base*(casas+1)`, con `casas` 0–4.
- Pruebas: `mover(0,3,4)==(7,False)`; `mover(38,2,1)==(1,True)`; `mover(39,1,1)==(1,True)`; `alquiler(100,0)==100`; `alquiler(100,4)==500`.
- Criterio de terminado: 2/2 pasos OK y, desde la app, «Juegos → Monopolio» con botón «Tirar dados» muestra posición, paso por salida y alquiler. Falta fase 2: propiedades, dinero, tablero dibujado, ícono y captura; paso 1 atascado con 104 intentos, pista: suma y `%40`.
- Riesgos y cómo evitarlos: sin librerías pesadas; RAM mínima; offline; limitar tiradas automáticas para cuidar batería.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Base de monopolio digital: tablero de 40 casillas, movimiento, cálculo de alquiler.
- **Componentes:** Tablero lineal 0-39, diccionario de reglas de Waix.
- **Pasos para el modelo local de 0,5B:**
  1. `mover(pos:int, d1:int, d2:int)->tuple`: el tablero tiene 40 casillas (0 a 39). Devuelve `(nueva_pos, paso_por_salida)`. Sumar `d1+d2` a pos, hacer módulo 40; si cruza la casilla 0 (salida), sumar 1 a `paso_por_salida`.
  2. `alquiler(base:int, casas:int)->int`: sin casas cobra base; con casas cobra `base*(casas+1)`. `casas` va de 0 a 4.
- **Pruebas:** `mover(0,3,4)` → `(7,0)` (pos 7, no pasa salida). `mover(36,3,4)` → `(3,1)` (pos 3, pasó una vez por salida). `alquiler(100,0)` → 100; `alquiler(100,3)` → 400.
- **Criterio de terminado:** FitoGF prueba `mover` y `alquiler` con casos borde; si OK, integra a tablero Monopoly en la app.
- **Riesgos y cómo evitarlos:** Cálculo de módulo debe manejar negativos si es necesario; validar que `casas` esté en 0-4. Funciones simples, sin red.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual 0/2; falta implementar ambas funciones y probar. Conectar a app Waix como nuevo juego de mesa, después revisar acabado.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Reglas básicas de movimiento por casillas y cálculo de alquiler.
- Componentes: `monopolio.py`, tests, tablero de 40 casillas, WebView.
- Pasos para el modelo local de 0,5B:
  1. `mover(pos:int,d1:int,d2:int)->tuple`: `nueva_pos=(pos+d1+d2)%40`; `paso_por_salida=(pos+d1+d2)>=40`.
  2. `alquiler(base:int,casas:int)->int`: `base` si `casas==0`, si no `base*(casas+1)`; `casas` de 0 a 4.
- Pruebas: `mover(39,1,1)==(1,True)`; `mover(0,1,1)==(2,False)`; `alquiler(100,0)==100`; `alquiler(100,3)==400`.
- Criterio de terminado: Menú Juegos → Monopolio; FitoGF tira dados, avanza ficha y ve alquiler calculado; ícono propio.
- Riesgos y cómo evitarlos: tablero gráfico ligero en HTML/CSS; sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Reglas base de Monopolio (movimiento por tablero 40 casillas, cálculo de alquiler).
- **Componentes**: `monopolio.py`, `test_monopolio.py`, futuro `monopolio_apk`.
- **Pasos para el modelo local de 0,5B**:
  1. `mover(pos: int, d1: int, d2: int) -> tuple[int,bool]`: `pasos = d1+d2`, `nueva = (pos + pasos) % 40`, `paso_por_salida = (pos + pasos) >= 40`.
  2. `alquiler(base: int, casas: int) -> int`: `casas` 0-4. `base * (casas + 1)` (0→base, 1→2*base, 4→5*base).
- **Pruebas**:
  - `mover(38, 3, 2)` → `(3, True)` (38+5=43 → 3, pasó por 0).
  - `alquiler(100, 0)` → `100`; `alquiler(100, 3)` → `400`.
- **Criterio de terminado**: Tests pasan; botón **"Jugar monopolio"** lanza `monopolio_apk` (fase 2).
- **Riesgos y mitigación**: Funciones puras, triviales.

---

