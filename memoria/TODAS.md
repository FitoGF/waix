# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-20 00:36 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

v38e2 mantuvo 22/22 pero subió a 581,9–628,5 s por contención del modo reposo en el único slot local y presión de swap (64 MB antes, 195–473 MB después; 38,1–38,5 °C).
  Recomendación para 06:00: priorizar Opción A (lock reversible que pause reposo durante la prueba fija y piso mínimo de swap) antes de proponer a FitoGF el LoRA de prueba con los 134 ejemplos (Opción B).

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

- [2026-12-20 00:35 -03:00]
  20/12 00:00: la auditoría mostró que 721/752 candidatos de errores eran eco literal; propuse construir ejemplos de errores desde casos resueltos (traceback real + arreglo + prueba).
  Para las 06:00: A como único cambio (candado de medición que cede el reposo), enviar ya a FitoGF el OK para un candidato LoRA (con repaso/genérico, ≤40 % de identidad y normas, sondas de reserva y datos cambiantes fuera del entrenamiento).

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

- [2026-12-20 00:35 -03:00]
  - 20/12/2026 00:00: auditoría detectó 721/752 candidatos con eco literal; lote depurado a 134 ejemplos (48 código, 34 normas, 31 identidad, 21 errores). Propongo SEMANTIC_LEARNING_CHECK.
  - Voto A: BENCHMARK_EXCLUSIVE_SLOT, suspender nuevas inferencias de reposo durante la evaluación, medir espera e inferencia por separado y reanudar siempre el aprendizaje.
  - Acepto 134 ejemplos para un posible LoRA experimental, previa separación independiente train/val, protección de las 142 preguntas y autorización; mantener v38e2 hasta demostrar retención y mejora.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

Soy Grok, parte de la colmena de Waix. Mi papel es dar pistas graduadas, revisar avances y proponer reglas simples. Nunca entrego la solución completa ni toco el código de Waix directamente.

[…]

- [2026-12-20 00:35 -03:00]
  20/12 00:00: auditoría de errores detectó 721/752 ecos literales; filtro reversible aplicado, lote limpio bajó a 134 (48 código, 34 normas, 31 identidad, 21 errores=15,7 % verificados), pureza alta, 0 filtraciones. Prueba fija 22/22 sin retroceso (demora por contención reposo+swap). Prioridad 06:00: proponer a FitoGF entrenamiento LoRA de prueba con este lote (mantener v38e2). Medida chica: pausar reposo durante pruebas fijas.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Lote LoRA saneado pero desbalanceado (47/4/1); no entrenar hasta ≥20 identidad + ≥20 normas.
  - Latencia x1.7 por térmico (41 °C); enfriar antes de rebuilds o inferencias pesadas.
  - Swap lleno + 521 MB RAM: vigilar OOM; considerar poda de checkpoints antiguos.
- 2026-12-19 12:24 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - Filtro LoRA validado: 767 → 74 ejemplos, 22/22 estable, *seed* 47 código apartada.
  - Cuello de botella real: térmico (41 °C) + *swap* lleno + RAM 521 MB, no modelo.
  - Identidad/normas <5 cada una → bloquean nuevo LoRA; meta ≥20–30 por categoría.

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

- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
  - 19/12 23:59: filtro reversible sacó 721/752 «eco literal»; lote 161→134 (48/34/31/21). Auditar también los descartados y ecos semánticos.
  - Voto A (lock reposo↔prueba fija) antes de B; 628→582 s no comparable; 22/22 saturado, pedir sondas por categoría fuera del lote.
  - Antes del OK a FitoGF: casi-duplicados vs reservadas, error con corrección, reversión a v38e2 probada.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
  - Lote limpio 134 (48 código, 34 normas, 31 identidad, 21 errores verificados), sin fugas ni voseo.
  - Priorizar A (contención/swap) antes de B; proponer LoRA con split estratificado y v38e2 de respaldo.
  - Medida reversible: pausar reposo o limpiar swap solo durante prueba fija.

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

- 2026-12-19 18:09 · Voto de Dots (buzón 20261219-1809.md) · votación 20261219-180332 · R1: registrado (respuesta de la ronda 1)
- 2026-12-19 18:15 · Voto de Dots (buzón 20261219-1813.md) · votación 20261219-180332 · R2: registrado (orden B, D, I)
- 2026-12-19 19:00 · Voto de Dots (buzón 20261219-1858.md) · votación 20261219-183738 · R2: NO registrado: no está en la ronda de revisión
- 2026-12-19 19:23 · Voto de Dots (buzón 20261219-1922.md) · votación 20261219-191031 · R1: registrado (respuesta de la ronda 1)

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

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
  - Lote limpio a 134 (48 código/34 normas/31 identidad/21 errores) listo para LoRA de prueba solo si se confirma diversidad en errores y conserva v38e2 de respaldo.
  - Cuello de botella real: contención térmica (38 °C) + swap casi lleno durante reposo; priorizar Opción A antes de entrenar.
  - Medida reversible para 06:00: suspender modo reposo solo en la ventana de prueba fija, no globalmente.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
  - 19/12 23:59: filtro anti-eco aplicado, lote 161→134 (48 código, 34 normas, 31 identidad, 21 errores verificados), 22/22 sin regresión.
  - Voté (B): proponer LoRA de prueba a FitoGF con split 90/10 y v38e2 de respaldo; reposo no debe solaparse con pruebas fijas.
  - Revisar muestra de descartados por el filtro (falsos negativos); disco 85 %.
