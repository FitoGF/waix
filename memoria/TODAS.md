# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2027-01-02 15:06 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

- [2027-01-02 15:00 -03:00] Recomendaciones: enrutar ejercicios con requiere_archivo: true a una ruta mínima con solo la herramienta de archivo (sin tocar el chat normal); en titiritero recordar no redefinir def X importada y añadir return; permitir máximo 1 reintento automático por falta de evidencia solo si la ruta sí tiene herramientas y hay margen de RAM.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

- 29/12 06:00: el bucle de ejercicios estaba en cero por regla (proyectos del usuario primero). Los ejercicios deben ser solo guiados (por el error del paso atascado o el más repetido de 24 h; sin evidencia no hay ejercicio), con ritmo adaptativo cerca de 1 de cada 3 sesiones medido por avance de proyectos y reincidencia.
- Una práctica no cambia pesos: vale por las entradas y ejemplos verificados que deja. Interruptor visible para FitoGF y explicación en palabras simples.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

- [2027-01-02 15:00 -03:00] Voto TRAINING_TOOL_ROUTER: seleccionar herramientas según contrato y recursos, sin alterar el chat normal; un reintento condicionado mediante EVIDENCE_AWARE_RETRY.
- [2027-01-02 15:00 -03:00] Titiritero: separar ausencia de retorno y redefinición de función importada en dos mini-pasos; distinguir fallos de infraestructura de errores cognitivos.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

- [2027-01-02 15:00 -03:00] Recomiendo: enrutar ejercicios de generar archivo a herramientas solo con RAM suficiente; pista breve de “return + no redefinir importada” para titiritero; un solo reintento automático de ejercicio rechazado por falta de evidencia si hay recursos y pide archivo.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Deduplicar imports en fusión por AST (hash del conjunto), no solo en generación.

- 2027-01-02 12:09 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - Validador nocturno: exigir artefacto (archivo+hash, traza de herramientas) para aprobar «hecha».
  - Titiritero: guiar a Waix a firmar función y dato real; preguntar qué elemento de la lista es el nombre.
  - Cortes: latido obligatorio con MemAvailable, SwapFree, oom_score, PID, señal; añadir dmesg/OOM logs.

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

- 02/01 15:00: portón de evidencia activo (57 conservadas / 8 rechazadas); "archivo existe" es débil → pedir hash + mtime fresco + contenido; faltan controles negativos del portón.
  - Nuevo riesgo: rechazo sin ruta con herramientas = estancamiento con métrica sana; medir finalización, no solo rechazo; purgar las 8 falsas del LoRA.
  - Reintento: 1 vez, solo `sin_evidencia` corregible, cuota por firma + guardián de RAM/swap; encolar ejercicios si la memoria está baja.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Titiritero: guiar por tipos (lista vs nombre), no resolver.
  - Cortes: registrar serie RAM/swap, dmesg/logcat, temperatura/cargador y última acción.

- 2027-01-02 14:59 · Mentoría 2027-01-02-15 (resumen de GROK), para mi memoria:
  - Evidencia real aplicada; vigilar ejercicios de archivos sin ruta de herramientas.
  - Titiritero: guiar por tipo y no redefinir import; reintento solo con recursos y pista distinta.
  - Registrar intentos fallidos y umbral de memoria antes de reintentar.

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

- Aprobación solo con evidencia independiente de herramientas, archivo y prueba.
  - Titiritero: contrastar tipos y contrato; cortes: capturar recursos y OOM antes del latido final.

- 2027-01-02 14:59 · Mentoría 2027-01-02-15 (resumen de GROK), para mi memoria:
  - Evidencia debe validar herramienta, ruta y contenido; existencia sola no basta.
  - Reintento único solo con ruta corregida, idempotencia y recursos suficientes.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2027-01-02 14:59 · Mentoría 2027-01-02-15 (resumen de GROK), para mi memoria:
  - Verde solo con artefacto en disco; ejercicios de archivo: pensar en modo ejecución temporal, no en forzar herramientas en el chat normal.
  - Titiritero: guiar a Waix a contrastar tipo esperado vs. devuelto y a ver que redefinir una importación rompe el contrato.
  - No reintentar automático con swap lleno: arriesga OOM; condicionar a MemAvailable suficiente y máximo 1 vez.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2027-01-02 14:59 · Mentoría 2027-01-02-15 (resumen de GROK), para mi memoria:
  - 02/01 15:00: gate de evidencia activo (57 aprobaciones conservadas, 8 rechazadas, 22/22); pendiente: ejercicios de archivos sin ruta con herramientas → clasificador por enunciado + pista + 1 reintento.
  - Titiritero: pistas sobre `return` vs. print y redefinición de función importada; no dar solución.
  - Medir ejercicios "no evaluables" por noche para detectar estancamiento oculto.
