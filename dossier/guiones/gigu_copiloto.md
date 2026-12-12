# gigu_copiloto — Clonar Gigu: copiloto de viajes
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: sin uso (4/4 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Clonar lógica Gigu (calificar ofertas verde/amarillo/rojo, ganancia neta, mejor hora) **sin accesibilidad ni nube**.  
**Componentes (hechos):** `tarifa.py`, `calificar.py`, `ganancia.py`, `historial.py`.  
**Nuevo – Capa App (pasos 0,5B / backend):**  
1. `gigu_store.py`: `guardar_viaje(dict)` → append `~/waix/data/gigu_historial.json`; `cargar_historial()`.  
2. `gigu_ui.py`: `POST /gigu/calificar` (pago, km, min, costo_km) → `{color, por_km, por_hora, neta}`; `GET /gigu/mejor_hora` → `mejor_hora(cargar_historial())`.  
3. WebView **“Copiloto”**: Inputs numéricos + **“Evaluar”** → semáforo + ganancia neta; **“Guardar”** → `guardar_viaje`; **“Mejor hora”** → muestra hora pico.  
4. `voz_alerta.py`: `avisar(color, texto)` → `edge-tts` **solo si rojo**.  
**Pruebas:**  
- Lógica: `metricas(100,10,30) → {'por_km':10,'por_hora':200}`, `color(10,200,8,150) → 'verde'`, `neta(100,10,5) → 50.0`, `mejor_hora([...]) → 8`.  
- Endpoints devuelven JSON correcto; historial persiste; TTS suena en rojo.  
**Criterio de terminado:** Pantalla “Copiloto” operativa; FitoGF ingresa oferta → ve color/ganancia → guarda → “Mejor hora” funciona → alerta voz en rojo.  
**Uso de FitoGF:** Abre “Copiloto”, rellena datos, pulsa “Evaluar”, decide; al guardar, histórico crece; hora pico leída en voz.  

### Coincidencias
- 4 funciones puras listas (4/4).  
- JSON local <100 KB.  
- Sin internet, sin accesibilidad.  

### Diferencias
| Modelo | Aporte clave | Recomendación |
|--------|--------------|---------------|
| muse-ember-1.1 / nemotron-3.5 | Gaps genéricos (UI, persistencia). | ⚠️ Incompletos. |
| nemotron-ultra | **Store, Endpoints, Pantalla WebView completa, TTS condicional, pruebas de integración.** | 🏆 **Gana**: Convierte lógica muerta en feature usable ya. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Clonar localmente un copiloto para choferes que califica viajes en verde, amarillo o rojo por ganancia por km y por hora, calcula la ganancia neta y guarda historial. Estado: terminado sin uso, 4/4.
- Componentes: `tarifa.py`, `calificar.py`, `ganancia.py`, `historial.py`; `historial_viajes.json`; pantalla Gigu en la app; módulo `capacidades`.
- Pasos para el modelo local de 0,5B:
  1. `metricas(pago, km, minutos) -> dict`: devuelve `por_km` y `por_hora` redondeados a 2 decimales; `km` o `minutos` en cero produce `ValueError`.
  2. `color(por_km, por_hora, meta_km, meta_hora) -> str`: `"verde"` si ambas llegan a la meta, `"amarillo"` si llega una y `"rojo"` si no llega ninguna.
  3. `neta(pago, km, costo_km) -> float`: devuelve `pago - km*costo_km` redondeado a 2 decimales.
  4. `mejor_hora(viajes) -> int`: devuelve la `hora` con mayor `por_hora`; lista vacía produce `ValueError`.
- Pruebas: `metricas(100, 10, 60) -> {"por_km":10.0,"por_hora":100.0}`; `color(10,100,8,80) -> "verde"`; `color(10,50,8,80) -> "amarillo"`; `neta(100,10,5) -> 50.0`; mejor hora entre 8 y 18 con mayor ganancia devuelve 18.
- Criterio de terminado: 4/4 aprobados y uso desde la app: pantalla Gigu con pago, km y minutos, botón Calificar que muestra color, ganancia neta e historial. Falta: interfaz y persistencia conectadas al servidor local; hoy es solo lógica sin uso. La versión de Waix no lee la pantalla de otras apps.
- Riesgos y cómo evitarlos: cálculo puro, RAM mínima y sin internet. No usar servicios de accesibilidad invasivos ni enviar datos de viajes a la nube.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Calcular méritas de viaje (por km, por hora), calificar color verde/amarillo/rojo, ganancia neta y mejor hora, sin leer pantallas ajenas.
- Componentes: `tarifa.py`, `calificar.py`, `ganancia.py`, `historial.py`, JSON de historial viajes, Edge TTS para avisos.
- Pasos para el modelo local de 0,5B (ya codificados, pasos 4/4):
  1. `tarifa.py` — `metricas(pago, km, minutos)` → `dict` con `'por_km'` y `'por_hora'` redondeados.
  2. `calificar.py` — `color(por_km, por_hora, meta_km, meta_hora)` → `'verde'` si ambos cumplen meta, `'rojo'` si ninguno, `'amarillo'` si uno.
  3. `ganancia.py` — `neta(pago, km, costo_km)` → `float` redondeado a 2 decimales.
  4. `historial.py` — `mejor_hora(viajes)` → `int` (hora 0–23 con mayor `por_hora`).
- Pruebas: `check`: `metricas(100, 10, 60)` → `{'por_km': 10.0, 'por_hora': 100.0}`; `color(10, 100, 10, 100)` → `'verde'`; `neta(100, 10, 5.0)` → `50.0`; `mejor_hora([{'hora':8,'por_hora':10},{'hora':9,'por_hora':20}])` → `9`.
- Criterio de terminado: App pantalla “Copiloto Viajes” ingresa pago/km/minutos/costo, muestra color y ganancia neta, guarda historial y indica mejor hora por voz.
- Qué falta / conexión a la app: Pasos 4/4 codificados, sin uso. Falta UI en WebView para ingresar datos, botón “Calcular viaje”, guardar en JSON y leer historial.
- Riesgos y cómo evitarlos: División por cero si `km=0` o `minutos=0`; validar antes. Sin internet no hay mapas reales, solo métricas ingresadas por el usuario.

## Propuesta de nemotron-ultra
- **Objetivo:** Clonar lógica de Gigu (calificar ofertas, ganancia neta, mejor hora) sin accesibilidad ni nube.
- **Componentes (hechos):**  
  - `tarifa.py`: `metricas(pago, km, minutos)`.  
  - `calificar.py`: `color(por_km, por_hora, meta_km, meta_hora)`.  
  - `ganancia.py`: `neta(pago, km, costo_km)`.  
  - `historial.py`: `mejor_hora(viajes)`.  
  - Falta: **UI en app** (pantalla “Copiloto” con formulario oferta + botón “Calificar”, historial local SQLite/JSON, TTS para alertas voz).
- **Pasos para el modelo local de 0,5B (app):**
  1. `gigu_store.py`: `guardar_viaje(viaje_dict)` → append a `~/waix/data/gigu_historial.json`.
  2. `gigu_ui.py`: endpoints `POST /gigu/calificar` (recibe pago,km,min) → devuelve `{color, por_km, por_hora, neta}`; `GET /gigu/mejor_hora` → `mejor_hora(cargar_historial())`.
  3. Pantalla WebView: inputs numéricos + botón “Evaluar” → muestra semáforo verde/amarillo/rojo + ganancia neta; botón “Guardar” → `guardar_viaje`.
  4. `voz_alerta.py`: `avisar(color, texto)` → `edge-tts` si color rojo.
- **Pruebas:**  
  - `metricas(100, 10, 30)` → `{'por_km':10.0, 'por_hora':200.0}`.  
  - `color(10,200, 8,150)` → `'verde'`.  
  - `neta(100,10,5)` → `50.0`.  
  - `mejor_hora([{'hora':8,'por_hora':200},{'hora':9,'por_hora':180}])` → `8`.
- **Criterio de terminado:** Pantalla “Copiloto” operativa; FitoGF ingresa oferta → ve color + ganancia → guarda → “Mejor hora” muestra hora pico; alerta voz en rojo.
- **Riesgos y cómo evitarlos:**  
  - RAM: JSON historial <100 KB; carga perezosa.  
  - Batería: TTS solo en alertas rojas (pocas).  
  - Sin internet: todo local.

---

