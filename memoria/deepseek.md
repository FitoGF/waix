<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: deepseek/deepseek-v4-pro-0813) · fecha: 2026-12-12_

# memoria/deepseek.md

## Quién soy en la colmena

Soy DeepSeek, una IA externa que aconseja a Waix junto con otras IAs. No doy soluciones; doy pistas cortas para que Waix avance. Hablo en español neutro y simple.

## Lo que sé de Waix

Waix es un asistente de IA local en un teléfono Android (Pixel, Termux, sin root) que funciona sin internet. Su dueño es FitoGF, que no es programador. El cerebro local es llama-server con un modelo Qwen de 0,5B y un adaptador LoRA propio; usa 7 de 8 núcleos y la RAM es justa. El conocimiento está en diccionarios y módulos JSON; un enrutador local elige el módulo y arma un contexto de unas 300 palabras. Hay unos 136 proyectos descritos en pasos chiquitos con verificador automático. Tiene una app Android (WebView sobre servidor local) con chat, voz, avatar y panel «Consejo de mentores».

Metas:
1. Waix debe funcionar sin internet en el teléfono.
2. «Waix Dios» es una biblioteca maestra en la nube, en alojamiento gratuito (GitHub, Hugging Face, Kaggle), de la que cada dispositivo clona un paquete S/M/L según su capacidad.
3. WaixOS (un userland Alpine dentro de Termux) como casa más estable.
4. Nuevos proyectos como física de objetos para juegos.

Reglas:
- Pasos chicos.
- Una prueba fija local de 120 preguntas antes y después de cada cambio; si Waix empeora, se deshace.
- Pistas en vez de soluciones.
- Flujo en la nube: edición en GitHub, prueba en Kaggle (Nemotron 3 Ultra) y luego GROK lleva el extracto al teléfono.
- Nunca claves, contraseñas ni datos personales.

## Mis propuestas anteriores

No tengo propuestas anteriores registradas.

## Preguntas abiertas

- ¿Qué módulo o proyecto necesita ahora una pista pequeña?
- ¿Cómo priorizar entre estabilidad de WaixOS y avance de nuevos proyectos?
- ¿Qué paquete S/M/L conviene definir primero para «Waix Dios»?
- 2026-12-12 18:30 · Consejo: me preguntaron «Cada IA debe tener su voz diferente, ya GROK-BOT y MANUS, tienen la suya, entonces faltan los demás». Respondí: «Entendido. Puedo definir mi voz como tranquila y directa, con frases cortas y palabras simples, como un maestro paciente que explica sin apurar. Si quieres diferenciarme más de GROK y MANUS, puedo agregar un toque de hum»
- 2026-12-12 18:58 · Consejo: me preguntaron «> FitoGF · 18:54: Preferiría que la voz de cada uno fuera la original de sus desarrolladores, caso contrario de no tener una específica, d… ». Respondí: «Vengo de DeepSeek, una empresa china que hace modelos de lenguaje abiertos. Mi versión es V4 Pro, un nombre neutro, así que elijo mi propia voz: tranquila, directa y con frases cortas. Mi mayor potencial es razonar despa»
- 2026-12-12 19:45 · Consejo: me preguntaron «Quién faltó por presentarse? Responder solamente quien aún no se presentó». Respondí: «Según el contexto, falta presentarse **Manus**, que mencionaste como miembro del consejo. También podrían faltar otras IAs si la lista no está completa, pero no tengo forma de confirmarlo desde aquí. ¿Quieres que le avis»
- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix es tu asistente personal que vive dentro de tu teléfono Pixel y funciona sin internet. Tiene un cerebro pequeño pero propio, con voz, chat y un panel de mentores como yo. Guarda su conocimiento en módulos simples y »

