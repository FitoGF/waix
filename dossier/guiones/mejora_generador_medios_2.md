# mejora_generador_medios_2 — Mejora: Generador de medios 2
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (2/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Elegir modo de generación (voz/imagen/audio), validar pedido y priorizar por longitud (menos palabras = mayor prioridad) para ahorrar batería/RAM.  
**Componentes**: `generador_medios.py` (3 funciones), `test_generador_medios.py`, cola de pedidos en JSON, Edge TTS / generador real (fuera del modelo 0,5B).  
**Pasos para modelo 0,5B** (pasos 1-2 hechos):
1. `elegir_modo(pedido: str) -> str`: palabras clave → `'imagen'` si contiene `'imagen'/'foto'`; `'audio'` si `'audio'/'sonido'`; sino `'voz'` (default ligero).  
2. `pedido_valido(pedido: str) -> bool`: `1 <= len(pedido.strip()) <= 200`.  
3. `prioridad_pedido(pedido: str) -> int`: `len(pedido.split())` (menos palabras = valor menor = más prioridad); vacío → `999`.  
**Pruebas**:
- `elegir_modo('genera imagen de gato') == 'imagen'`; `elegir_modo('cuenta un cuento') == 'voz'`.  
- `pedido_valido('') == False`; `pedido_valido('hola') == True`.  
- `prioridad_pedido('voz') == 1`; `prioridad_pedido('genera imagen de gato') == 4`; `prioridad_pedido('') == 999`.  
**Criterio de terminado**: Test pasa; pipeline de generación usa `prioridad_pedido` para ordenar cola; botón «Generar» en app muestra modo y prioridad antes de ejecutar; FitoGF pide «imagen de perro» y «voz hola» → se procesa primero «voz».  
**Cómo lo usa FitoGF**: En app, pantalla «Generador de medios» → escribe/pedido por voz → Waix muestra modo elegido y prioridad → confirma → genera offline (voz por defecto si batería baja).

### Coincidencias
- Tres funciones: `elegir_modo`, `pedido_valido`, `prioridad_pedido`.  
- Validación 1–200 chars.  
- Prioridad por longitud (corto = prioritario).  
- Voz como default ligero.  
- Generación pesada (imagen/audio) encolada, nunca con modelo 0,5B activo.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | `elegir_modo` prioriza `'voz'`/`'habla'` → `'voz'`; `'imagen'/'foto'` → `'imagen'`; resto `'audio'`. `prioridad_pedido` = `len(pedido)` (chars). | ❌ Prioridad por chars penaliza palabras cortas con muchos chars; orden de keywords ambiguo. |
| **nemotron-3.5-super-vl** | `elegir_modo`: `'imagen'` > `'audio'` > `'voz'` (default). `prioridad_pedido` = `len(pedido)` (chars). | ❌ Mismo problema de chars; default `'voz'` ok pero orden de chequeo mejorable. |
| **nemotron-ultra** | `prioridad_pedido` = `len(pedido.split())` (palabras); vacío → `999`. Integración en pipeline real (botón «Generar» usa prioridad). | **✅ RECOMENDADA**: Prioridad por palabras es más justa; integración concreta en app; pasos 1-2 ya hechos. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Elegir modo de generación (voz/imagen/audio), validar el pedido y priorizar pedidos cortos.
- Componentes: `generador_medios` existente, diccionario de palabras clave local, cola de pedidos en JSON; hoy sin UI propia.
- Pasos para el modelo local de 0,5B:
  1. `elegir_modo(pedido:str)->str`: si contiene `'voz'` o `'habla'` → `'voz'`; `'imagen'` o `'foto'` → `'imagen'`; si no → `'audio'`.
  2. `pedido_valido(pedido:str)->bool`: True si tras `strip()` tiene entre 1 y 200 caracteres.
  3. `prioridad_pedido(pedido:str)->int`: `len(pedido)`, más corto = más prioridad.
- Pruebas: `elegir_modo('quiero una imagen de un gato')=='imagen'`; `elegir_modo('lee esto en voz alta')=='voz'`; `pedido_valido('')==False`; `pedido_valido('hola')==True`; `prioridad_pedido('ab')<prioridad_pedido('abcd')`.
- Criterio de terminado: 3/3 pasos OK y, desde la app, «Generador de medios» muestra modo elegido y prioridad antes de generar. Falta conectar estas funciones al generador real y a su pantalla; hoy son solo lógica sin UI.
- Riesgos y cómo evitarlos: generar imagen/audio es lo pesado: encolar, avisar y nunca correrlo con el modelo local activo por RAM/batería; pedidos cortos y offline-first, con aviso si hace falta red.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Mejoras al generador de medios 2: funciones `elegir_modo`, `pedido_valido`, `prioridad_pedido`, cada una con prueba automática. Offline, cuida batería.
- **Componentes:** Configuración de modos de Waix (voz, imagen, audio), diccionario de pedidos.
- **Pasos para el modelo local de 0,5B:**
  1. `elegir_modo(pedido)->str` entre `'voz'`, `'imagen'`, `'audio'`: analiza el `pedido` y devuelve el modo más adecuado (palabras clave simples).
  2. `pedido_valido(pedido)->bool`: valida que el pedido tenga los mínimos requeridos (ej. no vacío, texto suficiente) para generar medios.
  3. `prioridad_pedido(pedido)->int`: más corto el pedido, más prioridad. Devolver entero decreciente: ej. `len(pedido)` o puntaje inverso.
- **Pruebas:** `elegir_modo("quiero una foto")` → `'imagen'`. `pedido_valido("")` → False; `pedido_valido("hola")` → True. `prioridad_pedido("hola")` → 4; `prioridad_pedido("un mensaje largo")` → 19 (ej.).
- **Criterio de terminado:** FitoGF ejecuta las tres funciones; si los casos de prueba pasan, el generador de medios está listo para usarse sin internet, cuidando batería al elegir modo liviano.
- **Riesgos y cómo evitarlos:** `elegir_modo` debe ser robusto ante entradas extrañas; devolver `'voz'` por defecto si no reconoce. `prioridad_pedido` debe ser determinista. Todo en cliente, sin red.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Derivado de `generador_medios`, pausado en serie tras `mejora_voz_garganta_2`. Falta implementar y probar las tres funciones; luego conectar a la app Waix como selector de modo de generación offline.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Elegir modo de generación (voz/imagen/audio), validar pedido y priorizar por longitud para ahorrar batería.
- Componentes: `medios.py`, diccionario `capacidades.json`, Edge TTS, generador de medios existente.
- Pasos para el modelo local de 0,5B:
  1. `elegir_modo(pedido:str)->str`: si contiene `'imagen'` → `'imagen'`; elif `'audio'` → `'audio'`; else `'voz'`.
  2. `pedido_valido(pedido:str)->bool`: `len(pedido.strip())>0` y `len(pedido)<=200`.
  3. `prioridad_pedido(pedido:str)->int`: `len(pedido)` (más corto = más prioridad).
- Pruebas: `elegir_modo('dime una imagen de perro')=='imagen'`; `elegir_modo('cuenta un cuento')=='voz'`; `pedido_valido('')` → `False`; `prioridad_pedido('hola') < prioridad_pedido('texto largo')`.
- Criterio de terminado: Desde el chat, Waix elige modo offline (voz por defecto para ahorrar batería) y genera el medio sin internet.
- Riesgos y cómo evitarlos: generación de imagen apaga modelo local por RAM; priorizar voz ligera; sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Mejorar generador de medios offline (elegir modo, validar pedido, prioridad por longitud).
- **Componentes**: `generador_medios.py` (3 funciones), `test_generador_medios.py`.
- **Pasos para el modelo local de 0,5B** (pasos 1-2 hechos):
  3. `prioridad_pedido(pedido: str) -> int`: `len(pedido.split())` (menos palabras = más prioridad → valor menor). Vacío → `999`.
- **Pruebas**:
  - `prioridad_pedido('genera imagen de gato')` → `4`.
  - `prioridad_pedido('voz')` → `1`.
  - `prioridad_pedido('')` → `999`.
- **Criterio de terminado**: Test pasa; integrado en pipeline de generación (app: botón **"Generar"** usa `prioridad_pedido` para ordenar cola). FitoGF pide "imagen de perro" y "voz hola" → se procesa primero "voz".
- **Riesgos y mitigación**: Sin dependencias pesadas. Batería: prioridad evita tareas largas si batería baja (chequeo externo).

---

