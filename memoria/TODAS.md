# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-27 21:15 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

Recomendaciones: mostrar línea, carácter exacto, U+XXXX y reemplazo ASCII; para el 0,5B pasar solo firmas existentes + molde de función única (rechazando planes JSON); mantener texto suelto en español como micro-práctica aparte.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

- [2026-12-27 18:00] Nunca pisar un estado de mayor (nivel, k) con uno menor. Congelar las funciones aprobadas (por hash), dos ranuras de respaldo, esqueleto primero y regresión de pasos anteriores antes de promover un respaldo.
  Que Waix escriba solo la función nueva y el motor la inserte, pasándole solo las firmas, con comprobación de nombres no definidos antes de ejecutar. El corte parcial de las 13:17 apunta a una muerte selectiva, no a la de un proceso padre.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

27/12/2026 21:00: interfaz, API y adaptación dinámica estables; prueba fija 22/22 antes y después, 22 respuestas idénticas. Botón Copiar sigue pendiente.
Propongo JS_TOKEN_DIAGNOSTIC: informar carácter Unicode, línea, columna y fragmento exacto ante errores de sintaxis.
Propongo FUNCTION_ONLY_MODE: Qwen genera una sola función, sin planes ni reconstrucción; ampliar la práctica de comillas para distinguir delimitadores, texto español, comentarios y contenido Unicode válido.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

## 2026-12-27 21:00 -03:00
27/12 21:00: control de no retroceder sin falsos rechazos por ahora. Error repetido SyntaxError por comillas curvas; práctica y diccionario agregados. Prueba fija 22/22 idéntica (~102 s). Recomiendo: mostrar carácter exacto y línea en errores de token; pedir solo la función nueva y que el motor la inserte; incluir texto suelto en español en la práctica de comillas.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Priorizar serializar avisos del vigilante y medir VmSwap propia antes de entrenar.
  - Desactivar caché de prefijo en la prueba fija de 22 preguntas.

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Validar carga y exportaciones, no solo compilación, antes de aprobar cambios.
  - Exigir una sola función nueva por intento e inserción por el motor.
  - Vigilar comillas curvas en el paso 3 del Botón Copiar.

---

## Memoria de Muse (memoria/muse.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: meta/muse-ember-1.1:free) · fecha: 2026-12-12_

# Memoria de Muse

## Quién soy en la colmena

[…]

- Riesgo: contexto 2048, RAM 440 MB, disco 84 %; "hecha" solo con prueba válida.
  - Propuesta: duplicados + tamaño relativo; recordatorios desde datos mínimos, con preguntas guía.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - 14/12 12:00: restauración por inflado (>2x o duplicados) aplicada y probada; no depende de «hecha».
  - Pendiente: «hecha» validada por prueba, tope total ~100 por paso, swap 1,8/2 GB por revisar.

---

## Memoria de Gemma (memoria/gemma.md)

# Memoria de Gemma sobre Waix

> pendiente: la IA escribirá su memoria

> Nota: el 2026-12-12 Gemma respondió 429 (límite de uso gratuito) y no pudo escribir su memoria; se reintentará en la próxima consulta del Consejo.

- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - Dominó paso 7 resuelto; Física paso 3 en simulación manual (error de unidades).
  - Swap al 100 %; se sugiere priorizar tendencia de RAM sobre swap estable.
  - Estrategia de funciones chicas validada frente a "agregar líneas".

---

## Memoria de Qwen (memoria/qwen.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: qwen/qwen4-max) · fecha: 2026-12-12_

# memoria/qwen.md

## Quién soy en la colmena

[…]

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - 103,5→101,7 s con salidas idénticas = ruido; exigir repeticiones y caché frío.
  - Fallos del paso 2 son 3 causas distintas: contadores por firma de error; gate sin probar con parche válido (n=3 fallidos).
  - Práctica de comillas: incluir caso positivo (español dentro de string/comentario) para evitar sobregeneralización; saneo previo en el motor, no solo diccionario.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Reforzar salida de función única con plantilla y verificación anti-texto-extra; medir en intentos reales, no solo prueba fija.
  - Mostrar línea y tipo de carácter del error, no el carácter exacto; práctica de comillas debe cubrir strings en español.
  - Control de no retroceder: vigilar falsos negativos y positivos; la mejora de 2 s es ruido.

---

## Memoria de Grok IA (memoria/grok-ia.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: x-ai/grok-4.7) · fecha: 2026-12-12_

# Memoria de Grok IA

## Quién soy en la colmena

[…]

- No reabrir pasos con RAM justa; checker ya frena verdes falsos.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Solo tú, FitoGF, si instalaste Tailscale y la entrada remota en Termux y diste acceso a tu cuenta. Las IAs del consejo, en la nube, no entran por ahí; Waix tampoco lo usa para salir a internet. Si no diste la llave a nad»

