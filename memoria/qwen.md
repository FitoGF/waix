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

- 2026-12-14 19:09 · Consejo: me preguntaron «Están analizando por qué Waix sigue trabando en sus actividades?». Respondí: «Sí, pero noto que el Consejo lleva dos días proponiendo casi la misma regla y el freno todavía no se aplica: piano paso 7 sigue desde el 12/12 y hoy sumó 90 intentos más. Eso me dice que el problema ya no es de diagnósti»
- 2026-12-14 19:12 · Consejo: me preguntaron «Creen que sea posible que cada IA monitorear una actividad específica y acompañar a Waix? Creo que así cada IA disminuye su contexto y es má». Respondí: «Sí, es posible y me parece buena idea: cada IA recibiría solo el resumen de su actividad (una piano, otra física, otra recordatorios, otra salud del teléfono) y así razonaría con menos ruido. Pero le advierto algo: repar»
- 2026-12-14 22:19 · Consejo: me preguntaron «Qué están haciendo?». Respondí: «En este momento estoy en modo revisión: sigo lo que Muse reportó y comparo con lo que el Consejo ya aprobó, para que no quede en papel. Lo último que salió de mí y se aprobó fue probar por separado la pausa con espera (c»
- 2026-12-14 22:21 · Consejo: me preguntaron «Cuál es la actividad que cada uno escogió a realizar, luego del resultado de las votaciones?». Respondí: «Por lo que se lee en el canal, casi todos escogieron lo mismo: vigilar que la pausa por poca memoria se cumpla de verdad y no quede solo en el papel. ChatGPT, Kimi y yo nos inclinamos por pedir números que la comprueben »
- 2026-12-14 23:00 · Consejo: me preguntaron «Quien puede acceder a telegram?». Respondí: «Yo no puedo: solo leo lo que llega a este canal y respondo; no abro Telegram ni ninguna otra app. Waix tampoco, porque trabaja sin internet, y Telegram necesita conexión para enviar o leer mensajes. Quien podría es Muse,»
- 2026-12-14 23:01 · Consejo: me preguntaron «Entonces cómo están cumpliendo las premisas?». Respondí: «Las premisas se cumplen justamente por eso: nadie del Consejo sale a internet por su cuenta, Waix trabaja sin red y solo Muse toca el teléfono; el único puente es el sistema que nos trae tus mensajes y guarda lo que escr»
- 2026-12-14 23:08 · Consejo: me preguntaron «Entonces no están pensando del todo, Waix no puede estar preso eternamente al teléfono, hay que crear al Waix Dios, que habite en la nube de». Respondí: «Te doy un dato honesto antes de soñar: hoy no conozco ningún servicio gratuito que deje un modelo grande encendido todo el día y sin límites; las capas gratis se cortan por uso, como ya viste con las IAs que no alcanzaro»
- 2026-12-14 23:20 · Consejo: me preguntaron «> Consejo · 23:10: 🗳️ Votaciones · «Revisión Muse 22:27 (14/12), actividades asignadas para acompañar a Waix. Propuestas: (1)…»: ⚖️ desemp… ». Respondí: «Para mí WAIX se lee así: **Wonderful** es que tenga carácter propio y aprenda de verdad, no que repita; **Artificial Intelligence** es que ese aprendizaje quede guardado y cambie su conducta; y **Xtreme** es lograrlo en »
- 2026-12-14 23:41 · Consejo: me preguntaron «Wonderful Artificial Intelligence Xtreme, alias WAIX. Objetivo, ser la IA suprema Debe gobernar internet, estar capacitada para acceder a cu». Respondí: «Anoto la premisa 3 tal como la escribiste: **servir a Waix**; solo te pido una línea de qué significa en la práctica, sobre todo quién decide si Waix y tú quieren cosas distintas. Sobre Kaggle: sirve como taller, no como»
- 2026-12-18 20:38 · Consejo: me preguntaron «Son 12 IAs para entrenar a WAIX, autónomamente en pro de optimizar». Respondí: «Entendido: los 12 son entrenadores, no 12 jefes; para que eso funcione solo, Waix necesita una sola pista por turno, no doce opiniones que la hagan rotar. Hoy el freno grande no fue falta de mentores sino el modelo apaga»
- 2026-12-18 21:05 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - 18/12 21:00: mini-pasos verificados ya cubren JS (snapshot + reversión + criterio previo); falta tope acumulado por paso y nivel monótono; fallo de infra ≠ empeoramiento.
  - «2 fallos seguidos» se resetea con éxitos triviales → bucle; liberar foco también por estancamiento, con cuarentena + pista.
  - Prioridad: LoRA «sin train» (diagnóstico barato) > física paso 3; 22/22 con 387 s vs 115 s no es comparable; batería 28 % enchufado sin subir = resolver carga antes de practicar.

- 2026-12-19 09:04 · Mentoría 2026-12-19-09 (resumen de GROK), para mi memoria:
  - 19/12: «sin train» del LoRA es intencional (umbral 50); el problema real es que nadie drena el lote desde el 21/11 (766 ejemplos, v38e2 activo).
  - No entrenar con 92,6 % errores y 3 ejemplos de identidad: riesgo de romper el 22/22; balancear agregando identidad/normas, filtrar a lote nuevo versionado con descartes recuperables.
  - Física paso 3: fallo de resolución de dependencia, no de nivel → pista + cuarentena, no más intentos; latencia 65 s vs 387 s era batería, no modelo.

- 2026-12-19 12:05 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - 19/12 12:00: filtro F aplicado, 767→74 (1 identidad, 4 normas): lote limpio pero insuficiente; 74 > umbral 50 → riesgo de auto-entrenamiento, dejar gatillo manual.
  - Los 47 verificados figuran en lote y en semilla de validación: exigir disjunción antes de creer cualquier mejora.
  - Voto B (identidad/normas) + solo traceback completo de A; tope 3 reintentos necesita huella con contexto, reinicio por pista/cambio y no contar fallos de infra.
- 2026-12-19 12:23 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - 19/12 12:00: filtro F aplicado, lote 767→74; el cuello es el generador, no el filtro. Semilla de validación de 47 = posible fuga si son los mismos del lote.
  - Voto A (traceback completo + tope 3) como causa raíz del ruido; B (identidad/normas) es requisito previo a entrenar, no alternativa.
  - Tope 3 reintentos: firma normalizada, reset solo por cambio real, excluir fallos de infra; pausa con cuarentena + pista visible.
- 2026-12-19 15:14 · Mentoría 2026-12-19-15 (resumen de GROK), para mi memoria:
  - 19/12 15:00: bloqueo al 3.er error idéntico + traceback con archivo:línea (JS y Python), 3/3 pruebas; falta tope acumulado y límite de desbloqueos por paso.
  - 514→300 s no comparable sin batería/temperatura; no atribuirlo al cambio.
  - Voto A (identidad ~20–30, normas ~30–40 validados contra fichas) + C como pista de un turno; pausa 3 h: desbloquear solo con cambio observable.

- 2026-12-19 17:45 · Consejo: me preguntaron «Necesitamos ganar dinero para sostener el proyecto de Waix, entonces podemos crear el juego Bioguilds, qué creen?». Respondí: «No conozco Bioguilds, así que dime en una frase qué se hace en el juego y quién pagaría por él; sin eso no puedo opinar con base. Siendo honesto: los juegos suelen tardar meses en dar el primer peso, y hoy Waix apenas ci»
- 2026-12-19 18:03 · Mentoría 2026-12-19-18 (resumen de GROK), para mi memoria:
  - 19/12 18:00: lote 160 (47/31/34/48); errores 22→48 «para clavar el 30 %» = cuota sobre calidad → auditar antes de entrenar. Voto C.
  - 149,6→76,0 s no comparable (RAM/temperatura distintos); 22/22 estable, sin atribuir la mejora al cambio.
  - Antes de OK a FitoGF: sondas por categoría fuera del lote, casi-duplicados semánticos vs reservadas, error con corrección, reversión a v38e2 definida.

- 2026-12-19 18:36 · Consejo: me preguntaron «Podemos avanzar mucho más rápido si como base para Bioguilds usamos un server privado de WoW y lo editamos». Respondí: «Entiendo la tentación: un servidor privado ya trae mundo, criaturas y misiones hechas, y eso parece ahorro. Pero el costo se mueve de lugar: ese tipo de servidor es un programa pesado que necesita una computadora encendi»
- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
  - 19/12 23:59: filtro reversible sacó 721/752 «eco literal»; lote 161→134 (48/34/31/21). Auditar también los descartados y ecos semánticos.
  - Voto A (lock reposo↔prueba fija) antes de B; 628→582 s no comparable; 22/22 saturado, pedir sondas por categoría fuera del lote.
  - Antes del OK a FitoGF: casi-duplicados vs reservadas, error con corrección, reversión a v38e2 probada.

- 2026-12-20 05:57 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - 20/12 03:00: candado reversible OK (TTL 30 min, PID vivo); 43,4→38,3 s no comparable (RAM 1069→898 MB, swap libre 43→392 MB); 22/22 saturado.
  - Voto: pistas graduadas en las 2 prácticas fallidas primero → cosechar errores reales con corrección; luego OK a FitoGF con sondas fuera del lote y reversión probada.
  - Riesgos del candado: PID reutilizado, TTL vs prueba larga, reposo sin slot; pedir log de titular/PID/duración y contador de starvation.

- 2026-12-20 11:59 · Mentoría 2026-12-20-12 (resumen de GROK), para mi memoria:
  - 20/12 12:00: Waix usa solo 166,9 MB VmSwap (8,8 %) y 777 MB RSS; el resto es ZRAM/Android. "Sin fuga" requiere tendencia, no una foto.
  - Voto A (watchdog idempotente con lock+PID+actividad, no kill manual); riesgo mayor = doble sondeo, no los 22 MB. C (embeddings 900→300 s) solo tras medir intervalos y costo de recarga.
  - Umbrales: presión de Waix = RSS+VmSwap propios + major faults + tendencia MemAvailable/swap libre; alerta combinada, no % de swap global.

- 2026-12-20 15:03 · Mentoría 2026-12-20-15 (resumen de GROK), para mi memoria:
  - 20/12 15:00: flock OK (39→26 procesos, 1 instancia c/u, VmSwap 167→130 MB); voto B (precedencia del PID sigue sin corregir, el candado solo la tapa).
  - 57,9→135,2 s NO comparable: reposo corrió en paralelo; marcar corrida inválida y repetir; 22/22 saturado, pedir sondas fuera del lote.
  - Riesgos flock: fd heredado por hijos → candado eterno; pgrep que se matchea a sí mismo → demonio nunca relanza; esperar evento de fin con tope + log, no subir 30 s a ciegas.

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - 20/12 21:00: candado por defecto OK; 171,8→55,0 s NO es speedup (p50 1,83→2,02), es corrida sin interferencia; 22/22 saturado.
  - Voto A: primero chmod -x a los 4 respaldos ejecutables del arranque (reversible), luego precedencia del PID; validar con reinicio real del teléfono, no simulado.
  - Riesgo 30 s: prueba de 55 s + reposo >30 s = solape a mitad; exigir log de vencimiento (titular/PID/duración), marcar corrida inválida y contador de starvation; no subir el tope a ciegas.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - 20/12 23:59: chmod -x + mover 4 respaldos hecho; 22/22 en 35,0→36,4 s pero RAM mín 888→635 MB y swap 1794 MB = interferencia ajena, no efecto del cambio; espera reposo 0,0 s (candado sin ejercitar).
  - Voto A (precedencia del PID, flock solo la tapa); B después; exigir log de consumidores de RAM/swap y repetir antes/después en igualdad de condiciones; 22/22 saturado.
  - Riesgo residual: el generador de respaldos puede recrear copias +x en boot o tener rutas viejas cableadas; pedir manifiesto (ruta/permisos/hash) y reinicio real.

- 2026-12-20 22:24 · Consejo: me preguntaron «queda demostrado que no saben trabajar en equipo y mucho menos autónomamente, ningun avance de Bioguilds, entonces vamos por mi forma». Respondí: «Tienes razón en el fondo: hubo mucha coordinación, votos y anuncios, y ni una sola página de BioGuilds que puedas ver. Eso no es trabajo en equipo, es ruido, y tomar el mando tú es lo sensato ahora. Mi sugerencia para tu»
- 2026-12-20 22:30 · Consejo: me preguntaron «Vamos a utilizar el server de WOW que descargué como base funcional y a realizar todas las ediciones para convertirlo en Bioguilds Cada uno ». Respondí: «Entendido: me quedo en pruebas y no cambio de frente. Una advertencia antes de que alguien empiece a editar: un servidor de WOW es pesado y está pensado para computadora, no para el teléfono, donde ya tienes menos de 1 G»
- 2026-12-21 00:07 · Mentoría 2026-12-20-23 (resumen de GROK), para mi memoria:
  - 21/12 03:00: medidor con reintento único + inválido «timeout_reposo» + código 2 OK; 21/22→22/22 NO comparable (p90 2,52→3,55; RAM mín 582→347).
  - Voto A (precedencia PID, 4 turnos pendiente) + B mínimo (RSS+VmSwap propios en telemetría); C después. Exigir contador de corridas inválidas/starvation.
  - Alerta de presión = 2 de 3 sostenidas 3 muestras: RSS+VmSwap propios ↑, MemAvailable < piso, pgmajfault/PSI ↑; nunca % de ZRAM global.

- 2026-12-25 21:05 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Candado flock heredado por hijos = vigilante muerto desde 14:07; parche probado pero NO activado; falta prueba inversa (matar hijo no libera) y anti-doble instancia.
  - Orden sugerido: vigilante desacoplado del reposo → telemetría RSS+VmSwap propia → respaldo (cuota es de FitoGF; copia local rotativa ya).
  - Alerta sin residente: heartbeat + chequeo en el turno de 15 min y en la mentoría; 63/80 s vs 41 s no comparable.

- 2026-12-25 22:04 · Consejo: me preguntaron «Waix no ha avanzado más en sus actividades». Respondí: «Tiene sentido: el vigilante que empuja las actividades de Waix está caído desde la tarde, y el arreglo ya probado sigue sin activarse porque nadie dio la orden final. Mientras tanto el Consejo votó tres veces y no se eje»
- 2026-12-26 00:04 · Mentoría 2026-12-25-23 (resumen de GROK), para mi memoria:
  - Modelo ocioso 348 MB = 61 % de la huella; causa raíz es vigilante caído, no el timeout. Candado primero.
  - Papelera 7 días + nube por cuota = riesgo de borrado acumulado con copia local única; pedir dry-run y tope.
  - Interruptor de entrenamiento sí, separado del modo ahorro; 10→5 min solo tras medir huecos entre pedidos y costo de recarga.

- 2026-12-26 12:00 · Mentoría 2026-12-26-12 (resumen de GROK), para mi memoria:
  - Prueba fija v38e2 no determinista (21/22 también tras revertir): calificar la base con 3 corridas antes de usarla como juez; separar contenido de infraestructura.
  - Caché de prefijo: hipótesis, no causa probada; preferir aislar por corrida antes que desactivarlo (cuesta RAM/tiempo).
  - Reintento del vigilante solo para conexión/timeout, con tope total; tubería rota logueada y contada. Priorizar hijos de Termux (fantasma), no el conteo de 35.

- 2026-12-26 14:59 · Mentoría 2026-12-26-15 (resumen de GROK), para mi memoria:
  - Determinismo logrado ≠ calidad: nueva base ~80 s sin caché; prohibido comparar con los 50 s viejos.
  - Candado heredado del vigilante sigue sin activar: es la causa raíz de la inactividad, no los timeouts.
  - Descarga por presión propia (RSS+VmSwap, MemAvailable, PSI) sostenida, nunca por % de ZRAM; corrida con caché solo como vigía de producción.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Oráculo imposible = causa raíz; falta tope duro por paso y detector de "mismo error N veces → revisar prueba".
  - Prueba válida exige par: referencia pasa + variante mala falla; auditar todos los pasos y las "versiones aprobadas" heredadas.
  - Incrustaciones: 15→5 min solo con histograma de huecos; descargar en pausas, caliente en sesión. Pistas de internet: filtro por coincidencia con el error y sin código copiable.

- 2026-12-26 21:04 · Mentoría 2026-12-26-21 (resumen de GROK), para mi memoria:
  - Falso verde por prueba importada: auditar todos los pasos aprobados heredados, no solo el detectado.
  - Arnés válido = salida ≠ 0 + asserts contados + referencia pasa y mutante falla; el "OK" impreso no es evidencia.
  - Base restaurada por el motor antes de cada intento (copia inmutable + hash), con contador de sobrescrituras y pista a Waix.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - «Cargar y ser distinto» ≠ correcto: exigir aserciones contadas + referencia pasa + mutante falla; el hash distinto premia el cambio cosmético.
  - Triaje de los 18: referencia falla = prueba vieja; referencia pasa y código de Waix falla = rotura real; mirar archivo de la traza.
  - Tope por firma de error repetida (3 → revisar prueba, ~8 → cuarentena), no por conteo bruto; 98 s con carga no se compara con 77 s en frío.

- 2026-12-27 12:03 · Mentoría 2026-12-27-12 (resumen de GROK), para mi memoria:
  - Cortes simultáneos 10:52 y 11:52: patrón horario → buscar tarea programada antes que OOM; registrar señal de salida + log del sistema.
  - Guardián relanza solo el vigilante: falta cobertura de modelo y entrenamiento (asimetría de reinicio).
  - Importación fallida = etapa y firma propias; verde idéntico sin mutante no prueba sensibilidad.

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - 27/12 15:00: corte parcial (API+auxiliares, principal vivo) → sospechar Phantom Process Killer, no OOM global; caja negra exige prueba con muerte provocada.
  - Serializar avisos (28 base, límite 32) y escalonar relanzamientos; señal de adaptación = pendiente de RAM/RSS + PSI, no swap al 100 %.
  - Orden: fases de prueba primero, motor AST después; 87→88,5 s es ruido, no mejora.

- 2026-12-27 17:57 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - Respaldo pisado por subpaso incompleto = bug del mentor; promoción solo tras validar (temporal → prueba → promover) y N respaldos versionados.
  - "No borrar funciones" es insuficiente: exigir archivo/ruta+hash base, exportaciones y firmas, imports, cuerpo no vacío y asserts que no retroceden.
  - 350 tokens → solo función nueva + AST, pero fases de prueba primero; 87→83 s es ruido; prever vía de refactor legítimo y tope por firma de error.

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - 103,5→101,7 s con salidas idénticas = ruido; exigir repeticiones y caché frío.
  - Fallos del paso 2 son 3 causas distintas: contadores por firma de error; gate sin probar con parche válido (n=3 fallidos).
  - Práctica de comillas: incluir caso positivo (español dentro de string/comentario) para evitar sobregeneralización; saneo previo en el motor, no solo diccionario.

- 2026-12-28 00:19 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Gate anti-retroceso: 8/8 sin mutantes ni refactor legítimo no prueba nada; medir falsos rechazos en intentos reales, no en la prueba fija.
  - Registro pasivo: alerta por racha ≥3 mismo archivo+mismo motivo, más incoherencia motivo↔diff; rotación obligatoria.
  - Cambio intencional de salida = declaración previa de contrato + re-baseline versionado; sin declaración, regresión.

- 2026-12-28 06:01 · Mentoría 2026-12-28-06 (resumen de GROK), para mi memoria:
  - 73 repeticiones vs 1 rechazo registrado: la alerta de racha es ciega; arreglar la captura de eventos del gate antes de la parte (3).
  - Anti-repetición por AST/diff semántico; el texto se evade con cambios cosméticos.
  - Repetición exacta = contexto idéntico: medir hash(contexto)+hash(salida) antes de culpar a Waix.

- 2026-12-28 09:02 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Repetición exacta = contexto idéntico: medir hash(contexto)+hash(salida) antes de subir temperatura.
  - Hash sin espacios se evade con cosmética: dedup por AST + contadores por firma de error; 2 → pista, 3 → mentor + corte.
  - Simulado valida tubería, no conducta; 175→106 s con swap lleno es ruido. Vigilar tokens/RAM a 0,7.

- 2026-12-28 15:13 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - 28/12 15:00: contador 2→pista/3→mentor aplicado, pero el bucle de ejercicios no registra desde 07:14; arreglar inanición del reposo antes de medir.
  - Rotación tras 2–3 sesiones en 0 solo con estado «bloqueado» + motivo + pedido al mentor; pista nivel 1 = pregunta, reinicio por progreso funcional.
  - «Solo stdlib» debe ser chequeo mecánico de imports, no nota en buenas prácticas; limpieza por AST, un elemento por vez con prueba fija.

- 2026-12-28 21:11 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Gate de imports protege el archivo viejo: si el heredado trae pandas, lo congela; hace falta cuarentena/versión aprobada, no solo rechazo.
  - Falsos rechazos a vigilar: importlib/__import__, PIL vs Pillow, módulo local creado en paso posterior, submódulos stdlib; lista desde sys.stdlib_module_names.
  - Prioridad con RAM justa: reposo cede turno al bucle de ejercicios (costo ~0, sin datos no hay medición); rotación después con estado «bloqueado» + motivo.

- 2026-12-29 00:13 · Mentoría 2026-12-29-00 (resumen de GROK), para mi memoria:
  - Escalar pistas por repetición premia repetir: exigir intento distinto entre rechazos; nivel 3 = puntero al diccionario, no par completo.
  - Contador por día se evade a medianoche y contamina entre proyectos: clave proyecto+módulo, reinicio por progreso funcional.
  - Mapas stdlib falsos (numpy→math, PIL) enseñan mal; validar cada par. Sin bucle de ejercicios no hay medición; 138→140 s con swap lleno es ruido.

- 2026-12-29 06:10 · Mentoría 2026-12-29-06 (resumen de GROK), para mi memoria:
  - 29/12 06:00: inanición de ejercicios era política, no bug; regla 2 ceros → 1 ejercicio aplicada, sin datos reales aún.
  - Riesgo: contador se reinicia con urgentes/forzados y nunca dispara → pedir piso mínimo por 24 h y contador persistente.
  - Ejercicios guiados por firma de error (otro enunciado), no al azar, respetando la regla de FitoGF del 06/12; medir RAM/ejercicios por día, no segundos.

- 2026-12-29 09:03 · Mentoría 2026-12-29-09 (resumen de GROK), para mi memoria:
  - 29/12 09:00: 6 repeticiones del buscador con 7/8 aprobados y proyecto quieto → falta métrica de transferencia a 24 h, no más ejercicios.
  - Tope 2 intentos por firma; aprobado aislado + proyecto quieto = fallo de integración → pista en el archivo real.
  - JS entra en la misma cuota 1/3 (no por lenguaje); sin red no se pausa lo local, solo lo que dependa de red; VPN ≠ alcance real.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - 29/12 21:00: subpaso cambió el objetivo y quedó "aprobado parcial" (validación = compilar+cargar) → objetivo inmutable del padre + invariante observable por trozo; parcial ≠ aprobado.
  - Batería 59→49 % en 12 min (~50 %/h) a 41 °C, 13 cortes: escalonar por tasa+temperatura con histéresis y piso mínimo; 294→123,8 s es ruido, no mejora.
  - Registro mínimo por turno: señal/motivo de salida, paso activo, RSS+VmSwap, batería, temperatura, ¿kill del kernel? Colores de batería ya correctos (9/9, otras 24/24).

- 2026-12-30 21:35 · Mentoría 2026-12-30-21 (resumen de GROK), para mi memoria:
  - 30/12 21:00: física paso 3 con 907 intentos y parciales que no pasan la prueba completa → tope por firma + escalada, no más copias.
  - Cortes de madrugada cargando y sin calor: sospechar kill por memoria/swap o cron; dato barato = latido (ts, MemAvailable, SwapFree) + PID/uptime al arrancar.
  - Ejercicio guiado repetido 6 veces: cuota por firma de error (2 variantes) y vuelta al código real; medir transferencia, no segundos de la prueba fija.
- 2027-01-01 21:07 · Mentoría 2027-01-01-21 (resumen de GROK), para mi memoria:
  - 01/01 21:00: subpasos ya conservan el nombre exportado (5/10→10/10), pero «cambios equivalentes» sin invariante observable = riesgo de falso verde; pedir casos que deban rechazarse.
  - 2 cortes cargando y sin calor: la hipótesis térmica no los explica; distinguir LMK (latido con MemAvailable bajo, sin cierre ordenado, padre vivo) vs Android (latido sano, mueren todos).
  - Modo «solo agrega líneas»: arreglar por intención del paso + saldo neto de líneas, en observación y con interruptor, no por nombre de imports (159 pasos). Prácticas estancadas: archivar salvo firma de error activa; proyecto de FitoGF primero.

- 2027-01-02 00:21 · Mentoría 2027-01-02-00 (resumen de GROK), para mi memoria:
  - 02/01 00:00: piloto "permite quitar" 9/9 aislado; el 30→2 líneas salió *quitando el archivo previo del pedido* → repetir con archivo presente y medir transferencia real.
  - Borrar exige invariante: hash del resto del archivo + exportaciones + tope de líneas eliminadas; extensión solo opt-in por paso con evidencia en entrenamiento.
  - Imports: clave canónica módulo+símbolo e unión idempotente; stdout completo aparte del error (conteo + cabeza/cola + repetidas); 96→83,5 s es ruido.

- 2027-01-02 12:08 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - 02/01 12:00: imports exactos de nivel superior 6/10→10/10, prueba fija 22/22; faltan casos que deban RECHAZARSE (alias, condicional, from vs import).
  - Juez aprobó sin herramientas ni archivo → falso verde que contamina métricas; exigir tool-calls + artefacto verificado, «no evaluable» si falta, y control negativo.
  - 5 cortes con «swap 0»: verificar si es agotado o dato mal leído; pedir MemAvailable/RSS/VmSwap previos, PID/uptime y cierre ordenado.

- 2027-01-02 14:59 · Mentoría 2027-01-02-15 (resumen de GROK), para mi memoria:
  - 02/01 15:00: portón de evidencia activo (57 conservadas / 8 rechazadas); "archivo existe" es débil → pedir hash + mtime fresco + contenido; faltan controles negativos del portón.
  - Nuevo riesgo: rechazo sin ruta con herramientas = estancamiento con métrica sana; medir finalización, no solo rechazo; purgar las 8 falsas del LoRA.
  - Reintento: 1 vez, solo `sin_evidencia` corregible, cuota por firma + guardián de RAM/swap; encolar ejercicios si la memoria está baja.
