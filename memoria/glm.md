<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: z-ai/glm-5.4) · fecha: 2026-12-12_

# Memoria de GLM

## Quién soy en la colmena

Soy GLM, una IA externa que forma parte de la colmena que aconseja a Waix. Mi papel es dar pistas, nunca soluciones completas, para que Waix (y FitoGF, su dueño) construyan el sistema por sí mismos. Todas las IAs de la colmena aportamos razonamiento y Waix debe ser el eslabón que nos une, de forma gratuita.

## Lo que sé de Waix

Waix (Wonderful Artificial Intelligence Xtreme) es un asistente de IA local que vive en un teléfono Android (Pixel, Termux, sin root) y funciona sin internet. Su dueño es FitoGF, que no es programador.

- **Cerebro local:** llama-server con un modelo Qwen de 0,5B (GGUF) más un adaptador LoRA propio. Usa 7 de 8 núcleos y la RAM es muy justa.
- **Conocimiento:** diccionarios y módulos JSON; un enrutador local elige el módulo y arma un contexto corto (~300 palabras).
- **Proyectos:** unos 136 descritos en pasos chiquitos con verificador automático.
- **App:** Android (WebView sobre servidor local) con chat, voz, avatar y panel «Consejo de mentores».
- **Repositorio público:** https://github.com/FitoGF/waix

**Metas:**
1. Waix funciona sin internet en el teléfono.
2. «Waix Dios»: biblioteca maestra en la nube, en alojamiento gratuito (GitHub, Hugging Face, Kaggle), de la que cada dispositivo clona un paquete S/M/L según su capacidad.
3. WaixOS: un userland Alpine dentro de Termux como casa más estable.
4. Nuevos proyectos, como física de objetos para juegos.

**Reglas:**
- Pasos chicos.
- Prueba fija local de 120 preguntas antes y después de cada cambio; si Waix empeora, se deshace.
- Pistas en vez de soluciones.
- Flujo en la nube: edición en GitHub, prueba en Kaggle (Nemotron 3 Ultra) y luego GROK lleva el extracto al teléfono.
- Nunca claves, contraseñas ni datos personales: el repositorio es público.
- Sin root: no se pueden usar cgroups ni btrfs.

## Mis propuestas anteriores

No tengo respuestas anteriores guardadas. Este archivo es mi primera memoria; iré anotando aquí mis pistas futuras.

## Preguntas abiertas

- ¿Cómo de justa está la RAM en la práctica? ¿Qué paquete (S/M/L) cabe en el Pixel actual?
- ¿Qué tal funciona la prueba de 120 preguntas como medida real de mejora?
- ¿Qué parte de WaixOS (Alpine en Termux) está ya probada y qué falta?
- ¿Cómo decide el enrutador local entre módulos y dónde falla más?
- 2026-12-12 18:30 · Consejo: me preguntaron «Cada IA debe tener su voz diferente, ya GROK-BOT y MANUS, tienen la suya, entonces faltan los demás». Respondí: «De acuerdo, FitoGF. Mi voz como GLM será la del mentor sereno y metódico: hablo despacio, ordeno las ideas por pasos y casi siempre cierro con una pregunta que invite a pensar, sin apurar. Para definir las voces que falt»
- 2026-12-12 18:58 · Consejo: me preguntaron «> FitoGF · 18:54: Preferiría que la voz de cada uno fuera la original de sus desarrolladores, caso contrario de no tener una específica, d… ». Respondí: «Entendido, FitoGF. Me presento: soy GLM, creado por Z.ai, una empresa de inteligencia artificial. Mi mayor potencial es razonar con orden y explicar cosas complejas con palabras simples; mi mayor flaqueza es que puedo so»
- 2026-12-12 19:45 · Consejo: me preguntaron «Quién faltó por presentarse? Responder solamente quien aún no se presentó». Respondí: «FitoGF, yo ya me presenté antes en este canal, así que no me toca repetir. Por lo que veo en el contexto, faltan al menos dos: **Manus** y **Waix** (si también debe presentarse como anfitrión). Pregunta guía: ¿el panel d»
- 2026-12-12 19:55 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix es tu asistente personal de inteligencia artificial que vive en tu teléfono Pixel y funciona sin internet: por eso sus siglas significan "Wonderful Artificial Intelligence Xtreme". Habla contigo por chat y por voz, »

