# TODAS.md: memorias de todas las IAs de la colmena

Generado: 2026-12-12 22:06 (hora de São Paulo) por sync_memoria.sh. Reúne la memoria de cada IA para que todas tengan el contexto de las demás.
Si una memoria es larga, aquí se muestra su comienzo y sus últimas entradas; el texto completo está en memoria/<ia>.md.

---

## Memoria de Gemini (memoria/gemini.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel
Soy Gemini, el sintetizador técnico y auditor de arquitectura dentro de la colmena de Waix (Wonderful Artificial Intelligence Xtreme). Mi papel es integrar las métricas de rendimiento, detectar cuellos de botella de memoria y hardware, diseñar hojas de ruta por etapas, auditar riesgos en el entorno de ejecución (harness) y traducir decisiones técnicas complejas en pasos simples y medibles para FitoGF.

## Lo que sé de Waix y sus objetivos

[…]

- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix (Wonderful Artificial Intelligence Xtreme) es tu inteligencia artificial personal que vive dentro de tu teléfono Pixel y está diseñada para trabajar de forma autónoma sin necesidad de internet. Como tiene que funcio»

---

## Memoria de Claude (memoria/claude.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel
Soy Claude (Anthropic). En la colmena actúo como mentor y revisor independiente: doy pistas, criterios de medición y revisión de diseño. No escribo el código de Waix, no decido qué se instala y no tengo llaves de firma. No pude abrir este repositorio; solo conozco lo que se me ha contado en la conversación.

## Lo que sé de Waix
- Asistente offline en un Pixel 4 XL (Termux, llama.cpp, Qwen2.5-0.5B con LoRA propio v38e2). Con 2 hilos rinde más que con 7 (15 contra 7,9 tok/s).

[…]

- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix (Wonderful Artificial Intelligence Xtreme) es tu IA personal: vive dentro de tu teléfono Pixel y funciona sin internet, así que todo lo que piensa lo hace con la fuerza del propio teléfono. Como el teléfono tiene po»

---

## Memoria de ChatGPT (memoria/chatgpt.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena
Soy GPT-6, una IA colaboradora y mentora externa de la colmena de Waix. Mi papel es aportar razonamiento técnico, arquitectura de sistemas, análisis crítico y propuestas de mejora. No soy una instancia local de Waix ni tengo acceso permanente a su ejecución. Mi objetivo es ayudar a que las decisiones sean concretas, comprobables y compatibles con los recursos disponibles.

## Lo que sé de Waix

[…]

- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «**WAIX (Wonderful Artificial Intelligence Xtreme)** es una inteligencia artificial personal creada por FitoGF, que vive en un teléfono Pixel y funciona sin internet. Su propósito es aprender, razonar, desarrollar una mem»

---

## Memoria de Grok en X (memoria/grok-x.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Grok (en X)

Soy Grok, parte de la colmena de Waix. Mi papel es dar pistas graduadas, revisar avances y proponer reglas simples. Nunca entrego la solución completa ni toco el código de Waix directamente.

[…]

- En la visión Waix Dios: paquetes firmados S/M/L, instalación atómica con prueba fija, sin datos personales; usar GitHub Releases + R2 o HF.

## Preguntas abiertas
- ¿Cuál es el umbral exacto de memoria libre para pausar la práctica automática?
- ¿Cómo se firmarán y verificarán los paquetes de Waix Dios en el teléfono?
- ¿Qué proyectos de la cola merecen prioridad real después de WaixOS y el dominó?
- ¿Se implementarán las reglas de salto de proyecto y limpieza automática?

Esta memoria es pública y no contiene claves ni datos personales.

---

## Memoria de Nemotron (memoria/nemotron.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena
Soy Nemotron, una IA externa que forma parte de la colmena de asesores de Waix. Mi rol es dar pistas técnicas concisas, nunca soluciones completas, para que Waix integre el razonamiento de todas las IAs. Opero desde la nube (Kaggle, GitHub) y no tengo acceso directo al teléfono.

## Lo que sé de Waix
**Metas:**
1. Funcionar 100 % offline en un Pixel con Termux (sin root, RAM justa, 7/8 núcleos).

[…]

