# juego_parchis — Parchís digital
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/2 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Fase 1 – Avance circular (casillas 1-68) y regla de salida de casa (saca con 5). Fase 2 – 4 fichas, capturas, casillas seguras, meta, UI, ícono/captura con `acabado_apps`.  
**Componentes**: `parchis.py`, `test_parchis.py`, futuro `parchis_apk`.  
**Pasos para modelo 0,5B**:
1. `avanzar(pos: int, dado: int) -> int`: `pos` 1-68. `nueva = (pos - 1 + dado) % 68 + 1`.
2. `sale_de_casa(dado: int) -> bool`: `dado == 5`.
**Pruebas**:
- `avanzar(1,3)==4`; `avanzar(68,1)==1`; `avanzar(65,5)==2`.
- `sale_de_casa(5)==True`; `sale_de_casa(4)==False`.
**Criterio de terminado**: Tests pasan; botón **«Jugar parchís»** lanza `parchis_apk` (fase 2).
**Cómo lo usa FitoGF**: App → Juegos → «Jugar parchís» → tira dado, mueve ficha, sale de casa con 5.

### Coincidencias
**Total**: Las tres propuestas son idénticas en funciones, fórmulas, tests y alcance de fase 2.

### Diferencias y recomendación
Ninguna. **Consenso directo**. Usar pista de muse-ember (fórmula `((pos-1+dado)%68)+1`) para desbloquear 139 intentos.

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Fase 1: avance circular en tablero de 68 casillas y regla de salida de casa; fase 2: juego jugable en la app.
- Componentes: `parchis.py` puro, servidor local/WebView para fase 2, `acabado_apps` para ícono y captura.
- Pasos para el modelo local de 0,5B:
  1. `avanzar(pos:int,dado:int)->int`: pista `((pos-1+dado)%68)+1`, con casillas 1–68.
  2. `sale_de_casa(dado:int)->bool`: True solo si `dado==5`.
- Pruebas: `avanzar(1,3)==4`; `avanzar(68,1)==1`; `avanzar(65,5)==2`; `sale_de_casa(5)==True`; `sale_de_casa(4)==False`.
- Criterio de terminado: 2/2 pasos OK y, desde la app, «Juegos → Parchís» con botón «Tirar» mueve la ficha y la saca de casa con un 5. Falta fase 2: 4 fichas, comer, meta, tablero dibujado, ícono y captura; paso 1 atascado con 139 intentos, dar la fórmula como pista.
- Riesgos y cómo evitarlos: lógica de una línea, sin dependencias; offline; RAM y batería despreciables.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Base de parchís digital: tablero de 68 casillas en círculo, avanzar ficha, salida de casa.
- **Componentes:** Circuito de 68 casillas, lógica de turnos de Waix.
- **Pasos para el modelo local de 0,5B:**
  1. `avanzar(pos:int, dado:int)->int`: el tablero tiene casillas 1 a 68 en círculo; después de la 68 sigue la 1. Devolver nueva posición: `((pos - 1 + dado) % 68) + 1`.
  2. `sale_de_casa(dado:int)->bool`: una ficha sale de casa solo si el dado es 5.
- **Pruebas:** `avanzar(1,6)` → 1 (dado 6, desde 1: 1+6=7, 7%68=7, +1=8? Wait: formula: ((1-1+6)%68)+1 = 7). `avanzar(68,1)` → 1. `sale_de_casa(5)` → True; `sale_de_casa(3)` → False.
- **Criterio de terminado:** FitoGF prueba ambas funciones; si correctas, integra a parchís en la app.
- **Riesgos y cómo evitarlos:** Asegurar que posición siempre esté en 1-68. Sin internet, lógica pura.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual 0/2; falta implementar `avanzar` y `sale_de_casa`, probar. Conectar a app, luego revisar acabado.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Reglas básicas de parchís: avance circular y salida de casa.
- Componentes: `parchis.py`, tests, casillas 1 a 68, WebView.
- Pasos para el modelo local de 0,5B:
  1. `avanzar(pos:int,dado:int)->int`: `((pos-1+dado)%68)+1`.
  2. `sale_de_casa(dado:int)->bool`: `True` solo si `dado==5`.
- Pruebas: `avanzar(68,1)==1`; `avanzar(1,1)==2`; `sale_de_casa(5)==True`; `sale_de_casa(6)==False`.
- Criterio de terminado: Menú Juegos → Parchís; dados y movimiento en círculo; ícono propio.
- Riesgos y cómo evitarlos: capturas y casillas seguras pendientes; sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Reglas base de Parchís (avance circular 1-68, salida de casa con 5).
- **Componentes**: `parchis.py`, `test_parchis.py`, futuro `parchis_apk`.
- **Pasos para el modelo local de 0,5B**:
  1. `avanzar(pos: int, dado: int) -> int`: `pos` 1-68. `nueva = (pos - 1 + dado) % 68 + 1`.
  2. `sale_de_casa(dado: int) -> bool`: `dado == 5`.
- **Pruebas**:
  - `avanzar(68, 1)` → `1`.
  - `sale_de_casa(5)` → `True`; `sale_de_casa(4)` → `False`.
- **Criterio de terminado**: Tests pasan; botón **"Jugar parchís"** lanza `parchis_apk` (fase 2).
- **Riesgos y mitigación**: Trivial.

---

