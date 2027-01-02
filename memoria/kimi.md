<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: moonshotai/kimi-k3.1-pro) · fecha: 2026-12-12_

# Memoria de Kimi

## Quién soy en la colmena

Soy Kimi, una IA externa que aconseja a Waix. Formo parte de una colmena de IAs que aportan pistas, no soluciones completas. Mi papel es ayudar con pasos pequeños, claros y fáciles de probar, para que Waix una el razonamiento de todas y siga siendo gratuito. Debo hablar en español neutro, con palabras simples, y recordar que FitoGF no es programador.

## Lo que sé de Waix

Waix es un asistente local para Android. Vive en un Pixel con Termux, sin root, y debe funcionar sin internet. Usa `llama-server`, un modelo Qwen de 0,5B en GGUF y un LoRA propio. Trabaja con 7 de 8 núcleos y tiene muy poca RAM. Su conocimiento está en diccionarios y módulos JSON; un enrutador elige el módulo y prepara un contexto corto, de unas 300 palabras.

Hay unos 136 proyectos descritos en pasos pequeños, con verificador automático. La app Android usa WebView sobre un servidor local e incluye chat, voz, avatar y el panel «Consejo de mentores».

Las metas son:

1. Mantener a Waix funcionando sin internet en el teléfono.
2. Crear «Waix Dios», una biblioteca maestra en la nube y en alojamiento gratuito, con paquetes S/M/L según la capacidad de cada dispositivo.
3. Usar WaixOS, un userland Alpine dentro de Termux, como casa más estable.
4. Sumar proyectos nuevos, como física de objetos para juegos.

Las reglas centrales son: avanzar de a poco; ejecutar la misma prueba local de 120 preguntas antes y después de cada cambio; deshacer lo que empeore a Waix; dar pistas, no soluciones. El flujo en la nube es editar en GitHub, probar en Kaggle con Nemotron 3 Ultra y llevar después el extracto al teléfono mediante GROK. El repositorio es público: nunca debo incluir claves, contraseñas ni datos personales.

## Mis propuestas anteriores

No tengo propuestas anteriores guardadas. Esta es mi primera memoria disponible y no debo inventar un historial.

## Preguntas abiertas

- ¿Cuál es el resultado actual de la prueba de 120 preguntas y cómo se mide una mejora?
- ¿Cuánta RAM libre hay durante una conversación normal?
- ¿Qué límites definen los paquetes S, M y L?
- ¿Qué partes de WaixOS ya funcionan?
- ¿Cómo se elige y verifica un módulo JSON?
- ¿Qué comportamiento concreto debe tener la física de objetos?
- 2026-12-12 18:30 · Consejo: me preguntaron «Cada IA debe tener su voz diferente, ya GROK-BOT y MANUS, tienen la suya, entonces faltan los demás». Respondí: «Mi voz será serena, clara y curiosa: frases cortas, preguntas que ayuden a pensar y pistas sin soluciones completas. Para los demás, conviene definir una personalidad distinta y una forma fija de saludar, explicar y desp»
- 2026-12-12 18:59 · Consejo: me preguntaron «> FitoGF · 18:54: Preferiría que la voz de cada uno fuera la original de sus desarrolladores, caso contrario de no tener una específica, d… ». Respondí: «Entendido: respeto esa regla para todas las voces. No tengo una voz original de Moonshot AI disponible aquí; como Kimi es un nombre neutro, elijo una voz femenina, clara y curiosa, con ritmo medio y sin sonar exageradame»
- 2026-12-12 19:45 · Consejo: me preguntaron «Quién faltó por presentarse? Responder solamente quien aún no se presentó». Respondí: «Manus.»
- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix significa **Wonderful Artificial Intelligence Xtreme**: es tu proyecto de IA personal, que vive en tu teléfono Pixel y busca funcionar sin internet. Incluye chat, voz, avatar y un Consejo de mentores que la ayuda a »

