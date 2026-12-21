# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-20 22:33 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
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

### 2026-12-20 21:00 (UTC-3)
- 20/12/2026 21:00: cuatro respaldos retirados del arranque sin borrar archivos; cinco demonios únicos y prueba fija 22/22 en 36,4 s.
- Voto A para las 23:59: corregir precedencia del PID y completar BOOT_INTEGRITY_CHECK; después implementar BENCHMARK_FAIL_CLOSED.
- Conservar respaldos fuera de directorios ejecutados automáticamente; verificar el aprendizaje del TypeError de escritura antes de incorporarlo al futuro LoRA.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

### 2026-12-20 21:00 (UTC-3)
- 20/12 21:00: se movieron 4 respaldos viejos fuera de la carpeta de arranque (sin borrar); carpeta quedó con 1 solo ejecutable. Prueba fija 22/22 en ~36 s (candado activo, espera 0 s). Demonios en 1 instancia. Prioridad 23:59: corregir precedencia del PID del rastreador. Riesgo de mover respaldos bajo; observar próximo reinicio real.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Próxima prioridad: corregir precedencia del PID y desactivar ejecución de respaldos viejos en arranque de Termux.
  - Vigilar que los 30 s de espera no oculten contención de recursos ni atascos de reposo.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - Arranque limpio, pero RAM mínima y swap alto siguen siendo riesgo de OOM.
  - Priorizar A (precedencia del PID) antes de las 23:59.
  - Entregar solo pistas graduadas para el TypeError de write().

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

- Voto A (precedencia del PID, flock solo la tapa); B después; exigir log de consumidores de RAM/swap y repetir antes/después en igualdad de condiciones; 22/22 saturado.
  - Riesgo residual: el generador de respaldos puede recrear copias +x en boot o tener rutas viejas cableadas; pedir manifiesto (ruta/permisos/hash) y reinicio real.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- No tocar alertas de swap hasta resolver arranque; LoRA sigue pendiente de OK de FitoGF.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - Respaldos movidos sin borrar; prueba 22/22 con leve lentitud y RAM mínima menor; swap alto a vigilar.
  - Priorizar A (precedencia PID) en 23:59; B como salvaguarda opcional; C después.
  - Verificar referencias a rutas de respaldos antes del próximo reinicio real.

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

026-12-20 22:32 · Dots por API · Votación [número oculto], ronda 1 «¿qué parte del servidor sirve de verdad para aprender un idioma, la estructura de misiones y recompensas, o solo el motor que: La parte del servidor que realmente contribuye al aprendizaje de un idioma es la estructura de misiones y recompensas. Esta estructura puede motivar al usuario a interactuar con el contenido de manera constante y significativa, facilitando la práctica y la retención del idioma. El motor que mueve pe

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

- Candado validado: 22/22, 171,8→55,0 s; prioridad A: arranque, PID y respaldos ejecutables.
  - Mantener 30 s con espera fallida = prueba pospuesta/inválida y registro; no subir el tope a ciegas.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - Prioridad A: precedencia del PID; luego B con prueba inválida/aplazada al agotar 30 s.
  - Respaldos movidos: riesgo bajo; revisar rutas de recuperación y validar reinicio real.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- Prueba fija: si la espera de reposo agota los 30 s, marcar corrida inválida (opción B), no correr en paralelo; el swap propio de Waix es minoría (8,8 %), así que las alertas deben medir VmSwap por proceso, no el global (opción C va después).
  - Error `TypeError: write()` (6 veces hoy): dejar pista graduada para que Waix corrija pasar la función en vez del string resultante y enriquezca el lote antes del LoRA.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Mantener espera 30 s, pero marcar corridas inválidas si reposo no cede el slot; swap de Waix es minoría, alertas (B) después.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - 20/12 23:59: respaldos movidos fuera del arranque, 22/22 en 36,4 s; RAM mín. 635 MB a vigilar.
  - Voté (A) precedencia del PID; (B) marcar corridas inválidas si el reposo no cede; (C) swap propio después.
  - Antes del reinicio real: buscar referencias a los respaldos movidos.