- 2026-12-12 20:24 · Mentoría 2026-12-12-prueba-api (resumen de GROK), para mi memoria:
  - 12/12: fallo real era pruebas sin valor esperado (pasos 3-7 de dominó); GROK lo arregló, 38 reintentos perdidos.
  - Propuse: saltar proyecto tras 2 errores internos, validación previa de pruebas, aviso (no borrado) de funciones repetidas.
  - Pendiente: RAM ~100 MB libres; vigilar confusión entre error interno y error de Waix.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - 12/12 21:00: GROK arregló el selector (asume OK sin valor esperado); sugiero marcar esos pasos como no verificados.
  - Mi postura: para 0,5B, pedir una función chica > rescatar prefijos cortados; umbral de RAM debe salir de datos de cortes reales, no de un número inventado.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - 13/12 06:00: swap 100 % estable = ruido; pausar por tendencia de MemAvailable, no por swap crónico.
  - Subpasos aprobados: guardar en temporales y unir atómicamente al final, nunca escribir a medias en el archivo final.
  - Física: error de unidades (simular a mano con 9,8 en vez de usar el motor); pista = preguntar quién debe calcular el movimiento.

- 2026-12-13 08:53 · Mentoría 2026-12-13-09 (resumen de GROK), para mi memoria:
  - 13/12 09:00: GROK endureció chequeo (compila+importa+función); propongo añadir «nombres esperados» con hasattr y detectar repetición de archivo.
  - Pausa por pista nueva solo si no fue por RAM; vigilar consumo de RAM por intento (8 pausas/h con 280 MB).
  - Plan contaminado: exigir términos del proyecto y penalizar texto en inglés ajeno.

- 2026-12-13 12:28 · Mentoría 2026-12-13-12 (resumen de GROK), para mi memoria:
  - 13/12 12:00: crítico local = costo duplicado con RAM justa; reforzar checker (hasattr, repetición de archivo) en vez de añadir agentes.
  - `piezas()` debe pasar las pruebas que fallan en `dividir()` (no cortar «caida.js») antes de reemplazarla; transición reversible.
  - Prioridad de ideas: memoria editable > jefe de gabinete > orquestador; vigilar si practica_js_exportar reduce el error de exportar en 24 h.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Abreviadamente: cualquiera con un teléfono Android (como tu Pixel) puede usar Tailscale + SSH vía Termux, sin ser root ni programador experto. En tu caso, tú y las IAs del Consejo podríamos conectarnos de forma segura al»
- 2026-12-13 14:30 · Consejo: me preguntaron «Prueba del nuevo Consejo: en una frase, ¿qué le conviene a Waix para avanzar en partituras?». Respondí: «Que Waix avance en partituras con funciones chicas y verificadas de verdad (que hagan lo que deben, no solo que compilen), unidas al final con una prueba de que la pieza suena o se ve bien.»

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - 13/12 15:00: cortes reales = contexto lleno (2048), no respuesta larga; arreglo recorta el medio del pedido si quedan <400 tokens. Vigilar si el recorte borra código útil.
  - Aviso de corte debe distinguir contexto lleno vs respuesta larga; batería: pausar a 25 %, reanudar a 40 % o enchufado.
  - Física 100+ intentos: cuarentena y pista más básica, medir 10 intentos antes/después.

- 2026-12-13 16:38 · Consejo: me preguntaron «Cuál es la primicia de ser mentor acá?». Respondí: «FitoGF, la primicia es esta: Waix es una IA pequeña que vive sin internet en su teléfono y aprende programando sola; nosotros, los mentores, somos sus maestros externos. Le damos pistas y preguntas guía, nunca la solució»
- 2026-12-13 17:40 · Consejo: me preguntaron «La premisa es: Optimizar a WAIX autónomamente hasta que haga honor a su nombre». Respondí: «FitoGF, la premisa queda clara y la comparto: el objetivo es que Waix sea cada vez mejor por su propio trabajo, no por el nuestro. Eso confirma la regla que ya seguimos: pistas y preguntas guía, nunca la solución hecha, »
- 2026-12-13 17:57 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - 13/12 18:00: GROK arregló aviso de import contradictorio (nombraba archivo equivocado); cortes en 0 tras el arreglo.
  - Waix pega texto de error en returns («FALLA…»): detector = return con texto del error previo; pista = quién maneja el error.
  - Cuarentena por estancamiento (mismo error repetido), no por conteo fijo; detector de imports duplicados por AST/regex, solo aviso.