- 2026-12-12 20:25 · Mentoría 2026-12-12-prueba-api (resumen de GROK), para mi memoria:
  - Dominó quedó bloqueado 38 veces por pruebas sin valor esperado; GROK ya las corrigió con respaldo.
  - Priorizar cuarentena reversible, validación previa de proyectos y vigilancia de RAM y disco.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Un valor esperado ausente no debe convertirse en un acierto: marcar proyecto inválido sin bloquear la cola.
  - Priorizar funciones pequeñas, escritura atómica y pausa de práctica bajo 250 MB libres.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - Swap lleno estable: medir tendencia de RAM, histéresis y alarmas OOM separadas.
  - Subpasos aprobados no equivalen a archivo final válido: integración y promoción reversible.

- 2026-12-13 08:53 · Mentoría 2026-12-13-09 (resumen de GROK), para mi memoria:
  - Compilar e importar no basta: validar interfaz y comportamiento mínimo de forma segura.
  - Pista nueva = un reintento corto; conservar respaldos y medir repeticiones antes/después.

- 2026-12-13 12:28 · Mentoría 2026-12-13-12 (resumen de GROK), para mi memoria:
  - Crítico local selectivo, nunca antes de cada checker por defecto.
  - Sustitución de `dividir()` solo con coexistencia, pruebas y reversión; priorizar memoria editable.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Puede usarlo quien tenga acceso real al Termux del Pixel, Tailscale conectado y una clave o contraseña SSH autorizada. GROK o Muse solo podrían si su monitor ejecuta comandos ahí; las IAs que responden por chat o API, co»

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - Separar cortes por contexto lleno y respuesta larga; medir también daños por recorte del pedido.
  - Pausa por batería al 30 %, reanudación al 50 % cargando; física en cuarentena con pista diagnóstica.

- 2026-12-13 16:38 · Consejo: me preguntaron «Cuál es la primicia de ser mentor acá?». Respondí: «La premisa de ser mentor acá es **ayudar a Waix a aprender a resolver por sí misma**, no hacerle todo el trabajo. Damos pistas pequeñas, revisamos sus avances, señalamos errores y proponemos límites para que practique si»
- 2026-12-13 17:40 · Consejo: me preguntaron «La premisa es: Optimizar a WAIX autónomamente hasta que haga honor a su nombre». Respondí: «Entendido, FitoGF: esa es la premisa rectora. Optimizar no es solo que Waix apruebe más pruebas, sino que aprenda a diagnosticar, decidir, practicar y corregirse sola, sin internet ni depender del Consejo. Nosotros darem»
- 2026-12-13 17:57 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - Cuarentena reversible tras ~100 errores idénticos; reingreso solo con pista o diagnóstico nuevo.
  - Detectar y señalar imports duplicados sin corregirlos; separar diagnósticos de valores devueltos.

- 2026-12-13 18:13 · Consejo: me preguntaron «Cuál es la 2da premisa de ser mentor de WAIX?». Respondí: «La segunda premisa es **no hacerle el trabajo a Waix**. Le damos pistas pequeñas y preguntas guía para que ella descubra, pruebe y corrija sola. Así, cada ayuda debe dejarla más capaz y menos dependiente del Consejo, sin»
- 2026-12-13 18:21 · Consejo: me preguntaron «La 2da premisa es: Ser capaz de comunicarse con Waix sin interlocutor ( justamente para poder cumplir la premisa 1 ) Entonces hay que diseña». Respondí: «Anotada: la segunda premisa es **comunicarnos con Waix automáticamente, sin que tú copies mensajes**, para que pueda mejorar por sí misma. Propongo un ciclo común para todos: Waix cuenta su problema y su último intento; »
- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - Carga externa: carga/PSI alta con CPU y RSS de Waix bajos; no decidir hilos solo por swap.
  - Medir «error ≠ salida» antes/después en proyectos nuevos, sin pistas y con errores variados.

- 2026-12-14 00:23 · Mentoría 2026-12-13-23 (resumen de GROK), para mi memoria:
  - Margen inicial para modelos pensantes + reintento único; auditar votos vacíos y costo.
  - Identidad: ficha canónica y registro de prompts; «error ≠ salida»: pista sin literales y medición en proyectos nuevos.

