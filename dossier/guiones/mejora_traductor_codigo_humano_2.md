# mejora_traductor_codigo_humano_2 — Mejora: Traductor código-humano 2
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: sin uso (3/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Detectar intención (explicar/resumir/código), generar respuesta con plantilla corta y validar consistencia (no vacíos), todo offline y expuesto en la app.  
**Componentes:**  
- Núcleo (hecho): `detectar_intencion`, `plantilla_explicacion`, `es_traduccion_consistente`.  
- Orquestador (falta): `traductor_pipe.py` con `traducir(entrada)` que encadena intención → acción (plantilla / `resumir_para_manejo` / `a_codigo` plantillado) → `assert consistencia`.  
- API: `POST /traducir` en `app_server.py`.  
- UI: Botón “🌐 Traducir” en chat (envía último mensaje) y comando `explica …`.  
**Pasos para modelo 0,5B (pipeline):**  
1. `traducir(entrada)`: `intencion = detectar_intencion(entrada)`; si `explicar` → `plantilla_explicacion('función', extraer_pasos(entrada))`; si `resumir` → `resumir_para_manejo(entrada)`; si `codigo` → `a_codigo(entrada)` (plantilla fija + replace, ≤30 líneas).  
2. `assert es_traduccion_consistente(entrada, salida)`.  
3. Endpoint `/traducir` llama a `traducir` y devuelve JSON.  
4. Botón en WebView dispara `fetch('/traducir', {texto})` y renderiza resultado.  
**Pruebas:**  
- Unidad: `detectar_intencion('explica def f')=='explicar'`, `plantilla_explicacion('suma',['a','b'])` contiene `'suma'`, `es_traduccion_consistente('','x')==False`.  
- Integración: `/traducir` con tres intenciones devuelve salida no vacía y consistente.  
**Criterio de terminado:** Botón “Traducir” funciona en app; tres intenciones responden coherentes; check de consistencia evita salidas vacías.  
**Uso de FitoGF:** Chat → botón “Traducir” o escribe `explica <código>`.

### Coincidencias
- Tres funciones núcleo idénticas (firmas, reglas keywords, consistencia = no vacíos).  
- Estado: 3/3 codificadas, **sin uso** (falta enrutador + UI).  
- Offline, diccionario local, sin nube.

### Diferencias
| Modelo | Propuesta clave | Recomendación |
|--------|----------------|---------------|
| **muse-ember-1.1** | Define bien los 3 pasos sueltos; dice “falta conectar enrutador e interfaz”. | Base funcional correcta. |
| **nemotron-3.5-super-vl** | Igual que muse; añade “reusa `resumir_para_manejo`”. | Redundante. |
| **nemotron-ultra** | **Propone pipeline `traductor_pipe.py`, endpoint `/traducir`, botón UI, `a_codigo` plantillado (seguro para 0,5B), SSML opcional.** | **Ganador**: cierra el ciclo “código sin uso → feature visible”. La plantilla fija en `a_codigo` evita alucinaciones del modelo pequeño. |

---

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Detectar si el pedido es explicar, resumir o escribir código, y generar explicaciones cortas y consistentes. Estado: terminado sin uso, 3/3.
- Componentes: módulo `traductor_codigo_humano_2`; diccionario JSON `lenguaje`; enrutador local que elige el módulo antes de llamar al modelo; chat de la app.
- Pasos para el modelo local de 0,5B:
  1. `detectar_intencion(texto) -> str`: devuelve `"explicar"`, `"resumir"` o `"codigo"` según palabras clave en minúsculas.
  2. `plantilla_explicacion(nombre, pasos) -> str`: devuelve el nombre y los pasos numerados en formato corto.
  3. `es_traduccion_consistente(a, b) -> bool`: devuelve `False` si alguna entrada está vacía y `True` en caso contrario.
- Pruebas: `"explica esta función" -> "explicar"`; `"resume este texto" -> "resumir"`; `"escribe código" -> "codigo"`; la plantilla contiene el nombre y cada paso; `es_traduccion_consistente("", "hello") -> False`.
- Criterio de terminado: 3/3 aprobados y la prueba de 120 preguntas no empeora. FitoGF lo usa desde el chat con el botón Traducir código o el comando `explica ...`. Falta: conectar la detección al enrutador local y a la interfaz; hoy es lógica sin uso.
- Riesgos y cómo evitarlos: mantener el contexto en unas 300 palabras. Sin internet gracias al diccionario local. No enviar código del usuario a la nube.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Detectar intención (explicar/resumir/código), generar plantilla corta y validar consistencia de traducción.
- Componentes: `detectar_intencion.py`, `plantilla_explicacion.py`, `es_traduccion_consistente.py`, enrutador local, diccionarios lenguaje/general.
- Pasos para el modelo local de 0,5B (ya codificados, pasos 3/3):
  1. `detectar_intencion(texto)` → `str` entre `'explicar'`, `'resumir'`, `'codigo'` (reglas de palabras clave).
  2. `plantilla_explicacion(nombre, pasos)` → `str` con formato corto.
  3. `es_traduccion_consistente(a, b)` → `bool`: `False` si alguno vacío.
- Pruebas: `check`: `detectar_intencion('explica esta función')` → `'explicar'`; `detectar_intencion('resume el código')` → `'resumir'`; `plantilla_explicacion('suma', ['a','b'])` → contiene `'suma'` y `'a'`; `es_traduccion_consistente('hola','')` → `False`.
- Criterio de terminado: App chat muestra intención detectada, plantilla de explicación y aviso si traducción no es consistente; FitoGF puede pedir “explica este código”.
- Qué falta / conexión a la app: Pasos 3/3 codificados, sin uso. Falta conectar al enrutador local y al chat de la WebView.
- Riesgos y cómo evitarlos: Intención ambigua; usar reglas simples offline. Sin dependencias pesadas.

## Propuesta de nemotron-ultra
- **Objetivo:** Mejorar traducción código↔humano con detección de intención, plantilla y consistencia.
- **Componentes (hechos):**  
  - `detectar_intencion(texto)->'explicar'|'resumir'|'codigo'`.  
  - `plantilla_explicacion(nombre, pasos)`.  
  - `es_traduccion_consistente(a,b)`.  
  - Falta: **pipeline en app** (botón “Traducir” que detecta intención, aplica plantilla y verifica consistencia antes de mostrar).
- **Pasos para el modelo local de 0,5B (pipeline):**
  1. `traductor_pipe.py`: `traducir(entrada)->salida`:
     - `intencion = detectar_intencion(entrada)`
     - si `'explicar'`: `salida = plantilla_explicacion('función', extraer_pasos(entrada))`
     - si `'resumir'`: `salida = resumir(entrada)` (reusa `resumir_para_manejo`)
     - si `'codigo'`: `salida = a_codigo(entrada)` (nueva función chica ≤30 líneas).
     - `assert es_traduccion_consistente(entrada, salida)`.
  2. Endpoint `POST /traducir` en `app_server.py`.
  3. Botón “🌐 Traducir” en chat: envía último mensaje → muestra resultado.
- **Pruebas:**  
  - `detectar_intencion('explica def suma')` → `'explicar'`.  
  - `plantilla_explicacion('suma',['recibe a,b','devuelve a+b'])` → string con formato.  
  - `es_traduccion_consistente('','x')` → `False`.
- **Criterio de terminado:** Botón “Traducir” en app funciona; traducción coherente en 3 intenciones; check de consistencia evita salidas vacías.
- **Riesgos y cómo evitarlos:**  
  - RAM: pipeline <10 KB.  
  - Modelo 0.5B puede fallar `a_codigo`; pista: “usa plantilla fija + replace”.  
  - Sin internet: todo local.

---