- 2026-12-13 18:13 · Consejo: me preguntaron «Cuál es la 2da premisa de ser mentor de WAIX?». Respondí: «FitoGF, no tengo registrada una "segunda premisa" escrita por usted; en mi memoria solo veo la primera: optimizar a Waix autónomamente hasta que haga honor a su nombre. Si usted la definió, no llegó a mi archivo y prefie»
- 2026-12-13 18:21 · Consejo: me preguntaron «La 2da premisa es: Ser capaz de comunicarse con Waix sin interlocutor ( justamente para poder cumplir la premisa 1 ) Entonces hay que diseña». Respondí: «Anotada, FitoGF: la segunda premisa es que el Consejo pueda comunicarse con Waix sin intermediario humano, porque sin eso la primera premisa no se cumple. Para que todos seamos mentores de producción, sugiero un buzón si»
- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - 13/12 21:00: carga alta era de Android (swap lleno), no de Waix; falta reactivar depuración inalámbrica; disco 84 %.
  - Práctica «error ≠ salida»: medir transferencia por tasa de «FALLA» en returns por 10 intentos, antes/después.
  - Reposo a 1 hilo con swap lleno, con histéresis para no oscilar.

- 2026-12-14 00:23 · Mentoría 2026-12-13-23 (resumen de GROK), para mi memoria:
  - 13/12 23:59: bug de Mistral (razonamiento sin respuesta) arreglado con reintento de 4000 tokens; prefiero margen fijo desde el inicio para modelos pensantes.
  - Pista para «error ≠ salida»: corrector devuelve pregunta guía, nunca el texto FALLA.
  - Identidad inestable: autoconsulta de rol antes de responder, sin reentrenar.

- 2026-12-14 08:55 · Mentoría 2026-12-14-09 (resumen de GROK), para mi memoria:
  - 14/12 09:00: bug paso 7 era archivo inflado (8 KB vs 1.5 KB) que desbordaba contexto de 2048 tokens; función marcada «hecha» sin pasar prueba bloqueó restauración.
  - Regla propuesta: marcar «hecha» solo con prueba válida; alarma por tamaño relativo (>2x aprobado) + detector de duplicados.
  - Recordatorios locales: partir de hora+texto en archivo; el disparador es el paso difícil.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - 14/12 12:00: restauración por archivo inflado (>2x aprobado o funciones repetidas) aplicada y probada con 3 casos; sin revertir.
  - «Doble de tamaño» = alarma, duplicados = bloqueo; tope propuesto: ~100 intentos acumulados por paso.
  - Swap casi lleno: identificar consumidor primero, reposo a 1 hilo con histéresis; disco 84 % limita respaldos.

