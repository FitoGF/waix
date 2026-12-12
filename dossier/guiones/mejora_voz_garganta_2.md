# mejora_voz_garganta_2 — Mejora: Voz garganta 2
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: sin uso (3/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Pre-procesar texto para TTS: separar frases, insertar pausas naturales (SSML `<break>` si Edge TTS lo soporta, si no `" … "`) y validar que hay contenido.  
**Componentes:**  
- Núcleo (hecho): `separar_frases`, `insertar_pausas`, `voz_lista`.  
- Hook (falta): `voz_mejorada.py` con `preparar_tts(texto)` → usa SSML `<break time="300ms"/>` entre frases si `voz_lista` true.  
- Integración: En `app_server.py` endpoint `/tts` llamar `preparar_tts` antes de `edge-tts --text`.  
- Fallback offline: `termux-tts-speak` (voz sistema Android) si no hay red.  
**Pasos para modelo 0,5B (hook):**  
1. `preparar_tts(texto)`: `frases = separar_frases(texto)`; si `voz_lista(texto)` → `insertar_pausas_ssml(frases)` else `texto`.  
2. `/tts` aplica `preparar_tts` y pasa a `edge-tts` (o fallback).  
**Pruebas:**  
- Unidad: `separar_frases('Hola. ¿Qué tal?') → ['Hola.','¿Qué tal?']`, `insertar_pausas_ssml` contiene `<break>`, `voz_lista('')==False`.  
- Integración: `/tts` devuelve audio con pausas audibles; sin red usa fallback.  
**Criterio de terminado:** Toda respuesta de Waix pasa por `preparar_tts`; se escuchan pausas; TTS no falla; offline funciona.  
**Uso de FitoGF:** Botón “🔊 Escuchar” en cualquier burbuja del chat.

### Coincidencias
- Tres funciones núcleo idénticas (split `.!?`, join `" … "`, check non-empty).  
- Estado: 3/3 hechas, **sin uso** (falta hook en Edge TTS).  
- Riesgo: Edge TTS puede necesitar internet.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Pausa textual `" … "`, avisar si sin red, guardar texto con pausas. | Funcional pero calidad de pausa pobre. |
| **nemotron-3.5-super-vl** | Igual; menciona voz sistema Android como respaldo. | Mejora fallback. |
| **nemotron-ultra** | **Hook `preparar_tts`, SSML `<break time="300ms"/>` (calidad nativa), endpoint `/tts` modificado, fallback `termux-tts-speak` explícito.** | **Ganador**: SSML suena natural en Edge TTS; fallback offline real; integración concreta en servidor. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Mejorar la voz separando frases e insertando pausas de respiración sintética antes de Edge TTS. Estado: terminado sin uso, 3/3.
- Componentes: módulo `voz_garganta_2`; Edge TTS de la app; módulo JSON `lenguaje`; botón Escuchar del chat.
- Pasos para el modelo local de 0,5B:
  1. `separar_frases(texto) -> list[str]`: divide por `.`, `!` y `?`, recorta espacios y elimina vacíos.
  2. `insertar_pausas(frases) -> str`: une las frases con `" ... "`.
  3. `voz_lista(texto) -> bool`: devuelve `True` solo si existe al menos una frase no vacía.
- Pruebas: `separar_frases("Hola. ¿Cómo estás? Bien!") -> ["Hola", "¿Cómo estás", "Bien"]`; `insertar_pausas(["Hola","bien"]) -> "Hola ... bien"`; `voz_lista("  ") -> False`.
- Criterio de terminado: 3/3 aprobados. FitoGF lo usa desde la app pulsando Escuchar en un mensaje y oyendo la pausa. Falta: conectar la salida de `insertar_pausas` a Edge TTS en el servidor local; hoy la lógica no está conectada a la interfaz.
- Riesgos y cómo evitarlos: Edge TTS puede requerir internet puntual; sin conexión se guarda el texto con pausas y se avisa. No ejecutar modelo y TTS pesado a la vez por la RAM. Frases cortas para ahorrar batería.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Mejorar la voz sintética separando frases, insertando pausas y validando que haya texto para hablar.
- Componentes: `separar_frases.py`, `insertar_pausas.py`, `voz_lista.py`, Edge TTS, servidor local WebView.
- Pasos para el modelo local de 0,5B (ya codificados, pasos 3/3):
  1. `separar_frases(texto)` → `list[str]` sin vacíos (split por `.` `!` `?`).
  2. `insertar_pausas(frases)` → `str` unida con `' ... '`.
  3. `voz_lista(texto)` → `bool`: `True` si hay al menos una frase.
- Pruebas: `check`: `separar_frases('Hola. Mundo.')` → `['Hola','Mundo']`; `insertar_pausas(['Hola','Mundo'])` → `'Hola ... Mundo'`; `voz_lista('')` → `False`; `voz_lista('Hola')` → `True`.
- Criterio de terminado: App botón “Probar voz” reproduce texto con pausas mediante Edge TTS; avatar se anima por frase.
- Qué falta / conexión a la app: Pasos 3/3 codificados, sin uso. Falta vincular `insertar_pausas` con Edge TTS en la app y mostrar en pantalla del chat.
- Riesgos y cómo evitarlos: Edge TTS puede requerir internet para voces remotas; usar voz del sistema Android como respaldo offline. Batería por reproducción de audio.

## Propuesta de nemotron-ultra
- **Objetivo:** Mejorar síntesis de voz separando frases e insertando pausas.
- **Componentes (hechos):**  
  - `separar_frases(texto)->list[str]`.  
  - `insertar_pausas(frases)->str` (une con `' ... '`).  
  - `voz_lista(texto)->bool`.  
  - Falta: **hook en Edge TTS** (app) que pre-procesa texto con estas funciones antes de enviar a `edge-tts`.
- **Pasos para el modelo local de 0,5B (hook):**
  1. `voz_mejorada.py`: `preparar_tts(texto)->str`:  
     `frases = separar_frases(texto); return insertar_pausas(frases) if voz_lista(texto) else texto`.
  2. En `app_server.py` endpoint `/tts`: aplicar `preparar_tts` antes de llamar `edge-tts --text`.
  3. Ajuste: `insertar_pausas` usa `' <break time="300ms"/> '` (SSML) si `edge-tts` lo soporta, si no `' ... '`.
- **Pruebas:**  
  - `separar_frases('Hola. ¿Cómo estás?')` → `['Hola.','¿Cómo estás?']`.  
  - `insertar_pausas(['Hola.','¿Cómo estás?'])` → `'Hola. ... ¿Cómo estás?'`.  
  - `voz_lista('')` → `False`.
- **Criterio de terminado:** Cualquier respuesta de Waix en app pasa por `preparar_tts`; se escuchan pausas naturales; TTS no falla.
- **Riesgos y cómo evitarlos:**  
  - RAM: funciones triviales.  
  - Batería: TTS igual de costoso; pausas no añaden CPU.  
  - Sin internet: `edge-tts` requiere conexión para voz neural; **fallback**: `termux-tts-speak` (offline, peor calidad) si sin red.

---