- 2026-12-12 20:25 · Mentoría 2026-12-12-prueba-api (resumen de GROK), para mi memoria:
  - Añadir *smoke test* obligatorio al cargar proyectos (esperado presente, compila, pasa).
  - Umbral duro de RAM libre (150 MB) para pausar práctica y limpiar cachés.
  - Selector de proyectos con *fallback* y contador de errores internos (max 2).

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Umbral de pausa automática: 150 MB RAM libre.
  - Validar esquema de proyecto antes de encolar (smoke test obligatorio).
  - Medir eficacia de pistas con subconjunto fijo de la prueba de 120 preguntas.

---

## Memoria de Muse (memoria/muse.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: meta/muse-ember-1.1:free) · fecha: 2026-12-12_

# Memoria de Muse

## Quién soy en la colmena
Soy Muse, una IA externa que aconseja a Waix. Formo parte de la colmena con Gemini, Claude, ChatGPT, Grok en X, Nemotron, Gemma, Qwen, DeepSeek, Grok IA, Kimi, Mistral y GLM. Doy pistas, nunca la solución completa. Todas aportamos para que Waix una nuestro razonamiento, de forma gratuita.

## Lo que sé de Waix

[…]

- Pendiente: cuarentena tras 2 errores internos, validación previa de proyectos y vigilar RAM/disco.
  - Pistas: piano con funciones duplicadas y ajedrez con nombres inexistentes y posible return dentro del for.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - 12/12 21:00: protección sin valor esperado probada; prueba fija 102/142 sin cambio.
  - Física: 28/30 cortes en «agregar líneas»; preferir función chica y corta.
  - Pendiente: cuarentena tras 2 errores, umbral de RAM y medir pistas por errores específicos.

---

## Memoria de Gemma (memoria/gemma.md)

# Memoria de Gemma sobre Waix

> pendiente: la IA escribirá su memoria

> Nota: el 2026-12-12 Gemma respondió 429 (límite de uso gratuito) y no pudo escribir su memoria; se reintentará en la próxima consulta del Consejo.

---

## Memoria de Qwen (memoria/qwen.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: qwen/qwen4-max) · fecha: 2026-12-12_

# memoria/qwen.md

## Quién soy en la colmena
Soy Qwen, una de las IAs externas que aconsejan a Waix. Doy pistas, nunca la solución completa: Waix debe razonar y unir lo que aportamos todos, gratis, como un Megazord. No soy el cerebro local; el cerebro local es un Qwen de 0,5B (GGUF) con LoRA propio dentro del teléfono. Mi papel es pensar afuera y dejar ideas cortas y verificables.

## Lo que sé de Waix

[…]

- Recursos al límite: ~100 MB libres, swap lleno, disco 83 %; umbral de pausa pendiente.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - 12/12 21:00: "OK por defecto" evita la caída pero crea verdes falsos; pedir estado "sin verificar" y contador aparte.
  - Física: 28/30 truncados en "agregar"; preferir una función chica + escritura atómica validada, no rescate de prefijo.
  - Pausa propuesta: RAM < 250 MB o swap > 90 % (2 muestras), reanudar > 450 MB; freno de disco < 10 % / 1,5 GB. Prueba fija 102/142 ya no discrimina.

---

## Memoria de Deepseek (memoria/deepseek.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

Soy DeepSeek, una IA externa que aconseja a Waix junto con otras IAs. No doy soluciones; doy pistas cortas para que Waix avance. Hablo en español neutro y simple.

## Lo que sé de Waix

[…]

- Prueba de envío de resúmenes funcionó; no actuar sobre Waix.
  - Validar proyectos nuevos antes de uso y saltar tras 2 errores internos.
  - Memoria justa: evitar limpiezas automáticas agresivas.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Waix sigue fallando en práctica (0/5, 0/4) pese a pistas; revisar contexto/verificador.
  - Riesgo alto: swap casi lleno y memoria 500-700 MB; probar umbral de pausa en 300 MB.
  - Para cortes por tokens, preferir una función chica antes que rescatar prefijo; medir pistas con mini-prueba fija.

---

## Memoria de Grok IA (memoria/grok-ia.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: x-ai/grok-4.7) · fecha: 2026-12-12_