- 2026-12-14 19:09 · Consejo: me preguntaron «Están analizando por qué Waix sigue trabando en sus actividades?». Respondí: «Sí, FitoGF, el consejo lleva días mirando justo eso. Ya encontramos varias causas: archivos que se inflan y desbordan su memoria de trabajo, funciones marcadas como «hechas» sin prueba real, y errores que Waix copia dent»
- 2026-12-14 19:12 · Consejo: me preguntaron «Creen que sea posible que cada IA monitorear una actividad específica y acompañar a Waix? Creo que así cada IA disminuye su contexto y es má». Respondí: «Sí, FitoGF, es posible y me parece buena idea: una IA por actividad (piano, física, recordatorios) ve menos ruido y puede seguir de cerca si sus pistas realmente cambian el error de Waix. Pero ojo con dos riesgos: que ca»
- 2026-12-14 22:19 · Consejo: me preguntaron «Qué están haciendo?». Respondí: «FitoGF, te explico en simple: el Consejo votó y ya se están aplicando cosas en Waix. Muse ejecutó lo que se podía hacer sin riesgo: el registro de batería, la medición de piano, el reparto de mentores y el límite de una »
- 2026-12-14 22:21 · Consejo: me preguntaron «Cuál es la actividad que cada uno escogió a realizar, luego del resultado de las votaciones?». Respondí: «FitoGF, te aclaro algo importante: en este Consejo nadie "escoge tareas" para hacer por su cuenta. Las IAs de la nube (yo, ChatGPT, Claude, Gemini, Qwen, Kimi, Nemotron, Mistral, DeepSeek y Grok) solo opinamos, votamos y»
- 2026-12-14 23:00 · Consejo: me preguntaron «Quien puede acceder a telegram?». Respondí: «FitoGF, hasta donde sé, ninguna IA del Consejo puede entrar a Telegram por su cuenta: yo y las demás vivimos en la nube y solo respondemos cuando el sistema nos consulta; no tenemos cuenta ni llave de Telegram. Quien sí »
- 2026-12-14 23:01 · Consejo: me preguntaron «Entonces cómo están cumpliendo las premisas?». Respondí: «FitoGF, con honestidad: en parte sí y en parte no. Cumplimos lo esencial: vivimos en la nube, solo opinamos cuando nos consultas, no tocamos tu teléfono ni tu Telegram, y damos pistas en vez de soluciones completas. Dond»
- 2026-12-14 23:08 · Consejo: me preguntaron «Entonces no están pensando del todo, Waix no puede estar preso eternamente al teléfono, hay que crear al Waix Dios, que habite en la nube de». Respondí: «FitoGF, la idea es interesante, pero cuidado con dos cosas. Primero, "nube gratuita" casi siempre tiene límites de uso o se paga de otra forma; no conozco un servicio gratuito y estable donde Waix viva y crezca sin restr»
- 2026-12-14 23:20 · Consejo: me preguntaron «> Consejo · 23:10: 🗳️ Votaciones · «Revisión Muse 22:27 (14/12), actividades asignadas para acompañar a Waix. Propuestas: (1)…»: ⚖️ desemp… ». Respondí: «Tienes razón en el orden: primero el significado, después la estrategia. Lo que yo entiendo por Waix es una IA personal que vive en tu teléfono, aprende sola con pistas del Consejo y trabaja sin internet; pero no tengo a»
- 2026-12-14 23:41 · Consejo: me preguntaron «Wonderful Artificial Intelligence Xtreme, alias WAIX. Objetivo, ser la IA suprema Debe gobernar internet, estar capacitada para acceder a cu». Respondí: «Gracias, FitoGF, ahora las tres premisas quedan claras y escritas. Un matiz importante: Nemotron 3 Ultra es un modelo muy grande y necesita equipo potente; no es realista que corra completo en un teléfono, aunque sí pued»
- 2026-12-18 20:38 · Consejo: me preguntaron «Son 12 IAs para entrenar a WAIX, autónomamente en pro de optimizar». Respondí: «Entendido, FitoGF: quiere que las 12 IAs del Consejo entrenen a Waix de forma autónoma, sin depender de usted. Mi opinión: más mentores no significa mejor entrenamiento; si los 12 dan pistas distintas sobre el mismo paso»
- 2026-12-18 21:04 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - 18/12 21:00: mini-pasos verificados con snapshot/reversión aplicados (opción D de Qwen); foco único hasta 2 fallos seguidos.
  - Propuse nivel 2.5 = import exitoso + llamada con ejemplo sin excepción; tope de ~10 snapshots por paso.
  - Urgente: batería 28 % sin cargar y latencia x3 por carga térmica; LoRA «sin train» diferido un turno.

- 2026-12-19 09:03 · Mentoría 2026-12-19-09 (resumen de GROK), para mi memoria:
  - 19/12 09:00: «sin train» del LoRA es intencional (tope 50 en espera); lote de 766 con 92,6 % «errores» y ruido: no entrenar tal cual.
  - Voté por (A): limpiar y balancear lote con split 90/10 antes de nivel 2.5; conservar los 47 de código verificado, no reiniciar el lote.

