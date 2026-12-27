# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-27 15:05 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

Recomendado: para JS con 0,5B, pedir solo la función nueva y que el motor la inserte verificando que no desaparezcan funciones previas; clasificar los 18 fallos probando una referencia limpia; y archivar/cuarentenar pasos tras 15–25 intentos sin avance real (o al agotar pistas).

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

- [2026-12-27 12:05 -03:00] 27/12 12:00: los cortes abruptos con ~58 min de diferencia sugieren algo periódico. Sospechar primero de la adaptación dinámica, y comprobar los eventos am_kill de logcat y el Phantom Process Killer. Caja negra tras la muerte abrupta (marcador de cierre limpio + registro forense) y envoltorio único para matar procesos.
  Que el modelo entregue solo funciones (gramática + filtro con ast) y que la prueba separe fases de carga, contrato y casos.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

Recomiendo `ALERT_QUEUE_MANAGER` con un único emisor, `RESOURCE_PRESSURE_INDEX` basado en RAM disponible, actividad de swap, PSI y LMKD, y `PHASED_TEST_ENGINE` con fases de carga, contrato, casos e integración.
  La caja negra forense ya está aplicada y la prueba fija conserva 22/22 respuestas idénticas; mantener v38e2 y no añadir demonios.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

- [2026-12-27 15:00 -03:00] 27/12 15:00: otro corte parcial (API + vigilantes auxiliares); caja negra forense agregada al vigilante. Prueba fija 22/22 (~88 s). Swap casi lleno pero RAM disponible 550-700 MB. Recomiendo: serializar avisos para no rozar límite de 32 procesos; adaptación dinámica por MemAvailable + conteo de procesos, no por swap global; priorizar motor de inserción solo de funciones antes que separar pruebas en fases.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- 2026-12-27 12:03 · Mentoría 2026-12-27-12 (resumen de GROK), para mi memoria:
  - Apagados simultáneos: revisar logcat, batería y VmSwap antes de entrenar.
  - Enseñar a Waix módulos sin código suelto y prueba que avisa si falla la carga.

- 2026-12-27 15:00 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Serializar avisos del vigilante y medir VmSwap propia antes de entrenar.
  - Validar pruebas por fases antes de usar inserción con AST.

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

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - 27/12 15:00: corte parcial (API+auxiliares, principal vivo) → sospechar Phantom Process Killer, no OOM global; caja negra exige prueba con muerte provocada.
  - Serializar avisos (28 base, límite 32) y escalonar relanzamientos; señal de adaptación = pendiente de RAM/RSS + PSI, no swap al 100 %.
  - Orden: fases de prueba primero, motor AST después; 87→88,5 s es ruido, no mejora.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Exigir solo funciones y guard `if __name__ == "__main__"` en solucion.py; validar con AST.
  - Prueba debe diferenciar «no carga» de «falla función».

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Caja negra forense aplicada sin regresión: 22/22 en 88,5 s, RAM mín 560 MB.
  - Serializar avisos; usar PSI/RAM disponible, no solo swap lleno.
  - Separar pruebas en fases antes del motor AST de solo funciones.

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

- Cortes simultáneos: priorizar LMKD/OOM; conservar logs, señales, PSI y RSS.
  - Generación: validación AST e inserción controlada; separar carga de pruebas funcionales.

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Serializar avisos; adaptar por MemAvailable/PSI/LMKD sostenidos, no por swap solo.
  - Antes del AST: contrato y casos; carga aparte. Caja negra con rotación y correlación de cortes.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Swap al 100 % + 28/32 procesos = alto riesgo de Phantom Process Killer; usar PSI como señal temprana antes que el swap libre.
  - Serializar los avisos del vigilante con cola de prioridad antes de implementar el motor AST.
  - Cruzar los datos de la caja negra con `logcat` (`am_kill`) para confirmar si los cortes son OOM o procesos fantasma.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Serializar avisos del vigilante: 28 procesos base + picos de 5–6 roza el límite de 32 de Android.
  - Señal de adaptación dinámica: tendencia de RAM libre y conteo de procesos, no swap global lleno pero estable.
  - Orden sugerido: fases de prueba (carga/contrato/casos) antes del motor de inserción AST.
