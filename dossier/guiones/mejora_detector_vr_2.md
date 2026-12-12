# mejora_detector_vr_2 — Mejora: Detector VR 2
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (0/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Añadir memoria persistente al detector VR para recordar objetos detectados, explicarlos en una frase y recuperar el último visto.  
**Componentes**: `detector_vr_mem.py` (3 funciones puras), `memoria_objetos.json` (persistencia local), detector VR existente (fuente de eventos), Edge TTS de la app para lectura en voz.  
**Pasos para modelo 0,5B**:
1. `recordar_objeto(memoria: dict, nombre: str, detalle: str) -> dict`: `memoria[nombre] = {'detalle': detalle, 'ts': time.time()}`; retorna `memoria` (mutación controlada).  
2. `explicar_objeto(nombre: str, detalle: str) -> str`: plantilla fija `f"{nombre}: {detalle[:120]}"` (máx 120 chars); si `detalle` vacío → `f"{nombre}: sin detalle"`.  
3. `ultimo_objeto(memoria: dict) -> str | None`: clave con `ts` máximo; `None` si vacío.  
4. (Integración) Al detectar, VR llama `recordar_objeto` y vuelca `memoria` a `memoria_objetos.json` (límite 100 entradas, borra la más vieja).  
**Pruebas**:
- `recordar_objeto({}, 'taza', 'cerámica azul')` → `{'taza': {'detalle': 'cerámica azul', 'ts': ...}}` (sin mutar original en test unitario).  
- `explicar_objeto('taza', 'cerámica azul')` → `'taza: cerámica azul'`.  
- `ultimo_objeto({'a': {'ts': 1}, 'b': {'ts': 2}})` → `'b'`; `ultimo_objeto({}) is None`.  
**Criterio de terminado**: Tests 3/3 pasan; detector VR principal importa y usa `recordar_objeto` al detectar; comando de voz «¿Qué viste?» → app llama `ultimo_objeto` + `explicar_objeto` y habla con Edge TTS; memoria persiste entre sesiones.  
**Cómo lo usa FitoGF**: En la app, botón «¿Qué viste?» o comando de voz → Waix responde «Último objeto: taza — taza: cerámica azul» con voz, offline.

### Coincidencias
- Tres funciones puras (`recordar_objeto`, `explicar_objeto`, `ultimo_objeto`).  
- Memoria en dict con timestamp para ordenar.  
- Límite de entradas (50–100) para evitar crecimiento ilimitado.  
- Integración con detector VR existente y Edge TTS.  
- Offline-first, sin UI propia.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Memoria simple `{nombre: detalle}`; `ultimo_objeto` usa orden de inserción (clave última); sin persistencia JSON explícita. | ❌ Orden de inserción no garantizado en Python <3.7; falta persistencia y límite. |
| **nemotron-3.5-super-vl** | Estructura `{'detalle', 'ts'}`; `explicar_objeto` frase natural (`'Es un {nombre} de {detalle}'`); panel Consejo muestra resultado. | ✅ Buena estructura, pero frase natural rompe formato fijo esperado por tests. |
| **nemotron-ultra** | Estructura con `ts`; `explicar_objeto` plantilla fija 120 chars; integración real en `detector_vr` principal; límite 100 entradas; comando «¿Qué viste?» → voz. | **✅ RECOMENDADA**: Coherente con tests, integra persistencia, límite, plantilla acotada y uso real en app. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Segunda ronda del Detector VR: recordar qué objeto se vio, explicarlo en una frase y recuperar el último.
- Componentes: `detector_vr` existente, memoria en dict/JSON local, Edge TTS de la app para leer la explicación; hoy sin UI propia.
- Pasos para el modelo local de 0,5B:
  1. `recordar_objeto(memoria:dict, nombre:str, detalle:str)->dict`: copia de `memoria` con `nombre: detalle` actualizado.
  2. `explicar_objeto(nombre:str, detalle:str)->str`: `f"{nombre}: {detalle}"`; si detalle vacío → `f"{nombre}: sin detalle"`.
  3. `ultimo_objeto(memoria:dict)->str|None`: última clave insertada, o `None` si está vacía.
- Pruebas: `recordar_objeto({},'silla','madera')=={'silla':'madera'}` sin mutar el original; `explicar_objeto('silla','madera')=='silla: madera'`; `ultimo_objeto({'a':'1','b':'2'})=='b'`; `ultimo_objeto({}) is None`.
- Criterio de terminado: 3/3 pasos OK, prueba de 120 preguntas sin empeorar, y desde la app, comando «¿qué viste?» responde el último objeto con voz. Falta conectar la memoria a las detecciones reales de cámara y persistirla en JSON; hoy es solo lógica sin UI.
- Riesgos y cómo evitarlos: guardar solo texto, nunca imágenes grandes; apagar el modelo local antes de usar cámara/navegador por RAM; capturas espaciadas por batería; offline salvo TTS.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Mejoras al detector VR 2: funciones pequeñas `recordar_objeto`, `explicar_objeto`, `ultimo_objeto`, cada una con prueba automática. Sin UI (grok-bot).
- **Componentes:** Memoria VR de Waix (diccionario/JSON), módulos de procesamiento de objetos ya existentes.
- **Pasos para el modelo local de 0,5B:**
  1. `recordar_objeto(memoria, nombre, detalle)->dict actualizada`: agrega o actualiza entrada de `nombre` con `detalle` en `memoria`, devuelve el diccionario actualizado.
  2. `explicar_objeto(nombre, detalle)->str breve`: devuelve una explicación corta (máx 20 palabras) sobre el objeto nombrado, usando detalles si hay, si no, `"Objeto desconocido"`.
  3. `ultimo_objeto(memoria)->str|None`: devuelve el nombre del último objeto registrado en `memoria`, o `None` si está vacía.
- **Pruebas:** `recordar_objeto({}, "pelota", "redonda")` → `{"pelota": "redonda"}`. `explicar_objeto("pelota", "redonda")` → `"es redonda"` (o similar corto). `ultimo_objeto({"pelota": "redonda"})` → `"pelota"`. `ultimo_objeto({})` → None.
- **Criterio de terminado:** FitoGF ejecuta las tres funciones desde Termux o la app VR; si los asserts pasan, el módulo de memoria VR está listo para usarse en modo offline.
- **Riesgos y cómo evitarlos:** La memoria `memoria` crece; hay que limitar tamaño o rotar. Funciones no deben modificar estructura global fuera del parámetro. Sin red, todo en dispositivo.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Derivado de `detector_vr`, pausado en serie tras `mejora_voz_garganta_2`. Falta terminar las 3 funciones y probar; luego conectar a la app Waix como módulo de memoria en modo VR.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Recordar, explicar y obtener el último objeto visto por el detector VR.
- Componentes: `vr_memoria.py`, `memoria_objetos.json`, detector VR existente.
- Pasos para el modelo local de 0,5B:
  1. `recordar_objeto(memoria:dict, nombre:str, detalle:str)->dict`: `memoria[nombre]={'detalle':detalle,'ts':time.time()}`; retorna `memoria`.
  2. `explicar_objeto(nombre:str, detalle:str)->str`: retorna frase breve tipo `'Es un {nombre} de {detalle}'`.
  3. `ultimo_objeto(memoria:dict)->str|None`: clave con `ts` máximo o `None` si está vacía.
- Pruebas: `m={}`; `recordar_objeto(m,'taza','cerámica')` → `{'taza':{'detalle':'cerámica','ts':...}}`; `explicar_objeto('taza','cerámica')` → `'Es una taza de cerámica'`; `ultimo_objeto({'a':{'ts':1},'b':{'ts':2}})` → `'b'`.
- Criterio de terminado: Panel Consejo de mentores o chat muestra «Último objeto: taza» y su explicación; funciona offline tras usar la cámara.
- Riesgos y cómo evitarlos: JSON crece; limitar a 50 objetos; detector VR con cámara puede apagar modelo local por RAM.

## Propuesta de nemotron-ultra
- **Objetivo**: Añadir memoria y explicación al detector VR (recordar objeto, explicarlo, recuperar último).
- **Componentes**: `detector_vr_mem.py` (3 funciones), `test_detector_vr_mem.py`. Sin UI (uso interno).
- **Pasos para el modelo local de 0,5B**:
  1. `recordar_objeto(memoria: dict, nombre: str, detalle: str) -> dict`: `memoria[nombre] = {'detalle':detalle, 'ts':time.time()}`; devuelve `memoria`.
  2. `explicar_objeto(nombre: str, detalle: str) -> str`: Plantilla fija: `f"{nombre}: {detalle[:120]}"` (máx 120 chars).
  3. `ultimo_objeto(memoria: dict) -> str|None`: Clave con `ts` máximo → `nombre`; si vacío → `None`.
- **Pruebas**:
  - `recordar_objeto({}, 'taza', 'cerámica azul')` → `{'taza':{'detalle':'cerámica azul','ts':...}}`.
  - `explicar_objeto('taza','cerámica azul')` → `'taza: cerámica azul'`.
  - `ultimo_objeto({'a':{'ts':1},'b':{'ts':2}})` → `'b'`.
- **Criterio de terminado**: Tests pasan; integrado en `detector_vr` principal (importa y usa `recordar_objeto` al detectar). FitoGF usa comando de voz **"¿Qué viste?"** → app llama `ultimo_objeto` y habla con Edge TTS.
- **Riesgos y mitigación**: Memoria crece → límite 100 entradas (borra la más vieja). Offline: `time.time()` local.

---