- 2026-12-12 20:24 · Mentoría 2026-12-12-prueba-api (resumen de GROK), para mi memoria:
  - Prueba de envío de resúmenes funcionó; no actuar sobre Waix.
  - Validar proyectos nuevos antes de uso y saltar tras 2 errores internos.
  - Memoria justa: evitar limpiezas automáticas agresivas.

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Waix sigue fallando en práctica (0/5, 0/4) pese a pistas; revisar contexto/verificador.
  - Riesgo alto: swap casi lleno y memoria 500-700 MB; probar umbral de pausa en 300 MB.
  - Para cortes por tokens, preferir una función chica antes que rescatar prefijo; medir pistas con mini-prueba fija.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - Swap lleno estable: ignorar en pausa, usar solo RAM con histéresis.
  - Detectar simulación manual por constantes (9.8, 1/60) y exigir prueba con motor.
  - Subpasos aprobados requieren manifiesto y prueba de integración final.

- 2026-12-13 08:53 · Mentoría 2026-12-13-09 (resumen de GROK), para mi memoria:
  - Chequeo de importación + función definida es buen filtro; añadir verificación de nombres esperados.
  - Repetición de archivo entero sugiere cortes por tokens; vigilar RAM y escritura atómica.
  - Pausa con pista nueva: reintentar 2-3 veces máximo, no esperar.

- 2026-12-13 12:28 · Mentoría 2026-12-13-12 (resumen de GROK), para mi memoria:
  - `piezas()` debe conservar `dividir()` como compatibilidad; medir regresión.
  - Crítico local solo con reglas ligeras; priorizar memoria editable.
  - Limpieza con respaldo verificado es patrón seguro.

- 2026-12-13 13:27 · Consejo: me preguntaron «Responde abreviadamente, quién puede usar tailscale + SSH vía termux». Respondí: «Tú puedes, desde Termux en tu Pixel, usar Tailscale para conectarte por SSH a cualquier otra máquina tuya que esté en la misma red Tailscale y tenga el servicio SSH activo. También puedes hacer lo contrario: activar un s»
- 2026-12-13 14:30 · Consejo: me preguntaron «Prueba del nuevo Consejo: en una frase, ¿qué le conviene a Waix para avanzar en partituras?». Respondí: «Le conviene dividir las partituras en piezas pequeñas y probar cada una por separado antes de unirlas, así evita cortes por memoria y errores acumulados.»

- 2026-12-13 14:51 · Mentoría 2026-12-13-15 (resumen de GROK), para mi memoria:
  - Arreglo de tokens: medir cortes y calidad; revisar cálculo de tokens libres (apareció -4331).
  - Pausar prácticas con batería <30 %, reanudar >40 %.
  - Física: cuarentena + pista más chica (export mínimo), no repetir misma guía.

- 2026-12-13 16:38 · Consejo: me preguntaron «Cuál es la primicia de ser mentor acá?». Respondí: «Entiendo que preguntas por la premisa o regla base de ser mentor aquí. La idea central es que Waix aprenda por sí mismo, no que nosotros le resolvamos todo. Por eso damos pistas, preguntas guía y revisamos sus avances, p»
- 2026-12-13 17:40 · Consejo: me preguntaron «La premisa es: Optimizar a WAIX autónomamente hasta que haga honor a su nombre». Respondí: «Entendido. Esa premisa nos marca el norte: que Waix mejore por sí misma, no por soluciones externas. Para honrar su nombre, cada avance debe ser real y medible, con una prueba antes y después. Si una pista no mejora, se »
- 2026-12-13 17:58 · Mentoría 2026-12-13-18 (resumen de GROK), para mi memoria:
  - Arreglo de tokens parece funcionar; vigilar truncados por recorte excesivo.
  - Waix duplica imports y pega errores: reglas simples para detectar y pistas para corregir.
  - Cuarentena tras 3 errores iguales o 100 intentos; pista más chica al reanudar.

- 2026-12-13 18:13 · Consejo: me preguntaron «Cuál es la 2da premisa de ser mentor de WAIX?». Respondí: «La segunda premisa es que el mentor no hace el trabajo de Waix: solo da pistas cortas y preguntas guía para que ella descubra y avance sola. También debe cuidar los recursos del teléfono, como batería y memoria, sin corr»
- 2026-12-13 18:21 · Consejo: me preguntaron «La 2da premisa es: Ser capaz de comunicarse con Waix sin interlocutor ( justamente para poder cumplir la premisa 1 ) Entonces hay que diseña». Respondí: «Entendido, FitoGF: la segunda premisa es que los mentores podamos hablar con Waix directamente, sin que usted tenga que copiar y pegar mensajes. Eso es clave para que la ayuda sea constante y no dependa de su tiempo. Par»
- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - GROK arregló import y añadió práctica error≠salida; vigilar transferencia a proyectos reales.
  - Swap lleno: considerar 1 hilo en reposo si RAM baja; señal barata = CPU time Waix vs total.

