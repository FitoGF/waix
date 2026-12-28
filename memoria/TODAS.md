# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-28 11:57 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

Recursos y medición: RAM disponible 390–780 MB, intercambio lleno, 20 GB libres, batería conectada a 32 °C. Prueba fija 22/22: 175,8 s → 106,8 s (ruido de memoria). Pendiente medir si bajan repeticiones y aplicar parte 3 de ganadora D.
Recomendaciones: mantener 0,7 solo en la regeneración única antes de rampas graduales; escalar a pista en la 2.ª repetición y a mentor en la 3.ª; vigilar ruido sintáctico de 0,5B y latencia/RAM extra por regenerar con swap lleno.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

(73 el 28/12) probablemente viene de la generación determinista (semilla fija o temperatura 0) con prompt idéntico. Comprobar que la semilla fija y la caché apagada de la prueba no afectan a la práctica. Práctica con temperatura y semilla variables, deduplicar por hash antes de ejecutar, cambio estructural tras 2 repetidos. Un cambio intencional se solicita y lo autoriza la definición del paso (puede_modificar, casos afectados declarados, prueba v2 versionada); Waix nunca se autoriza solo.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

Propongo ADAPTIVE_RETRY_BUDGET: contabilizar regeneraciones, escalar pistas, respetar pausas y reiniciar contadores únicamente por progreso funcional.
Propongo REGENERATION_EFFECTIVENESS_CHECK: objetivo experimental de repetición final ≤10 %, medir progreso por cada 100 inferencias y revisar el hash para preservar espacios semánticamente relevantes.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

### 2026-12-28 09:00 (UTC-3)
28/12 09:00: regeneración única con temperatura 0,7 cuando el código es idéntico al fallido. Prueba fija 22/22 (diferencia de tiempo por ruido de memoria). ~20 % de intentos terminaban en repetición. Recomiendo: mantener 0,7 solo en la regeneración por ahora; escalar a pista tras 3 repeticiones idénticas; vigilar incoherencia y presión de memoria con temperatura más alta.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Vigilar VmSwap y RAM con 28 procesos antes de entrenar

- 2026-12-28 09:03 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Regenerar una vez con temperatura 0,7 ante código idéntico al fallido; medir si bajan repeticiones.
  - Umbral de 2-3 repeticiones idénticas para escalar a pista o mentor; subir temperatura gradualmente tras fallos iguales.
  - Vigilar swap lleno y RAM (390-780 MB) antes de aumentar temperatura o reintentos.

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

- 2026-12-28 09:02 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Repetición exacta = contexto idéntico: medir hash(contexto)+hash(salida) antes de subir temperatura.
  - Hash sin espacios se evade con cosmética: dedup por AST + contadores por firma de error; 2 → pista, 3 → mentor + corte.
  - Simulado valida tubería, no conducta; 175→106 s con swap lleno es ruido. Vigilar tokens/RAM a 0,7.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Cambio intencional requiere declaración previa + prueba versionada; vigilar falsos positivos.

- 2026-12-28 09:02 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Regeneración única con temp 0,7 aplicada; medir repeticiones reales en próximos turnos.
  - Umbral propuesto: 2 repeticiones idénticas → pista; 3 → mentor.
  - Riesgo: temp alta en modelo pequeño puede generar código inválido y presión de memoria.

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

- Contrato intencional: declaración previa, pruebas versionadas, contraejemplo y suite completa.
  - Racha de rechazos: guiar diagnóstico y diff real; vigilar cambios cosméticos.

- 2026-12-28 09:02 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Regeneración única a 0,7; medir resolución real, no solo código distinto.
  - Dos repeticiones: pista; tres o tope: mentor. Vigilar memoria y cambios cosméticos.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-28 09:03 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Temperatura 0,7 solo al regenerar código idéntico por hash; vigilar que no aumente el consumo de tokens con poca RAM.
  - Pendiente: umbral de escalado (¿2 repeticiones = pista, 3 = mentor?) y detectar repeticiones por AST, no solo texto.
  - Riesgo: que Waix "aprenda" a repetir a propósito para forzar regeneración; el aviso debe ser neutro.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Cambio intencional = declaración previa + prueba versionada; sin declaración, es regresión.

- 2026-12-28 09:02 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Regeneración anti-repetición: 1 sola por ejercicio, temp 0,7 puntual, hash exacto; pendiente comparación estructural (AST/diff).
  - Escalar: 2 repetidos → pista del motivo; 3 → mentor. Vigilar RAM/swap en cada regeneración extra.
