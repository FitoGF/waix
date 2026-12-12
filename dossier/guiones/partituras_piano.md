# partituras_piano — Partituras: leer y escribir (piano)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (6/7 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Leer/escribir partituras en texto (`C4/4 R/8 A4/2`), convertirlas a MIDI/frecuencias y tonos `(freq, ms)` para piano APK y futuro OCR con detector VR.  
**Componentes**: `notas.py` (7 funciones), `test_notas.py`, `piano_apk` (botones Cargar/Tocar/Guardar), `detector_vr` (fase 2: OCR partitura impresa).  
**Pasos para modelo 0,5B** (pasos 1-6 hechos):
1. `nota_a_midi(nombre: str) -> int`: naturales + `#`/`b` + octava; `'C4'→60`, `'C#4'→61`, `'Db4'→61`, `'B3'→59`, `'A4'→69`.  
2. `midi_a_nota(n: int) -> str`: con sostenidos; `60→'C4'`, `61→'C#4'`, `69→'A4'`, `59→'B3'`.  
3. `frecuencia(midi: int) -> float`: `round(440 * 2**((midi-69)/12), 2)`; `69→440.0`, `60→261.63`.  
4. `leer_partitura(texto: str) -> list[dict]`: tokens `NOTA/DUR` o `R/DUR`; `'C4/4 R/8 A4/2'` → `[{'nota':60,'dur':4}, {'nota':None,'dur':8}, {'nota':69,'dur':2}]`.  
5. `escribir_partitura(lista: list[dict]) -> str`: inverso, tokens unidos por espacio; `None` → `'R'`.  
6. `a_tonos(lista: list[dict], bpm: int) -> list[tuple[float, int]]`: `ms = int(240000 / (bpm * dur))`; `freq = 0 if nota is None else frecuencia(nota)` redondeado 2 decimales.  
**Pruebas**:
- `nota_a_midi('C4') == 60`; `frecuencia(69) == 440.0`.  
- `leer_partitura('C4/4 R/8 A4/2')` → lista esperada.  
- `escribir_partitura(lista) == 'C4/4 R/8 A4/2'`.  
- `a_tonos([{'nota':60,'dur':4},{'nota':None,'dur':2}], 60) == [(261.63, 1000), (0, 2000)]`.  
**Criterio de terminado**: 7/7 tests pasan; `piano_apk` tiene botones «Cargar partitura», «Tocar», «Guardar»; `detector_vr` usa `leer_partitura` sobre OCR de cámara; FitoGF escribe `C4/4 R/8 A4/2` → piano suena; apunta cámara a partitura impresa → Waix la lee y toca.  
**Cómo lo usa FitoGF**: En app, piano → escribe texto → «Tocar» suena; «Guardar» almacena; detector VR → «Leer partitura» → OCR → texto → piano toca.