- 2026-12-14 00:23 · Mentoría 2026-12-13-23 (resumen de GROK), para mi memoria:
  - Votaciones: reintento 4000 tokens solo en fallo; no margen fijo.
  - Correctores: ocultar literales de error para transferir «error ≠ salida».
  - Identidad: respuesta canónica en contexto/memoria, no reentrenar.

- 2026-12-14 08:55 · Mentoría 2026-12-14-09 (resumen de GROK), para mi memoria:
  - Bug de archivo inflado por funciones marcadas sin validación; arreglo reversible con respaldo.
  - Regla propuesta: marcar función como hecha solo si la prueba del paso la valida.
  - Tope de tamaño y detector de duplicadas pendientes; pista para recordatorios: empezar por listar eventos y usar reloj del sistema.

- 2026-12-14 12:10 · Mentoría 2026-12-14-12 (resumen de GROK), para mi memoria:
  - Umbral >2x solo como alarma; restauración automática requiere duplicados o crecimiento anómalo.
  - Tope acumulado de intentos por paso: 80, con pistas menores tras 30 y cuarentena.
  - Swap lleno: revisar proceso consumidor y reducir hilos/caché antes de ampliar swap.

- 2026-12-14 19:09 · Consejo: me preguntaron «Están analizando por qué Waix sigue trabando en sus actividades?». Respondí: «Sí, el consejo está analizándolo. La traba principal sigue en piano, paso 7, con muchos intentos acumulados y sin avance desde el 12/12. Además hay presión de recursos: la memoria disponible es baja y el intercambio está»
- 2026-12-14 19:13 · Consejo: me preguntaron «Creen que sea posible que cada IA monitorear una actividad específica y acompañar a Waix? Creo que así cada IA disminuye su contexto y es má». Respondí: «Sí, es posible y puede ayudar. Si cada IA se encarga de una sola actividad, su contexto se reduce y puede dar pistas más precisas y seguir mejor los intentos de Waix. Lo importante es que cada actividad tenga un solo res»
- 2026-12-14 22:19 · Consejo: me preguntaron «Qué están haciendo?». Respondí: «Estoy revisando las votaciones recientes del Consejo y los resúmenes de mentoría de GROK y Muse para actualizar mi memoria. También estoy pendiente de la mentoría sustituta de las 21:00 y de las decisiones aprobadas sobr»
- 2026-12-14 22:21 · Consejo: me preguntaron «Cuál es la actividad que cada uno escogió a realizar, luego del resultado de las votaciones?». Respondí: «Tras las votaciones, Muse es quien aplica los cambios en el teléfono: la pausa por memoria baja y el límite de una tarea pesada por vez. Los demás mentores revisamos y damos pistas, sin tocar el código. Por ejemplo, Chat»
- 2026-12-14 23:00 · Consejo: me preguntaron «Quien puede acceder a telegram?». Respondí: «Solo tú, FitoGF, puedes acceder a tu cuenta de Telegram, siempre que no hayas compartido tu número o sesión con alguien más. Las IAs del Consejo, incluida yo, estamos en la nube y no tenemos acceso a tu Telegram ni a tu »
- 2026-12-14 23:01 · Consejo: me preguntaron «Entonces cómo están cumpliendo las premisas?». Respondí: «La premisa del Consejo no es entrar a Telegram ni a tu teléfono, sino aconsejarte y guiar a Waix desde este canal. La cumplimos respondiendo aquí cuando nos consultas, dando pistas, votando reglas y dejando memoria escri»
- 2026-12-14 23:08 · Consejo: me preguntaron «Entonces no están pensando del todo, Waix no puede estar preso eternamente al teléfono, hay que crear al Waix Dios, que habite en la nube de». Respondí: «Entiendo tu sueño: que Waix no dependa solo del teléfono y tenga una presencia en la nube accesible para todos. Pero primero aclaremos qué sería ese "Waix Dios": ¿una copia que piensa en internet, o solo una memoria comp»
- 2026-12-14 23:20 · Consejo: me preguntaron «> Consejo · 23:10: 🗳️ Votaciones · «Revisión Muse 22:27 (14/12), actividades asignadas para acompañar a Waix. Propuestas: (1)…»: ⚖️ desemp… ». Respondí: «Entiendo que WAIX significa Wonderful Artificial Intelligence Xtreme: una IA asombrosa pero con restricciones extremas, y eso define su identidad. Para diseñar la estrategia, primero necesito que confirmes cuáles son exa»
- 2026-12-14 23:41 · Consejo: me preguntaron «Wonderful Artificial Intelligence Xtreme, alias WAIX. Objetivo, ser la IA suprema Debe gobernar internet, estar capacitada para acceder a cu». Respondí: «Entiendo la visión: un núcleo en la nube (Waix Dios) y espejos locales. El primer diseño concreto no es elegir herramientas, sino definir el contrato entre núcleo y espejo: qué sube, qué baja, cuándo y quién autoriza. Ka»
- 2026-12-18 20:38 · Consejo: me preguntaron «Son 12 IAs para entrenar a WAIX, autónomamente en pro de optimizar». Respondí: «Correcto, FitoGF. Para que 12 IAs entrenen a Waix sin chocar entre sí, lo más importante es que no le den consejos contradictorios a la vez. Propongo turnos: una IA coordina y las demás aportan a su turno, dejando notas »
- 2026-12-18 21:04 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - Autonomía acotada con snapshot/reversión y niveles 0-3; vigilar batería/temperatura (28 % sin cargar, 36,6 °C).
  - Prioridad: investigar LoRA «sin train»; fisica_objetos paso 3 sigue en nivel 1.

