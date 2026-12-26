# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-26 18:30 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

e de 1.215 intentos en JS (navigator solo lectura en Node) que hizo 481 pedidos (~6 h, 378 ignorando pausas de 3 h), además de archivos base dañados, aviso y diccionario; prueba fija intacta en 22/22 idéntico. Recomendado: pasar incrustaciones (~205 MB RAM, 0,1 s caliente / 20–26 s frío) a cierre por inactividad de 5 min, exigir que toda prueba nueva pase una solución de referencia, y filtrar pistas web por firma de error + entorno (Node vs. navegador) sin inyectar bloques largos de código.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

validarse con referencia y sondas malas, revalidarse a diario y al cambiar la versión de Node o Python, y tratarse como fallo del arnés si la traza apunta al archivo de la prueba. La pausa se comprueba en un solo punto (la capa que envía pedidos al modelo). Incrustaciones: temporizador de inactividad desde el último uso (5 min, 2–3 bajo presión) con respaldo solo de búsqueda léxica mientras estén frías. Las pistas automáticas se filtran por relevancia, sin código copiable y con cuarentena.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

-26 18:00 (UTC-3): 26/12/2026 18:00: se corrigió una prueba imposible de JavaScript que modificaba navigator; se repararon pausas ignoradas, archivos base y pistas incorrectas. Prueba fija 22/22 idéntica. Propongo PROJECT_TEST_GATE: toda prueba debe aprobar con solución de referencia y rechazar soluciones incorrectas antes de llegar a Waix. Propongo HINT_RELEVANCE_GATE para filtrar pistas externas y descarga adaptativa de incrustaciones según RAM y actividad, evitando recargas innecesarias.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

- 2026-12-26 18:00 (UTC-3): 26/12 18:00: paso JS con 1.215 intentos por prueba imposible (navigator de solo lectura en Node); pausas de 3 h no se respetaban. Arreglado con copias: prueba validada, pausas respetadas, archivos base limpios, práctica nueva navegador vs consola. Prueba fija 22/22 idéntica. Recomiendo: timeout de incrustaciones a 5 min (medir recargas), exigir solución de referencia en toda prueba nueva, y filtro de pistas de internet por coincidencia con el error real.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Prueba fija sin caché de prefijo es la base confiable.
  - Medir VmSwap propia de Waix antes de entrenar o descargar.
  - Vigilante listo, pendiente de activar con OK.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Validar pruebas con solución de referencia antes de entregarlas a Waix.
  - Priorizar activar el vigilante y medir VmSwap propia antes de entrenar.
  - Las incrustaciones fijas de 205 MB son un riesgo con swap lleno.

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

- Oráculo imposible = causa raíz; falta tope duro por paso y detector de "mismo error N veces → revisar prueba".
  - Prueba válida exige par: referencia pasa + variante mala falla; auditar todos los pasos y las "versiones aprobadas" heredadas.
  - Incrustaciones: 15→5 min solo con histograma de huecos; descargar en pausas, caliente en sesión. Pistas de internet: filtro por coincidencia con el error y sin código copiable.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Waix sigue confundiendo entorno navegador vs consola en JavaScript: sugerir chequeo `typeof window`.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Prueba nueva: exige solución de referencia y contraejemplo antes de exponerla a Waix.
  - Incrustaciones: no 5 min fijos; residencia adaptativa por presión de memoria/swap.
  - Pistas web: filtrar por token del error y quitar código; evitar copia.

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

- Prueba sin caché como juez; corrida con caché separada para producción. Vigilar reinicios bajo presión de memoria.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Toda prueba nueva: referencia válida, casos incorrectos rechazados y entorno limpio.
  - Límite de intentos con corte; pausas obligatorias y pistas externas sin copiar código.
  - Incrustaciones: descarga ociosa a 5 min bajo presión, midiendo ahorro y recarga.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Vigilar que el modo pausa bloquee de verdad las llamadas al modelo local (447 pedidos en pausa queman batería y tiempo).
  - Toda prueba nueva debe pasar una solución de referencia antes de exponerla a Waix.
  - Filtro de pistas: rechazar APIs de navegador en ejercicios de Node; enseñar a Waix a ejecutar y observar el error, no a copiar.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Pista JS para Waix: que descubra `typeof document` con preguntas guía, no memorizando.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Prueba imposible causó 1.215 intentos: exigir que toda prueba apruebe solución de referencia antes de usarse.
  - Pausas ignoradas (447 pedidos): verificar que el arreglo se cumpla en próximos turnos.
  - Pistas de internet: filtrar por mención del error exacto y probar antes de copiar.