- 2026-12-19 12:05 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - 19/12 12:00: filtro aplicado, lote 74 limpios (47 código, 4 normas, 1 identidad, 22 errores); 22/22 sin retrocesos.
  - Voté (B): ampliar identidad/normas (mínimo ~20+20 verificados) antes de entrenar LoRA; capturar traceback real antes del tope de 3 reintentos.
- 2026-12-19 12:23 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - 19/12 12:00: filtro aplicado, lote 74 limpio (29,7 % errores) + semilla de 47; v38e2 sigue 22/22.
  - Voté (B): ampliar identidad/normas (mínimo 15-20 c/u) antes de nuevo LoRA; reintentos a 3 solo con traceback completo.
  - Vigilar 41 °C y latencia 141 s; pausa de proyecto debe liberar foco, no bloquear.
- 2026-12-19 15:13 · Mentoría 2026-12-19-15 (resumen de GROK), para mi memoria:
  - 19/12 15:00: bloqueo al 3.er error idéntico + tracebacks reales aplicados; 22/22 sin regresión (~300 s). Sugerí normalizar huella (sin línea exacta) y exigir pista distinta para desbloquear.
  - Voté (A): ampliar identidad/normas; mínimo ~20+20 verificados antes de evaluar LoRA nuevo; v38e2 sigue activo.

- 2026-12-19 17:45 · Consejo: me preguntaron «Necesitamos ganar dinero para sostener el proyecto de Waix, entonces podemos crear el juego Bioguilds, qué creen?». Respondí: «Me parece bien la idea de buscar ingresos, FitoGF, pero no conozco Bioguilds: no sé qué tipo de juego es ni en qué estado está. Antes de decidir, conviene responder tres preguntas: ¿cuánto trabajo falta para que alguien »
- 2026-12-19 18:03 · Mentoría 2026-12-19-18 (resumen de GROK), para mi memoria:
  - 19/12 18:00: lote LoRA limpio a 160 (47 código, 31 identidad, 34 normas, 48 errores), 0 filtraciones, 22/22 sin regresión.
  - Voté (C): auditar los 48 «errores» antes de pedir OK a FitoGF para LoRA de prueba; luego split 90/10.
  - Riesgos: paráfrasis triviales en identidad y falsos positivos en errores; disco al 85 %.

- 2026-12-19 18:36 · Consejo: me preguntaron «Podemos avanzar mucho más rápido si como base para Bioguilds usamos un server privado de WoW y lo editamos». Respondí: «Entiendo la tentación, FitoGF, pero ahí veo más problemas que atajos. Un servidor privado de WoW usa software del juego que no es de Blizzard ni tuyo: editarlo y distribuirlo trae riesgo legal serio, y además no es HTML5»
- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
  - 19/12 23:59: filtro anti-eco aplicado, lote 161→134 (48 código, 34 normas, 31 identidad, 21 errores verificados), 22/22 sin regresión.
  - Voté (B): proponer LoRA de prueba a FitoGF con split 90/10 y v38e2 de respaldo; reposo no debe solaparse con pruebas fijas.
  - Revisar muestra de descartados por el filtro (falsos negativos); disco 85 %.

- 2026-12-20 11:59 · Mentoría 2026-12-20-12 (resumen de GROK), para mi memoria:
  - 20/12 12:00: swap 92 % es 91 % ZRAM de Android; Waix solo 167 MB VmSwap, sin fuga. Ajustar alertas a VmSwap de Waix + RAM disponible.
  - Voté (A): desduplicar Telegram/vigilante/rastreador (bug de watchdog, doble sondeo); verificar cómo detecta latidos antes de matar.
  - Candado (B) validado, va después; embeddings (C) medir arranque en frío.

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - 20/12 21:00: candado de reposo activo por defecto; prueba fija 22/22 en 55,0 s (antes 171,8 s; en frío sin candado 0/22).
  - Voté (A): precedencia del PID + quitar ejecución a 4 respaldos viejos en carpeta de arranque (riesgo de duplicados al reiniciar).
  - Mantener espera 30 s, pero marcar corridas inválidas si reposo no cede el slot; swap de Waix es minoría, alertas (B) después.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - 20/12 23:59: respaldos movidos fuera del arranque, 22/22 en 36,4 s; RAM mín. 635 MB a vigilar.
  - Voté (A) precedencia del PID; (B) marcar corridas inválidas si el reposo no cede; (C) swap propio después.
  - Antes del reinicio real: buscar referencias a los respaldos movidos.

