# detector_vr — Detector VR: reconocer, explicar y traducir
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: sin uso (4/4 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Reconocer objetos guardados (paño, aguacate, espejuelos), explicar al tocar/nombrar y **traducir texto de cámara offline**.  
**Componentes (lógica hecha):** `memoria_objetos.py`, `tocar.py`, `explicar.py`, `traducir.py`.  
**Nuevo – Pila Visión Real (pasos integración):**  
1. `camara.py`: `capturar_frame()` → `termux-camera-photo -c 0 /tmp/f.jpg` + `cv2.imread`.  
2. `detector.py`: `detectar(frame)` → **YOLOv8n NCNN** (`~/waix/models/yolov8n_ncnn`, 6 MB, <150 ms, 4 hilos) → lista `[{'nombre','x','y','w','h'}]`.  
3. `vr_loop.py`: Hilo 2 Hz: captura → detecta → actualiza `memoria_objetos` → si toque en cola → `objeto_en_toque` → `explicar_objeto` → **Edge TTS** habla; igual para traducción con glosario local.  
4. `app_server.py`: `POST /vr/start` (mata `llama-server`, lanza hilo), `POST /vr/stop` (restaura LLM).  
5. WebView: Botón **“VR”** → vista cámara + overlay táctil.  
**Pruebas:**  
- `detectar(frame_con_pañó)` → bbox correcto.  
- Toque dentro → nombre objeto.  
- `explicar_objeto` → string no vacío.  
- `traducir_texto('hola', {'hola':'hello'})` → `'hello'`.  
**Criterio de terminado:** Botón “VR” abre cámara; tocar objeto → Waix habla explicación; apuntar texto → Waix habla traducción; **offline, <300 MB RAM extra (LLM apagado)**.  
**Uso de FitoGF:** Pulsa “VR” → ve cámara; toca paño → oye “Paño: tela para limpiar. Uso: secar”; enfoca cartel → oye traducción palabra a palabra.  

### Coincidencias
- 4 módulos lógicos listos (4/4).  
- Glosario/JSON locales, sin internet.  
- Cámara = consumo alto → sesiones cortas.  

### Diferencias
| Modelo | Aporte clave | Recomendación |
|--------|--------------|---------------|
| muse-ember-1.1 | Simula visión con rasgos/toques (modelo solo texto). | ❌ No cumple “Detector VR”. |
| nemotron-3.5-super-vl | Idem + Termux:camera/intent, pero sin modelo visión. | ❌ Igual. |
| nemotron-ultra | **YOLOv8n NCNN real, hilo 2 Hz, swap LLM↔Visión, TTS, endpoints, overlay.** | 🏆 **Gana**: Única que entrega visión real en embebido; arquitectura swap respeta RAM. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Reconocer y recordar objetos como paño, aguacate y espejuelos, explicarlos al tocarlos o nombrarlos y traducir texto palabra por palabra. Estado: terminado sin uso, 4/4.
- Componentes: `memoria_objetos.py`, `tocar.py`, `explicar.py`, `traducir.py`; `objetos.json` y glosario en los módulos `general` y `lenguaje`; pantalla de la app.
- Pasos para el modelo local de 0,5B:
  1. `guardar(nombre, rasgos, archivo) -> None`: agrega `{nombre: rasgos}` al JSON existente.
  2. `reconocer(rasgo, archivo) -> str | None`: devuelve el primer nombre cuyos rasgos contienen el rasgo, o `None`.
  3. `objeto_en_toque(objetos, tx, ty) -> str | None`: devuelve el nombre si el punto cae dentro de su rectángulo `x, y, w, h`.
  4. `explicar_objeto(nombre, fichas) -> str`: devuelve `"<Nombre>: <que>. Uso: <uso>"` o indica que no lo conoce.
  5. `traducir_texto(texto, glosario) -> str`: traduce cada palabra buscando en minúsculas y deja intactas las desconocidas.
- Pruebas: guardar y reconocer `"aguacate"`; toque `(15,15)` dentro de un rectángulo en `(10,10,20,20)` devuelve su nombre y fuera devuelve `None`; explicar un objeto conocido incluye qué es y su uso; `traducir_texto("hola mundo", {"hola":"hello"}) -> "hello mundo"`.
- Criterio de terminado: 4/4 aprobados y uso desde la app en la pantalla Detector VR con botones Tocar, Explicar y Traducir. Falta: interfaz, captura de cámara y conexión al servidor local; el modelo de 0,5B es de texto, por lo que el reconocimiento inicial es por rasgos y toques, no visión real.
- Riesgos y cómo evitarlos: no cargar un modelo de visión ni mantener la cámara abierta; sesiones cortas para ahorrar batería. Glosario local para funcionar sin internet. Apagar el modelo si la cámara consume RAM.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Reconocer y recordar objetos simples (paño, aguacate, espejuelos), explicar al tocar/nombrar y traducir texto de cámara offline con glosario.
- Componentes: `memoria_objetos.py`, `tocar.py`, `explicar.py`, `traducir.py`, JSON de objetos/fichas, glosario JSON, Edge TTS (opcional).
- Pasos para el modelo local de 0,5B (ya codificados, pasos 4/4):
  1. `memoria_objetos.py` — `guardar(nombre, rasgos, archivo)` agrega `{nombre: rasgos}` a JSON; `reconocer(rasgo, archivo)` → nombre o None.
  2. `tocar.py` — `objeto_en_toque(objetos, tx, ty)` → `nombre` o `None`; `objetos` lista de dict con `nombre,x,y,w,h`.
  3. `explicar.py` — `explicar_objeto(nombre, fichas)` → `str` `'<Nombre> | <que> | <uso>'` o similar.
  4. `traducir.py` — `traducir_texto(texto, glosario)` → `str` palabra por palabra en minúsculas, deja igual si no está.
- Pruebas: `check` por paso: guardar/reconocer roundtrip en JSON temporal; `objeto_en_toque([{'nombre':'aguacate','x':10,'y':10,'w':20,'h':20}], 15, 15)` → `'aguacate'`; `explicar_objeto('aguacate', {'aguacate':{'que':'fruta','uso':'comer'}})` → contiene `'aguacate'` y `'fruta'`; `traducir_texto('hola mundo', {'hola':'hello'})` → `'hello mundo'`.
- Criterio de terminado: App pantalla “Detector VR” muestra objeto reconocido al tocar, explica con voz (Edge TTS) y traduce texto de cámara con glosario offline.
- Qué falta / conexión a la app: Pasos 4/4 codificados pero sin uso. Falta integrar cámara (Termux:camera o intent), conectar `tocar.py` con coordenadas de toque en la WebView, y mostrar explicación/traducción en el chat.
- Riesgos y cómo evitarlos: Cámara consume mucha RAM y batería; apagar modelo local antes de usar Chromium/Selenium si se usa para visión. Sin internet, depender solo de glosario local pequeño.

## Propuesta de nemotron-ultra
- **Objetivo:** Reconocer objetos guardados, explicar el tocado y traducir texto de cámara offline.
- **Componentes (hechos):**  
  - `memoria_objetos.py`: `guardar`, `reconocer`.  
  - `tocar.py`: `objeto_en_toque`.  
  - `explicar.py`: `explicar_objeto`.  
  - `traducir.py`: `traducir_texto`.  
  - Falta: **captura de cámara + YOLOv8n (NCNN) en Termux** y **puente a app** (botón “Escanear”, overlay táctil, TTS para explicación/traducción).
- **Pasos para el modelo local de 0,5B (integración):**
  1. `camara.py`: `capturar_frame()->numpy` usando `termux-camera-photo -c 0 /tmp/frame.jpg` + `cv2.imread`.
  2. `detector.py`: `detectar(frame)->list[dict]` con modelo NCNN `yolov8n_ncnn` (precompilado en `~/waix/models/`); inferencia <150 ms en 4 hilos.
  3. `vr_loop.py`: hilo que cada 500 ms captura → detecta → actualiza `memoria_objetos` → si toque en `(tx,ty)` llama `objeto_en_toque` → `explicar_objeto` → `Edge TTS` habla.
  4. Endpoint `POST /vr/start` y `/vr/stop` en `app_server.py`; botón “VR” en app lanza/detiene hilo.
- **Pruebas:**  
  - `detectar(frame_con_paño)` → lista con `{'nombre':'paño','x':...,'y':...,'w':...,'h':...}`.  
  - `objeto_en_toque(lista, tx, ty)` → `'paño'` si toque dentro.  
  - `explicar_objeto('paño', fichas)` → string no vacío.  
  - `traducir_texto('hola', {'hola':'hello'})` → `'hello'`.
- **Criterio de terminado:** Botón “VR” en app abre vista cámara con overlay; tocar objeto → Waix habla explicación; apuntar texto → Waix habla traducción; todo offline, <300 MB RAM extra.
- **Riesgos y cómo evitarlos:**  
  - RAM: descargar modelo NCNN (6 MB) + `cv2` (compartido); cerrar `llama-server` antes de iniciar VR (ya previsto en arquitectura).  
  - Batería: hilo 2 Hz, no 30 Hz; `time.sleep(0.5)`.  
  - Sin internet: modelo NCNN y glosario JSON locales.

---

