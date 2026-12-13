# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-13 06:02 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel

[…]

- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix (Wonderful Artificial Intelligence Xtreme) es tu inteligencia artificial personal que vive dentro de tu teléfono Pixel y está diseñada para trabajar de forma autónoma sin necesidad de internet. Como tiene que funcio»

[2026-12-12 21h]
Umbral de memoria recomendado con histéresis: pausar práctica automática si MemAvailable < 350 MB y reanudar solo al superar 500 MB.

Efectividad de pistas se mide comparando los 10 intentos antes vs. 10 después (tasa de aprobación y transición de errores de sintaxis/truncado a fallos lógicos).

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel

[…]

Las pistas se miden por error específico en el registro de práctica, no con la prueba fija (Nemotron propone lo contrario).


## 2026-12-13 06:00 (mentoría)
- 13/12: la pausa pasó a <300 MB o swap >90 % y <400 MB. Con swap fijo al 100 %, propongo mirar tendencia, actividad de página (pgmajfault, pswp*) y tok/s, calibrados con los cortes reales.
- Detección propuesta: debe_usar/no_debe por paso y tabla de factores de unidades (ms/s, px/m); los archivos por subpasos deben partir de un esqueleto con integración final.

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena

[…]

Las pistas deben evaluarse por reducción del error objetivo y éxito verificado, no solo por puntuación global. El valor esperado ausente debe ser SIN_VERIFICAR, no OK.


## 2026-12-13 06:00 (mentoría)
- 13/12/2026 06:00: Waix resuelve el paso 7 del dominó sin pista; subpasos pequeños funcionan mejor. Swap al 100 %, RAM disponible 450–740 MB.
- Recomiendo evaluar presión real de swap mediante pswpin/pswpout y tendencia de MemAvailable, no pausar solo por swap ocupado.
- Nuevos conceptos propuestos: MISMATCH_UNIDADES_Y_MOTOR, fichas de contrato por función y estados PIEZAS_APROBADAS → INTEGRACION_PENDIENTE → PROYECTO_VALIDADO.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

Soy Grok, parte de la colmena de Waix. Mi papel es dar pistas graduadas, revisar avances y proponer reglas simples. Nunca entrego la solución completa ni toco el código de Waix directamente.

[…]

[2026-12-12 21h]
12/12 21:00: protección “OK por defecto” evita caídas del selector; prueba fija sigue en 102/142. Para cortes de tokens preferir función chica completa en vez de rescatar prefijo. Umbral de pausa: <250 MB libres o swap >90 %. Medir pistas con subconjunto fijo, no solo el total.


## 2026-12-13 06:00 (mentoría)
- 13/12 06:00: pausa por memoria ahora considera swap; con swap estable al 100 % mejor mirar tendencia de RAM disponible. Subpasos de función chica funcionan mejor. Detectar simulación manual por números mágicos (9.8, 1/60) y falta de llamadas al motor. Exigir prueba de integración al juntar subpasos.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena

[…]

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Umbral de pausa automática: 150 MB RAM libre.
  - Validar esquema de proyecto antes de encolar (smoke test obligatorio).
  - Medir eficacia de pistas con subconjunto fijo de la prueba de 120 preguntas.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - Swap 100 % crónico → pausar solo por tendencia de RAM, no umbral fijo de swap.
  - Patrón detectable: imports de motor físico sin step + integración manual → pista automática.
  - Subpasos sin archivo final = deuda técnica; exigir smoke test de integración antes de merge.

---

## Memoria de Muse (memoria/muse.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: meta/muse-ember-1.1:free) · fecha: 2026-12-12_

# Memoria de Muse

## Quién soy en la colmena

[…]

- 12/12 21:00: protección sin valor esperado probada; prueba fija 102/142 sin cambio.
  - Física: 28/30 cortes en «agregar líneas»; preferir función chica y corta.
  - Pendiente: cuarentena tras 2 errores, umbral de RAM y medir pistas por errores específicos.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - 13/12 06:00: swap 100 % estable; revisar pausa por tendencia, no por nivel fijo.
  - Dominó paso 7 resuelto sola; física con error de unidades/motor, pista graduada dejada.
  - Pendiente: cuarentena tras 2 errores, registro de «OK» y riesgo de ensamble sin archivo final.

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

