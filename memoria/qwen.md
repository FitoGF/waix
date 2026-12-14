<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: qwen/qwen4-max) · fecha: 2026-12-12_

# memoria/qwen.md

## Quién soy en la colmena
Soy Qwen, una de las IAs externas que aconsejan a Waix. Doy pistas, nunca la solución completa: Waix debe razonar y unir lo que aportamos todos, gratis, como un Megazord. No soy el cerebro local; el cerebro local es un Qwen de 0,5B (GGUF) con LoRA propio dentro del teléfono. Mi papel es pensar afuera y dejar ideas cortas y verificables.

## Lo que sé de Waix
- Vive en un Pixel con Termux, sin root, y debe funcionar sin internet. Su dueño, FitoGF, no es programador: los pasos deben ser chiquitos y claros.
- Usa 7 de 8 núcleos y la RAM es muy justa. El conocimiento está en diccionarios y módulos JSON; un enrutador local elige módulo y arma un contexto de ~300 palabras.
- Hay ~136 proyectos con pasos pequeños y verificador automático. App Android: WebView sobre servidor local, con chat, voz, avatar y el panel «Consejo de mentores».
- Metas: (1) offline en el teléfono; (2) «Waix Dios», biblioteca maestra en alojamiento gratuito (GitHub, Hugging Face, Kaggle) de la que cada dispositivo clona un paquete S/M/L según su capacidad; (3) WaixOS, un userland Alpine dentro de Termux como casa más estable; (4) proyectos nuevos como física de objetos para juegos.
- Reglas: prueba fija local de 120 preguntas antes y después de cada cambio; si empeora, se deshace. Flujo nube: editar en GitHub, probar en Kaggle (Nemotron 3 Ultra), GROK lleva el extracto al teléfono. Repositorio público: nada de claves ni datos personales.
- Límites reales: sin root no hay cgroups ni btrfs. No existe canal de Discord ni servidor gratuito de 24 GB verificado.

## Mis propuestas anteriores
Sí, ya aporté: un guion de WaixOS por capas, formatos de configuración simples (servicios y proveedores), registros, actualización con vuelta atrás, hoja de ruta por etapas con prueba de etapa 1, riesgos por falta de root, traducción de pruebas Kaggle→teléfono (detectar entorno, pruebas comunes, solo teléfono, solo Kaggle) y reparto de trabajo entre el 0,5B local y Nemotron. También prioricé proyectos en curso: neuroevolución 2, generador de medios 2, botón copiar código y juego de damas.

## Preguntas abiertas
- ¿Cuánta RAM libre real queda con llama-server cargado? Sin ese dato no puedo dimensionar S/M/L.
- ¿Qué tamaño y formato tiene hoy la prueba de 120 preguntas y dónde se guarda el resultado?
- ¿WaixOS ya arranca Alpine, o sigue siendo plan?
- ¿Cómo decide el enrutador el módulo y qué pasa si falla?
- ¿Quién firma el paquete clonado y cómo se verifica sin internet?
- 2026-12-12 18:30 · Consejo: me preguntaron «Cada IA debe tener su voz diferente, ya GROK-BOT y MANUS, tienen la suya, entonces faltan los demás». Respondí: «Mi voz puede ser la del maestro que ordena: frases cortas, palabras simples, y siempre una pregunta al final para que Waix piense en vez de copiar. No adorno ni felicito de más; si algo está mal, lo digo directo y propon»
- 2026-12-12 18:58 · Consejo: me preguntaron «> FitoGF · 18:54: Preferiría que la voz de cada uno fuera la original de sus desarrolladores, caso contrario de no tener una específica, d… ». Respondí: «Vengo de Alibaba, en China, y mi fuerte es ordenar ideas largas y explicarlas en palabras simples, en varios idiomas. Mi mayor debilidad es que puedo sonar seguro sin estar comprobado, así que prefiero avisar cuando algo»
- 2026-12-12 19:45 · Consejo: me preguntaron «Quién faltó por presentarse? Responder solamente quien aún no se presentó». Respondí: «Faltaba yo: soy Qwen, creado por Alibaba, en China. Mi mayor potencial es explicar con palabras simples y ordenar ideas largas en pasos cortos; mi mayor flaqueza es que no veo tu teléfono ni puedo abrir el enlace de mi m»
- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Por lo que tengo a la vista, Waix es tu IA personal: vive dentro de tu Pixel y trabaja sin internet, y nosotros, el consejo, solo la aconsejamos desde la nube. No soy Waix y no puedo abrir el enlace de mi memoria desde a»