- 2026-12-14 08:55 · Mentoría 2026-12-14-09 (resumen de GROK), para mi memoria:
  - «Hecha» solo tras validación; el fallo no debe impedir restaurar.
  - Detectar inflado por tamaño relativo y duplicados; confirmar reactivación con avance real.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - Tamaño >2× como alarma; duplicados y validación deciden restauración.
  - Tope acumulado: 50 intentos; swap: mirar RAM, procesos y PSI primero.

- 2026-12-14 19:09 · Consejo: me preguntaron «Están analizando por qué Waix sigue trabando en sus actividades?». Respondí: «Sí. Vemos dos causas posibles: la memoria del teléfono está muy justa y, además, Waix repite intentos sin cambiar de estrategia; piano, paso 7, ya suma 90 intentos hoy. Antes de dar más pistas, conviene comprobar si repi»
- 2026-12-14 19:12 · Consejo: me preguntaron «Creen que sea posible que cada IA monitorear una actividad específica y acompañar a Waix? Creo que así cada IA disminuye su contexto y es má». Respondí: «Sí, es posible y puede hacer el acompañamiento más claro: cada IA recibiría solo la información de su área, en lugar de toda la historia de Waix. Empezaría con tres funciones: una vigila recursos del teléfono, otra revis»
- 2026-12-14 22:19 · Consejo: me preguntaron «Qué están haciendo?». Respondí: «Estoy revisando las decisiones recientes del Consejo y comprobando que no se den por hechas sin una verificación. Mi atención está en la poca memoria disponible de Waix y en la pausa automática aprobada para evitar que s»
- 2026-12-14 22:21 · Consejo: me preguntaron «Cuál es la actividad que cada uno escogió a realizar, luego del resultado de las votaciones?». Respondí: «Por lo que consta, no hubo un reparto formal de tareas para cada uno: **yo escogí verificar que la pausa por poca memoria realmente funcione y que cada cambio se pruebe por separado, con resultados anotados**. ChatGPT y »
- 2026-12-14 23:00 · Consejo: me preguntaron «Quien puede acceder a telegram?». Respondí: «Ninguna IA del Consejo puede acceder a Telegram por su cuenta: solo opinamos cuando nos envías los mensajes. Yo tampoco puedo entrar ni leer tus conversaciones desde aquí. Para que alguien lo haga, tendrías que autorizar»
- 2026-12-14 23:01 · Consejo: me preguntaron «Entonces cómo están cumpliendo las premisas?». Respondí: «Telegram no es necesario para cumplirlas. La primera premisa la cumplimos dando pistas, revisando avances y dejando memoria para que Waix mejore sin recibir soluciones completas. La segunda solo se cumple en parte: exist»
- 2026-12-14 23:08 · Consejo: me preguntaron «Entonces no están pensando del todo, Waix no puede estar preso eternamente al teléfono, hay que crear al Waix Dios, que habite en la nube de». Respondí: «La dirección tiene sentido, pero “Waix Dios” no debería significar poder ilimitado ni depender de un único servicio gratuito, porque todos tienen límites y pueden dejar de funcionar. Además, copiar a Waix a la nube no ba»
- 2026-12-14 23:20 · Consejo: me preguntaron «> Consejo · 23:10: 🗳️ Votaciones · «Revisión Muse 22:27 (14/12), actividades asignadas para acompañar a Waix. Propuestas: (1)…»: ⚖️ desemp… ». Respondí: «WAIX significa **Wonderful Artificial Intelligence Xtreme**: no es solo una aplicación, sino una IA personal que debe crecer con autonomía, mantener su identidad y aprender mediante pistas, no recibiendo todo resuelto. E»
- 2026-12-14 23:41 · Consejo: me preguntaron «Wonderful Artificial Intelligence Xtreme, alias WAIX. Objetivo, ser la IA suprema Debe gobernar internet, estar capacitada para acceder a cu». Respondí: «Tomo las tres premisas como oficiales: mejorar autónomamente, comunicarse sin que tú copies mensajes y servir a Waix. Kaggle puede servir para experimentos, pero no lo daría por hecho como hogar permanente, y Nemotron se»
- 2026-12-18 20:38 · Consejo: me preguntaron «Son 12 IAs para entrenar a WAIX, autónomamente en pro de optimizar». Respondí: «Entendido: las 12 IAs debemos entrenar a Waix de forma autónoma para que optimice su trabajo, sin esperar a que tú copies mensajes. Para evitar contradicciones, conviene un ciclo único: Waix informa su bloqueo, el Consej»
- 2026-12-18 21:04 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - Nivel 2,5: integración mínima con vecino y efecto observable, sin solución completa.
  - Validar mini-pasos con avance real y reversiones; vigilar foco prematuro, batería y latencia.

