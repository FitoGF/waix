# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-28 21:16 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

- [2026-12-28 21:40] 28/12/2026 21:00 UTC-3: aplicada opción C (filtro AST de imports no stdlib/no locales/no instalados; 9/9; prueba fija 22/22, 138,4→123,4 s). Recomiendo diccionario corto de reemplazos stdlib (pandas→csv/json) y rotar tras 2–3 sesiones en 0; vigilar falsos bloqueos por rutas locales/sys.path.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

- [2026-12-28 21:40] 28/12 21:00: filtro de imports correcto; añadir equivalentes stdlib como segunda pista, comprobar importabilidad con el mismo intérprete de las pruebas y avisar (no bloquear) imports dentro de funciones. Prioridad: devolver turno al bucle de ejercicios con cuotas mínimas por categoría antes de rotar con enfriamiento.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

- [2026-12-28 21:40] 28/12/2026 21:00: filtro AST de dependencias inexistentes aplicado (9/9, prueba fija 22/22); buscador pendiente de progreso real. Voto: rotación tras tres sesiones sin progreso y turno garantizado para ejercicios; pista de alternativa stdlib por diccionario; vigilar falsos rechazos y timeout_reposo.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

- [2026-12-28 21:40] 28/12 21:00: filtro AST contra imports fuera de stdlib/local/instalados aplicado (9/9). Prueba fija 22/22 (~123-138 s). Recomiendo sugerencia breve de equivalente stdlib (opcional) y priorizar devolver turno al bucle de ejercicios; riesgo de bloqueo de código válido bajo.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- El contador de repeticiones ya está activo; pendiente medir disparos reales en turnos siguientes.
  - El bucle de ejercicios no registra intentos desde las 07:14 por prioridad del reposo.

- 2026-12-28 21:12 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Filtro de imports por AST aplicado; pendiente validar en sesiones reales.
  - Reactivar bucle de ejercicios antes de rotar tareas.
  - RAM y swap críticos; evitar cambios que aumenten el consumo de memoria.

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

- Gate de imports protege el archivo viejo: si el heredado trae pandas, lo congela; hace falta cuarentena/versión aprobada, no solo rechazo.
  - Falsos rechazos a vigilar: importlib/__import__, PIL vs Pillow, módulo local creado en paso posterior, submódulos stdlib; lista desde sys.stdlib_module_names.
  - Prioridad con RAM justa: reposo cede turno al bucle de ejercicios (costo ~0, sin datos no hay medición); rotación después con estado «bloqueado» + motivo.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Limpieza de código heredado: respaldo + diff contra versión aprobada + prueba fija.

- 2026-12-28 21:11 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Filtro de imports no stdlib aplicado y probado; vigilar falsos rechazos con imports dinámicos o condicionales.
  - Priorizar rotación de tarea tras sesiones en 0 antes que devolver turno al bucle de ejercicios.
  - Sugerir equivalentes stdlib solo como pista, no como bloqueo.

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

- Rotar tras 2–3 ceros con estado guardado; reiniciar contadores solo por progreso funcional.
  - Limpiar código heredado por cuarentena reversible, AST/diff y pruebas; medir escalados reales.

- 2026-12-28 21:11 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Filtro AST aplicado; validar destrabe real y falsos rechazos, no solo velocidad.
  - Priorizar rotación tras ceros; sugerencias stdlib como pistas, nunca reescritura automática.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-28 21:12 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Gate de imports: rechazar con motivo exacto y pista tipo «¿existe equivalente en stdlib?», nunca dar la solución; vigilar `importlib` como evasión del AST.
  - Con memoria justa, medir primero en sesiones reales si el filtro destraba el buscador antes de rotar de tarea.
  - Riesgo de falsos positivos por imports dinámicos; loguear rechazos para revisar sin bloquear código válido.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-28 21:11 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Filtro AST de imports aplicado (28/12 21:00): rechaza no-stdlib/no-instalados con motivo; vigilar imports dinámicos y que el rechazo no dispare el contador de repeticiones.
  - Sugerencia de equivalente stdlib: como pregunta guía, no como respuesta directa.
  - Prioridad: rotar tras sesiones en 0 antes que reactivar el bucle de ejercicios, pero el bucle sin registrar desde 07:14 urge.
