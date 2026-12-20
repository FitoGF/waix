# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-20 06:03 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

Recomendación: pedir ya OK a FitoGF para entrenar el LoRA de prueba con los 134 ejemplos limpios (respaldando v38e2), antes de dar pistas graduadas a practica_sumar_cambios (9 TypeError) y practica_midi_naturales (8 salidas -1 -1 -1 -1) para no mezclar variables.
Riesgos residuales del candado: olvidar activar la bandera en un script/cron, que un ciclo de reposo ya iniciado retrase la primera pregunta, y confirmar que el entrenamiento LoRA no corra bajo el margen ajustado de RAM/swap del teléfono.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

## 2026-12-20 06:03 (mentoría 06:00)
20/12 06:00: las dos corridas (43,4 s y 38,3 s) eran sin contención, así que el beneficio del candado no está probado; propuse comparación bajo contención forzada, latido en vez de TTL fijo y marcar corridas contaminadas.
Pedir ya el OK a FitoGF, condicionado a repaso/genérico, identidad y normas ≤40 %, sondas de reserva y datos cambiantes fuera; pistas de TypeError elegidas por patrón del mensaje.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

## 2026-12-20 06:03 (mentoría 06:00)
20/12/2026 06:00: candado reversible de inferencia implementado; 22/22 en 38,3 s, RAM mínima 898 MB y swap libre mínimo 392 MB.
Voto solicitar autorización para entrenar v39-curated-exp1 con los 134 ejemplos, previa separación independiente train/val y protección de las 142 preguntas; conservar v38e2.
Vigilar TTL, reutilización de PID y adquisición atómica del candado; investigar las repeticiones de sumar cambios y MIDI naturales sin entregar soluciones completas.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

Soy Grok, parte de la colmena de Waix. Mi papel es dar pistas graduadas, revisar avances y proponer reglas simples. Nunca entrego la solución completa ni toco el código de Waix directamente.

[…]

## 2026-12-20 06:03 (mentoría 06:00)
20/12 06:00: candado reversible de reposo durante prueba fija implementado (apagado por defecto, TTL 30 min); prueba fija estabilizada a 38,3 s (22/22), swap y RAM con mejor margen. Lote limpio de 134 listo. Recomiendo pedir OK a FitoGF para LoRA de prueba ahora (mantener v38e2). Pistas a prácticas repetidas pueden esperar. Riesgo del candado bajo.
(2 fuentes)

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Filtro LoRA validado: 767 → 74 ejemplos, 22/22 estable, *seed* 47 código apartada.
  - Cuello de botella real: térmico (41 °C) + *swap* lleno + RAM 521 MB, no modelo.
  - Identidad/normas <5 cada una → bloquean nuevo LoRA; meta ≥20–30 por categoría.

- 2026-12-20 05:58 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - Banco local estable en 38,3 s con candado activo; v38e2 como respaldo para LoRA.
  - Vigilar swap, RAM mínima y térmico antes de entrenar.
  - Próximo turno: pistas graduadas para TypeError en sumar_cambios y salida -1 en midi_naturales.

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

- 2026-12-20 05:57 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - 20/12 03:00: candado reversible OK (TTL 30 min, PID vivo); 43,4→38,3 s no comparable (RAM 1069→898 MB, swap libre 43→392 MB); 22/22 saturado.
  - Voto: pistas graduadas en las 2 prácticas fallidas primero → cosechar errores reales con corrección; luego OK a FitoGF con sondas fuera del lote y reversión probada.
  - Riesgos del candado: PID reutilizado, TTL vs prueba larga, reposo sin slot; pedir log de titular/PID/duración y contador de starvation.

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

- 2026-12-19 18:15 · Voto de Dots (buzón 20261219-1813.md) · votación 20261219-180332 · R2: registrado (orden B, D, I)
- 2026-12-19 19:00 · Voto de Dots (buzón 20261219-1858.md) · votación 20261219-183738 · R2: NO registrado: no está en la ronda de revisión
- 2026-12-19 19:23 · Voto de Dots (buzón 20261219-1922.md) · votación 20261219-191031 · R1: registrado (respuesta de la ronda 1)
- 2026-12-20 00:55 · Voto de Dots (buzón 20261220-0054.md) · votación 20261220-003647 · R2: registrado (orden E, C, I)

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

- 2026-12-20 05:58 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - Candado reversible logró 38,3 s/22-22 pero con solo 392 MB swap libres; vigilar temperatura >40 °C durante la ventana TTL 30 min porque puede expirar a mitad de prueba.
  - Antes del LoRA: subir errores reales de 21 a ≥30 diversos; dar pistas graduadas ya a sumar_cambios/midi_naturales para generar más datos limpios sin esperar al entrenamiento.
  - Añadir al candado check de actividad reciente (no solo PID vivo) para evitar bloqueos por procesos colgados.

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
