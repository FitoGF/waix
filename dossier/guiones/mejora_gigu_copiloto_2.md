# mejora_gigu_copiloto_2 — Mejora: Gigu copiloto 2
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (1/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Puntuar zonas de viaje, hallar el mejor rango horario (horas con `por_hora` máximo) y sugerir salida (zona con mayor promedio + hora media redondeada) sin tocar el historial.  
**Componentes**: `gigu_copiloto.py` (3 funciones), `test_gigu.py`, `historial_viajes.json` (lista de dicts `{'zona': str, 'hora': int, 'por_hora': float}`), pantalla *Gigu* en app.  
**Pasos para modelo 0,5B** (paso 1 hecho):
1. `puntuar_zona(viajes: list[dict], zona: str) -> float`: promedio `por_hora` de esa zona; sin viajes → `0.0`.  
2. `mejor_rango(viajes: list[dict]) -> tuple[int, int] | None`: filtra viajes con `por_hora` máximo; retorna `(min(hora), max(hora))` de esos; vacío → `None`.  
3. `sugerir_salida(viajes: list[dict]) -> dict | None`: agrupa por zona, promedia `por_hora`; zona con mayor promedio → `{'zona': zona, 'hora_mejor': round(media_horas_zona)}`; vacío → `None`.  
**Pruebas**:
- `puntuar_zona([{'zona':'A','por_hora':10},{'zona':'A','por_hora':20}], 'A') == 15.0`.  
- `mejor_rango([{'hora':8,'por_hora':20},{'hora':9,'por_hora':25},{'hora':10,'por_hora':25}]) == (9, 10)`.  
- `sugerir_salida([{'zona':'A','por_hora':20},{'zona':'A','por_hora':30},{'zona':'B','por_hora':10}]) == {'zona':'A', 'hora_mejor': ...}`.  
- Listas vacías → `0.0`, `None`, `None`.  
**Criterio de terminado**: Tests pasan; app muestra tarjeta «Mejor hora para salir» en pantalla *Gigu* (usa `sugerir_salida` con historial local); FitoGF ve zona y hora.  
**Cómo lo usa FitoGF**: En app, pestaña *Gigu* → tarjeta «Mejor hora para salir: Zona A, 09:00» calculada offline con su historial.

### Coincidencias
- Mismas 3 funciones puras.  
- Historial local JSON con `zona`, `hora`, `por_hora`.  
- Manejo de vacíos (`0.0` / `None`).  
- Offline, sin nube, RAM mínima.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | `sugerir_salida` devuelve `{'zona': mejor_zona, 'hora_mejor': hora_del_maximo}` (hora del viaje individual con max `por_hora`). | ❌ Hora del máximo individual no representa el rango óptimo. |
| **nemotron-3.5-super-vl** | `sugerir_salida` → `{'zona': zona_max, 'hora_mejor': hora_promedio}` (promedio de horas de la zona top). `mejor_rango` filtra por `por_hora` máximo global. | ✅ Correcto, pero `hora_promedio` sin redondear explícito. |
| **nemotron-ultra** | `mejor_rango` = `(min(hora), max(hora))` de los viajes con `por_hora` máximo global. `sugerir_salida` = zona con mayor promedio + `hora_mejor` = `hora_media_redondeada`. Integración en pantalla *Gigu*. | **✅ RECOMENDADA**: Definiciones precisas, redondeo, integración real en app, tests alineados. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Puntuar zonas de viaje, hallar el mejor rango horario y sugerir una salida sin tocar el historial.
- Componentes: historial de viajes JSON de `gigu_copiloto` (dicts con `zona`, `hora`, `por_hora`), funciones puras nuevas; hoy sin UI.
- Pasos para el modelo local de 0,5B:
  1. `puntuar_zona(viajes:list, zona:str)->float`: promedio de `por_hora` de esa zona; sin viajes → `0.0`.
  2. `mejor_rango(viajes:list)->tuple|None`: entre los viajes con `por_hora` máximo, `(hora_min, hora_max)`; vacío → `None`.
  3. `sugerir_salida(viajes:list)->dict|None`: `{'zona': mejor_zona, 'hora_mejor': hora_del_maximo}`; vacío → `None`.
- Pruebas: con viajes de ejemplo, `puntuar_zona(v,'centro')` da el promedio exacto; zona sin viajes → `0.0`; `mejor_rango` devuelve min/max solo de los máximos; `sugerir_salida([]) is None`.
- Criterio de terminado: 3/3 pasos OK y, desde la app, «Gigu copiloto → Sugerir salida» muestra zona y hora sin modificar el historial. Falta conectar datos reales y pantalla; hoy solo hay funciones sin UI.
- Riesgos y cómo evitarlos: datos de ubicación solo locales, nunca a la nube; cálculo trivial en RAM; offline total.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Mejoras al Gigu copiloto 2: funciones `puntuar_zona`, `mejor_rango`, `sugerir_salida`, cada una con prueba automática. Sin UI (grok-bot).
- **Componentes:** Historial de viajes de Waix (lista de dicts con hora, distancia, zona), módulos de análisis ya existentes.
- **Pasos para el modelo local de 0,5B:**
  1. `puntuar_zona(viajes, zona)->float`: promedio por_hora de una zona dada; si vacío, devuelve `0.0`.
  2. `mejor_rango(viajes)->tuple[int,int]|None`: hora mínima y máxima de los viajes con `por_hora` máximo. Si no hay datos, `None`.
  3. `sugerir_salida(viajes)->dict|None` con `zona`/`hora_mejor` si hay datos.
- **Pruebas:** `puntuar_zona([{"zona":"park","hora":10,"dist":5}], "park")` → `0.5` (5km/10h). `mejor_rango([{"hora":9,"por_hora":5},{"hora":14,"por_hora":8}])` → `(14,8)` o similar. `sugerir_salida` devuelve dict con zona y hora si hay al menos un viaje.
- **Criterio de terminado:** FitoGF ejecuta pruebas; si OK, el copiloto puede sugerir viajes offline, sin consumir datos ni batería excesiva.
- **Riesgos y cómo evitarlos:** `mejor_rango` debe manejar lista vacía → `None`. `puntuar_zona` debe filtrar por zona exacta. Funciones <15 líneas, sin red.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Derivado de `gigu_copiloto`, pausado en serie tras `mejora_voz_garganta_2`. Falta terminar las 3 funciones y probar; luego conectar a la app Waix como asistente de viajes local.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Puntuar zonas, encontrar mejor rango horario y sugerir salida para viajes.
- Componentes: `copiloto.py`, `historial_viajes.json` (lista de dicts con `zona`, `hora`, `por_hora`).
- Pasos para el modelo local de 0,5B:
  1. `puntuar_zona(viajes:list, zona:str)->float`: promedio de `por_hora` de viajes en esa zona; vacío → `0.0`.
  2. `mejor_rango(viajes:list)->tuple[int,int]|None`: filtra viajes con `por_hora` máximo; retorna `(min_hora, max_hora)` o `None`.
  3. `sugerir_salida(viajes:list)->dict|None`: `{'zona': zona_max, 'hora_mejor': hora_promedio}` si hay datos.
- Pruebas: `puntuar_zona([{'zona':'A','por_hora':10},{'zona':'A','por_hora':20}],'A')` → `15.0`; `mejor_rango([])` → `None`; `sugerir_salida([])` → `None`.
- Criterio de terminado: FitoGF pregunta «¿Cuándo salir?» y Waix responde zona y hora mejor desde historial local.
- Riesgos y cómo evitarlos: historial vacío manejado; sin internet; bajo RAM.

## Propuesta de nemotron-ultra
- **Objetivo**: Mejorar copiloto Gigu (puntuar zona, mejor rango horario, sugerir salida).
- **Componentes**: `gigu_copiloto.py` (3 funciones), `test_gigu.py`.
- **Pasos para el modelo local de 0,5B** (paso 1 hecho):
  2. `mejor_rango(viajes: list[dict]) -> tuple[int,int]|None`: Cada viaje `{'hora':int,'zona':str,'por_hora':float}`. Encuentra `por_hora` máximo; devuelve `(min(hora), max(hora))` de viajes con ese máximo. Si lista vacía → `None`.
  3. `sugerir_salida(viajes: list[dict]) -> dict|None`: Agrupa por zona, promedia `por_hora`; zona con mayor promedio → `{'zona':zona,'hora_mejor':hora_media_redondeada}`. Si vacío → `None`.
- **Pruebas**:
  - `mejor_rango([{'hora':8,'por_hora':20},{'hora':9,'por_hora':25},{'hora':10,'por_hora':25}])` → `(9,10)`.
  - `sugerir_salida([{'zona':'A','por_hora':20},{'zona':'A','por_hora':30},{'zona':'B','por_hora':10}])` → `{'zona':'A','hora_mejor':...}`.
- **Criterio de terminado**: Tests pasan; app muestra tarjeta **"Mejor hora para salir"** en pantalla *Gigu* (usa `sugerir_salida` con historial local). FitoGF ve zona y hora.
- **Riesgos y mitigación**: Historial en JSON local (diccionario `capacidades.json`). Offline: todo en Python.

---

