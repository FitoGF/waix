# juego_damas — Damas digitales
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/2 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Fase 1 – Tablero inicial y movimientos simples de ficha negra (sube). Fase 2 – UI jugable (capturas, damas, ícono/captura con `acabado_apps`).  
**Componentes**: `damas.py`, `test_damas.py`, futuro `damas_apk`.  
**Pasos para modelo 0,5B**:
1. `tablero_inicial() -> list[str]`: 8 strings de 8 chars. Casillas oscuras `(f+c)%2==1`: filas 0-2 `'b'` (blancas), filas 5-7 `'n'` (negras), resto `'.'`.
2. `movs_simples(t: list[str], f: int, c: int) -> list[tuple[int,int]]`: Si `t[f][c]=='n'`, prueba `(f-1,c-1)` y `(f-1,c+1)` dentro de tablero y destino `'.'`. Devuelve lista ordenada.
**Pruebas**:
- `len(tablero_inicial())==8`, 12 `'b'` y 12 `'n'`.
- `tablero_inicial()[0]=='.b.b.b.b'`.
- `movs_simples(tablero_inicial(), 5, 2) == [(4,1),(4,3)]`.
- `movs_simples(tablero_inicial(), 0, 1) == []` (ficha blanca).
**Criterio de terminado**: Tests pasan; botón **«Jugar damas»** lanza `damas_apk` (fase 2 validada por `acabado_apps`).
**Cómo lo usa FitoGF**: App → Juegos → «Jugar damas» → tablero interactivo.

### Coincidencias
Misma lógica de tablero (casillas oscuras, 12 fichas por bando), misma firma `movs_simples` solo para negras (suben), mismo test canónico `(5,2)→(4,1),(4,3)`.

### Diferencias y recomendación
- **muse-ember**: Paso 1 atascado 128 intentos, pide doble bucle como pista.  
- **nemotron-3.5**: Test alternativo `(5,1)→(4,0),(4,2)`.  
- **nemotron-ultra**: **Recomendado**. Test de conteo (12+12) valida tablero completo; archivo único; pista de doble bucle `[ (f,c) for f in range(8) for c in range(8) if (f+c)%2==1 ]` desbloquea 128 intentos.  
**Por qué**: Conteo detecta errores de inicialización; pista concreta acelera convergencia del modelo pequeño.

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Fase 1: tablero y movimientos simples de damas en código; fase 2: tablero jugable en la app.
- Componentes: `damas.py` con tablero `list[str]` 8×8, servidor local/WebView para fase 2, `acabado_apps` para ícono y captura.
- Pasos para el modelo local de 0,5B:
  1. `tablero_inicial()->list[str]`: doble bucle fila/columna; si `(f+c)%2==1` y f≤2 → `'b'`, f≥5 → `'n'`, resto `'.'`.
  2. `movs_simples(t:list[str],f:int,c:int)->list`: si `t[f][c]=='n'`, diagonales hacia `f-1` dentro del tablero y con `'.'`; ordenadas.
- Pruebas: `tablero_inicial()[0]=='.b.b.b.b'`; fila 5 empieza con ficha `n` en columna impar; `movs_simples` de una `n` en `(5,2)` sobre tablero inicial → `[(4,1),(4,3)]`; ficha rival o borde → sin esa casilla.
- Criterio de terminado: 2/2 pasos OK y, desde la app, «Juegos → Damas» muestra el tablero y los movimientos simples al tocar una ficha. Falta fase 2: comer ficha, turnos, dibujo, ícono y captura; paso 1 atascado con 128 intentos, dar el doble bucle como pista.
- Riesgos y cómo evitarlos: lógica mínima sin librerías; RAM despreciable; sin internet; no abrir navegador con el modelo encendido.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Base de damas digitales: tablero 8x8 con fichas, reglas de movimiento simple.
- **Componentes:** Misma estructura de tablero que ajedrez, pero con piezas de damas.
- **Pasos para el modelo local de 0,5B:**
  1. `tablero_inicial()->list[str]`: 8 filas. En casillas oscuras `((fila+col)%2==1)`: filas 0-2 `'b'`, filas 5-7 `'n'`, el resto `'.'`.
  2. `movs_simples(t:list[str], f:int, c:int)->list`: para una ficha `'n'` (sube: fila-1), devuelve casillas diagonales vacías `'.'` dentro del tablero.
- **Pruebas:** `tablero_inicial()` tiene `'b'` en posiciones esperadas. `movs_simples(tablero, 5, 3)` devuelve lista de coordenadas diagonales arriba-izquierda y arriba-derecha si están vacías.
- **Criterio de terminado:** FitoGF valida reglas básicas; luego se integra en flujo de juegos de mesa, y después de probado, se revisa acabado con `acabado_apps`.
- **Riesgos y cómo evitarlos:** Matriz de 8x8 pequeña, sin carga de red. Cada función ≤10 líneas. Probar bordes y esquinas para evitar errores de índice.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual 0/2; falta implementar `movs_simples` y probar, luego conectar a la app de juegos de mesa y revisar acabado.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Reglas básicas de damas en código probables, luego UI con ícono propio.
- Componentes: `damas.py`, tests, WebView, `acabado_apps` para ícono y captura.
- Pasos para el modelo local de 0,5B:
  1. `tablero_inicial()->list[str]`: 8 filas; casillas oscuras `((f+c)%2==1)`: filas 0-2 `'b'`, filas 5-7 `'n'`, resto `'.'`.
  2. `movs_simples(t:list[str], f:int, c:int)->list`: para ficha `'n'` (sube `f-1`), diagonales vacías `'.'` dentro del tablero.
- Pruebas: `len(tablero_inicial())==8`; `tablero_inicial()[0][1]=='b'`; `movs_simples(tablero_inicial(),5,1)` → `[(4,0),(4,2)]` si están vacías.
- Criterio de terminado: Menú Juegos → Damas; tablero dibujado, ícono propio, captura revisada; FitoGF puede mover una ficha simple.
- Riesgos y cómo evitarlos: lógica de capturas pendiente (fase 2); sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Reglas base de damas (tablero inicial, movimientos simples de ficha negra).
- **Componentes**: `damas.py`, `test_damas.py`, futuro `damas_apk`.
- **Pasos para el modelo local de 0,5B**:
  1. `tablero_inicial() -> list[str]`: 8 strings de 8 chars. Casillas oscuras `(f+c)%2==1`: filas 0-2 `'b'` (blancas), filas 5-7 `'n'` (negras), resto `'.'`.
  2. `movs_simples(t: list[str], f: int, c: int) -> list[tuple[int,int]]`: Para ficha `'n'` (sube: `f-1`), diagonales `(f-1,c-1)` y `(f-1,c+1)` dentro de tablero y destino `'.'`.
- **Pruebas**:
  - `tablero_inicial`: Cuenta 12 `'b'` y 12 `'n'`.
  - `movs_simples(tablero_inicial(), 5, 2)` → `[(4,1),(4,3)]` (ficha negra en fila 5).
- **Criterio de terminado**: Tests pasan; botón **"Jugar damas"** en app lanza `damas_apk` (fase 2: UI, ícono, captura validada).
- **Riesgos y mitigación**: Igual que ajedrez.

---

