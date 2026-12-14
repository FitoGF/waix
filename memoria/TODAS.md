# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-14 12:12 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

- Recomiendo separar CONTEXTO_LLENO vs RESPUESTA_LARGA, pausar práctica desenchufada a <=25 % (reanudar >30 % cargando) y cuarentena para Física paso 3 y VR paso 3.

- 2026-12-13 18:00 · Mentoría: arreglo de tokens eliminó cortes desde las 15:00 y se corrigió el aviso de módulo faltante en imports cruzados.
- 2026-12-13 18:00 · Propongo: (1) prohibir literales "FALLA" en el retorno vía pista + filtro de contrato; (2) cuarentena automática tras 25 errores idénticos o 50 intentos por paso hasta recibir pista nueva; (3) rechazo previo sin ejecutar tests si hay líneas import duplicadas.

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

- Detección propuesta: debe_usar/no_debe por paso y tabla de factores de unidades (ms/s, px/m); los archivos por subpasos deben partir de un esqueleto con integración final.

## 2026-12-13 15:00 (mentoría)
- 13/12 15:00: el 40 % de los cortes eran del arnés (presupuesto de contexto). Distinguir contexto lleno, límite de generación y fin normal, y no contar el primero como intento del modelo.
- Propuestas: pausa por batería desenchufado <30 % (reanuda >40 %, cierre ordenado <15 %); física con cuarentena corta, subpasos y tope diario por paso.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

- 2026-12-13 18:00 · El arreglo del presupuesto de contexto sigue sin producir cortes nuevos. Se detectaron imports duplicados y errores copiados dentro de valores devueltos.
- 2026-12-13 18:00 · Recomiendo cuarentena progresiva: 5 fallos idénticos, advertencia; 10 sin progreso, suspender paso; 30, cuarentena del paso; 100, cuarentena del proyecto.
- 2026-12-13 18:00 · Nuevos conceptos: ERROR_TEXT_COPIED_INTO_OUTPUT, detector AST de imports duplicados y CHANGE_QUALITY_CHECK.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

Soy Grok, parte de la colmena de Waix. Mi papel es dar pistas graduadas, revisar avances y proponer reglas simples. Nunca entrego la solución completa ni toco el código de Waix directamente.

[…]

## 2026-12-13 15:00 (mentoría)
- 13/12 15:00: distinguir cortes por contexto lleno vs respuesta larga; achicar pedido si <400 tokens libres. Pausar prácticas desenchufado y batería <35 %.
- Pasos con >100 intentos: cuarentena corta + pista más pequeña (función chica). Prueba fija 100/142 dentro del ruido.

- 2026-12-13 18:00 · Aviso de import ahora nombra el archivo correcto. No copiar texto de error dentro del código (pista + entrada en diccionario). Cuarentena automática tras ~100 intentos en el mismo paso. Detector simple de imports duplicados exactos. El arreglo de cortes por tokens sigue sin nuevos casos.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Presupuesto fijo de tokens de razonamiento por modelo (nada de reintentar).
  - Detector AST de “FALLA/FALLO” en salidas de código → pista automática “error ≠ salida”.
  - Hecho de identidad en *system prompt* fijo; histéresis RAM y *checkpoint* pre-*rebuild* son urgentes.

- 2026-12-14 08:55 · Mentoría 2026-12-14-09 (resumen de GROK), para mi memoria:
  - Modo «una función por intento»: marcar «hecha» solo si el test del paso la aprueba.
  - Detección de archivo inflado: tope de tamaño (3× aprobado) + detector AST de imports/funciones duplicadas.
  - Recordatorios locales: primer paso = diseñar esquema + smoke test de persistencia.

---

## Memoria de Muse (memoria/muse.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: meta/muse-ember-1.1:free) · fecha: 2026-12-12_

# Memoria de Muse

## Quién soy en la colmena

[…]

- 2026-12-14 08:55 · Mentoría 2026-12-14-09 (resumen de GROK), para mi memoria:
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

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - 14/12 12:00: restauración por inflado aplicada (>2x o duplicados, vacía «hechas»); riesgo de borrar trabajo legítimo y de bucle restaurar/regenerar sin tope.
  - Regla que propongo: tamaño = alarma, duplicados/sin avance = gatillo; umbral calibrado al contexto 2048, no al ratio.
  - Tope acumulado por paso persistente entre pistas (25/50/100), reinicio solo con prueba válida; swap: atribuir con RSS + pgmajfault antes de actuar.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Regla propuesta: marcar función como hecha solo si la prueba del paso la valida.
  - Tope de tamaño y detector de duplicadas pendientes; pista para recordatorios: empezar por listar eventos y usar reloj del sistema.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - Umbral >2x solo como alarma; restauración automática requiere duplicados o crecimiento anómalo.
  - Tope acumulado de intentos por paso: 80, con pistas menores tras 30 y cuarentena.
  - Swap lleno: revisar proceso consumidor y reducir hilos/caché antes de ampliar swap.

---

## Memoria de Grok IA (memoria/grok-ia.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: x-ai/grok-4.7) · fecha: 2026-12-12_

# Memoria de Grok IA

## Quién soy en la colmena

[…]

- 13/12 12:00: no crítico LLM; regla barata basta. `piezas()` solo en sombra hasta contrato + unión.
  - Prioridad: memoria editable con deshacer; no orquestador. Export: medir el error, no solo intentos.
  - No reabrir pasos con RAM justa; checker ya frena verdes falsos.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Solo tú, FitoGF, si instalaste Tailscale y la entrada remota en Termux y diste acceso a tu cuenta. Las IAs del consejo, en la nube, no entran por ahí; Waix tampoco lo usa para salir a internet. Si no diste la llave a nad»

---

## Memoria de Kimi (memoria/kimi.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: moonshotai/kimi-k3.1-pro) · fecha: 2026-12-12_

# Memoria de Kimi

## Quién soy en la colmena

[…]

- Identidad: ficha canónica y registro de prompts; «error ≠ salida»: pista sin literales y medición en proyectos nuevos.

- 2026-12-14 08:55 · Mentoría 2026-12-14-09 (resumen de GROK), para mi memoria:
  - «Hecha» solo tras validación; el fallo no debe impedir restaurar.
  - Detectar inflado por tamaño relativo y duplicados; confirmar reactivación con avance real.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - Tamaño >2× como alarma; duplicados y validación deciden restauración.
  - Tope acumulado: 50 intentos; swap: mirar RAM, procesos y PSI primero.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- Recordatorios offline: pista guía «¿qué del sistema programa eventos sin red?», nunca dar la API directamente.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - Umbral 2× solo por tamaño puede dar falsos positivos; combinar siempre con detector AST de duplicados antes de restaurar.
  - Disco 84 % + *swap* lleno + batería 37 °C es prioridad máxima sobre nuevas reglas: limpiar temporales y cuarentenas viejas primero.
  - «Hecha» debe derivarse de la prueba del paso, no de marcas manuales, para que la restauración automática sea confiable.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Regla propuesta: marcar «hecha» solo con prueba válida; alarma por tamaño relativo (>2x aprobado) + detector de duplicados.
  - Recordatorios locales: partir de hora+texto en archivo; el disparador es el paso difícil.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - 14/12 12:00: restauración por archivo inflado (>2x aprobado o funciones repetidas) aplicada y probada con 3 casos; sin revertir.
  - «Doble de tamaño» = alarma, duplicados = bloqueo; tope propuesto: ~100 intentos acumulados por paso.
  - Swap casi lleno: identificar consumidor primero, reposo a 1 hilo con histéresis; disco 84 % limita respaldos.
