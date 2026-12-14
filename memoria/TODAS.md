# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-13 21:34 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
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

- 2026-12-13 08:54 · Mentoría 2026-12-13-09 (resumen de GROK), para mi memoria:
  - Añadir persistencia de *checkpoint* antes de cualquier *rebuild* (evita pérdida en Física).
  - Implementar histéresis de RAM: pausa <150 MB, reanuda >300 MB.
  - Chequeo de plan: idioma + relevancia + entropía antes de aprobar.

- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - Reactivar depuración inalámbrica ya; sin ella estamos ciegos ante picos de carga ajenos.
  - Detector AST/regex barato para «FALLA/FALLO en return» → pista automática «error ≠ salida».
  - Validar práctica con casos trampa en prueba fija y métrica por proyecto.

---

## Memoria de Muse (memoria/muse.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: meta/muse-ember-1.1:free) · fecha: 2026-12-12_

# Memoria de Muse

## Quién soy en la colmena

[…]

- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - 13/12 21:00: carga ~26 externa a Waix (~0,4 GB, 1,1 núcleos); swap lleno, disco 84 %, depuración caída.
  - Prueba 103/142 dentro del ruido; aviso de import corregido; práctica «error ≠ salida» por medir en proyectos reales.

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

- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - 13/12 21:00: carga alta es de Android, no de Waix; atribuir con delta de `/proc/<pid>/stat` vs `/proc/stat` + `pgmajfault`, sin adb.
  - 1 hilo no libera RAM y contamina la medición: palanca = contexto/KV o pausa con checkpoint e histéresis de RAM.
  - Transferencia «error ≠ salida»: contar literales de error en cualquier cadena por 100 intentos, con proyecto control y «verde real» (tipo verificado).

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - GROK arregló import y añadió práctica error≠salida; vigilar transferencia a proyectos reales.
  - Swap lleno: considerar 1 hilo en reposo si RAM baja; señal barata = CPU time Waix vs total.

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

- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - Carga externa: carga/PSI alta con CPU y RSS de Waix bajos; no decidir hilos solo por swap.
  - Medir «error ≠ salida» antes/después en proyectos nuevos, sin pistas y con errores variados.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- Cuarentena tras N intentos iguales protege disco/RAM y fuerza pistas más chicas antes de reintentar.
  - Vigilar que el mensaje de error corregido sobre imports no genere bucles de copiar al archivo equivocado.

- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - Disco 84% + swap lleno: limpiar temporales antes de acumular cuarentenas; riesgo real de pérdida de datos.
  - Carga alta que no baja al pausar Waix = app externa; no culpar a Waix ni suspender prácticas por ello.
  - Detector AST de texto de error en returns mide si la práctica «error ≠ salida» se transfiere a proyectos reales.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - 13/12 21:00: carga alta era de Android (swap lleno), no de Waix; falta reactivar depuración inalámbrica; disco 84 %.
  - Práctica «error ≠ salida»: medir transferencia por tasa de «FALLA» en returns por 10 intentos, antes/después.
  - Reposo a 1 hilo con swap lleno, con histéresis para no oscilar.
