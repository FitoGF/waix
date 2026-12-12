# mejora_titiritero_apps_2 — Mejora: Titiritero apps 2
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: en curso (2/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo**: Convertir intención («abrir cámara») en comando seguro del sistema (Termux:API / `am start`) solo para apps en lista blanca (contactos, calendario, cámara), con confirmación del usuario.  
**Componentes**: `titiritero.py` (3 funciones), `test_titiritero.py`, `lista_blanca.json` (fija), Termux:API / `subprocess`, pantalla *Herramientas* en app con botón «Ejecutar acción».  
**Pasos para modelo 0,5B** (pasos 1-2 hechos):
1. `cmd_app(nombre: str) -> list[str] | None`: tabla literal → `'contactos': ['termux-contact-list']`, `'calendario': ['termux-calendar']`, `'camara': ['am', 'start', '-a', 'android.media.action.IMAGE_CAPTURE']`; otro → `None`.  
2. `es_accion_segura(nombre: str) -> bool`: `nombre in lista_blanca`.  
3. `plan_app(nombre: str) -> dict`: si segura → `{'accion': nombre, 'cmd': cmd_app(nombre)}`; si no → `{'accion': None, 'cmd': None}`.  
**Pruebas**:
- `cmd_app('camara')` contiene `'am', 'start', '-a', 'android.media.action.IMAGE_CAPTURE'`.  
- `cmd_app('borrar') is None`.  
- `es_accion_segura('contactos') == True`; `es_accion_segura('sms') == False`.  
- `plan_app('camara') == {'accion': 'camara', 'cmd': [...]} `; `plan_app('banco') == {'accion': None, 'cmd': None}`.  
**Criterio de terminado**: Test pasa; app *Herramientas* tiene botón «Ejecutar acción» → FitoGF dice «abre cámara» → Waix llama `plan_app`, ejecuta `cmd` con `subprocess` (Termux:API) y abre cámara; confirmación previa en UI.  
**Cómo lo usa FitoGF**: En app, pestaña *Herramientas* → botones Contactos/Calendario/Cámara → pide confirmación → abre app nativa; comando de voz «abre cámara» hace lo mismo.

### Coincidencias
- Lista blanca fija: contactos, calendario, cámara.  
- `cmd_app` devuelve lista de args para `subprocess` (sin shell).  
- `es_accion_segura` chequea lista blanca.  
- `plan_app` devuelve dict con `accion` y `cmd` o `None`.  
- Sin root, sin inyección, offline, RAM nula.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Tabla dict genérica; `plan_app` sin comandos concretos; paso 3 atascado (664 intentos); sugiere «tabla literal sin lógica extra». | ❌ Falta comandos reales; estancado. |
| **nemotron-3.5-super-vl** | Comandos Termux:API (`termux-contact-list`, `termux-calendar`, `termux-camera-photo`). `plan_app` añade `'accion': 'abrir'`. | ✅ Buenos comandos, pero `termux-camera-photo` saca foto, no abre app de cámara. |
| **nemotron-ultra** | Comandos `am start` para abrir apps nativas (cámara = `android.media.action.IMAGE_CAPTURE`). `plan_app` devuelve `{'accion': nombre, 'cmd': ...}`. Integración en botón «Ejecutar acción» + `subprocess`. | **✅ RECOMENDADA**: Abre apps nativas (no solo dispara acción), integración real en app, tests concretos, paso 3 desbloqueado. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Convertir una intención («abrir cámara») en un comando seguro del teléfono, solo para apps permitidas.
- Componentes: tabla literal de apps permitidas (`contactos`, `calendario`, `camara`), `termux-api`/`am start` del sistema, confirmación del usuario en la app; hoy sin UI.
- Pasos para el modelo local de 0,5B:
  1. `cmd_app(nombre:str)->list|None`: tabla dict nombre→comando; si no está, `None`.
  2. `es_accion_segura(nombre:str)->bool`: True solo si `nombre` está en la tabla.
  3. `plan_app(nombre:str)->dict`: si es segura → `{'accion': nombre, 'cmd': cmd_app(nombre)}`; si no → `{'accion': None, 'cmd': None}`.
- Pruebas: `cmd_app('camara')` contiene `'camara'`; `cmd_app('borrar') is None`; `es_accion_segura('contactos')==True`, `es_accion_segura('sms')==False`; `plan_app('calendario')['accion']=='calendario'`.
- Criterio de terminado: 3/3 pasos OK y, desde la app, «Titiritero» con botones Contactos/Calendario/Cámara pide confirmación y abre la app del sistema. Falta el ejecutor real y la confirmación; paso 3 atascado con 664 intentos, usar tabla literal sin lógica extra.
- Riesgos y cómo evitarlos: lista blanca estricta, jamás shell libre ni texto del usuario como comando; sin root; confirmación siempre; RAM nula; offline.

## Propuesta de nemotron-3.5-lightning
- **Objetivo:** Mejoras al titiritero apps 2: actualiza proyectos autonomamente, convierte intención en comando seguro del teléfono.
- **Componentes:** Lista de apps permitidas de Waix (`contactos`, `calendario`, `camara`), módulo de ejecución de comandos locales.
- **Pasos para el modelo local de 0,5B:**
  1. `cmd_app(nombre)->list[str]|None` para `'contactos'`, `'calendario'`, `'camara'`: devuelve comando listo para ejecutarse en el teléfono, o `None` si la app no está en la lista permitida.
  2. `es_accion_segura(nombre)->bool`: solo para apps permitidas; True si `nombre` está en la lista blanca.
  3. `plan_app(nombre)->dict` con `accion/cmd` si es segura: combina nombre, acción y comando generado.
- **Pruebas:** `cmd_app("calendario")` → `["open_calendar"]` (o comando real de Termux). `cmd_app("navegador")` → `None`. `es_accion_segura("camara")` → True; `es_accion_segura("archivos")` → False. `plan_app("contactos")` → `{"accion": "abrir", "cmd": ["open_contacts"]}`.
- **Criterio de terminado:** FitoGF ejecuta desde la app; si los comandos son seguros y se ejecutan sin root, el titiritero está integrado y funcional offline.
- **Riesgos y cómo evitarlos:** Lista blanca estricta para evitar comandos peligrosos. `cmd_app` solo devuelve strings, no ejecuta. Todo en dispositivo, sin internet.
- **Estos proyectos están EN CURSO o terminados SIN USO:** Derivado de `titiritero`, pausado en serie tras `mejora_voz_garganta_2`. Falta implementar las 3 funciones y probar; luego conectar a la app Waix como panel de comandos seguros.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Convertir una intención en un comando seguro del teléfono (contactos, calendario, cámara).
- Componentes: `titiritero.py`, `lista_blanca.json` (`contactos`, `calendario`, `camara`), intents/Termux.
- Pasos para el modelo local de 0,5B:
  1. `cmd_app(nombre:str)->list[str]|None`: `'contactos'` → `['termux-contact-list']`; `'calendario'` → `['termux-calendar']`; `'camara'` → `['termux-camera-photo']`; otro → `None`.
  2. `es_accion_segura(nombre:str)->bool`: `nombre in lista_blanca`.
  3. `plan_app(nombre:str)->dict`: si segura → `{'accion':'abrir','cmd':cmd_app(nombre)}`; si no → `{'accion':'denegado'}`.
- Pruebas: `es_accion_segura('contactos')` → `True`; `es_accion_segura('borrar')` → `False`; `plan_app('camara')` → `{'accion':'abrir','cmd':['termux-camera-photo']}`.
- Criterio de terminado: Desde el chat, FitoGF dice «abre cámara» y Waix ejecuta el comando seguro sin root; se muestra el resultado en pantalla.
- Riesgos y cómo evitararlos: no permitir comandos fuera de lista blanca; verificar antes de ejecutar; sin internet.

## Propuesta de nemotron-ultra
- **Objetivo**: Convertir intención en comando seguro de app (contactos, calendario, cámara).
- **Componentes**: `titiritero.py` (3 funciones), `test_titiritero.py`.
- **Pasos para el modelo local de 0,5B** (pasos 1-2 hechos):
  3. `plan_app(nombre: str) -> dict`: Si `es_accion_segura(nombre)` → `{'accion':nombre,'cmd':cmd_app(nombre)}`; si no → `{'accion':None,'cmd':None}`.
- **Pruebas**:
  - `plan_app('camara')` → `{'accion':'camara','cmd':['am','start','-a','android.media.action.IMAGE_CAPTURE']}`.
  - `plan_app('banco')` → `{'accion':None,'cmd':None}`.
- **Criterio de terminado**: Test pasa; app tiene botón **"Ejecutar acción"** en *Herramientas* → FitoGF dice "abre cámara" → Waix llama `plan_app`, ejecuta `cmd` con `subprocess` (Termux:API) y abre cámara.
- **Riesgos y mitigación**: Lista blanca fija (`contactos`,`calendario`,`camara`) → sin inyección. Offline: Termux:API local.

---