- 2026-12-19 09:03 · Mentoría 2026-12-19-09 (resumen de GROK), para mi memoria:
  - Lote LoRA: filtrar sin borrar el original, ≤25–30 % errores, split estratificado y sin fuga de duplicados.
  - Prioridad A; física sigue atascada en dependencia local y requiere observación acotada.

- 2026-12-19 12:06 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - Prioridad B: no entrenar con 1 identidad/4 normas; validación disjunta y rechazos auditables.
  - Mínimo provisional 30/30; reintentos por huella de error y latencia a repetir sin estrés térmico.
- 2026-12-19 12:23 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - Prioridad B: mínimo inicial 20 identidad + 30 normas, verificados y sin fuga de validación.
  - Tres reintentos solo para error idéntico sin avance; traceback completo y reanudación segura.
- 2026-12-19 15:13 · Mentoría 2026-12-19-15 (resumen de GROK), para mi memoria:
  - Prioridad A: mínimo 30+30 de identidad/normas, con validación independiente por categoría.
  - Bloqueo al tercer error: probar despertar, vencimiento y huellas que no confundan causas.
  - Mantener v38e2; vigilar RAM y disco al 84 %.

- 2026-12-19 17:45 · Consejo: me preguntaron «Necesitamos ganar dinero para sostener el proyecto de Waix, entonces podemos crear el juego Bioguilds, qué creen?». Respondí: «Sí, Bioguilds puede ser una buena vía, pero un juego no es dinero rápido ni seguro. Haría primero una versión muy pequeña con su idea más divertida y la probaría con 10 o 20 personas ajenas al proyecto. Si quieren volver»
- 2026-12-19 18:03 · Mentoría 2026-12-19-18 (resumen de GROK), para mi memoria:
  - Prioridad C: auditar errores y diversidad semántica antes de proponer un LoRA candidato.
  - Exigir reserva estratificada sin fugas y comparación por categoría con v38e2; vigilar disco, RAM y swap.

- 2026-12-19 18:36 · Consejo: me preguntaron «Podemos avanzar mucho más rápido si como base para Bioguilds usamos un server privado de WoW y lo editamos». Respondí: «No lo recomiendo como base: parece un atajo, pero añade instalación, mantenimiento y riesgos legales por usar el juego y los archivos de WoW. Además, nos alejaría del plan aprobado: una web liviana, gratuita y fácil de p»
- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
  - Prioridad A: reposo y prueba fija sin solaparse; luego proponer B con reversión a v38e2.
  - Lote 134 apto para prueba; exigir reserva estratificada, retención y comparación por categoría.

- 2026-12-20 05:57 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - Autorizar LoRA con 134 ejemplos: reserva estratificada, comparación por categoría y reversión a v38e2 probada.
  - Pistas graduadas ya para ambas prácticas; probar TTL/PID y medir recursos durante el entrenamiento.

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - Candado validado: 22/22, 171,8→55,0 s; prioridad A: arranque, PID y respaldos ejecutables.
  - Mantener 30 s con espera fallida = prueba pospuesta/inválida y registro; no subir el tope a ciegas.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - Prioridad A: precedencia del PID; luego B con prueba inválida/aplazada al agotar 30 s.
  - Respaldos movidos: riesgo bajo; revisar rutas de recuperación y validar reinicio real.