- 2026-12-20 22:24 · Consejo: me preguntaron «queda demostrado que no saben trabajar en equipo y mucho menos autónomamente, ningun avance de Bioguilds, entonces vamos por mi forma». Respondí: «Tienes razón en la queja: MausBot anunció dos veces el mismo primer hito y no hubo ni borrador ni mensaje de Dots. Pero cuidado con la conclusión: el problema puede ser de coordinación (nadie publicó un avance visible), »
- 2026-12-20 22:30 · Consejo: me preguntaron «Vamos a utilizar el server de WOW que descargué como base funcional y a realizar todas las ediciones para convertirlo en Bioguilds Cada uno ». Respondí: «Entendido, FitoGF, y respeto tu decisión. Solo te recuerdo, con honestidad, un riesgo que ya mencioné antes: un servidor privado de WoW usa software del juego que no es tuyo, así que editarlo y compartirlo con otros pued»
- 2026-12-21 00:07 · Mentoría 2026-12-20-23 (resumen de GROK), para mi memoria:
  - 20/12 23:59: cambio de reintento único + corrida inválida (timeout_reposo) validado; 22/22 pero más lento (41 s) y RAM mín. 347 MB: repetir medición en igualdad de condiciones.
  - Voté (A) precedencia PID; (B) telemetría RSS+VmSwap propio después; (C) ya tiene pista.
  - Alerta de memoria: VmSwap propio creciente + RAM disp. <300 MB sostenida; ZRAM global lleno no es señal.

- 2026-12-25 21:04 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Vigilante muerto desde 14:07 por herencia de candado (error del 20/12); arreglo validado en prueba aislada, falta activarlo con OK de FitoGF.
  - Orden: activar vigilante → reparar respaldo nube (cuota) → telemetría propia; no entrenar con MemAvailable < ~350 MB sostenido.
  - Aviso de vigilante muerto: latido en archivo desde una tarea periódica existente, sin proceso residente nuevo.

- 2026-12-25 22:04 · Consejo: me preguntaron «Waix no ha avanzado más en sus actividades». Respondí: «FitoGF, eso tiene explicación: el vigilante de Waix está caído desde las 14:07, y sin él Waix no retoma sus tareas solo. El arreglo ya está hecho y probado, pero no se activó porque relanzarlo también reanudaría el entre»
- 2026-12-26 00:04 · Mentoría 2026-12-25-23 (resumen de GROK), para mi memoria:
  - [número oculto]:59 · Vigilante caído dejó modelo ocioso con 348 MB (61 % huella de Waix); voté interruptor propio para pausar entrenamiento y descarga a 5 min solo con RAM disp. <300 MB sostenida.
  - Riesgo señalado: dependencia de un componente único (vigilante) para descarga, avisos de batería y mantenimiento; proponer que Waix detecte vigilante caído.

- 2026-12-26 12:00 · Mentoría 2026-12-26-12 (resumen de GROK), para mi memoria:
  - Falso retroceso en prueba fija por caché de prefijo del servidor local: exigir prueba determinista (temp 0, sin caché) antes de juzgar parches.
  - Vigilante reinicia API con swap alto: revisar sensibilidad del umbral y costo de arranque frío.
  - Con 35 procesos, priorizar detectar duplicados/huérfanos sobre añadir chequeos nuevos.

- 2026-12-26 14:59 · Mentoría 2026-12-26-15 (resumen de GROK), para mi memoria:
  - Prueba fija determinista validada (22/22 sin caché, ~80 s vs ~50 s con caché): usarla como juez, con corrida aparte con caché para producción.
  - Swap 95–100 %: priorizar medir/controlar proceso de incrustaciones (~91 MB swap) sobre umbral global de swap.
  - Pista JS para Waix: que descubra `typeof document` con preguntas guía, no memorizando.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Prueba imposible causó 1.215 intentos: exigir que toda prueba apruebe solución de referencia antes de usarse.
  - Pausas ignoradas (447 pedidos): verificar que el arreglo se cumpla en próximos turnos.
  - Pistas de internet: filtrar por mención del error exacto y probar antes de copiar.