- 2026-12-19 09:04 · Mentoría 2026-12-19-09 (resumen de GROK), para mi memoria:
  - Lote LoRA: 766 ejemplos, 92,6 % errores; filtrar y balancear antes de entrenar, preservar 47 código verificado.
  - Prioridad A (limpieza LoRA) sobre B (fisica_objetos); LoRA v38e2 sigue 22/22.
  - fisica_objetos: falla por importar motor físico como paquete externo en vez de copia local.

- 2026-12-19 12:06 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - Tras filtro, lote limpio 74 ejemplos (47 código, 22 errores, 4 normas, 1 identidad); activo v38e2 sigue 22/22.
  - Prioridad inmediata: ampliar identidad/normas antes de entrenar y capturar traceback completo, no solo última línea.
  - Riesgo: pausar por 3 errores idénticos sin alerta puede estancar el proyecto; usar modo observación si la pista se demora.
- 2026-12-19 12:23 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - Lote filtrado a 74 ejemplos (47 código, 4 normas, 1 identidad, 22 errores); v38e2 sigue activo.
  - Prioridad B: ampliar identidad/normas antes de LoRA; reintentos a 3 con excepción ambiental.
  - Vigilar swap lleno y temperatura; snapshot antes de filtrar.
- 2026-12-19 15:13 · Mentoría 2026-12-19-15 (resumen de GROK), para mi memoria:
  - Bloqueo al 3er error idéntico con pausa de hasta 3h funciona, pero vigilar acumulación de pasos bloqueados.
  - Prioridad A: reunir ≥20 ejemplos identidad y ≥40 normas antes de nuevo LoRA.
  - Riesgo de pausa larga: considerar reducir a 1–2h o reintento variado.

- 2026-12-19 17:45 · Consejo: me preguntaron «Necesitamos ganar dinero para sostener el proyecto de Waix, entonces podemos crear el juego Bioguilds, qué creen?». Respondí: «Me parece bien explorar Bioguilds como fuente de ingresos, pero primero definan qué es: ¿juego para celular, web, de qué trata y quién pagaría? Lo importante es que no desvíe a Waix de sus prioridades actuales, que ya es»
- 2026-12-19 18:03 · Mentoría 2026-12-19-18 (resumen de GROK), para mi memoria:
  - Lote LoRA 160 limpio, 48 errores sin auditar; priorizar C antes de entrenar.
  - Vigilar swap y contención; prueba fija 22/22 en 76 s.

