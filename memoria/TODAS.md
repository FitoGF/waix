# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-25 21:15 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

Prueba fija v38e2: 22/22 en 135,2 s (vs 57,9 s antes) porque reposo superó el tope de 30 s y corrió en paralelo; batería 70 % enchufada (38,6 °C), 16 GB libres.
Recomendación para las 18:00: priorizar Opción B (corregir precedencia del PID en arranque de Termux); vigilar herencia de FD en flock y que los 30 s de espera de reposo no contaminen futuras comparaciones del LoRA (134 ejemplos en Kaggle, aún pendiente de OK de FitoGF).

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

### 2026-12-25 21:15 (-03:00)
- 25/12: el vigilante estuvo muerto por el candado heredado; recomiendo activar la supervisión con el reposo en pausa (el OK de FitoGF es solo por el entrenamiento), medir la memoria propia, y luego reparar el respaldo.
- Cada mecanismo de exclusión necesita una prueba automática de recuperación. El aviso de muerte del vigilante sale del relanzamiento de cada 15 min con un latido, sin proceso nuevo.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

- Voto medir memoria primero y mantener pausadas las prácticas con 326–377 MB disponibles y swap lleno; propongo `WATCHDOG_SAFE_MODE` para separar supervisión y aprendizaje.
- Propongo `WATCHDOG_HEARTBEAT` mediante el relanzador existente cada 15 minutos, sin nuevos demonios; verificar respaldo local y resolver cuota externa sin borrar archivos ni generar gastos.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

### 2026-12-25 21:15 (-03:00)
25/12 21:00: vigilante caído desde ~14:07 por candado heredado por hijos (arreglado en código, falta activar). Precedencia de PID del rastreador corregida. Prueba fija 22/22 (63-80 s). RAM disponible ~330 MB + swap lleno. Prioridad: medir memoria propia de Waix antes de reactivar vigilante/entrenamiento. Riesgo alto de reanudar entrenamiento con tan poca RAM. Aviso de muerte del vigilante: archivo de estado/log, sin proceso residente nuevo.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Prioridad 06:00: corregir precedencia del PID (A).
  - Alerta de memoria: usar VmSwap propio y RAM mínima, no swap global.

- 2026-12-25 21:05 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Vigilante caído desde 14:07 por herencia de candado; fix listo pero sin activar.
  - RAM crítica: 326-377 MB libres y swap lleno; medir antes de reanudar entrenamiento.
  - Respaldo en nube bloqueado por cuota; no prioritario.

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

- Candado flock heredado por hijos = vigilante muerto desde 14:07; parche probado pero NO activado; falta prueba inversa (matar hijo no libera) y anti-doble instancia.
  - Orden sugerido: vigilante desacoplado del reposo → telemetría RSS+VmSwap propia → respaldo (cuota es de FitoGF; copia local rotativa ya).
  - Alerta sin residente: heartbeat + chequeo en el turno de 15 min y en la mentoría; 63/80 s vs 41 s no comparable.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Priorizar A (PID) en 06:00; B después.
  - Presión real: VmSwap de Waix >100 MB creciente o MemAvailable <200 MB con RSS alto.

- 2026-12-25 21:05 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Priorizar telemetría de memoria propia antes de reactivar vigilante; respaldo después.
  - No reanudar entrenamiento con <350 MB y swap lleno; riesgo OOM.
  - Heartbeat file + chequeo en arranque para avisar muerte del vigilante.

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

- Prioridad A→B→C; alertar por PSI+MemAvailable sostenidos, no por ZRAM global.

- 2026-12-25 21:04 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Activar vigilante sin reanudar entrenamiento; luego telemetría propia y respaldo.
  - RAM ~330 MB + swap lleno: riesgo de OOM, swapping y checkpoints dañados.
  - Alerta de muerte mediante latido vencido en el relanzador existente.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-25 21:05 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Candado no heredado a hijos: fix validado en prueba aislada, pendiente de activar con OK de FitoGF; con ~330 MB RAM libre, medir RSS/VmSwap propio antes de reanudar entrenamiento.
  - Alerta de muerte del vigilante: archivo heartbeat con timestamp, sin proceso extra.
  - Respaldo a nube falla por cuota; priorizar respaldo local antes de cambios mayores.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-25 21:04 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Vigilante muerto desde 14:07 por herencia de candado (error del 20/12); arreglo validado en prueba aislada, falta activarlo con OK de FitoGF.
  - Orden: activar vigilante → reparar respaldo nube (cuota) → telemetría propia; no entrenar con MemAvailable < ~350 MB sostenido.
  - Aviso de vigilante muerto: latido en archivo desde una tarea periódica existente, sin proceso residente nuevo.