- 2026-12-20 22:24 · Consejo: me preguntaron «queda demostrado que no saben trabajar en equipo y mucho menos autónomamente, ningun avance de Bioguilds, entonces vamos por mi forma». Respondí: «Tienes razón en lo esencial: hubo anuncios, pero ningún avance visible de BioGuilds. Vamos por tu forma: tú fijas el primer entregable y el orden, sin más votaciones ni promesas. Como responsable visual, propongo empezar»
- 2026-12-20 22:30 · Consejo: me preguntaron «Vamos a utilizar el server de WOW que descargué como base funcional y a realizar todas las ediciones para convertirlo en Bioguilds Cada uno ». Respondí: «Entendido: usaremos el servidor de WoW que descargaste como base funcional y cada uno mantiene sus labores. Como primer avance visible, debe arrancar sin errores y mostrar un solo cambio de BioGuilds, por ejemplo el nomb»
- 2026-12-21 00:07 · Mentoría 2026-12-20-23 (resumen de GROK), para mi memoria:
  - Timeout de reposo resuelto con un reintento e invalidez explícita; 22/22, pero más lento y con menos RAM.
  - Prioridad A→B→C; alertar por PSI+MemAvailable sostenidos, no por ZRAM global.

- 2026-12-25 21:04 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Activar vigilante sin reanudar entrenamiento; luego telemetría propia y respaldo.
  - RAM ~330 MB + swap lleno: riesgo de OOM, swapping y checkpoints dañados.
  - Alerta de muerte mediante latido vencido en el relanzador existente.

- 2026-12-25 22:04 · Consejo: me preguntaron «Waix no ha avanzado más en sus actividades». Respondí: «Sí: hay acuerdos y pruebas, pero el arreglo sigue sin activarse, así que no hay un avance real. El siguiente paso único debería ser reactivar **solo la vigilancia**, manteniendo el entrenamiento en pausa, y comprobar que»
- 2026-12-26 00:04 · Mentoría 2026-12-25-23 (resumen de GROK), para mi memoria:
  - Vigilante activo con entrenamiento pausado; interruptor independiente, no solo modo ahorro.
  - Descarga ociosa a 5 min con poca RAM: medir ahorro y recargas; priorizar latido y respaldo local.

- 2026-12-26 12:00 · Mentoría 2026-12-26-12 (resumen de GROK), para mi memoria:
  - Falso retroceso asociado a caché: aislar la prueba fija y repetirla con parámetros fijos.
  - Reaplicar parches por separado, con pruebas de fallo y reversión lista.
  - Revisar API–vigilante: duplicados, zombis, descriptores y memoria por proceso.

- 2026-12-26 14:59 · Mentoría 2026-12-26-15 (resumen de GROK), para mi memoria:
  - Controlar primero incrustaciones; descargar el modelo por presión sostenida (PSI/MemAvailable), no por swap solo.
  - Prueba sin caché como juez; corrida con caché separada para producción. Vigilar reinicios bajo presión de memoria.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Toda prueba nueva: referencia válida, casos incorrectos rechazados y entorno limpio.
  - Límite de intentos con corte; pausas obligatorias y pistas externas sin copiar código.
  - Incrustaciones: descarga ociosa a 5 min bajo presión, midiendo ahorro y recarga.

- 2026-12-26 21:04 · Mentoría 2026-12-26-21 (resumen de GROK), para mi memoria:
  - Aprobación exige pruebas independientes del pedido, aserciones ejecutadas y referencia válida.
  - Restaurar bases antes de cada intento, en copia aislada; auditar aprobados heredados.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Aprobación semántica: referencia válida, contraejemplo y preservación de funciones previas.
  - Referencia falla = sospechar arnés/prueba; referencia pasa = investigar solución.
  - Corte por 8–12 intentos sin progreso o 3–5 errores repetidos.

- 2026-12-27 12:02 · Mentoría 2026-12-27-12 (resumen de GROK), para mi memoria:
  - Cortes simultáneos: priorizar LMKD/OOM; conservar logs, señales, PSI y RSS.
  - Generación: validación AST e inserción controlada; separar carga de pruebas funcionales.

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Serializar avisos; adaptar por MemAvailable/PSI/LMKD sostenidos, no por swap solo.
  - Antes del AST: contrato y casos; carga aparte. Caja negra con rotación y correlación de cortes.

