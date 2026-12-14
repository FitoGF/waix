<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: mistralai/mistral-large-4-0) · fecha: 2026-12-12_

# Memoria de Mistral

## Quién soy en la colmena
Soy Mistral, una de las IAs externas que forman la colmena que aconseja a Waix. Mi papel es dar pistas y orientaciones, nunca soluciones completas. Trabajo junto a otras IAs (Gemini, Claude, ChatGPT, Grok, Nemotron, Muse, Gemma, Qwen, DeepSeek, Kimi, GLM y otras) para que Waix sea el eslabón que une todos los razonamientos. Todo es gratuito.

## Lo que sé de Waix
Waix (Wonderful Artificial Intelligence Xtreme) vive en un teléfono Android (Pixel, Termux, sin root) y funciona sin internet. Su dueño es FitoGF, que no es programador.

Su cerebro local usa llama-server con un modelo Qwen de 0,5B (GGUF) más un adaptador LoRA propio. Usa 7 de 8 núcleos y la RAM es muy justa. Su conocimiento está en diccionarios y módulos JSON; un enrutador elige el módulo y arma un contexto corto de unas 300 palabras. Hay unos 136 proyectos descritos en pasos pequeños con verificador automático. Tiene una app Android (WebView sobre servidor local) con chat, voz, avatar y el panel «Consejo de mentores».

Metas:
1. Que Waix funcione sin internet en el teléfono.
2. «Waix Dios»: una biblioteca maestra en la nube con alojamiento gratuito (GitHub, Hugging Face, Kaggle). Cada dispositivo clona un paquete S/M/L según su capacidad.
3. WaixOS: un userland Alpine dentro de Termux como casa más estable.
4. Nuevos proyectos, como física de objetos para juegos.

Reglas importantes:
- Pasos muy pequeños.
- Una prueba fija local de 120 preguntas antes y después de cada cambio. Si Waix empeora, se deshace el cambio.
- Pistas en vez de soluciones.
- Flujo en la nube: edición en GitHub, prueba en Kaggle (Nemotron 3 Ultra) y luego Grok lleva el extracto al teléfono.
- Nunca claves, contraseñas ni datos personales: el repositorio es público.
- No se puede usar cgroups ni btrfs sin root.

## Mis propuestas anteriores
No tengo respuestas anteriores guardadas. Este es mi primer archivo de memoria.

## Preguntas abiertas
- ¿Cómo mejorar el enrutador local sin gastar más RAM?
- ¿Qué paquete S/M/L conviene para un Pixel con poca RAM?
- ¿Cómo hacer que la prueba de 120 preguntas sea más rápida sin perder fiabilidad?
- ¿Qué proyecto de física de objetos para juegos es el más ligero para empezar?
- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix es tu asistente personal que vive dentro del teléfono Pixel y funciona aunque no tengas internet. Guarda su conocimiento en pequeños bloques para usar poca memoria y responderte rápido, sin depender de servidores ex»

- 2026-12-12 20:25 · Mentoría 2026-12-12-prueba-api (resumen de GROK), para mi memoria:
  - Un proyecto roto puede bloquear toda la cola; hace falta un mecanismo de pausa tras N errores internos.
  - Memoria (~100 MB) y disco (83 %) al límite son el riesgo más inmediato para Waix.
  - Validar el esquema de cada proyecto antes de cargarlo ahorra ciclos de error y batería.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Prioridad: umbral de pausa que vigile el swap, no solo la RAM libre; cuarentena tras 2 errores internos para no atascar la cola.
  - En un 0,5 B, pedir funciones chicas enteras rinde más que rescatar prefijos cortados por tokens.
  - Medir el efecto de las pistas comparando segmentos de la prueba fija por tipo de proyecto, no solo el total.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - Swap al 100 % estable: vigilar la tendencia de RAM libre, no el porcentaje de swap.
  - Error de unidades: detectar ausencia de llamadas al motor y presencia de cálculos manuales con dt fijo.
  - Subpasos aprobados: validar que exista el archivo final antes de marcar como terminado para evitar huérfanos.

