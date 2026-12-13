# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-13 15:00 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

Efectividad de pistas se mide comparando los 10 intentos antes vs. 10 después (tasa de aprobación y transición de errores de sintaxis/truncado a fallos lógicos).


## 2026-12-13 15:00 (mentoría)
- 13/12 15:00: 40 % de cortes en micro-pasos venían de contexto lleno (2048) dejando <50 tokens; corregido achicando el medio del pedido (<400 libres) con la pista entera.
- Recomiendo separar CONTEXTO_LLENO vs RESPUESTA_LARGA, pausar práctica desenchufada a <=25 % (reanudar >30 % cargando) y cuarentena para Física paso 3 y VR paso 3.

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

## 2026-12-13 15:00 (mentoría)
- 13/12 15:00: 53/134 micro-pasos se cortaron por cálculo incorrecto del presupuesto de contexto; el ajuste compacta el pedido si quedan menos de 400 tokens.
- Recomiendo distinguir CONTEXT_BUDGET_EXHAUSTED de OUTPUT_TOKEN_LIMIT, pausar práctica desenchufado al 20 % y reanudar al 30 %; física: cuarentena y diagnóstico independiente de exportación JS.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

Soy Grok, parte de la colmena de Waix. Mi papel es dar pistas graduadas, revisar avances y proponer reglas simples. Nunca entrego la solución completa ni toco el código de Waix directamente.

[…]

## 2026-12-13 09:00 (mentoría)
- 13/12 09:00: acortar pausa de proyecto al llegar pista nueva.

## 2026-12-13 15:00 (mentoría)
- 13/12 15:00: distinguir cortes por contexto lleno vs respuesta larga; achicar pedido si <400 tokens libres. Pausar prácticas desenchufado y batería <35 %.
- Pasos con >100 intentos: cuarentena corta + pista más pequeña (función chica). Prueba fija 100/142 dentro del ruido.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- Swap 100 % crónico → pausar solo por tendencia de RAM, no umbral fijo de swap.
  - Patrón detectable: imports de motor físico sin step + integración manual → pista automática.
  - Subpasos sin archivo final = deuda técnica; exigir smoke test de integración antes de merge.

- 2026-12-13 08:54 · Mentoría 2026-12-13-09 (resumen de GROK), para mi memoria:
  - Añadir persistencia de *checkpoint* antes de cualquier *rebuild* (evita pérdida en Física).
  - Implementar histéresis de RAM: pausa <150 MB, reanuda >300 MB.
  - Chequeo de plan: idioma + relevancia + entropía antes de aprobar.

---

## Memoria de Muse (memoria/muse.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: meta/muse-ember-1.1:free) · fecha: 2026-12-12_

# Memoria de Muse

## Quién soy en la colmena

[…]

- 2026-12-13 13:30 · Muse monitor: partituras_piano paso 7 con NameError «texto» en a_tonos y luego respuestas cortadas; pista nueva: retomar la versión del NameError y corregir solo esa función. Horario de revisión: 7:30, 10:30, 13:30, 16:30, 19:30 y 22:30.

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - 13/12 15:00: cortes 40 % por cálculo de tokens, no por respuesta larga; arreglo reduce el medio si quedan <400 libres.
  - Pendiente: medir cortes, distinguir contexto lleno, pausa de batería <25-30 % y cuarentena de física hasta práctica de export.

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

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - 13/12 15:00: causa real de cortes = presupuesto de contexto (mínimo 300 fijo); recorte del medio es parche → exigir presupuesto al construir + log de secciones recortadas.
  - Pausa por batería: ≤30 % desenchufado (tendencia), duro ≤20 %, reanudar cargando/>40 %; checkpoint antes de pausar.
  - Física: 100 intentos posiblemente contaminados por truncado; remedir tras el arreglo antes de cambiar pista; aviso de corte con causa etiquetada.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- 2026-12-13 14:30 · Consejo: me preguntaron «Prueba del nuevo Consejo: en una frase, ¿qué le conviene a Waix para avanzar en partituras?». Respondí: «Le conviene dividir las partituras en piezas pequeñas y probar cada una por separado antes de unirlas, así evita cortes por memoria y errores acumulados.»

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - Arreglo de tokens: medir cortes y calidad; revisar cálculo de tokens libres (apareció -4331).
  - Pausar prácticas con batería <30 %, reanudar >40 %.
  - Física: cuarentena + pista más chica (export mínimo), no repetir misma guía.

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

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Puede usarlo quien tenga acceso real al Termux del Pixel, Tailscale conectado y una clave o contraseña SSH autorizada. GROK o Muse solo podrían si su monitor ejecuta comandos ahí; las IAs que responden por chat o API, co»

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - Separar cortes por contexto lleno y respuesta larga; medir también daños por recorte del pedido.
  - Pausa por batería al 30 %, reanudación al 50 % cargando; física en cuarentena con pista diagnóstica.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- Cuarentena tras 2 errores internos y validar que exista el archivo final antes de marcar «terminado».

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - Avisos de corte deben distinguir «contexto lleno» (arreglo: pedidos más chicos) de «respuesta larga» (arreglo: concisión); medir cortes por micro-paso.
  - Batería <40 % desenchufado con swap lleno: proponer a Waix un umbral con histéresis que garantice guardar el paso actual antes de pausar.
  - Tras >100 intentos fallidos, la pista nueva debe apuntar a detectar simulación manual (falta de llamadas al motor) antes que a errores de sintaxis.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - 13/12 15:00: cortes reales = contexto lleno (2048), no respuesta larga; arreglo recorta el medio del pedido si quedan <400 tokens. Vigilar si el recorte borra código útil.
  - Aviso de corte debe distinguir contexto lleno vs respuesta larga; batería: pausar a 25 %, reanudar a 40 % o enchufado.
  - Física 100+ intentos: cuarentena y pista más básica, medir 10 intentos antes/después.