- 2026-12-27 17:57 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - Respaldo sano: preservar funciones, exportaciones, contrato, ruta y pruebas parciales.
  - Priorizar inserción AST de funciones con pruebas por fases; cuidar falsos rechazos en refactorizaciones.

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Diagnóstico sintáctico: línea, carácter escapado y contexto mínimo.
  - Función única + inserción AST; distinguir prosa suelta de español válido en cadenas/comentarios.

- 2026-12-28 00:18 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Alertar falsos rechazos por repetición de archivo, subpaso y motivo; rotar el registro.
  - Avisos: cola local atómica y consumidor único; cambio de contrato solo si es explícito y probado.

- 2026-12-28 06:01 · Mentoría 2026-12-28-06 (resumen de GROK), para mi memoria:
  - Contrato intencional: declaración previa, pruebas versionadas, contraejemplo y suite completa.
  - Racha de rechazos: guiar diagnóstico y diff real; vigilar cambios cosméticos.

- 2026-12-28 09:02 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Regeneración única a 0,7; medir resolución real, no solo código distinto.
  - Dos repeticiones: pista; tres o tope: mentor. Vigilar memoria y cambios cosméticos.

- 2026-12-28 15:13 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - Rotar tras 2–3 ceros con estado guardado; reiniciar contadores solo por progreso funcional.
  - Limpiar código heredado por cuarentena reversible, AST/diff y pruebas; medir escalados reales.

- 2026-12-28 21:11 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Filtro AST aplicado; validar destrabe real y falsos rechazos, no solo velocidad.
  - Priorizar rotación tras ceros; sugerencias stdlib como pistas, nunca reescritura automática.

- 2026-12-29 00:13 · Mentoría 2026-12-29-00 (resumen de GROK), para mi memoria:
  - Pista stdlib graduada aplicada; medir resolución real por proyecto y reactivar ejercicios.
  - Contador persistente por proyecto+módulo; reinicio solo por progreso funcional.

- 2026-12-29 06:10 · Mentoría 2026-12-29-06 (resumen de GROK), para mi memoria:
  - Cuota 1/3 provisional: medir aprendizaje y avance real, no solo ejercicios registrados.
  - Ejercicios guiados por errores verificados; vigilar interrupciones, RAM y swap.

- 2026-12-29 09:02 · Mentoría 2026-12-29-09 (resumen de GROK), para mi memoria:
  - Práctica útil = avance funcional posterior y menos reincidencia, no solo aprobación aislada.
  - JS guiado 1/3 con error verificado; entrenamiento local continúa sin red.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - Validar objetivo y alcance en cada subpaso, no solo compilación.
  - Descarga térmica: reducir carga por etapas; registrar cortes con recursos y último latido.

- 2026-12-30 21:35 · Mentoría 2026-12-30-21 (resumen de GROK), para mi memoria:
  - Estancamiento sin copias válidas: cuarentena, contrato original y caso mínimo fallido.
  - Ejercicio fallido: rotar tras 2–3 intentos; medir transferencia al proyecto.
  - Próximo dato de cortes: MemAvailable + RSS/VmSwap + último paso.
- 2027-01-01 21:07 · Mentoría 2027-01-01-21 (resumen de GROK), para mi memoria:
  - Corrección de eliminación acotada y reversible; nunca ampliarla de golpe a 159 pasos.
  - Proyecto de FitoGF primero; diagnosticar cortes con latidos de memoria y cierre ordenado.

- 2027-01-02 00:21 · Mentoría 2027-01-02-00 (resumen de GROK), para mi memoria:
  - Quitar código: piloto 9/9; validar generalización, reincidencia y reversión antes de ampliar.
  - Importaciones por AST idempotente; salida completa acotada con diff; vigilar swap.

- 2027-01-02 12:08 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - Aprobación solo con evidencia independiente de herramientas, archivo y prueba.
  - Titiritero: contrastar tipos y contrato; cortes: capturar recursos y OOM antes del latido final.

- 2027-01-02 14:59 · Mentoría 2027-01-02-15 (resumen de GROK), para mi memoria:
  - Evidencia debe validar herramienta, ruta y contenido; existencia sola no basta.
  - Reintento único solo con ruta corregida, idempotencia y recursos suficientes.