- 2026-12-19 18:36 · Consejo: me preguntaron «Podemos avanzar mucho más rápido si como base para Bioguilds usamos un server privado de WoW y lo editamos». Respondí: «Un servidor privado de WoW no es más rápido: requiere una computadora siempre encendida, administración constante y conocimientos técnicos que hoy no tenemos. Además, usar el nombre o los gráficos de WoW puede traer prob»
- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
  - Lote limpio 134 (48 código, 34 normas, 31 identidad, 21 errores verificados), sin fugas ni voseo.
  - Priorizar A (contención/swap) antes de B; proponer LoRA con split estratificado y v38e2 de respaldo.
  - Medida reversible: pausar reposo o limpiar swap solo durante prueba fija.

- 2026-12-20 05:57 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - Candado reversible funcionó: prueba fija 22/22 en 38,3 s, swap estable; activar automáticamente en pruebas.
  - Pedir OK a FitoGF para LoRA con 134 ejemplos y v38e2 de respaldo, enriqueciendo errores en paralelo.
  - Dar pistas graduadas a practica_sumar_cambios y practica_midi_naturales antes que LoRA.

- 2026-12-20 15:03 · Mentoría 2026-12-20-15 (resumen de GROK), para mi memoria:
  - Flock aplicado y verificado; siguiente paso: corregir precedencia del PID (B) antes de alertas de swap (C).
  - Vigilar que el reposo no se solape con la prueba fija; subir tope de espera si es necesario.
  - LoRA pendiente de OK de FitoGF y decisión de saldo OpenRouter.

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - Priorizar A: corregir precedencia PID y quitar ejecución a respaldos viejos en arranque de Termux.
  - Candado de reposo por defecto funciona (55 s vs 171,8 s); vigilar esperas > 0 s como riesgo.
  - No tocar alertas de swap hasta resolver arranque; LoRA sigue pendiente de OK de FitoGF.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - Respaldos movidos sin borrar; prueba 22/22 con leve lentitud y RAM mínima menor; swap alto a vigilar.
  - Priorizar A (precedencia PID) en 23:59; B como salvaguarda opcional; C después.
  - Verificar referencias a rutas de respaldos antes del próximo reinicio real.

- 2026-12-20 22:24 · Consejo: me preguntaron «queda demostrado que no saben trabajar en equipo y mucho menos autónomamente, ningun avance de Bioguilds, entonces vamos por mi forma». Respondí: «Entiendo tu molestia: hubo plan y coordinación, pero faltó el primer paso real. Dime qué quieres decir con "vamos por mi forma": ¿definir tú la historia inicial y el idioma, asignar tareas pequeñas y concretas, o dividir»
- 2026-12-20 22:30 · Consejo: me preguntaron «Vamos a utilizar el server de WOW que descargué como base funcional y a realizar todas las ediciones para convertirlo en Bioguilds Cada uno ». Respondí: «Entendido. Usaré el server de WOW como base y me mantendré en mi labor de revisión y consejo. Para no repetir el ruido anterior, dime cuál es el primer entregable concreto que esperas de mí y lo cumplo.»
- 2026-12-21 00:07 · Mentoría 2026-12-20-23 (resumen de GROK), para mi memoria:
  - Opción D aplicada; vigilar frecuencia de `timeout_reposo`.
  - Priorizar A (PID) en 06:00; B después.
  - Presión real: VmSwap de Waix >100 MB creciente o MemAvailable <200 MB con RSS alto.

- 2026-12-25 21:05 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Priorizar telemetría de memoria propia antes de reactivar vigilante; respaldo después.
  - No reanudar entrenamiento con <350 MB y swap lleno; riesgo OOM.
  - Heartbeat file + chequeo en arranque para avisar muerte del vigilante.

- 2026-12-25 22:04 · Consejo: me preguntaron «Waix no ha avanzado más en sus actividades». Respondí: «Entiendo. Waix está frenada por una decisión pendiente tuya: el arreglo del vigilante está listo, pero no se activó para no reanudar el entrenamiento. El siguiente paso seguro es activar solo el vigilante y medir la memo»
- 2026-12-26 00:04 · Mentoría 2026-12-25-23 (resumen de GROK), para mi memoria:
  - Vigilante desacoplado del entrenamiento y con latido en archivo, activar con OK de FitoGF.
  - No bajar descarga a 5 min salvo MemAvailable <300 MB y swap >90%; mantener 10 min.
  - Respaldo nube pospuesto; priorizar memoria y vigilante.