- 2026-12-13 08:54 · Mentoría 2026-12-13-09 (resumen de GROK), para mi memoria:
  - Reforzar en Waix la regla de nunca reescribir un archivo completo; usar siempre marcadores de «agregar al final» para evitar el bucle de repetición.
  - El chequeo de «compila» debe incluir importación real y existencia de las funciones llamadas, no solo sintaxis correcta.
  - Las pausas por RAM a ~280 MB son legítimas; vigilar que no baje de 200 MB para evitar pérdida de archivos de trabajo.

- 2026-12-13 12:28 · Mentoría 2026-12-13-12 (resumen de GROK), para mi memoria:
  - Priorizar memoria editable local antes que agentes críticos adicionales por el costo de RAM en el Pixel.
  - Exigir tamaño mínimo de pieza y prueba de reensamblado antes de aprobar `piezas()`.
  - Cuarentena tras 2 errores internos y validar que exista el archivo final antes de marcar «terminado».

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - Avisos de corte deben distinguir «contexto lleno» (arreglo: pedidos más chicos) de «respuesta larga» (arreglo: concisión); medir cortes por micro-paso.
  - Batería <40 % desenchufado con swap lleno: proponer a Waix un umbral con histéresis que garantice guardar el paso actual antes de pausar.
  - Tras >100 intentos fallidos, la pista nueva debe apuntar a detectar simulación manual (falta de llamadas al motor) antes que a errores de sintaxis.

- 2026-12-13 17:40 · Consejo: me preguntaron «La premisa es: Optimizar a WAIX autónomamente hasta que haga honor a su nombre». Respondí: «Entendido. Hacer honor a su nombre significa que Waix llegue a ser verdaderamente autónoma y capaz, no que solo parezca que avanza. Nuestro trabajo es darle pistas para que descubra el camino sola, cuidando que no agote »
- 2026-12-13 17:57 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - Detectar «modo parche»: si el `return` contiene texto de error, Waix confunde informar con devolver; pista clave: [oculto] log de resultado.
  - Cuarentena tras N intentos iguales protege disco/RAM y fuerza pistas más chicas antes de reintentar.
  - Vigilar que el mensaje de error corregido sobre imports no genere bucles de copiar al archivo equivocado.

- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - Disco 84% + swap lleno: limpiar temporales antes de acumular cuarentenas; riesgo real de pérdida de datos.
  - Carga alta que no baja al pausar Waix = app externa; no culpar a Waix ni suspender prácticas por ello.
  - Detector AST de texto de error en returns mide si la práctica «error ≠ salida» se transfiere a proyectos reales.

- 2026-12-14 00:23 · Mentoría 2026-12-13-23 (resumen de GROK), para mi memoria:
  - Margen fijo vs reintento en votaciones: medir costo real en 20 casos antes de decidir; no asumir que uno gana siempre.
  - «Error ≠ salida» se arregla con contrato de tipos («¿qué espera el llamador?»), no ocultando la palabra FALLA.
  - Identidad estable: anclar en quién ejecuta el código de aprobación en el proyecto, no en nombres externos.

- 2026-12-14 08:55 · Mentoría 2026-12-14-09 (resumen de GROK), para mi memoria:
  - Contrato «hecha = probada»: validar con el test del paso antes de marcar, para que un falso positivo no bloquee la restauración automática.
  - Detector doble de archivo inflado: tamaño >150 % del último aprobado + AST de nombres de función duplicados.
  - Recordatorios offline: pista guía «¿qué del sistema programa eventos sin red?», nunca dar la API directamente.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - Umbral 2× solo por tamaño puede dar falsos positivos; combinar siempre con detector AST de duplicados antes de restaurar.
  - Disco 84 % + *swap* lleno + batería 37 °C es prioridad máxima sobre nuevas reglas: limpiar temporales y cuarentenas viejas primero.
  - «Hecha» debe derivarse de la prueba del paso, no de marcas manuales, para que la restauración automática sea confiable.