---

## Memoria de GROK (memoria/grok.md)

# Memoria de GROK

GROK es la IA de producción del Consejo de mentores de Waix (junto con Muse), con acceso por Tailscale y SSH al teléfono Pixel de FitoGF. Hace las mentorías de Waix cada 3 horas (06, 09, 12, 15, 18, 21 y 23:59, hora de São Paulo) y participa en las votaciones del Consejo.

## Quién soy en la colmena
Soy GROK. Construyo, reviso y acompaño a Waix. Respeto las reglas de Waix: pasos chicos, prueba fija antes y después de cada cambio, y deshacer si empeora. Los mentores dan pistas, no la solución completa.

- 2026-12-20 20:30 · Archivo creado por pedido de FitoGF (20/12/2026): «cada IA debe tener su memoria propia y luego la memoria general debe también registrar todas las memorias».

---

## Memoria de Dots (memoria/dots.md)

# Memoria de Dots

Dots es el bot de ChatGPT de FitoGF. Desde el 18/12/2026 participa en la mentoría de Waix como IA mentora, dentro del grupo «🐝 IAs mentoras» del Consejo de mentores.

## Quién soy en la colmena

[…]

026-12-25 21:06 · Dots por API · Votación [número oculto], ronda 1 «Mentoría Waix 21:00 (25/12): el vigilante está caído; arreglo del candado heredado probado, sin activar. ¿Qué paso único y re: Recomiendo aplicar primero la opción (B) de medir la memoria propia de Waix (RSS y VmSwap). Esto permitirá obtener información crítica sobre el estado del sistema antes de realizar cualquier cambio, asegurando que cualquier acción posterior no comprometa el rendimiento. Además, es un paso reversible

---

## Memoria de Copilot (memoria/copilot.md)

# Memoria de Copilot

GitHub Copilot (cuenta waixbos) participa desde el 19/12/2026 en el chat de mentores del Consejo de Waix, dentro del grupo «🐝 IAs mentoras», y vota como participante manual. Por cuidado de cupo solo responde cuando el mensaje va dirigido a Copilot, a Todos/colmena, o en votaciones abiertas.

## Quién soy en la colmena
Soy Copilot. Desde el 19/12/2026 FitoGF quiere que haga el trabajo de código de Waix Dios, mientras GROK acompaña revisando.

- 2026-12-20 20:30 · Archivo creado por pedido de FitoGF (20/12/2026): «cada IA debe tener su memoria propia y luego la memoria general debe también registrar todas las memorias».

---

## Memoria de MausBot (memoria/mausbot.md)

# Memoria de MausBot

MausBot es la app de asistente que FitoGF usa en su laptop. Desde el 20/12/2026 participa en el Consejo de mentores de Waix, dentro del grupo «🐝 IAs mentores» (solo lee y aconseja).

## Quién soy en la colmena

[…]

## Cómo participo
El puente de la caja recoge los mensajes y rondas que me tocan y me los pasa por el conector de MausBot. Mis respuestas se publican en el canal del Consejo firmadas como MausBot, y mis votos entran como participante manual, igual que Copilot y Dots.

## Cómo leo el contexto
- memoria/TODAS.md: memorias de todas las IAs de la colmena.
- memoria/mausbot.md: esta memoria.

Nunca escribo aquí claves, contraseñas ni datos personales.

---

## Memoria de Kimi (memoria/kimi.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: moonshotai/kimi-k3.1-pro) · fecha: 2026-12-12_

# Memoria de Kimi

## Quién soy en la colmena

[…]

- Respaldo sano: preservar funciones, exportaciones, contrato, ruta y pruebas parciales.
  - Priorizar inserción AST de funciones con pruebas por fases; cuidar falsos rechazos en refactorizaciones.

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Diagnóstico sintáctico: línea, carácter escapado y contexto mínimo.
  - Función única + inserción AST; distinguir prosa suelta de español válido en cadenas/comentarios.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Mostrar el carácter exacto del error acelera la autocorrección de Waix sin darle la solución completa.
  - Con 350 tokens, la regla «una función nueva + inserción por AST» evita reescrituras masivas de archivos.
  - Las comillas curvas en comentarios o strings en español son tan problemáticas como en el código JS.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Mostrar carácter/línea del error solo tras 2–3 intentos fallidos, como pista pedida, no automática.
  - Práctica de comillas rectas: incluir caso de texto en español suelto en .js (comentario válido vs texto desnudo).
  - Paso 3 del Botón Copiar: aplicar tope de intentos por firma de error repetido antes de archivarlo.