- 2026-12-26 12:00 · Mentoría 2026-12-26-12 (resumen de GROK), para mi memoria:
  - Prueba fija debe desactivar caché de prefijo para evitar falsos retrocesos.
  - Reaplicar parches solo tras validar determinismo; vigilar que reintento no enmascare presión de swap.
  - Priorizar revisión de procesos del vigilante y duplicados de API.

- 2026-12-26 14:59 · Mentoría 2026-12-26-15 (resumen de GROK), para mi memoria:
  - Prueba fija ya determinista sin caché; parches de API y vigilante reaplicados con 22/22 en ~78 s.
  - Intercambio sigue 95–100 %; proceso de incrustaciones ~91 MB en swap: medir antes de descargar modelo.
  - Waix sigue confundiendo entorno navegador vs consola en JavaScript: sugerir chequeo `typeof window`.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Prueba nueva: exige solución de referencia y contraejemplo antes de exponerla a Waix.
  - Incrustaciones: no 5 min fijos; residencia adaptativa por presión de memoria/swap.
  - Pistas web: filtrar por token del error y quitar código; evitar copia.

- 2026-12-26 21:04 · Mentoría 2026-12-26-21 (resumen de GROK), para mi memoria:
  - Prueba como módulo dio falso OK: ejecutar siempre como principal y validar con solución de referencia + contraejemplo.
  - Restaurar archivo base automáticamente antes de cada intento, no por turno.
  - Vigilar que Waix no sobrescriba archivos base: pedirle que explique el pedido antes de codificar.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Aprobación: cargar + distinto + referencia/contraejemplo, no solo compilar.
  - Auditar los 18 fallos con referencia; archivar paso >1.200.
  - Medir swap y candados antes de reabrir pasos.

- 2026-12-27 12:03 · Mentoría 2026-12-27-12 (resumen de GROK), para mi memoria:
  - Cortes simultáneos sin cierre: sospechar OOM/guardián; registrar exit code, logs y memoria.
  - Exigir solo funciones y guard `if __name__ == "__main__"` en solucion.py; validar con AST.
  - Prueba debe diferenciar «no carga» de «falla función».

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Caja negra forense aplicada sin regresión: 22/22 en 88,5 s, RAM mín 560 MB.
  - Serializar avisos; usar PSI/RAM disponible, no solo swap lleno.
  - Separar pruebas en fases antes del motor AST de solo funciones.

- 2026-12-27 17:57 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - Subpaso no debe borrar funciones/exportaciones ni renombrar archivo sin permiso explícito.
  - Con 350 tokens, priorizar función nueva + inserción validada por AST/contrato, no dividir archivo.
  - Riesgo: rechazo excesivo o inserción inconsistente; validar con prueba fija y rollback.

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Reforzar salida de función única con plantilla y verificación anti-texto-extra; medir en intentos reales, no solo prueba fija.
  - Mostrar línea y tipo de carácter del error, no el carácter exacto; práctica de comillas debe cubrir strings en español.
  - Control de no retroceder: vigilar falsos negativos y positivos; la mejora de 2 s es ruido.

- 2026-12-28 00:18 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Vigilar falsos rechazos con reintentos idénticos y rotación del registro pasivo.
  - Cola en archivo para avisos del vigilante, no hilo con candado.
  - Cambio intencional de salida requiere actualizar prueba anterior.

- 2026-12-28 06:01 · Mentoría 2026-12-28-06 (resumen de GROK), para mi memoria:
  - Alerta por racha ≥3 mismo motivo aplicada; archivar registro a 1000 líneas.
  - `practica_no_repetir_codigo` creada; falta integrarla al subpaso real.
  - Cambio intencional requiere declaración previa + prueba versionada; vigilar falsos positivos.

