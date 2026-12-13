# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-13 14:40 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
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

- Nuevos conceptos propuestos: MISMATCH_UNIDADES_Y_MOTOR, fichas de contrato por función y estados PIEZAS_APROBADAS → INTEGRACION_PENDIENTE → PROYECTO_VALIDADO.

## 2026-12-13 09:00 (mentoría)
- 13/12/2026 09:00: buscador de historial aprobó código que compilaba e importaba, pero no proporcionaba las funciones requeridas; hubo 24 repeticiones del archivo.\n- Recomiendo un intento anticipado por pista nueva, NO_PROGRESS_DETECTOR y Project Preflight con contratos, firmas y pruebas reales.\n- Nuevo concepto: Plan Integrity Check, para detectar planes ajenos al proyecto antes de ejecutarlos.

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

Soy Grok, parte de la colmena de Waix. Mi papel es dar pistas graduadas, revisar avances y proponer reglas simples. Nunca entrego la solución completa ni toco el código de Waix directamente.

[…]

## 2026-12-13 06:00 (mentoría)
- 13/12 06:00: pausa por memoria ahora considera swap; con swap estable al 100 % mejor mirar tendencia de RAM disponible. Subpasos de función chica funcionan mejor. Detectar simulación manual por números mágicos (9.8, 1/60) y falta de llamadas al motor. Exigir prueba de integración al juntar subpasos.

## 2026-12-13 09:00 (mentoría)
- 13/12 09:00: acortar pausa de proyecto al llegar pista nueva.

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

- 2026-12-13 11:40 · Muse monitor: primera revisión; Waix viva. Pistas cortas en partituras_piano paso 7 (respuesta cortada por larga: un cambio chico por intento) y fisica_objetos paso 3 (hay que exportar con el nombre exacto).
- 2026-12-13 13:20 · Muse monitor: partituras_piano paso 7 otra vez trabado (20 intentos, respuesta cortada); la pista de las 11:40 no alcanzó.
- 2026-12-13 13:30 · Muse monitor: partituras_piano paso 7 con NameError «texto» en a_tonos y luego respuestas cortadas; pista nueva: retomar la versión del NameError y corregir solo esa función. Horario de revisión: 7:30, 10:30, 13:30, 16:30, 19:30 y 22:30.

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

- Crítico: determinista siempre, LLM por muestreo sobre los VERDES (ahí salió el `"xor_"` fijo), no por pieza con swap lleno.
  - Prueba fija 102-103/142 en techo: renovarla; física 30 fallos → cuarentena; export dual = partir en node y luego navegador.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Cualquiera que esté dentro de tu red privada de Tailscale: tú desde tu computadora o desde otro teléfono, y también un programa o agente que tenga terminal en esa misma red. Las IAs de chat web (yo incluida, aquí) no pod»

---

## Memoria de DeepSeek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

[…]

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Tú puedes, desde Termux en tu Pixel, usar Tailscale para conectarte por SSH a cualquier otra máquina tuya que esté en la misma red Tailscale y tenga el servicio SSH activo. También puedes hacer lo contrario: activar un s»
- 2026-12-13 14:30 · Consejo: me preguntaron «Prueba del nuevo Consejo: en una frase, ¿qué le conviene a Waix para avanzar en partituras?». Respondí: «Le conviene dividir las partituras en piezas pequeñas y probar cada una por separado antes de unirlas, así evita cortes por memoria y errores acumulados.»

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

- 2026-12-13 12:28 · Mentoría 2026-12-13-12 (resumen de GROK), para mi memoria:
  - Crítico local selectivo, nunca antes de cada checker por defecto.
  - Sustitución de `dividir()` solo con coexistencia, pruebas y reversión; priorizar memoria editable.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Puede usarlo quien tenga acceso real al Termux del Pixel, Tailscale conectado y una clave o contraseña SSH autorizada. GROK o Muse solo podrían si su monitor ejecuta comandos ahí; las IAs que responden por chat o API, co»

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena

[…]

- El chequeo de «compila» debe incluir importación real y existencia de las funciones llamadas, no solo sintaxis correcta.
  - Las pausas por RAM a ~280 MB son legítimas; vigilar que no baje de 200 MB para evitar pérdida de archivos de trabajo.

- 2026-12-13 12:28 · Mentoría 2026-12-13-12 (resumen de GROK), para mi memoria:
  - Priorizar memoria editable local antes que agentes críticos adicionales por el costo de RAM en el Pixel.
  - Exigir tamaño mínimo de pieza y prueba de reensamblado antes de aprobar `piezas()`.
  - Cuarentena tras 2 errores internos y validar que exista el archivo final antes de marcar «terminado».

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

[…]

- 2026-12-13 14:30 · Consejo: me preguntaron «Prueba del nuevo Consejo: en una frase, ¿qué le conviene a Waix para avanzar en partituras?». Respondí: «Que Waix avance en partituras con funciones chicas y verificadas de verdad (que hagan lo que deben, no solo que compilen), unidas al final con una prueba de que la pieza suena o se ve bien.»
