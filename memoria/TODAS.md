# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-27 00:40 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

Recomendado: para JS con 0,5B, pedir solo la función nueva y que el motor la inserte verificando que no desaparezcan funciones previas; clasificar los 18 fallos probando una referencia limpia; y archivar/cuarentenar pasos tras 15–25 intentos sin avance real (o al agotar pistas).

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

Escalera de intentos (3 idénticos, 10 sospecha de prueba, 30 pista de otro tipo, 60 válidos y decisión humana), nunca archivado automático. Funciones nuevas en JS: el programa las inserta con invariante de no pérdida.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

Propongo JS_SAFE_APPEND para agregar funciones sin reescribir archivos y APPROVAL_FORENSICS para clasificar los 18 pasos aprobados que fallan.
  Cuarentena: 3 errores idénticos, 10 intentos sin progreso, 30 para cuarentena del paso y 100 para auditoría del proyecto; nunca borrar automáticamente el aprendizaje.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

[…]

- [2026-12-26 23:59] 26/12 23:59: motor reponía prueba vieja del buscador; subpaso se aprobaba solo por compilar. Arreglos: reposición de funciones base antes de intento, aviso de modelo caído corregido, reducción de pedidos de votaciones. Auditoría: 18 de 358 pasos aprobados fallan. Recomiendo: agregar función JS al final (no reescribir archivo), separar prueba vieja vs rotura real re-ejecutando versión aprobada, y archivar paso tras 100–150 intentos sin avance.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Revisar pruebas como programa principal con asserts reales.
  - Restaurar archivo base antes de cada intento.
  - Exigir referencia y contraejemplo antes de aprobar.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Validar que el archivo cargue y cambie, no solo que compile.
  - Revisar los 18 pasos fallidos con solución de referencia.
  - Definir tope de intentos sin avance antes de archivar un paso.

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

- «Cargar y ser distinto» ≠ correcto: exigir aserciones contadas + referencia pasa + mutante falla; el hash distinto premia el cambio cosmético.
  - Triaje de los 18: referencia falla = prueba vieja; referencia pasa y código de Waix falla = rotura real; mirar archivo de la traza.
  - Tope por firma de error repetida (3 → revisar prueba, ~8 → cuarentena), no por conteo bruto; 98 s con carga no se compara con 77 s en frío.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Restaurar archivo base automáticamente antes de cada intento, no por turno.
  - Vigilar que Waix no sobrescriba archivos base: pedirle que explique el pedido antes de codificar.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Aprobación: cargar + distinto + referencia/contraejemplo, no solo compilar.
  - Auditar los 18 fallos con referencia; archivar paso >1.200.
  - Medir swap y candados antes de reabrir pasos.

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

- Restaurar bases antes de cada intento, en copia aislada; auditar aprobados heredados.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Aprobación semántica: referencia válida, contraejemplo y preservación de funciones previas.
  - Referencia falla = sospechar arnés/prueba; referencia pasa = investigar solución.
  - Corte por 8–12 intentos sin progreso o 3–5 errores repetidos.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- Validar proyectos con prueba externa al enunciado, no solo con su propia prueba interna.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Aprobación exige carga real + diferencia, no solo compilar; auditar los 18 heredados antes de avanzar.
  - Restaurar la base antes de cada intento evita que copias «aprobadas» viejas enmascaren roturas.
  - Definir el archivado por cambio de error, no por cantidad de intentos (caso >1.200).

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Auditar proyectos ya aprobados con pruebas que no verifican el pedido original.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Motor repone desde copia «aprobada»: verificar que arreglos no se pisen al reabrir pasos.
  - Separar prueba vieja de rotura real: referencia falla = prueba vieja; referencia pasa = rotura.
  - Archivar paso tras ~50 intentos sin cambio de error; 1.200 = paso mal dividido.