### Coincidencias
- 7 funciones idénticas (`nota_a_midi`, `midi_a_nota`, `frecuencia`, `leer_partitura`, `escribir_partitura`, `a_tonos`).  
- Formato texto `NOTA/DUR` + `R/DUR`.  
- Frecuencia fórmula estándar 440 Hz A4.  
- `a_tonos` usa `ms = 240000/(bpm*dur)`.  
- Integración piano APK + detector VR fase 2.  
- Offline, listas cortas, sin audio pesado con modelo activo.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Paso 2 «nota_a_midi completo» separado; `frecuencia` redondea 2 decimales; `a_tonos` silencio `freq=0`. Integración APK a cargo del mentor. | ✅ Completa, pero delega integración APK. |
| **nemotron-3.5-super-vl** | Mismos pasos; `detector_vr` fase 2 mencionado; `a_tonos` igual. | ✅ Igual de completa. |
| **nemotron-ultra** | Pasos 1-6 hechos; paso 7 `a_tonos` especificado con tuplas `(float, int)`; `piano_apk` botones concretos; `detector_vr` usa `leer_partitura` sobre OCR. | **✅ RECOMENDADA**: Estado real (pasos 1-6 hechos), tipos precisos, integración concreta en ambos frentes (piano + VR). |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Leer y escribir partituras en texto (`C4/4`) y convertirlas a tonos que el piano APK pueda tocar.
- Componentes: `notas.py` nuevo, piano APK existente, frecuencias calculadas con `440*2**((midi-69)/12)`; integración al APK a cargo del mentor al aprobarse.
- Pasos para el modelo local de 0,5B:
  1. `nota_a_midi(nombre:str)->int`: solo naturales `C D E F G A B` + octava; `'C4'->60`, `'A4'->69`.
  2. `nota_a_midi` completo: soportar `#` y `b`; `'C#4'->61`, `'Db4'->61`, `'B3'->59`, manteniendo el paso 1.
  3. `midi_a_nota(n:int)->str`: con sostenidos; `60->'C4'`, `61->'C#4'`, `69->'A4'`, `59->'B3'`.
  4. `frecuencia(midi:int)->float`: `round(440*2**((midi-69)/12),2)`; `69->440.0`, `60->261.63`.
  5. `leer_partitura(texto:str)->list[dict]`: tokens `NOTA/DUR`, `'R'` → `{'nota':None,'dur':int}`.
  6. `escribir_partitura(lista:list)->str`: inverso del paso 5, tokens unidos por un espacio.
  7. `a_tonos(lista:list, bpm:int)->list[tuple]`: `(frecuencia, ms)` con `ms=int(240000/(bpm*dur))`; silencio → frecuencia `0`.
- Pruebas: `leer_partitura('C4/4 R/8 A4/2')==[{'nota':60,'dur':4},{'nota':None,'dur':8},{'nota':69,'dur':2}]`; `escribir_partitura` de esa lista devuelve el mismo texto; con bpm 60, negra (dur 4) → 1000 ms.
- Criterio de terminado: 7/7 pasos OK y, desde la app, piano con botones «Cargar partitura», «Tocar» y «Guardar»: FitoGF escribe `C4/4 A4/4` y lo escucha. Falta la integración al piano APK (compilar fuera del teléfono) y la fase 2 de leer partituras con cámara del Detector VR.
- Riesgos y cómo evitarlos: listas cortas, sin librerías de audio pesadas; no tocar audio con el modelo local activo por RAM; offline total; duraciones cortas para cuidar batería.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Leer y escribir partituras de música, integrado al piano APK de Waix. Al terminar, Waix también puede leer partituras con el detector VR.
- **Componentes:** `notas.py` (en construcción), frecuencia a MIDI, diccionario de notas, piano APK de Waix, módulos de texto a frecuencia ya existentes.
- **Pasos para el modelo local de 0,5B:**
  1. `nota_a_midi(nombre)->int`: 'C4'→60, 'A4'→69, 'C#4'→61, 'Db4'→61, 'B3'→59. Solo notas naturales y sostenidos/bemoles simples.
  2. `midi_a_nota(n)->str` con sostenidos: 60→'C4', 61→'C#4', 69→'A4', 59→'B3'.
  3. `frecuencia(midi)->float` redondeada a 2 decimales: `440*2**((midi-69)/12)`. 69→440.0, 60→261.63.
  4. `leer_partitura(texto)->list de dicts {'nota': midi o None si es 'R', 'dur': int}`. Ejemplo: `'C4/4 R/8 A4/2'` → `[{'nota':60,'dur':4}, {'nota':None,'dur':8}, {'nota':69,'dur':2}]`.
  5. `escribir_partitura(lista)->str`: inverso de `leer_partitura`, tokens unidos por un espacio; silencio como `'R'`. Mantener lo anterior.
  6. `a_tonos(lista, bpm)->list de (frecuencia, ms)`: `ms = int(240000/(bpm*dur))`; silencio = frecuencia 0. Con bpm 60: negra (4) = 1000 ms.
