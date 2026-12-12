# mejora_android_auto_2 — Mejora: Android Auto 2
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: sin uso (3/3 pasos).

# GUION CONSOLIDADO (colmena)
### Guion consolidado
**Objetivo:** Modo conducción: comandos cortos primero, resúmenes ≤8 palabras, lista de acciones seguras.  
**Componentes (hechos):** `ordenar_comandos`, `resumir_para_manejo`, `acciones_seguras`.  
**Nuevo – Integración App (pasos 0,5B / middleware):**  
1. `modo_conduccion.py`: Flag global `DRIVING_MODE`; `activar()`/`desactivar()`.  
2. `app_server.py` **Middleware en endpoint chat**: si `DRIVING_MODE` → `response = resumir_para_manejo(response, 8)`; `commands = ordenar_comandos(available_commands)`.  
3. WebView: Botón **“🚗 Conducción”** → toggle flag + TTS “Modo conducción activado/desactivado”; CSS: brillo bajo, fuente grande.  
4. `GET /conduccion/acciones` → `acciones_seguras()` para menú voz.  
**Pruebas:**  
- Respuesta larga → ≤8 palabras.  
- Comandos ordenados corto→largo.  
- Flag togglea por botón/voz; TTS confirma.  
- `acciones_seguras()` no vacía, sin “video”/“juegos”.  
**Criterio de terminado:** Botón “🚗” cambia modo; chat responde conciso; voz lista comandos cortos primero; offline.  
**Uso de FitoGF:** Pulsa “🚗” o dice “modo conducción”; Waix habla poco y claro; comandos de voz priorizan “navegar casa”, “llamar mamá”.  

### Coincidencias
- 3 funciones puras listas (3/3).  
- Tope 8 palabras, orden por longitud, acciones seguras fijas.  
- Offline, batería baja.  

### Diferencias
| Modelo | Aporte clave | Recomendación |
|--------|--------------|---------------|
| muse-ember-1.1 / nemotron-3.5 | Falta conexión real con app/voz. | ⚠️ Incompletos. |
| nemotron-ultra | **Middleware (no toca LLM), Flag global, Botón + TTS toggle, Endpoint acciones para menú voz.** | 🏆 **Gana**: Arquitectura limpia (intercepta salida), UX completa, listo para producir. |

# Propuestas originales
## Propuesta de muse-ember-1.1
- Objetivo: Segunda ronda de Android Auto con comandos cortos, resúmenes mínimos y acciones seguras para manejar con menos distracción. Estado: terminado sin uso, 3/3.
- Componentes: módulo `android_auto_2`; voz Edge TTS ya presente en la app; prueba fija local de 120 preguntas; módulo `lenguaje`.
- Pasos para el modelo local de 0,5B:
  1. `ordenar_comandos(comandos) -> list[str]`: ordena primero por longitud y luego alfabéticamente.
  2. `resumir_para_manejo(texto, max_palabras=8) -> str`: recorta a las primeras palabras sin devolver vacío si hay texto.
  3. `acciones_seguras() -> list[str]`: devuelve una lista fija de acciones no distractivas, como leer un mensaje corto o navegar a casa.
- Pruebas: `ordenar_comandos(["llamar mamá","ok","ruta"]) -> ["ok","ruta","llamar mamá"]`; un texto largo se recorta al máximo pedido; `acciones_seguras()` no contiene acciones como abrir video o juegos.
- Criterio de terminado: 3/3 aprobados y la prueba de 120 preguntas no empeora. FitoGF lo usa desde la app con el botón Modo Manejo y comandos de voz cortos. Falta: conectar la salida al TTS y a la pantalla Android Auto; hoy no tiene uso visible.
- Riesgos y cómo evitarlos: nunca mostrar textos largos mientras se maneja. Apagar el modelo local si se usa voz o navegador. Resumen local sin internet; limitar la escucha para ahorrar batería.

## Propuesta de nemotron-3.5-super-vl
- Objetivo: Reducir distracción al manejar con comandos ordenados, resúmenes cortos y acciones seguras para voz.
- Componentes: `ordenar_comandos.py`, `resumir_para_manejo.py`, `acciones_seguras.py`, módulo de voz Edge TTS.
- Pasos para el modelo local de 0,5B (ya codificados, pasos 3/3):
  1. `ordenar_comandos(comandos)` → `list[str]`: más cortos primero, luego alfabético.
  2. `resumir_para_manejo(texto, max_palabras=8)` → `str`: recorta sin vaciar.
  3. `acciones_seguras()` → `list[str]`: lista fija de acciones no distractivas.
- Pruebas: `check`: `ordenar_comandos(['llamar','a','navigar'])` → `['a','llamar','navigar']`; `resumir_para_manejo('Este es un texto largo para manejar', 4)` → 4 palabras o menos y no vacío; `acciones_seguras()` devuelve lista con ≥1 elemento.
- Criterio de terminado: App panel “Android Auto” muestra comandos ordenados, resumen de ≤8 palabras y lista de acciones seguras; FitoGF puede activar modo voz mientras maneja.
- Qué falta / conexión a la app: Pasos 3/3 codificados, sin uso. Falta integrar con el servidor local y mostrar en pantalla de manejo (modo bajo brillo, texto grande).
- Riesgos y cómo evitarlos: Resumen muy largo distrae; tope de 8 palabras. Sin internet OK. Batería baja por TTS.

## Propuesta de nemotron-ultra
- **Objetivo:** Funciones auxiliares para modo conducción: ordenar comandos, resumir texto, listar acciones seguras.
- **Componentes (hechos):**  
  - `ordenar_comandos(comandos)`.  
  - `resumir_para_manejo(texto, max_palabras=8)`.  
  - `acciones_seguras()`.  
  - Falta: **integración en app** (modo “Conducción” activable por voz/botón que usa estas funciones para filtrar respuestas del chat y comandos de voz).
- **Pasos para el modelo local de 0,5B (integración):**
  1. `modo_conduccion.py`: `activar()->bool` (setea flag global), `desactivar()`.
  2. En `app_server.py` chat endpoint: si flag activo → pasa respuesta por `resumir_para_manejo` y comandos por `ordenar_comandos`.
  3. Botón “🚗 Conducción” en UI → toggle flag + TTS “Modo conducción activado”.
  4. `acciones_seguras` expuesto en `GET /conduccion/acciones` para menú voz.
- **Pruebas:**  
  - `ordenar_comandos(['navegar a casa','musica','llamar mama'])` → `['musica','llamar mama','navegar a casa']`.  
  - `resumir_para_manejo('Llegarás en quince minutos por la autopista',8)` → `'Llegarás en quince minutos por la autopista'` (≤8 palabras).  
  - `acciones_seguras()` → lista fija no vacía.
- **Criterio de terminado:** Botón “🚗” en app cambia modo; respuestas en chat se acortan; comandos de voz listados en orden corto→largo.
- **Riesgos y cómo evitarlos:**  
  - RAM: flag booleano + 3 funciones <5 KB.  
  - Batería: TTS solo al activar/desactivar.  
  - Sin internet: todo local.

---