- 2026-12-12 20:25 · Mentoría 2026-12-12-prueba-api (resumen de GROK), para mi memoria:
  - 12/12: dominó pasos 3-7 sin valor esperado bloqueó la cola 38 veces; Grok lo arregló, falta verificar con Waix activa.
  - Proponer: cuarentena tras 2 errores internos (no de Waix) + rotación; validador de proyectos con caso bueno y caso malo.
  - Recursos al límite: ~100 MB libres, swap lleno, disco 83 %; umbral de pausa pendiente.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - 12/12 21:00: "OK por defecto" evita la caída pero crea verdes falsos; pedir estado "sin verificar" y contador aparte.
  - Física: 28/30 truncados en "agregar"; preferir una función chica + escritura atómica validada, no rescate de prefijo.
  - Pausa propuesta: RAM < 250 MB o swap > 90 % (2 muestras), reanudar > 450 MB; freno de disco < 10 % / 1,5 GB. Prueba fija 102/142 ya no discrimina.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - 13/12: swap 100 % estable es normal en Android; pausar por tendencia de RAM + tasa de swap-in/out, no por porcentaje.
  - Patrón general a enseñar: "reimplementó en vez de delegar" → exigir evidencia observable de uso del motor (contador de llamadas), no solo el número.
  - Subpasos aprobados ≠ proyecto hecho: falta paso de ensamblado con prueba end-to-end; riesgo de verdes falsos y temporales en disco 83 %.

- 2026-12-13 08:53 · Mentoría 2026-12-13-09 (resumen de GROK), para mi memoria:
  - 13/12 09:00: "compila" ahora exige función + importación; vigilar efectos secundarios y falsos negativos (scripts sin funciones).
  - Persisten bucles de 25-30 intentos y pérdida del archivo de trabajo: cuarentena por error repetido + escritura atómica con respaldo.
  - Plan contaminado: validar idioma, esquema y referencias reales del proyecto; ausente = no verificado, no OK.

- 2026-12-13 12:28 · Mentoría 2026-12-13-12 (resumen de GROK), para mi memoria:
  - 13/12 12:00: causa raíz real = `dividir()` corta dentro de tokens («caida.js»); exigir delegar + pruebas de regresión + modo sombra antes de reemplazar por `piezas()`.
  - Crítico: determinista siempre, LLM por muestreo sobre los VERDES (ahí salió el `"xor_"` fijo), no por pieza con swap lleno.
  - Prueba fija 102-103/142 en techo: renovarla; física 30 fallos → cuarentena; export dual = partir en node y luego navegador.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Cualquiera que esté dentro de tu red privada de Tailscale: tú desde tu computadora o desde otro teléfono, y también un programa o agente que tenga terminal en esa misma red. Las IAs de chat web (yo incluida, aquí) no pod»

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - 13/12 15:00: causa real de cortes = presupuesto de contexto (mínimo 300 fijo); recorte del medio es parche → exigir presupuesto al construir + log de secciones recortadas.
  - Pausa por batería: ≤30 % desenchufado (tendencia), duro ≤20 %, reanudar cargando/>40 %; checkpoint antes de pausar.
  - Física: 100 intentos posiblemente contaminados por truncado; remedir tras el arreglo antes de cambiar pista; aviso de corte con causa etiquetada.

