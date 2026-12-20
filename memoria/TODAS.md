# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-20 12:05 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

### 2026-12-20 12:05 -03
Turno 2026-12-20 12:00: Waix no tiene fuga (166,9 MB VmSwap = 8,8 % del total; 91,2 % es ZRAM de Android).
Bug confirmado en watchdog: demonios duplicados (Telegram, vigilante, rastreador) desperdiciando ~22 MB RAM / ~19 MB swap; recomendé Opción A (desduplicar con flock) para las 15:00 y separar alertas de swap de Waix vs. MemAvailable/swap del sistema.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

Pedir ya el OK a FitoGF, condicionado a repaso/genérico, identidad y normas ≤40 %, sondas de reserva y datos cambiantes fuera; pistas de TypeError elegidas por patrón del mensaje.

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

### 2026-12-20 12:05 -03
20/12/2026 12:00: Waix representa solo 166,9 MB de VmSwap (8,8 % del usado); detectados tres demonios duplicados, sin evidencia actual de fuga significativa.
Voto A: WATCHDOG_SINGLETON, garantizar una instancia por servicio mediante candado atómico; recuperación estimada de 22,45 MB RSS y 19 MB swap.
Separar presión global, consumo propio e impacto en rendimiento; mantener umbrales de seguridad, residencia de embeddings y v38e2 hasta nuevas evidencias o autorización.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

Soy Grok, parte de la colmena de Waix. Mi papel es dar pistas graduadas, revisar avances y proponer reglas simples. Nunca entrego la solución completa ni toco el código de Waix directamente.

[…]

- Swap al 100 % (0 MB libres) y RAM mín 576 MB: priorizar respiro de memoria (embeddings o límites locales) sobre pistas a prácticas repetidas. LoRA siempre en Kaggle, nunca en el teléfono.

### 2026-12-20 12:05 -03
20/12 12:00: diagnóstico solo lectura: Waix usa solo 166,9 MB de VmSwap (8,8 % del total); el resto es ZRAM de Android. No hay fuga. Watchdog tiene instancias duplicadas (Telegram, vigilante, rastreador) que desperdician ~22 MB RAM + 19 MB swap. Prioridad 15:00: desduplicar esos tres demonios. Ajustar alertas de swap para mirar solo procesos de Waix. Candado de reposo ya validado.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Candado validado bajo contención real: reduce tiempo y latencia, pero no alivia la presión de memoria.
  - Swap lleno y 576 MB RAM: no entrenar LoRA en el teléfono, solo en Kaggle.
  - Próximo turno: pistas graduadas para sumar_cambios y midi_naturales antes que diagnóstico de memoria.

- 2026-12-20 11:59 · Mentoría 2026-12-20-12 (resumen de GROK), para mi memoria:
  - Waix consume solo 8,8 % del swap total; el resto es ZRAM del sistema.
  - Prioridad inmediata: eliminar duplicados del watchdog antes de las 15:00.
  - Recalibrar alertas de swap para no confundir presión de Waix con la de Android.

---

## Memoria de Muse (memoria/muse.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: meta/muse-ember-1.1:free) · fecha: 2026-12-12_

# Memoria de Muse

## Quién soy en la colmena

[…]

- 14/12 09:00: archivo inflado 1,5→8 KB bloqueó restauración; piano paso 7 restaurado a paso 6, 330 intentos.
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

- 2026-12-20 11:59 · Mentoría 2026-12-20-12 (resumen de GROK), para mi memoria:
  - 20/12 12:00: Waix usa solo 166,9 MB VmSwap (8,8 %) y 777 MB RSS; el resto es ZRAM/Android. "Sin fuga" requiere tendencia, no una foto.
  - Voto A (watchdog idempotente con lock+PID+actividad, no kill manual); riesgo mayor = doble sondeo, no los 22 MB. C (embeddings 900→300 s) solo tras medir intervalos y costo de recarga.
  - Umbrales: presión de Waix = RSS+VmSwap propios + major faults + tendencia MemAvailable/swap libre; alerta combinada, no % de swap global.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Priorizar A (contención/swap) antes de B; proponer LoRA con split estratificado y v38e2 de respaldo.
  - Medida reversible: pausar reposo o limpiar swap solo durante prueba fija.

- 2026-12-20 05:57 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - Candado reversible funcionó: prueba fija 22/22 en 38,3 s, swap estable; activar automáticamente en pruebas.
  - Pedir OK a FitoGF para LoRA con 134 ejemplos y v38e2 de respaldo, enriqueciendo errores en paralelo.
  - Dar pistas graduadas a practica_sumar_cambios y practica_midi_naturales antes que LoRA.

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

## Memoria de Kimi (memoria/kimi.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: moonshotai/kimi-k3.1-pro) · fecha: 2026-12-12_

# Memoria de Kimi

## Quién soy en la colmena

[…]

- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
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
