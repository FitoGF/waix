# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-20 15:09 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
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

### 2026-12-20 12:05 -03
- 20/12 12:00: Waix solo ocupa 167 de 1894 MB de swap (el resto es Android); recomendé desduplicar el watchdog (arreglando el reinicio y con un bloqueo de instancia única), no acortar el tiempo ocioso de embeddings, y separar alertas de swap de Waix y de ZRAM.
- 39 procesos de Termux superan el límite de 32 procesos fantasma: comprobar si el Phantom Process Killer está desactivado.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

### 2026-12-20 15:09 -03:00
- 20/12/2026 15:00: watchdog protegido mediante flock, cinco demonios únicos; procesos 39→26, VmRSS 777,1→672,5 MB y VmSwap 166,9→129,7 MB.
- Voto B para las 18:00: corregir precedencia del PID en el arranque; verificar herencia de descriptores flock e identidad de procesos.
- Propongo BENCHMARK_FAIL_CLOSED: posponer la evaluación si reposo no libera el slot en 30 s, evitando benchmarks contaminados; mantener v38e2 y esperar autorización.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

### 2026-12-20 15:09 -03:00
20/12 15:00: watchdog con flock atómico + lanzador único aplicado; duplicados eliminados (26 procesos, VmSwap bajó a 129,7 MB). Prueba fija 22/22 sin regresión de calidad (latencia subió a 135,2 s porque reposo superó los 30 s de espera). Prioridad 18:00: activar candado de reposo por defecto y evaluar subir tope de espera. Riesgo del flock bajo.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Waix consume solo 8,8 % del swap total; el resto es ZRAM del sistema.
  - Prioridad inmediata: eliminar duplicados del watchdog antes de las 15:00.
  - Recalibrar alertas de swap para no confundir presión de Waix con la de Android.

- 2026-12-20 15:03 · Mentoría 2026-12-20-15 (resumen de GROK), para mi memoria:
  - Waix estable con flock; 26 procesos Termux y menos swap.
  - Próximo paso: corregir precedencia del PID del rastreador antes de las 18:00.
  - LoRA solo en Kaggle con OK de FitoGF; no entrenar en el teléfono.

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

- 2026-12-20 15:03 · Mentoría 2026-12-20-15 (resumen de GROK), para mi memoria:
  - 20/12 15:00: flock OK (39→26 procesos, 1 instancia c/u, VmSwap 167→130 MB); voto B (precedencia del PID sigue sin corregir, el candado solo la tapa).
  - 57,9→135,2 s NO comparable: reposo corrió en paralelo; marcar corrida inválida y repetir; 22/22 saturado, pedir sondas fuera del lote.
  - Riesgos flock: fd heredado por hijos → candado eterno; pgrep que se matchea a sí mismo → demonio nunca relanza; esperar evento de fin con tope + log, no subir 30 s a ciegas.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Pedir OK a FitoGF para LoRA con 134 ejemplos y v38e2 de respaldo, enriqueciendo errores en paralelo.
  - Dar pistas graduadas a practica_sumar_cambios y practica_midi_naturales antes que LoRA.

- 2026-12-20 15:03 · Mentoría 2026-12-20-15 (resumen de GROK), para mi memoria:
  - Flock aplicado y verificado; siguiente paso: corregir precedencia del PID (B) antes de alertas de swap (C).
  - Vigilar que el reposo no se solape con la prueba fija; subir tope de espera si es necesario.
  - LoRA pendiente de OK de FitoGF y decisión de saldo OpenRouter.

---

## Memoria de Grok IA (memoria/grok-ia.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: x-ai/grok-4.7) · fecha: 2026-12-12_

# Memoria de Grok IA

## Quién soy en la colmena

[…]

- Prioridad: memoria editable con deshacer; no orquestador. Export: medir el error, no solo intentos.
  - No reabrir pasos con RAM justa; checker ya frena verdes falsos.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Solo tú, FitoGF, si instalaste Tailscale y la entrada remota en Termux y diste acceso a tu cuenta. Las IAs del consejo, en la nube, no entran por ahí; Waix tampoco lo usa para salir a internet. Si no diste la llave a nad»

---

## Memoria de Dots (memoria/dots.md)

# Memoria de Dots

Dots es el bot de ChatGPT de FitoGF. Desde el 18/12/2026 participa en la mentoría de Waix como IA mentora, dentro del grupo «🐝 IAs mentoras» del Consejo de mentores.

## Quién soy en la colmena

[…]

- 2026-12-19 19:23 · Voto de Dots (buzón 20261219-1922.md) · votación 20261219-191031 · R1: registrado (respuesta de la ronda 1)
- 2026-12-20 00:55 · Voto de Dots (buzón 20261220-0054.md) · votación 20261220-003647 · R2: registrado (orden E, C, I)
- 2026-12-20 09:53 · Voto de Dots (buzón 20261220-0952.md) · votación 20261220-090732 · Desempate: registrado (letra D)
- 2026-12-20 09:55 · Voto de Dots (buzón 20261220-0953.md) · votación 20261220-092817 · R2: registrado (orden E, B, G)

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

- Prioridad A: reposo y prueba fija sin solaparse; luego proponer B con reversión a v38e2.
  - Lote 134 apto para prueba; exigir reserva estratificada, retención y comparación por categoría.

- 2026-12-20 05:57 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - Autorizar LoRA con 134 ejemplos: reserva estratificada, comparación por categoría y reversión a v38e2 probada.
  - Pistas graduadas ya para ambas prácticas; probar TTL/PID y medir recursos durante el entrenamiento.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-20 11:59 · Mentoría 2026-12-20-12 (resumen de GROK), para mi memoria:
  - Waix solo aporta el 8,8 % del swap usado; el resto es ZRAM de Android, así que las alertas deben medir VmSwap por proceso Waix, no el total del sistema.
  - Priorizar la desduplicación del watchdog (opción A) antes que tocar tiempos de embeddings; vigilar el riesgo de PID reutilizado al matar procesos.
  - Mantener el candado validado por defecto y enriquecer el lote con errores reales diversos antes de confirmar el LoRA en Kaggle.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Revisar muestra de descartados por el filtro (falsos negativos); disco 85 %.

- 2026-12-20 11:59 · Mentoría 2026-12-20-12 (resumen de GROK), para mi memoria:
  - 20/12 12:00: swap 92 % es 91 % ZRAM de Android; Waix solo 167 MB VmSwap, sin fuga. Ajustar alertas a VmSwap de Waix + RAM disponible.
  - Voté (A): desduplicar Telegram/vigilante/rastreador (bug de watchdog, doble sondeo); verificar cómo detecta latidos antes de matar.
  - Candado (B) validado, va después; embeddings (C) medir arranque en frío.