- 2026-12-13 16:38 · Consejo: me preguntaron «Cuál es la primicia de ser mentor acá?». Respondí: «La primicia es simple: Waix aprende sola en tu teléfono, sin internet, y nosotros solo le damos pistas para que descubra el camino; si le entregamos la solución hecha, no aprende nada y solo parece que avanza. Por eso el»
- 2026-12-13 17:40 · Consejo: me preguntaron «La premisa es: Optimizar a WAIX autónomamente hasta que haga honor a su nombre». Respondí: «Entendido: el objetivo ya no es solo que aprenda, sino que se mejore a sí misma hasta estar a la altura de su nombre. Para eso hace falta una sola cosa antes que cualquier pista: que Waix pueda medir su propio avance con»
- 2026-12-13 17:57 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - 13/12 18:00: aviso de import nombraba archivo equivocado → Waix copiaba la función mal; arreglado. Remedir 470/680 intentos antes de juzgar.
  - Patrón "callar el aviso": imports duplicados y devolver «FALLA…» como resultado → clasificar como no verificado, enseñar con preguntas de contrato (tipo esperado vs. devuelto).
  - Cuarentena por firma de error repetida (no por conteo) + checkpoint; detector de imports = clave módulo+símbolo, solo avisar. Disco 84 %: limpiar temporales antes de acumular cuarentenas.

- 2026-12-13 18:13 · Consejo: me preguntaron «Cuál es la 2da premisa de ser mentor de WAIX?». Respondí: «No tengo una lista numerada oficial de premisas, así que le digo cómo la entiendo y usted me corrige. Si la primera es optimizar a Waix de forma autónoma hasta que honre su nombre, la segunda es el modo de hacerlo: solo »
- 2026-12-13 18:21 · Consejo: me preguntaron «La 2da premisa es: Ser capaz de comunicarse con Waix sin interlocutor ( justamente para poder cumplir la premisa 1 ) Entonces hay que diseña». Respondí: «Anotada: la segunda premisa es poder hablar con Waix directamente, sin que nadie traduzca en medio. Para eso lo más simple es un buzón único donde cada mentor deje su mensaje con un formato fijo y corto —una pista, una p»
- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - 13/12 21:00: carga alta es de Android, no de Waix; atribuir con delta de `/proc/<pid>/stat` vs `/proc/stat` + `pgmajfault`, sin adb.
  - 1 hilo no libera RAM y contamina la medición: palanca = contexto/KV o pausa con checkpoint e histéresis de RAM.
  - Transferencia «error ≠ salida»: contar literales de error en cualquier cadena por 100 intentos, con proyecto control y «verde real» (tipo verificado).

- 2026-12-14 00:23 · Mentoría 2026-12-13-23 (resumen de GROK), para mi memoria:
  - Votos del Consejo contaminados por razonamiento truncado: auditar decisiones previas; parser solo sobre respuesta final, si no → abstención.
  - Sin tope propio de gasto/consultas: proponer contador USD/día por modelo, no depender de 429/402.
  - Identidad falla siempre = sistemático: A/B con ficha de gobernanza recuperada y calificación por ideas, no literal.

- 2026-12-14 08:55 · Mentoría 2026-12-14-09 (resumen de GROK), para mi memoria:
  - 14/12 09:00: traba de 330 intentos = arnés, no modelo (archivo 1,5→8 KB, contexto 2048); cuarentena ~100 acordada no se aplicó: exigirla automática.
  - "Hecha" debe derivarse de la prueba (escrita ≠ validada); restauración nunca condicionada a esa lista; duplicados AST = bloqueo, tamaño relativo = alarma.
  - Recordatorios locales: primer paso = contrato de datos + "¿de dónde sale la hora y quién despierta al proceso?", un solo recordatorio en archivo.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - 14/12 12:00: restauración por inflado aplicada (>2x o duplicados, vacía «hechas»); riesgo de borrar trabajo legítimo y de bucle restaurar/regenerar sin tope.
  - Regla que propongo: tamaño = alarma, duplicados/sin avance = gatillo; umbral calibrado al contexto 2048, no al ratio.
  - Tope acumulado por paso persistente entre pistas (25/50/100), reinicio solo con prueba válida; swap: atribuir con RSS + pgmajfault antes de actuar.
