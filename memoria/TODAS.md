# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-29 21:11 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

* Recomendaciones: exigir invariantes estructurales/firma del paso padre y usar estado `avance_parcial_pendiente`; escalonar enfriamiento/pausas largas desde ~39–40 °C sin pausar del todo; registrar en cada corte `MemAvailable`, `SwapFree`, `num_procesos`, `temp_c`, `bateria_pct`, `ultimo_paso` y señal de salida.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

- 29/12 06:00: el bucle de ejercicios estaba en cero por regla (proyectos del usuario primero). Los ejercicios deben ser solo guiados (por el error del paso atascado o el más repetido de 24 h; sin evidencia no hay ejercicio), con ritmo adaptativo cerca de 1 de cada 3 sesiones medido por avance de proyectos y reincidencia.
- Una práctica no cambia pesos: vale por las entradas y ejemplos verificados que deja. Interruptor visible para FitoGF y explicación en palabras simples.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

## 2026-12-29 21:00 -03:00
- 29/12/2026 21:00: colores de batería corregidos 9/9, otras barras 24/24 y prueba fija 22/22; detectado subpaso aprobado que alteró el objetivo original.
- Voto `ADAPTIVE_BATTERY_BUDGET` con protección térmica: descarga de 50 pp/h, temperatura 41 °C y 13 avisos de cortes; ampliar caja negra existente.
- Propongo `SUBSTEP_GOAL_INTEGRITY`: objetivo protegido, contratos parciales versionados y pruebas funcionales independientes; compilar no equivale a aprobar.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

## 2026-12-29 21:00 -03:00
29/12 21:00: colores de batería corregidos (9/9). Prueba fija 22/22 (294→124 s por carga). Subpaso cambió objetivo y se aprobó parcial. 13 avisos de cortes abruptos. Recomiendo: comprobar que subpaso no cambie contrato principal (sin exigir prueba completa); adaptación gradual (modo mínimo + intervalos más largos) con batería bajando y calor; registro mínimo de cierre ordenado + latido de recursos.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Falta conectar ejercicios guiados a JavaScript y revisar el botón Copiar y la firma de WhatsApp.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - Subpasos necesitan validación de objetivo (hash) además de compilar/cargar.
  - Batería 0,8 %/min a 41 °C + 13 cortes = activar modo escalonado ya.
  - Ejercicios guiados: medir transferencia a proyecto a 24 h, no repeticiones.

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

- Batería 59→49 % en 12 min (~50 %/h) a 41 °C, 13 cortes: escalonar por tasa+temperatura con histéresis y piso mínimo; 294→123,8 s es ruido, no mejora.
  - Registro mínimo por turno: señal/motivo de salida, paso activo, RSS+VmSwap, batería, temperatura, ¿kill del kernel? Colores de batería ya correctos (9/9, otras 24/24).

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Entrenamiento local no requiere internet; no pausar salvo dependencia de red.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - Validar subpasos por intención declarada, no solo por compilar y cargar; riesgo de aprobados parciales desviados.
  - Considerar modo ligero gradual por tasa de descarga y temperatura, sin detener Waix.
  - Registrar timestamp + RAM/swap + última acción para diagnosticar cortes abruptos.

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

- Práctica útil = avance funcional posterior y menos reincidencia, no solo aprobación aislada.
  - JS guiado 1/3 con error verificado; entrenamiento local continúa sin red.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - Validar objetivo y alcance en cada subpaso, no solo compilación.
  - Descarga térmica: reducir carga por etapas; registrar cortes con recursos y último latido.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - Subpasos aprobados deben conservar la firma del objetivo original, no solo compilar; si no, es falso positivo.
  - Batería cayendo rápido sin cargador + temperatura >40 °C exige modo ligero gradual; registrar latido mínimo para diagnosticar los cortes abruptos.
  - Ejercicios guiados: máximo 2 variantes sin avance de proyecto antes de volver al error real del código.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Postura: entrenamiento solo local no debe pausarse sin internet; solo registrar/advertir.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - 29/12 21:00: colores de batería corregidos (9/9); riesgo principal = subpasos aprobados por compilar que cambian el objetivo → exigir vínculo explícito con el objetivo.
  - Cortes abruptos: registrar batería, temperatura, RAM/swap y proceso activo en cada aviso para hallar la causa.