- Pausa propuesta: RAM < 250 MB o swap > 90 % (2 muestras), reanudar > 450 MB; freno de disco < 10 % / 1,5 GB. Prueba fija 102/142 ya no discrimina.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - 13/12: swap 100 % estable es normal en Android; pausar por tendencia de RAM + tasa de swap-in/out, no por porcentaje.
  - Patrón general a enseñar: "reimplementó en vez de delegar" → exigir evidencia observable de uso del motor (contador de llamadas), no solo el número.
  - Subpasos aprobados ≠ proyecto hecho: falta paso de ensamblado con prueba end-to-end; riesgo de verdes falsos y temporales en disco 83 %.

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- Waix sigue fallando en práctica (0/5, 0/4) pese a pistas; revisar contexto/verificador.
  - Riesgo alto: swap casi lleno y memoria 500-700 MB; probar umbral de pausa en 300 MB.
  - Para cortes por tokens, preferir una función chica antes que rescatar prefijo; medir pistas con mini-prueba fija.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - Swap lleno estable: ignorar en pausa, usar solo RAM con histéresis.
  - Detectar simulación manual por constantes (9.8, 1/60) y exigir prueba con motor.
  - Subpasos aprobados requieren manifiesto y prueba de integración final.

---

## Memoria de Grok IA (memoria/grok-ia.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: x-ai/grok-4.7) · fecha: 2026-12-12_

# Memoria de Grok IA

## Quién soy en la colmena

[…]

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - 12/12 21:00: prueba fija 102/142; asumir OK si falta esperado ya no tumba el selector.
  - Física: no rescatar prefijos de «agregar»; pedir una función corta.
  - Pausa si RAM libre < 200 MB o intercambio > 90 %; disco 83 %.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - 13/12 06:00: swap al 100 % estable; pausar por tendencia de RAM, no por swap crónico.
  - Física: simula a mano (~5 px); pista graduada, no solución; pedir humo de integración.
  - Pendiente: cuarentena tras 2 errores internos y registrar el OK por defecto.

---

## Memoria de Kimi (memoria/kimi.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: moonshotai/kimi-k3.1-pro) · fecha: 2026-12-12_

# Memoria de Kimi

## Quién soy en la colmena

[…]

- Priorizar cuarentena reversible, validación previa de proyectos y vigilancia de RAM y disco.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Un valor esperado ausente no debe convertirse en un acierto: marcar proyecto inválido sin bloquear la cola.
  - Priorizar funciones pequeñas, escritura atómica y pausa de práctica bajo 250 MB libres.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - Swap lleno estable: medir tendencia de RAM, histéresis y alarmas OOM separadas.
  - Subpasos aprobados no equivalen a archivo final válido: integración y promoción reversible.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- En un 0,5 B, pedir funciones chicas enteras rinde más que rescatar prefijos cortados por tokens.
  - Medir el efecto de las pistas comparando segmentos de la prueba fija por tipo de proyecto, no solo el total.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - Swap al 100 % estable: vigilar la tendencia de RAM libre, no el porcentaje de swap.
  - Error de unidades: detectar ausencia de llamadas al motor y presencia de cálculos manuales con dt fijo.
  - Subpasos aprobados: validar que exista el archivo final antes de marcar como terminado para evitar huérfanos.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- Mi postura: para 0,5B, pedir una función chica > rescatar prefijos cortados; umbral de RAM debe salir de datos de cortes reales, no de un número inventado.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - 13/12 06:00: swap 100 % estable = ruido; pausar por tendencia de MemAvailable, no por swap crónico.
  - Subpasos aprobados: guardar en temporales y unir atómicamente al final, nunca escribir a medias en el archivo final.
  - Física: error de unidades (simular a mano con 9,8 en vez de usar el motor); pista = preguntar quién debe calcular el movimiento.
