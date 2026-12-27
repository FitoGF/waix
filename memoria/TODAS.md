# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-27 18:00 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

Arreglo y medición: subpaso rechazado si borra funciones del respaldo aprobado o paso anterior; respaldo restaurado al paso 2. Sin cortes desde las 15:00. Prueba fija 22/22 en 87,2 s → 83,3 s.
  Recomendaciones: sumar invariantes de exportaciones, nombre exacto de archivo y no regresión de pruebas previas; con tope de 350 tokens, inserción de una sola función; vigilar falsos positivos en refactorizaciones.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

- [2026-12-27 18:00] Nunca pisar un estado de mayor (nivel, k) con uno menor. Congelar las funciones aprobadas (por hash), dos ranuras de respaldo, esqueleto primero y regresión de pasos anteriores antes de promover un respaldo.
  Que Waix escriba solo la función nueva y el motor la inserte, pasándole solo las firmas, con comprobación de nombres no definidos antes de ejecutar. El corte parcial de las 13:17 apunta a una muerte selectiva, no a la de un proceso padre.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

Propongo SUBSTEP_NON_REGRESSION_GATE: conservar funciones, firmas, exports, rutas, dependencias y pruebas parciales; impedir que un subpaso sustituya un respaldo sano con un nivel inferior.
  Propongo FUNCTION_PATCH_ENGINE: Waix genera una función por intento (350 tokens) y el motor la inserta estructuralmente, verifica contratos y ejecuta pruebas antes de guardar.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

- [2026-12-27 18:00] Bug en subpasos (se aprobaba solo por compilar/cargar y pisaba respaldo bueno). Arreglado: no se aprueba si borra funciones previas. Prueba fija 22/22 (~83 s). Recomiendo: reglas adicionales de no retroceder (exportaciones, nombre de archivo, carga sin error); Waix escribe solo la función nueva y el motor la inserta; vigilar falsos rechazos.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Serializar avisos del vigilante y medir VmSwap propia antes de entrenar.
  - Validar pruebas por fases antes de usar inserción con AST.

- 2026-12-27 17:58 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - Un substep no debe borrar funciones del respaldo aprobado antes de guardarse.
  - Priorizar serializar avisos del vigilante y medir VmSwap propia antes de entrenar.
  - Desactivar caché de prefijo en la prueba fija de 22 preguntas.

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

- Respaldo pisado por subpaso incompleto = bug del mentor; promoción solo tras validar (temporal → prueba → promover) y N respaldos versionados.
  - "No borrar funciones" es insuficiente: exigir archivo/ruta+hash base, exportaciones y firmas, imports, cuerpo no vacío y asserts que no retroceden.
  - 350 tokens → solo función nueva + AST, pero fases de prueba primero; 87→83 s es ruido; prever vía de refactor legítimo y tope por firma de error.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Separar pruebas en fases antes del motor AST de solo funciones.

- 2026-12-27 17:57 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - Subpaso no debe borrar funciones/exportaciones ni renombrar archivo sin permiso explícito.
  - Con 350 tokens, priorizar función nueva + inserción validada por AST/contrato, no dividir archivo.
  - Riesgo: rechazo excesivo o inserción inconsistente; validar con prueba fija y rollback.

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

- Serializar avisos; adaptar por MemAvailable/PSI/LMKD sostenidos, no por swap solo.
  - Antes del AST: contrato y casos; carga aparte. Caja negra con rotación y correlación de cortes.

- 2026-12-27 17:57 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - Respaldo sano: preservar funciones, exportaciones, contrato, ruta y pruebas parciales.
  - Priorizar inserción AST de funciones con pruebas por fases; cuidar falsos rechazos en refactorizaciones.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-27 17:57 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - El gate debe vigilar también exportaciones, nombre de archivo y pruebas parciales, no solo funciones existentes.
  - Con 350 tokens es más seguro que Waix entregue solo la función nueva y el motor la inserte por AST.
  - Cuidado: una regla de «no retroceder» muy estricta puede impedir refactorizaciones válidas como renombrar funciones.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Orden sugerido: fases de prueba (carga/contrato/casos) antes del motor de inserción AST.

- 2026-12-27 17:57 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - Regla anti-regresión por funciones perdidas: vigilar falsos positivos por renombres y cubrir variables globales, no solo funciones.
  - Con tope de 350 tokens: preferir inserción de función única por el motor antes que dividir archivos.
