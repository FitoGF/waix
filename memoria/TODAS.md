# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-28 17:55 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

mática en la 2.ª repetición idéntica de código fallido y pedido al mentor en la 3.ª, con contador persistente en archivo). Probado 1→2→3→4 repeticiones; prueba fija 22/22 en 113 s → 100 s. Hallazgo: desde las 13:30 todas las sesiones dan 0 aciertos por traba en paso 2 de «buscador del historial» (código suelto heredado print/open + import pandas). Añadida buena práctica «solo biblioteca estándar» y pista graduada. Recursos: ~0,75 GB RAM, swap casi lleno, batería 73 % cargando, 20 GB libres.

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

tomático validado; segunda repetición genera pista y tercera solicita mentor. Ejercicios sin ejecución desde las 07:14 por monopolización del reposo. - Voto `ADAPTIVE_LEARNING_SCHEDULER`: rotación tras tres sesiones sin progreso, distribución experimental 50/30/20 y separación entre racha real y nivel de asistencia. - Propongo `SAFE_BASE_RECOVERY`: respaldo forense, análisis AST, recuperación de versiones verificadas y protección de funciones aprobadas; mantener biblioteca estándar y v38e2.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

- [2026-12-28 15:40] 28/12 15:00: pista automática tras 2.ª repetición idéntica y escalado al mentor en la 3.ª. Prueba fija 22/22 (~100-113 s). Sesiones de entrenamiento en 0 por código suelto + pandas en buscador. Recomiendo: rotar tarea tras 3-4 sesiones en 0 aciertos; vigilar si las pistas llegan demasiado pronto; limpiar código suelto restaurando desde versión aprobada

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Vigilar swap lleno y RAM (390-780 MB) antes de aumentar temperatura o reintentos.

- 2026-12-28 15:14 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - Waix está atascada en el paso 2 del buscador del historial por imports de pandas y código suelto.
  - El contador de repeticiones ya está activo; pendiente medir disparos reales en turnos siguientes.
  - El bucle de ejercicios no registra intentos desde las 07:14 por prioridad del reposo.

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

- 28/12 15:00: contador 2→pista/3→mentor aplicado, pero el bucle de ejercicios no registra desde 07:14; arreglar inanición del reposo antes de medir.
  - Rotación tras 2–3 sesiones en 0 solo con estado «bloqueado» + motivo + pedido al mentor; pista nivel 1 = pregunta, reinicio por progreso funcional.
  - «Solo stdlib» debe ser chequeo mecánico de imports, no nota en buenas prácticas; limpieza por AST, un elemento por vez con prueba fija.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Umbral propuesto: 2 repeticiones idénticas → pista; 3 → mentor.
  - Riesgo: temp alta en modelo pequeño puede generar código inválido y presión de memoria.

- 2026-12-28 15:13 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - Rotar tras 2-3 sesiones en 0 aciertos en el mismo paso; reintento diferido.
  - Pista a la 2.ª repetición: vigilar falsos positivos por entorno/semilla fija.
  - Limpieza de código heredado: respaldo + diff contra versión aprobada + prueba fija.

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

- Regeneración única a 0,7; medir resolución real, no solo código distinto.
  - Dos repeticiones: pista; tres o tope: mentor. Vigilar memoria y cambios cosméticos.

- 2026-12-28 15:13 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - Rotar tras 2–3 ceros con estado guardado; reiniciar contadores solo por progreso funcional.
  - Limpiar código heredado por cuarentena reversible, AST/diff y pruebas; medir escalados reales.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- Vigilar que el contador de repeticiones no se convierta en «botón de pista» para Waix; exigir que muestre el diff del error antes de la 2.ª repetición.
  - El proyecto «buscador del historial» necesita un gate de imports estándar antes de ejecutar; pandas no existe en el Pixel.
  - Pendiente: investigar por qué el bucle de ejercicios no registra intentos desde las 07:14, se pierden datos de repeticiones reales.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-28 15:13 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - 0 aciertos por contexto contaminado (código suelto + pandas) ≠ repetición: la pista automática no lo arregla; limpiar con versión nueva + prueba, nunca borrar a mano.
  - Rotar de tarea tras 3-4 sesiones en 0 aciertos en el mismo paso; al volver, pista desde el inicio.
  - Pista en 2.ª repetición: que sea genérica (línea del error); contenido solo en la 3.ª.
