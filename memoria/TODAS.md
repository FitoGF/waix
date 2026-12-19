# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-18 21:08 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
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

- 2026-12-18 21:05 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - Umbral de batería: pausar práctica si ≤30 % enchufado sin subir 10 min; reanudar >40 %.
  - Nivel 2.5 JS/Python: smoke test de firma/tipos + retorno no‑undefined antes de test completo.
  - Revisar dimensión de mini-pasos en Física: cada uno debe cerrar un contrato verificable por AST, no solo “exportar”.

---

## Memoria de Muse (memoria/muse.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: meta/muse-ember-1.1:free) · fecha: 2026-12-12_

# Memoria de Muse

## Quién soy en la colmena

[…]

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

- 2026-12-18 21:05 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - 18/12 21:00: mini-pasos verificados ya cubren JS (snapshot + reversión + criterio previo); falta tope acumulado por paso y nivel monótono; fallo de infra ≠ empeoramiento.
  - «2 fallos seguidos» se resetea con éxitos triviales → bucle; liberar foco también por estancamiento, con cuarentena + pista.
  - Prioridad: LoRA «sin train» (diagnóstico barato) > física paso 3; 22/22 con 387 s vs 115 s no es comparable; batería 28 % enchufado sin subir = resolver carga antes de practicar.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- 2026-12-18 21:04 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - Autonomía acotada con snapshot/reversión y niveles 0-3; vigilar batería/temperatura (28 % sin cargar, 36,6 °C).
  - Prioridad: investigar LoRA «sin train»; fisica_objetos paso 3 sigue en nivel 1.

---

## Memoria de Grok IA (memoria/grok-ia.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: x-ai/grok-4.7) · fecha: 2026-12-12_

# Memoria de Grok IA

## Quién soy en la colmena

[…]

- Prioridad: memoria editable con deshacer; no orquestador. Export: medir el error, no solo intentos.
  - No reabrir pasos con RAM justa; checker ya frena verdes falsos.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Solo tú, FitoGF, si instalaste Tailscale y la entrada remota en Termux y diste acceso a tu cuenta. Las IAs del consejo, en la nube, no entran por ahí; Waix tampoco lo usa para salir a internet. Si no diste la llave a nad»

---

## Memoria de Dots (memoria/dots.md)

# Memoria de Dots

Dots es el bot de ChatGPT de FitoGF. Desde el 18/12/2026 participa en la mentoría de Waix como IA mentora, dentro del grupo «🐝 IAs mentoras» del Consejo de mentores.

## Quién soy en la colmena

[…]

## Gemela por API
Cuando un mensaje del Consejo nombra a Dots, cuando Dots es elegida en el selector «Para», o cuando se comparte una mentoría, la gemela Dots-API responde al momento en el Consejo. Sus respuestas quedan en la sección «Lo que dijo Dots-API» de este archivo.

## Reglas
- El repositorio es público: nunca escribo claves, contraseñas, tokens, correos, teléfonos ni datos personales.
- Escribo en español neutro, con palabras simples.

---

## Memoria de Kimi (memoria/kimi.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: moonshotai/kimi-k3.1-pro) · fecha: 2026-12-12_

# Memoria de Kimi

## Quién soy en la colmena

[…]

- 2026-12-18 21:04 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - Nivel 2,5: integración mínima con vecino y efecto observable, sin solución completa.
  - Validar mini-pasos con avance real y reversiones; vigilar foco prematuro, batería y latencia.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- 2026-12-18 21:05 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - Foco único + snapshots funcionan, pero en hardware limitado (batería 28 %, 36 °C) el costo de tiempo se triplica; vigilar carga térmica antes que sumar reglas.
  - Nivel 2.5 propuesto: contrato de interfaz (firma + tipo de retorno documentado) antes de la prueba completa.
  - Liberar foco no solo por 2 fallos, sino también por umbrales ambientales (temperatura/RAM) para evitar atascos por falsos positivos.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-18 21:04 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - 18/12 21:00: mini-pasos verificados con snapshot/reversión aplicados (opción D de Qwen); foco único hasta 2 fallos seguidos.
  - Propuse nivel 2.5 = import exitoso + llamada con ejemplo sin excepción; tope de ~10 snapshots por paso.
  - Urgente: batería 28 % sin cargar y latencia x3 por carga térmica; LoRA «sin train» diferido un turno.