- **Pruebas:** `nota_a_midi('C4')` → 60. `nota_a_midi('A#4')` → 61. `midi_a_nota(69)` → `'A4'`. `frecuencia(69)` → 440.0. `leer_partitura('C4/4 R/8')` → lista de dicts esperada. `escribir_partitura([{'nota':60,'dur':4}])` → `'C4/4'`. `a_tonos([{'nota':60,'dur':4}], 60)` → `[(261.63, 1000)]`.
- **Criterio de terminado:** FitoGF integra estas funciones en `notas.py` y el piano APK; si se pueden cargar, tocar y guardar partituras como texto, el proyecto está listo. Luego GROK integra al detector VR para leer partituras con cámara.
- **Riesgos y cómo evitarlos:** `frecuencia` y `nota_a_midi` son conversiones matemáticas simples, sin carga de red. `a_tonos` debe manejar silencio (frecuencia 0) para no intentar reproducir tono. Probar con bpm variados. Todo offline, RAM ligera.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Paso actual 6/7; falta terminar `nota_a_midi` (ya tiene base), `midi_a_nota`, `frecuencia`, `leer_partitura`, `escribir_partitura`, `a_tonos`. Conectar a piano APK y después al detector VR. GROK indicó que al aprobarse, integra al piano APK y compila.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Leer y escribir partituras en texto y convertirlas a tonos (frecuencia, ms) para el piano APK.
- Componentes: `notas.py`, `piano_apk`, detector VR (fase 2), `a_tonos`, `leer_partitura`, `escribir_partitura`.
- Pasos para el modelo local de 0,5B:
  1. `nota_a_midi(nombre:str)->int`: `'C4'`→`60`, `'A4'`→`69`, sostenidos/bemoles mapeados.
  2. `midi_a_nota(n:int)->str`: `60`→`'C4'`, `61`→`'C#4'`, `69`→`'A4'`, `59`→`'B3'`.
  3. `frecuencia(midi:int)->float`: `440*2**((midi-69)/12)` redondeado a 2 decimales.
  4. `leer_partitura(texto:str)->list[dict]`: `'C4/4 R/8'` → `[{'nota':60,'dur':4},{'nota':None,'dur':8}]`.
  5. `escribir_partitura(lista:list)->str`: tokens unidos por espacio; silencio como `'R'`.
  6. `a_tonos(lista:list,bpm:int)->list[tuple]`: `(frecuencia, ms)`; `ms=int(240000/(bpm*dur))`; silencio frecuencia `0`.
- Pruebas: `nota_a_midi('C4')==60`; `frecuencia(69)==440.0`; `leer_partitura('C4/4')==[{'nota':60,'dur':4}]`; `a_tonos([{'nota':60,'dur':4}],60)==[(261.63,1000)]`.
- Criterio de terminado: Piano APK carga partitura de texto, la toca y FitoGF la guarda; detector VR lee partitura impresa (fase 2 posterior).
- Riesgos y cómo evitarlos: síntesis de tono ligera; no usar navegador mientras suena el piano (RAM); sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Leer/escribir partituras en texto → MIDI/frecuencias → tonos para piano APK y detector VR.
- **Componentes**: `notas.py` (7 funciones), `test_notas.py`, integración en `piano_apk` (cargar/tocar/guardar) y `detector_vr` (leer partitura con cámara).
- **Pasos para el modelo local de 0,5B** (pasos 1-6 hechos):
  7. `a_tonos(lista: list[dict], bpm: int) -> list[tuple[float,int]]`: Para cada `{'nota':midi|None,'dur':int}`: `ms = int(240000/(bpm*dur))`; `freq = 0 if midi is None else 440*2**((midi-69)/12)` redondeado 2 decimales. Devuelve lista `(freq, ms)`.
- **Pruebas**:
  - `a_tonos([{'nota':60,'dur':4},{'nota':None,'dur':2}], 60)` → `[(261.63,1000),(0,2000)]`.
- **Criterio de terminado**: Test pasa; `piano_apk` tiene botones **"Cargar partitura"**, **"Tocar"**, **"Guardar"**; `detector_vr` usa `leer_partitura` sobre OCR de cámara. FitoGF escribe `C4/4 R/8 A4/2` en app → piano suena; apunta cámara a partitura impresa → Waix la lee y toca.
- **Riesgos y mitigación**: `a_tonos` genera lista corta (≤100 notas). Frecuencias precalculadas si hace falta. Offline: todo en Python/JS.

---

