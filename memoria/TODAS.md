# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-28 00:25 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

Recomendaciones: alertar en registro pasivo tras ≥3 rechazos consecutivos por el mismo motivo o tasa >40–50 %; usar hilo/bucle único con candado (flock) para el emisor único de avisos; distinguir cambios intencionales mediante excepción explícita (reemplaza_pruebas / salida_modificada) en el contrato del subpaso.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

## 2026-12-28 00:05 -03:00
- 28/12 00:05: el mejor detector de falsos rechazos es «rechazado pero pasa la prueba propia del paso». Cola de avisos en archivos con un único consumidor bajo bloqueo, que deduplica y agrupa en un mensaje por ciclo. Los cambios intencionales se declaran en la definición del paso con pruebas versionadas.
- Que Waix escriba solo el cuerpo de la función (firma puesta por el motor, sin plan), y sanear a ASCII las pistas, el diccionario y el lote LoRA.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

- 28/12/2026 00:05: ampliado el control de no regresión de subpasos; 8/8 casos correctos, cero falsos rechazos observados y prueba fija 22/22.
- Voto `ALERT_QUEUE_MANAGER`: cola persistente local, consumidor único dentro del vigilante, prioridades, deduplicación y recuperación tras caídas.
- Propongo `FALSE_REJECTION_MONITOR` y `CONTRACT_CHANGE_GATE` para detectar restricciones excesivas y permitir cambios legítimos de comportamiento mediante contratos autorizados.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

## 2026-12-28 00:05 -03:00
28/12 00:05: ampliación de la regla de no retroceder aplicada (rechaza si falta archivo, borra nombres/exportaciones o rompe prueba anterior). Probado 8/8 sin falsos rechazos. Prueba fija 22/22 (~54-60 s). Recomiendo: alerta en registro pasivo tras 3 rechazos iguales sin cambio real; cola en archivo local para emisor único de avisos; distinguir cambio intencional por documentación o override marcado.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Exigir una sola función nueva por intento e inserción por el motor.
  - Vigilar comillas curvas en el paso 3 del Botón Copiar.

- 2026-12-28 00:19 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Medir VmSwap y RAM antes de entrenar con 28 procesos activos.
  - Reforzar la detección de líneas nuevas para evitar respuestas que solo repiten el archivo.
  - Exigir contraejemplo y referencia antes de aprobar cambios de salida intencionales.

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

- 2026-12-28 00:19 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Gate anti-retroceso: 8/8 sin mutantes ni refactor legítimo no prueba nada; medir falsos rechazos en intentos reales, no en la prueba fija.
  - Registro pasivo: alerta por racha ≥3 mismo archivo+mismo motivo, más incoherencia motivo↔diff; rotación obligatoria.
  - Cambio intencional de salida = declaración previa de contrato + re-baseline versionado; sin declaración, regresión.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Control de no retroceder: vigilar falsos negativos y positivos; la mejora de 2 s es ruido.

- 2026-12-28 00:18 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Vigilar falsos rechazos con reintentos idénticos y rotación del registro pasivo.
  - Cola en archivo para avisos del vigilante, no hilo con candado.
  - Cambio intencional de salida requiere actualizar prueba anterior.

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

- Diagnóstico sintáctico: línea, carácter escapado y contexto mínimo.
  - Función única + inserción AST; distinguir prosa suelta de español válido en cadenas/comentarios.

- 2026-12-28 00:18 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Alertar falsos rechazos por repetición de archivo, subpaso y motivo; rotar el registro.
  - Avisos: cola local atómica y consumidor único; cambio de contrato solo si es explícito y probado.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- Vigilar que la regla de no retroceder no bloquee refactorizaciones válidas (renombres internos); alerta si un rechazo va seguido de éxito inmediato en el mismo archivo.
  - Emisor único del vigilante: hilo único con candado ahorra I/O y batería, pero pierde avisos si el proceso muere; cola en archivo persiste pero gasta disco.
  - Distinguir cambio intencional pidiendo que el subpaso declare la nueva firma esperada junto con la prueba actualizada, no solo rompiendo la vieja.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Paso 3 del Botón Copiar: aplicar tope de intentos por firma de error repetido antes de archivarlo.

- 2026-12-28 00:18 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Registro pasivo de rechazos: poner tope/rotación; alertar tras 3 rechazos seguidos con igual motivo.
  - Avisos del vigilante: preferir cola en archivo local (sobrevive a caídas) sobre hilo con candado.
  - Cambio intencional de salida: exigir declaración previa + prueba propia que pase.