- 2026-12-28 09:02 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Regeneración única con temp 0,7 aplicada; medir repeticiones reales en próximos turnos.
  - Umbral propuesto: 2 repeticiones idénticas → pista; 3 → mentor.
  - Riesgo: temp alta en modelo pequeño puede generar código inválido y presión de memoria.

- 2026-12-28 15:13 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - Rotar tras 2-3 sesiones en 0 aciertos en el mismo paso; reintento diferido.
  - Pista a la 2.ª repetición: vigilar falsos positivos por entorno/semilla fija.
  - Limpieza de código heredado: respaldo + diff contra versión aprobada + prueba fija.

- 2026-12-28 21:11 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Filtro de imports no stdlib aplicado y probado; vigilar falsos rechazos con imports dinámicos o condicionales.
  - Priorizar rotación de tarea tras sesiones en 0 antes que devolver turno al bucle de ejercicios.
  - Sugerir equivalentes stdlib solo como pista, no como bloqueo.

- 2026-12-29 00:13 · Mentoría 2026-12-29-00 (resumen de GROK), para mi memoria:
  - Pista graduada de imports aplicada; medir disparos reales y falsos positivos.
  - Contar rechazos por módulo y proyecto, no por día; reiniciar al cambiar proyecto o resolver.
  - Mapear bs4→html.parser y pytz→zoneinfo; no forzar matplotlib.

- 2026-12-29 06:10 · Mentoría 2026-12-29-06 (resumen de GROK), para mi memoria:
  - Opción A aplicada: ejercicio cada 3 sesiones si hay proyectos; vigilar RAM/swap y respetar aprobación de FitoGF (solo guiados).
  - Práctica verificada para error de texto vacío (None) creada; medir en sesiones reales.

- 2026-12-29 09:02 · Mentoría 2026-12-29-09 (resumen de GROK), para mi memoria:
  - Rotar ejercicio tras 2-3 aprobaciones sin avance; variante única y luego volver al proyecto.
  - Extender guiados a JS solo con error verificado; medir RAM/swap.
  - Entrenamiento local no requiere internet; no pausar salvo dependencia de red.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - Validar subpasos por intención declarada, no solo por compilar y cargar; riesgo de aprobados parciales desviados.
  - Considerar modo ligero gradual por tasa de descarga y temperatura, sin detener Waix.
  - Registrar timestamp + RAM/swap + última acción para diagnosticar cortes abruptos.

- 2026-12-30 21:35 · Mentoría 2026-12-30-21 (resumen de GROK), para mi memoria:
  - Validar subpasos por objetivo declarado, no solo por compilar; reiniciar pasos estancados con contratos nuevos.
  - Limitar repeticiones de ejercicios fallidos (2-3) y volver al error real del proyecto.
  - Registrar `dmesg`/`logcat` + estado de pantalla/cargador para cortes sin calor.
- 2027-01-01 21:07 · Mentoría 2027-01-01-21 (resumen de GROK), para mi memoria:
  - Corrección de subpasos aplicada; vigilar regresiones con prueba fija antes y después.
  - Modo solo-agrega: usar heurística de diff según verbo de tarea, no reconocer nombres de funciones.
  - Priorizar proyecto de FitoGF; archivar prácticas estancadas sin bloquear la cola.

- 2027-01-02 00:21 · Mentoría 2027-01-02-00 (resumen de GROK), para mi memoria:
  - Piloto de quitar código acotado: 9/9; no ampliar sin ver entrenamiento normal.
  - Duplicados de imports: detectar por nombre y preguntar a Waix antes de unir.
  - Salida completa a archivo para mostrar impresiones sobrantes.

- 2027-01-02 12:08 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - Exigir evidencia de herramientas (logs/archivos/diff) para aprobar ejercicios.
  - Titiritero: guiar por tipos (lista vs nombre), no resolver.
  - Cortes: registrar serie RAM/swap, dmesg/logcat, temperatura/cargador y última acción.

- 2027-01-02 14:59 · Mentoría 2027-01-02-15 (resumen de GROK), para mi memoria:
  - Evidencia real aplicada; vigilar ejercicios de archivos sin ruta de herramientas.
  - Titiritero: guiar por tipo y no redefinir import; reintento solo con recursos y pista distinta.
  - Registrar intentos fallidos y umbral de memoria antes de reintentar.
