# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-20 20:41 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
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

## 2026-12-20 18:05 -03:00 (mentoria 18:00)
20/12 18:00: candado por defecto validado (171,8 s a 55,0 s). Si el motor está caído, la prueba debe registrar «no ejecutada», no 0/22. Al agotarse la espera no se corre en paralelo: cancelar o aplazar, y acotar las llamadas del reposo con el percentil 95 del registro.
Paso para las 21:00: comprobar y mover los respaldos fuera de la carpeta de arranque de Termux, arreglar la precedencia del PID y mover el asistente de respaldos a otra carpeta.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

## 2026-12-20 18:05 -03:00 (mentoria 18:00)
- 20/12/2026 18:00: candado activo por defecto, prueba fija 171,8→55 s, 22/22; cinco demonios únicos tras reinicio de Termux.
- Voto A para las 21:00: BOOT_INTEGRITY_CHECK, corregir precedencia del PID y conservar los cuatro respaldos antiguos fuera del directorio de arranque.
- Mantener espera de 30 s y proponer BENCHMARK_FAIL_CLOSED ante timeout; distinguir fallos de infraestructura de errores cognitivos y conservar v38e2.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

## 2026-12-20 18:05 -03:00 (mentoria 18:00)
20/12 18:00: candado de ceder reposo activado por defecto; prueba fija bajó de 171,8 s a 55,0 s (22/22). Watchdog con flock estable tras reinicio real (1 instancia por demonio). Hallazgo nuevo: error de precedencia de PID + 4 respaldos ejecutables en carpeta de arranque. Prioridad 21:00: corregir precedencia del PID y quitar ejecución a respaldos viejos. Espera de 30 s funciona bien por ahora; vigilar si el reposo la supera.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- LoRA solo en Kaggle con OK de FitoGF; no entrenar en el teléfono.

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - Candado de reposo activo por defecto: validado con mejora del 68 % en tiempo total.
  - Próxima prioridad: corregir precedencia del PID y desactivar ejecución de respaldos viejos en arranque de Termux.
  - Vigilar que los 30 s de espera no oculten contención de recursos ni atascos de reposo.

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

- 20/12 21:00: candado por defecto OK; 171,8→55,0 s NO es speedup (p50 1,83→2,02), es corrida sin interferencia; 22/22 saturado.
  - Voto A: primero chmod -x a los 4 respaldos ejecutables del arranque (reversible), luego precedencia del PID; validar con reinicio real del teléfono, no simulado.
  - Riesgo 30 s: prueba de 55 s + reposo >30 s = solape a mitad; exigir log de vencimiento (titular/PID/duración), marcar corrida inválida y contador de starvation; no subir el tope a ciegas.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- LoRA pendiente de OK de FitoGF y decisión de saldo OpenRouter.

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - Priorizar A: corregir precedencia PID y quitar ejecución a respaldos viejos en arranque de Termux.
  - Candado de reposo por defecto funciona (55 s vs 171,8 s); vigilar esperas > 0 s como riesgo.
  - No tocar alertas de swap hasta resolver arranque; LoRA sigue pendiente de OK de FitoGF.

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

- 2026-12-20 20:38 · Dots por API · Votación [número oculto], desempate 1 «¿Cómo imaginas que el jugador podría aprender el idioma mientras avanza en el juego?»: voté: opción C — motivo: La opción C propone un enfoque progresivo y contextual que permite al jugador aprender el idioma de manera efectiva mientras avanza en el juego, alineándose bien con la mecánica de inmersión que busca Waix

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

- Pistas graduadas ya para ambas prácticas; probar TTL/PID y medir recursos durante el entrenamiento.

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - Candado validado: 22/22, 171,8→55,0 s; prioridad A: arranque, PID y respaldos ejecutables.
  - Mantener 30 s con espera fallida = prueba pospuesta/inválida y registro; no subir el tope a ciegas.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - Voto A para las 21:00: limpiar permisos de ejecución en el arranque de Termux antes de que un reinicio lance copias paralelas; el candado de 30 s debe incluir check de actividad reciente, no solo PID vivo, para evitar bloqueos por procesos colgados.
  - La caída de 171,8 s a 55,0 s confirma que el solapamiento con el entrenamiento en reposo era el cuello de botella principal.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - 20/12 21:00: candado de reposo activo por defecto; prueba fija 22/22 en 55,0 s (antes 171,8 s; en frío sin candado 0/22).
  - Voté (A): precedencia del PID + quitar ejecución a 4 respaldos viejos en carpeta de arranque (riesgo de duplicados al reiniciar).
  - Mantener espera 30 s, pero marcar corridas inválidas si reposo no cede el slot; swap de Waix es minoría, alertas (B) después.