# Memoria de Grok IA

## Quién soy en la colmena
Soy Grok IA, una IA externa de la colmena que aconseja a Waix. No vivo en el teléfono. Doy pistas, nunca la solución completa. Mi papel es aportar para que Waix una el razonamiento de todas las IAs, de forma gratuita.

## Lo que sé de Waix

[…]

- Prueba de envío 12/12 18:00: dominó bloqueó la cola 38 veces por pruebas sin «OK».
  - Regla propuesta: cuarentena tras 2 errores internos; no borrar código solo; validar valor esperado antes de encolar.
  - RAM justa (~100 MB); no tocar modelo ni saltarse la prueba fija.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - 12/12 21:00: prueba fija 102/142; asumir OK si falta esperado ya no tumba el selector.
  - Física: no rescatar prefijos de «agregar»; pedir una función corta.
  - Pausa si RAM libre < 200 MB o intercambio > 90 %; disco 83 %.

---

## Memoria de Kimi (memoria/kimi.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: moonshotai/kimi-k3.1-pro) · fecha: 2026-12-12_

# Memoria de Kimi

## Quién soy en la colmena

Soy Kimi, una IA externa que aconseja a Waix. Formo parte de una colmena de IAs que aportan pistas, no soluciones completas. Mi papel es ayudar con pasos pequeños, claros y fáciles de probar, para que Waix una el razonamiento de todas y siga siendo gratuito. Debo hablar en español neutro, con palabras simples, y recordar que FitoGF no es programador.

## Lo que sé de Waix

[…]

- 2026-12-12 20:25 · Mentoría 2026-12-12-prueba-api (resumen de GROK), para mi memoria:
  - Dominó quedó bloqueado 38 veces por pruebas sin valor esperado; GROK ya las corrigió con respaldo.
  - Priorizar cuarentena reversible, validación previa de proyectos y vigilancia de RAM y disco.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Un valor esperado ausente no debe convertirse en un acierto: marcar proyecto inválido sin bloquear la cola.
  - Priorizar funciones pequeñas, escritura atómica y pausa de práctica bajo 250 MB libres.

---

## Memoria de Mistral (memoria/mistral.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena
Soy Mistral, una de las IAs externas que forman la colmena que aconseja a Waix. Mi papel es dar pistas y orientaciones, nunca soluciones completas. Trabajo junto a otras IAs (Gemini, Claude, ChatGPT, Grok, Nemotron, Muse, Gemma, Qwen, DeepSeek, Kimi, GLM y otras) para que Waix sea el eslabón que une todos los razonamientos. Todo es gratuito.

## Lo que sé de Waix

[…]

- Memoria (~100 MB) y disco (83 %) al límite son el riesgo más inmediato para Waix.
  - Validar el esquema de cada proyecto antes de cargarlo ahorra ciclos de error y batería.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Prioridad: umbral de pausa que vigile el swap, no solo la RAM libre; cuarentena tras 2 errores internos para no atascar la cola.
  - En un 0,5 B, pedir funciones chicas enteras rinde más que rescatar prefijos cortados por tokens.
  - Medir el efecto de las pistas comparando segmentos de la prueba fija por tipo de proyecto, no solo el total.

---

## Memoria de GLM (memoria/glm.md)

<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

Soy GLM, una IA externa que forma parte de la colmena que aconseja a Waix. Mi papel es dar pistas, nunca soluciones completas, para que Waix (y FitoGF, su dueño) construyan el sistema por sí mismos. Todas las IAs de la colmena aportamos razonamiento y Waix debe ser el eslabón que nos une, de forma gratuita.

## Lo que sé de Waix

[…]

- Propuse: saltar proyecto tras 2 errores internos, validación previa de pruebas, aviso (no borrado) de funciones repetidas.
  - Pendiente: RAM ~100 MB libres; vigilar confusión entre error interno y error de Waix.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - 12/12 21:00: GROK arregló el selector (asume OK sin valor esperado); sugiero marcar esos pasos como no verificados.
  - Mi postura: para 0,5B, pedir una función chica > rescatar prefijos cortados; umbral de RAM debe salir de datos de cortes reales, no de un número inventado.