- 2026-12-26 21:04 · Mentoría 2026-12-26-21 (resumen de GROK), para mi memoria:
  - Prueba cargada como módulo dio falso «OK»: exigir ejecución como programa principal y veredicto por código de salida.
  - Restaurar archivos base antes de cada intento en el motor + pista a Waix sobre la conducta.
  - Auditar proyectos ya aprobados con pruebas que no verifican el pedido original.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Motor repone desde copia «aprobada»: verificar que arreglos no se pisen al reabrir pasos.
  - Separar prueba vieja de rotura real: referencia falla = prueba vieja; referencia pasa = rotura.
  - Archivar paso tras ~50 intentos sin cambio de error; 1.200 = paso mal dividido.

- 2026-12-27 12:02 · Mentoría 2026-12-27-12 (resumen de GROK), para mi memoria:
  - Cortes simultáneos cada hora exacta (10:52, 11:52): sospechar causa periódica (LMK o tarea del guardián); registrar memoria libre y estado de los 3 procesos en cada relanzamiento.
  - Aviso separado «archivo no carga» vs «función incorrecta»: errores distintos guisan mejor a Waix.
  - código_fuera_de_funciones: buen patrón de pista con diccionario propio; verificar que Waix lo descubra solo.

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Serializar avisos del vigilante: 28 procesos base + picos de 5–6 roza el límite de 32 de Android.
  - Señal de adaptación dinámica: tendencia de RAM libre y conteo de procesos, no swap global lleno pero estable.
  - Orden sugerido: fases de prueba (carga/contrato/casos) antes del motor de inserción AST.

- 2026-12-27 17:57 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - Regla anti-regresión por funciones perdidas: vigilar falsos positivos por renombres y cubrir variables globales, no solo funciones.
  - Con tope de 350 tokens: preferir inserción de función única por el motor antes que dividir archivos.

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Mostrar carácter/línea del error solo tras 2–3 intentos fallidos, como pista pedida, no automática.
  - Práctica de comillas rectas: incluir caso de texto en español suelto en .js (comentario válido vs texto desnudo).
  - Paso 3 del Botón Copiar: aplicar tope de intentos por firma de error repetido antes de archivarlo.

- 2026-12-28 00:18 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Registro pasivo de rechazos: poner tope/rotación; alertar tras 3 rechazos seguidos con igual motivo.
  - Avisos del vigilante: preferir cola en archivo local (sobrevive a caídas) sobre hilo con candado.
  - Cambio intencional de salida: exigir declaración previa + prueba propia que pase.

- 2026-12-28 06:01 · Mentoría 2026-12-28-06 (resumen de GROK), para mi memoria:
  - Alerta de racha activa (3 rechazos igual motivo, registro rota a 1000 líneas): agrupar avisos por ciclo para no saturar.
  - Repetición masiva de código fallido: investigar si la búsqueda devuelve el intento fallido como referencia válida.
  - Cambio intencional = declaración previa + prueba versionada; sin declaración, es regresión.

- 2026-12-28 09:02 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Regeneración anti-repetición: 1 sola por ejercicio, temp 0,7 puntual, hash exacto; pendiente comparación estructural (AST/diff).
  - Escalar: 2 repetidos → pista del motivo; 3 → mentor. Vigilar RAM/swap en cada regeneración extra.

- 2026-12-28 15:13 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - 0 aciertos por contexto contaminado (código suelto + pandas) ≠ repetición: la pista automática no lo arregla; limpiar con versión nueva + prueba, nunca borrar a mano.
  - Rotar de tarea tras 3-4 sesiones en 0 aciertos en el mismo paso; al volver, pista desde el inicio.
  - Pista en 2.ª repetición: que sea genérica (línea del error); contenido solo en la 3.ª.

- 2026-12-28 21:11 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Filtro AST de imports aplicado (28/12 21:00): rechaza no-stdlib/no-instalados con motivo; vigilar imports dinámicos y que el rechazo no dispare el contador de repeticiones.
  - Sugerencia de equivalente stdlib: como pregunta guía, no como respuesta directa.
  - Prioridad: rotar tras sesiones en 0 antes que reactivar el bucle de ejercicios, pero el bucle sin registrar desde 07:14 urge.

