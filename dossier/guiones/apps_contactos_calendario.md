# apps_contactos_calendario — Apps del teléfono: Contactos y Calendario
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: sin uso (4/4 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Exponer Contactos y Calendario del teléfono vía Termux:API e intents `am` para que FitoGF los use desde la app **sin crear apps nuevas**.  
**Componentes (lógica ya hecha):** `contactos.py`, `abrir_contactos.py`, `abrir_calendario.py`, `evento.py`.  
**Nuevo – Puente App (pasos para 0,5B / backend):**  
1. `app_server.py` – `GET /contactos?q=` → `buscar_contactos(json_cargado, q)` → JSON.  
2. `POST /abrir_contactos` → `subprocess.run(cmd_abrir_contactos())`.  
3. `POST /abrir_calendario` → `subprocess.run(cmd_abrir_calendario())`.  
4. `POST /crear_evento` → `armar_evento(**json)` + `termux-calendar-event` (fallback: JSON local).  
5. WebView: Botones **“Contactos”**, **“Calendario”**, **“Nuevo evento”**, input búsqueda, lista resultados.  
**Pruebas:**  
- `GET /contactos?q=Juan` → lista filtrada.  
- `POST /abrir_contactos` → `am start ...APP_CONTACTS` código 0.  
- `POST /crear_evento` JSON válido → `{"ok":true}`.  
- Arranque: `which termux-contact-list` o aviso “Instala Termux:API”.  
**Criterio de terminado:** 4 endpoints <500 ms; botones en pantalla principal funcionan offline.  
**Uso de FitoGF:** Pulsa “Contactos” → ve lista; “Abrir Contactos” → lanza app nativa; “Crear evento” → formulario → guarda; voz: “buscar Ana”, “crear evento Reunión 09:00 10:00”.  

### Coincidencias
- 4 módulos lógicos completados (4/4).  
- Termux:API + `am` intents.  
- Privacidad: datos solo locales, sin nube.  

### Diferencias
| Modelo | Aporte clave | Recomendación |
|--------|--------------|---------------|
| muse-ember-1.1 | Lista gaps genéricos (UI, perms, server). | ⚠️ Poco accionable. |
| nemotron-3.5-super-vl | Detalla botones WebView y panel chat. | ✅ Buena UX. |
| nemotron-ultra | **Endpoints concretos, `subprocess.run`, fallback `termux-calendar-event`, check `which`, pruebas de latencia.** | 🏆 **Gana**: Plan de ingeniería completo para pasar de “sin uso” a “en uso”. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Usar Contactos y Calendario del teléfono con Termux:API e intents, sin crear aplicaciones nuevas. Estado: terminado sin uso, 4/4.
- Componentes: `contactos.py`, `abrir_contactos.py`, `abrir_calendario.py`, `evento.py`; salida de `termux-contact-list`; comando `am`; módulo JSON `capacidades`; servidor local de la app.
- Pasos para el modelo local de 0,5B:
  1. `buscar_contactos(contactos, q) -> list`: filtra dicts `name`/`number` sin distinguir mayúsculas; `q` vacío devuelve todos.
  2. `cmd_abrir_contactos() -> list[str]`: devuelve `["am","start","-a","android.intent.action.MAIN","-c","android.intent.category.APP_CONTACTS"]`.
  3. `cmd_abrir_calendario() -> list[str]`: igual que el anterior, con `android.intent.category.APP_CALENDAR`.
  4. `armar_evento(titulo, inicio, fin) -> dict`: devuelve `{titulo, inicio, fin}` recortados; título vacío produce `ValueError`.
- Pruebas: búsqueda `"ana"` encuentra a Ana; `q=""` devuelve todos; cada comando contiene `am`, `MAIN` y su categoría; evento válido devuelve el dict y título vacío falla.
- Criterio de terminado: 4/4 aprobados y uso real desde la app con botones Contactos y Calendario y comandos `buscar Ana` y `crear evento ...`. Falta: conectar las funciones a endpoints del servidor local y pedir el permiso de Termux:API; hoy no tiene interfaz.
- Riesgos y cómo evitarlos: RAM baja y sin internet. Los contactos son datos sensibles: lectura solo local, nunca enviarlos a la nube ni a la colmena. No ejecutar el modelo mientras se abre la app del teléfono.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Leer contactos del teléfono con Termux:API y abrir apps Contactos/Calendario mediante intents `am`, sin reinventar UI.
- Componentes: `contactos.py`, `abrir_contactos.py`, `abrir_calendario.py`, `evento.py`, Termux:API, comando `am`, diccionario JSON de contactos.
- Pasos para el modelo local de 0,5B (ya codificados, pasos 4/4):
  1. `contactos.py` — `buscar_contactos(contactos, q)` → `list`: filtra dicts con `name`/`number`; `q` vacío devuelve todos.
  2. `abrir_contactos.py` — `cmd_abrir_contactos()` → `list[str]`: comando `am` para `APP_CONTACTS`.
  3. `abrir_calendario.py` — `cmd_abrir_calendario()` → `list[str]`: comando `am` para `APP_CALENDAR`.
  4. `evento.py` — `armar_evento(titulo, inicio, fin)` → `dict` con claves `titulo`, `inicio`, `fin`; `titulo` vacío → error.
- Pruebas: `check` por paso: `buscar_contactos([{'name':'Ana','number':'123'}], 'Ana')` → `[{'name':'Ana','number':'123'}]`; `cmd_abrir_contactos()` devuelve lista no vacía con `am`; `armar_evento('Reunión','09:00','10:00')` → dict con esas claves.
- Criterio de terminado: FitoGF usa desde la app botones “Ver contactos”, “Abrir Contactos”, “Abrir Calendario” y “Crear evento”; se muestra lista filtrada y se lanza el intent correspondiente.
- Qué falta / conexión a la app: Los 4 pasos están codificados pero sin uso. Falta: instalar Termux:API y conceder permisos de contactos/calendario en Android; agregar botones en la WebView que llamen al servidor local de Waix y ejecuten estos scripts; mostrar resultados en pantalla del chat o panel dedicado.
- Riesgos y cómo evitarlos: Sin root no se leen contactos sin Termux:API; `am` requiere intents válidos del fabricante; batería por lanzamiento de apps; sin internet no afecta (local).

## Propuesta de nemotron-ultra
- **Objetivo:** Exponer contactos y calendario del teléfono vía Termux:API e intents `am` para que FitoGF los use desde la app.
- **Componentes:**  
  - `contactos.py` (hecho): `buscar_contactos(contactos, q)`.  
  - `abrir_contactos.py` (hecho): `cmd_abrir_contactos()`.  
  - `abrir_calendario.py` (hecho): `cmd_abrir_calendario()`.  
  - `evento.py` (hecho): `armar_evento(titulo, inicio, fin)`.  
  - Falta: **puente en `app_server.py`** (WebView) que exponga endpoints `/contactos`, `/abrir_contactos`, `/abrir_calendario`, `/crear_evento` y botones en la UI.
- **Pasos para el modelo local de 0,5B (conectar a la app):**
  1. En `app_server.py` añadir ruta `GET /contactos?q=` → llama `buscar_contactos(json_cargado, q)` y devuelve JSON.
  2. Ruta `POST /abrir_contactos` → `subprocess.run(cmd_abrir_contactos())`.
  3. Ruta `POST /abrir_calendario` → `subprocess.run(cmd_abrir_calendario())`.
  4. Ruta `POST /crear_evento` → `armar_evento(**json)` + `termux-calendar-event` (si existe) o guarda en JSON local.
- **Pruebas:**  
  - `GET /contactos?q=Juan` → lista filtrada.  
  - `POST /abrir_contactos` → `am start -a android.intent.action.MAIN -c android.intent.category.APP_CONTACTS` ejecuta sin error (código 0).  
  - `POST /crear_evento` con JSON válido → devuelve `{"ok":true}`.
- **Criterio de terminado:** 4 endpoints responden en <500 ms; botones “Contactos”, “Calendario”, “Nuevo evento” en pantalla principal de la app funcionan sin internet.
- **Riesgos y cómo evitarlos:** Termux:API no instalado → check previo `which termux-contact-list`; si falta, app muestra aviso “Instala Termux:API”. RAM: cada endpoint usa <2 MB.

---

