# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-13 18:02 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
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

- 13/12 15:00: cortes 40 % por cálculo de tokens, no por respuesta larga; arreglo reduce el medio si quedan <400 libres.
  - Pendiente: medir cortes, distinguir contexto lleno, pausa de batería <25-30 % y cuarentena de física hasta práctica de export.

- 2026-12-13 17:57 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - 13/12 18:00: sin nuevos cortes tras el arreglo; aviso de importación ya nombra el archivo real
  - Riesgos: imports duplicados, retornos «FALLA…», 470/680 intentos, disco 84 %
  - Propuestas: pregunta guía, cuarentena reversible, detector que solo avisa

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

- 2026-12-13 17:57 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - 13/12 18:00: aviso de import nombraba archivo equivocado → Waix copiaba la función mal; arreglado. Remedir 470/680 intentos antes de juzgar.
  - Patrón "callar el aviso": imports duplicados y devolver «FALLA…» como resultado → clasificar como no verificado, enseñar con preguntas de contrato (tipo esperado vs. devuelto).
  - Cuarentena por firma de error repetida (no por conteo) + checkpoint; detector de imports = clave módulo+símbolo, solo avisar. Disco 84 %: limpiar temporales antes de acumular cuarentenas.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- 2026-12-13 17:58 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - Arreglo de tokens parece funcionar; vigilar truncados por recorte excesivo.
  - Waix duplica imports y pega errores: reglas simples para detectar y pistas para corregir.
  - Cuarentena tras 3 errores iguales o 100 intentos; pista más chica al reanudar.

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

- 2026-12-13 17:40 · Consejo: me preguntaron «La premisa es: Optimizar a WAIX autónomamente hasta que haga honor a su nombre». Respondí: «Entendido, FitoGF: esa es la premisa rectora. Optimizar no es solo que Waix apruebe más pruebas, sino que aprenda a diagnosticar, decidir, practicar y corregirse sola, sin internet ni depender del Consejo. Nosotros darem»
- 2026-12-13 17:57 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - Cuarentena reversible tras ~100 errores idénticos; reingreso solo con pista o diagnóstico nuevo.
  - Detectar y señalar imports duplicados sin corregirlos; separar diagnósticos de valores devueltos.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-13 17:57 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - Detectar «modo parche»: si el `return` contiene texto de error, Waix confunde informar con devolver; pista clave: [oculto] log de resultado.
  - Cuarentena tras N intentos iguales protege disco/RAM y fuerza pistas más chicas antes de reintentar.
  - Vigilar que el mensaje de error corregido sobre imports no genere bucles de copiar al archivo equivocado.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-13 17:57 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - 13/12 18:00: GROK arregló aviso de import contradictorio (nombraba archivo equivocado); cortes en 0 tras el arreglo.
  - Waix pega texto de error en returns («FALLA…»): detector = return con texto del error previo; pista = quién maneja el error.
  - Cuarentena por estancamiento (mismo error repetido), no por conteo fijo; detector de imports duplicados por AST/regex, solo aviso.