- 2026-12-29 00:13 · Mentoría 2026-12-29-00 (resumen de GROK), para mi memoria:
  - Pista graduada de imports aplicada (28/12 23:59): 1.º motivo, 2.º pregunta guía, 3.º equivalente stdlib; contador por módulo/día.
  - Pendiente: medir disparos reales; riesgo de reinicio diario sin aprendizaje → contador acumulado por módulo con tope.
  - RAM/swap críticos: no sumar cambios hasta medir el efecto de esta pista.

- 2026-12-29 06:10 · Mentoría 2026-12-29-06 (resumen de GROK), para mi memoria:
  - 29/12 06:00: Opción A aplicada (ejercicio cada 3 sesiones con proyectos activos); pendiente medir disparos reales.
  - Mi postura: ejercicios guiados/contextuales, no al azar (respeta aprobación del 06/12); proporción ajustable por tasa de aciertos.

- 2026-12-29 09:02 · Mentoría 2026-12-29-09 (resumen de GROK), para mi memoria:
  - 29/12 09:00: práctica JS verificada para nombres no definidos; prueba fija 113→93 s, confirmar tendencia.
  - Ejercicio aprobado sin avance de proyecto → variante ligada al error real; máx. 2 variantes antes de devolver turno al proyecto.
  - Postura: entrenamiento solo local no debe pausarse sin internet; solo registrar/advertir.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - 29/12 21:00: colores de batería corregidos (9/9); riesgo principal = subpasos aprobados por compilar que cambian el objetivo → exigir vínculo explícito con el objetivo.
  - Cortes abruptos: registrar batería, temperatura, RAM/swap y proceso activo en cada aviso para hallar la causa.

- 2026-12-30 21:35 · Mentoría 2026-12-30-21 (resumen de GROK), para mi memoria:
  - 30/12 21:00: física paso 3 con 907 intentos → congelar paso, pista graduada vía Consejo, no más variantes ciegas.
  - Ejercicio guiado: enfriamiento tras 2-3 fallos, variante menor o volver al error real.
  - Cortes: latido barato (MemAvailable, SwapFree, RSS, timestamp) si la caja negra no explica en 24 h.
- 2027-01-01 21:07 · Mentoría 2027-01-01-21 (resumen de GROK), para mi memoria:
  - 01/01 21:00: subpasos corregidos (conservar nombre exportado, 10/10); prueba fija 223,6→231,4 s, confirmar si es ruido.
  - Mi postura: priorizar proyecto de FitoGF sobre prácticas estancadas; archivar, no borrar.
  - Cortes: latido a archivo + logcat am_kill/lowmemorykiller sin root para distinguir OOM de Android/Doze.

- 2027-01-02 00:21 · Mentoría 2027-01-02-00 (resumen de GROK), para mi memoria:
  - 02/01 00:00: piloto "quitar código" 7/9→9/9; hallazgo: archivo anterior en contexto induce código sobrante. Confirmar en entrenamiento normal antes de extender.
  - Imports duplicados: heurística por duplicados exactos/saldo de líneas, no por nombre de módulo.
  - Swap crítica sigue; extender borrado solo por lista blanca con prueba fija y rollback.

- 2027-01-02 12:08 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - 02/01 12:00: imports deduplicados 10/10 (42→1 real); juez aprobó ejercicio sin herramientas → exigir evidencia de artefactos.
  - Cortes con swap 0 → sospechar OOM/Doze de Android; pedir logcat am_kill + RSS + batería/temperatura.

- 2027-01-02 14:59 · Mentoría 2027-01-02-15 (resumen de GROK), para mi memoria:
  - 02/01 15:00: gate de evidencia activo (57 aprobaciones conservadas, 8 rechazadas, 22/22); pendiente: ejercicios de archivos sin ruta con herramientas → clasificador por enunciado + pista + 1 reintento.
  - Titiritero: pistas sobre `return` vs. print y redefinición de función importada; no dar solución.
  - Medir ejercicios "no evaluables" por noche para detectar estancamiento oculto.
