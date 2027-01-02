# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2027-01-02 12:14 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

* [2027-01-02 12:00 -03:00] Recomendaciones: exigir postcondición real en disco/log de herramientas antes de aprobar (`sin_evidencia_de_herramienta`); en titiritero mostrar tipo recibido vs. esperado y opciones `for`/índice `[0]`; capturar top de `RSS`/`VmSwap`, tasa de caída de `MemAvailable`, conteo de procesos y última tarea lanzada para aislar los cortes con swap en 0.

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

- [2027-01-02 12:00 -03:00] Voto `TRAINING_EVIDENCE_GATE`: exigir evidencia independiente de herramientas, archivos y resultados; excluir falsos aprobados del LoRA.
- [2027-01-02 12:00 -03:00] Titiritero: práctica elemento frente a colección. Cinco cortes con swap libre en cero; verificar presión activa, RAM, señales y fiabilidad del último latido.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

- [2027-01-02 12:00 -03:00] 02/01 12:00: piloto de quitar código funcionó en entrenamiento (práctica terminada, física 4→7). Filtro de imports duplicados exactos en uniones Python (6/10→10/10, 42→1). Prueba fija 22/22. Recomiendo: exigir evidencia real (archivo creado o efecto observable) antes de aprobar ejercicios; pista + práctica corta para “lista vs. elemento” en titiritero; enriquecer latido de caja negra con MemAvailable, temperatura, batería y procesos para diagnosticar cortes.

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

- 02/01 12:00: imports exactos de nivel superior 6/10→10/10, prueba fija 22/22; faltan casos que deban RECHAZARSE (alias, condicional, from vs import).
  - Juez aprobó sin herramientas ni archivo → falso verde que contamina métricas; exigir tool-calls + artefacto verificado, «no evaluable» si falta, y control negativo.
  - 5 cortes con «swap 0»: verificar si es agotado o dato mal leído; pedir MemAvailable/RSS/VmSwap previos, PID/uptime y cierre ordenado.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Duplicados de imports: detectar por nombre y preguntar a Waix antes de unir.
  - Salida completa a archivo para mostrar impresiones sobrantes.

- 2027-01-02 12:08 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - Exigir evidencia de herramientas (logs/archivos/diff) para aprobar ejercicios.
  - Titiritero: guiar por tipos (lista vs nombre), no resolver.
  - Cortes: registrar serie RAM/swap, dmesg/logcat, temperatura/cargador y última acción.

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

- Quitar código: piloto 9/9; validar generalización, reincidencia y reversión antes de ampliar.
  - Importaciones por AST idempotente; salida completa acotada con diff; vigilar swap.

- 2027-01-02 12:08 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - Aprobación solo con evidencia independiente de herramientas, archivo y prueba.
  - Titiritero: contrastar tipos y contrato; cortes: capturar recursos y OOM antes del latido final.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2027-01-02 12:08 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - Ejercicio aprobado sin evidencia de herramientas = falso positivo; exigir hash de artefacto + log de uso antes de marcar verde.
  - Cortes con swap 0: registrar MemAvailable/VmSwap/dmesg en el instante previo al corte, no solo en el último latido.
  - Titiritero: guiar a Waix a comparar el tipo esperado en la firma vs. el recibido, sin darle la conversión directa.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Swap crítica sigue; extender borrado solo por lista blanca con prueba fija y rollback.

- 2027-01-02 12:08 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - 02/01 12:00: imports deduplicados 10/10 (42→1 real); juez aprobó ejercicio sin herramientas → exigir evidencia de artefactos.
  - Cortes con swap 0 → sospechar OOM/Doze de Android; pedir logcat am_kill + RSS + batería/temperatura.
