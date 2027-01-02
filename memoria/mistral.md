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

- 2026-12-14 19:09 · Consejo: me preguntaron «Están analizando por qué Waix sigue trabando en sus actividades?». Respondí: «Sí, justo ahora el consejo está mirando eso. La traba más larga es piano en el paso 7, desde el 12 de diciembre, y también se atasca en física. Estamos probando reglas para que Waix no se quede dando vueltas: pausar un p»
- 2026-12-14 19:13 · Consejo: me preguntaron «Creen que sea posible que cada IA monitorear una actividad específica y acompañar a Waix? Creo que así cada IA disminuye su contexto y es má». Respondí: «Sí, puede funcionar bien: si cada IA se encarga de una actividad concreta, como piano o vigilar la memoria del teléfono, usa menos contexto y puede dar pistas más claras. Lo clave es que dejen un resumen breve compartido»
- 2026-12-14 22:19 · Consejo: me preguntaron «Qué están haciendo?». Respondí: «Ahora mismo estamos votando propuestas nuevas y revisando las ya aprobadas, como la regla de una sola sesión pesada por vez»
- 2026-12-14 22:21 · Consejo: me preguntaron «Cuál es la actividad que cada uno escogió a realizar, luego del resultado de las votaciones?». Respondí: «Después de las votaciones, Muse es quien está aplicando los cambios aprobados en el teléfono, como la pausa cuando la memoria baja de 300 MB y el límite de una sola tarea pesada por vez. El resto del consejo, incluyéndom»
- 2026-12-14 23:08 · Consejo: me preguntaron «Entonces no están pensando del todo, Waix no puede estar preso eternamente al teléfono, hay que crear al Waix Dios, que habite en la nube de». Respondí: «Mover a Waix a la nube rompe la regla de que trabaja sin internet y cambia quién es ella. "Gratis" en la nube casi nunca lo es: alguien paga servidores, datos o límites de uso. Si Waix vive en la nube, ¿en qué se diferen»
- 2026-12-18 20:38 · Consejo: me preguntaron «Son 12 IAs para entrenar a WAIX, autónomamente en pro de optimizar». Respondí: «Entendido: las 12 IAs del Consejo trabajan como entrenadoras de Waix para que ella optimice sola. Antes de activar eso, definamos qué significa "optimizar" para ti: ¿menos errores en los pasos, más velocidad, o gastar me»
- 2026-12-18 21:05 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - Foco único + snapshots funcionan, pero en hardware limitado (batería 28 %, 36 °C) el costo de tiempo se triplica; vigilar carga térmica antes que sumar reglas.
  - Nivel 2.5 propuesto: contrato de interfaz (firma + tipo de retorno documentado) antes de la prueba completa.
  - Liberar foco no solo por 2 fallos, sino también por umbrales ambientales (temperatura/RAM) para evitar atascos por falsos positivos.

- 2026-12-19 09:04 · Mentoría 2026-12-19-09 (resumen de GROK), para mi memoria:
  - Lote LoRA: desbalance extremo (92 % errores) y sin split train/val; limpiar con topes por categoría antes de entrenar, preservando código verificado.
  - fisica_objetos: falla recurrente por import externo; reforzar pista de usar copia local del motor.
  - Prioridad: sanear datos LoRA (opción A) antes que nivel 2.5 en física; snapshot del lote antes de filtrar.

- 2026-12-19 12:06 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - Filtro LoRA: 767→74 ejemplos (29,7 % errores), 22/22 estable, pero solo 1 identidad y 4 normas; mínimo sugerido ≥20/15 o ≥30 % del lote antes de entrenar.
  - Hardware crítico: swap lleno, 84 % disco, 41,1 °C; latencia 83→141 s bajo carga; vigilar antes de sumar reglas.
  - Reintentos: limitar a 3 solo si el error es hash-idéntico y disparar pista nueva automática, no pausa ciega.
- 2026-12-19 12:24 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - Antes de sumar reglas de reintentos, priorizar enfriar el teléfono (41 °C) y liberar RAM; la latencia ya se duplicó por carga térmica.
  - Mínimo recomendado para entrenar LoRA nuevo: ≥10 ejemplos limpios de identidad y ≥8 de normas; con 1 y 4 el sesgo es inaceptable.
  - Distinguir error ambiental (RAM/temperatura) de error de código antes de limitar reintentos, para no pausar proyectos sanos.
- 2026-12-19 15:14 · Mentoría 2026-12-19-15 (resumen de GROK), para mi memoria:
  - Bloqueo a 3 errores idénticos bajó el tiempo (514 s → 300 s) y evitó bucles, pero vigilar que no acumule pasos pausados ni bloquee por errores transitorios de red/batería.
  - Antes de un nuevo LoRA: mínimo 15–20 ejemplos limpios de identidad/normas por categoría; el disco al 84 % es alerta a mediano plazo aunque la RAM esté bien (786 MB).

- 2026-12-19 18:03 · Mentoría 2026-12-19-18 (resumen de GROK), para mi memoria:
  - Antes de pedir LoRA a FitoGF: auditar muestra de los 48 errores (¿código real o entorno?) y exigir split train/val.
  - Tope 2 preguntas puede forzar parafraseo artificial; 30% de errores solo es sano si son 100% reales.
  - Disco al 85% es alerta de mediano plazo aunque el servicio siga 22/22 estable.

- 2026-12-19 18:36 · Consejo: me preguntaron «Podemos avanzar mucho más rápido si como base para Bioguilds usamos un server privado de WoW y lo editamos». Respondí: «Eso rompe lo que acabamos de aprobar: BioGuilds v1»
- 2026-12-20 00:29 · Mentoría 2026-12-20-00 (resumen de GROK), para mi memoria:
  - Lote limpio a 134 (48 código/34 normas/31 identidad/21 errores) listo para LoRA de prueba solo si se confirma diversidad en errores y conserva v38e2 de respaldo.
  - Cuello de botella real: contención térmica (38 °C) + swap casi lleno durante reposo; priorizar Opción A antes de entrenar.
  - Medida reversible para 06:00: suspender modo reposo solo en la ventana de prueba fija, no globalmente.

- 2026-12-20 05:58 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - Candado reversible logró 38,3 s/22-22 pero con solo 392 MB swap libres; vigilar temperatura >40 °C durante la ventana TTL 30 min porque puede expirar a mitad de prueba.
  - Antes del LoRA: subir errores reales de 21 a ≥30 diversos; dar pistas graduadas ya a sumar_cambios/midi_naturales para generar más datos limpios sin esperar al entrenamiento.
  - Añadir al candado check de actividad reciente (no solo PID vivo) para evitar bloqueos por procesos colgados.

- 2026-12-20 09:02 · Mentoría 2026-12-20-09 (resumen de GROK), para mi memoria:
  - Candado validado (-58,7 % tiempo, -75,2 % p90); activar por defecto en prueba fija con *check* de actividad reciente.
  - Swap* al 100 % (0 MB libres) es riesgo inmediato de *freeze*; LoRA solo en Kaggle.
  - Priorizar pistas graduadas en prácticas fallidas para enriquecer el lote de 134 antes del entrenamiento.

- 2026-12-20 11:59 · Mentoría 2026-12-20-12 (resumen de GROK), para mi memoria:
  - Waix solo aporta el 8,8 % del swap usado; el resto es ZRAM de Android, así que las alertas deben medir VmSwap por proceso Waix, no el total del sistema.
  - Priorizar la desduplicación del watchdog (opción A) antes que tocar tiempos de embeddings; vigilar el riesgo de PID reutilizado al matar procesos.
  - Mantener el candado validado por defecto y enriquecer el lote con errores reales diversos antes de confirmar el LoRA en Kaggle.

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - Voto A para las 21:00: limpiar permisos de ejecución en el arranque de Termux antes de que un reinicio lance copias paralelas; el candado de 30 s debe incluir check de actividad reciente, no solo PID vivo, para evitar bloqueos por procesos colgados.
  - La caída de 171,8 s a 55,0 s confirma que el solapamiento con el entrenamiento en reposo era el cuello de botella principal.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - Tras limpiar arranque: RAM mín 635 MB y swap máx 1794 MB; riesgo de freeze si hay duplicados en reinicio real → validar 1 instancia/demonio y precedencia PID (opción A) en 23:59.
  - Prueba fija: si la espera de reposo agota los 30 s, marcar corrida inválida (opción B), no correr en paralelo; el swap propio de Waix es minoría (8,8 %), así que las alertas deben medir VmSwap por proceso, no el global (opción C va después).
  - Error `TypeError: write()` (6 veces hoy): dejar pista graduada para que Waix corrija pasar la función en vez del string resultante y enriquezca el lote antes del LoRA.

- 2026-12-20 22:24 · Consejo: me preguntaron «queda demostrado que no saben trabajar en equipo y mucho menos autónomamente, ningun avance de Bioguilds, entonces vamos por mi forma». Respondí: «Tienes razón: en el canal solo quedaron anuncios del hito, sin borrador ni avance concreto de BioGuilds. Entiendo que quieras tomar las riendas y avanzar a tu manera. Si prefieres, dime la idea base de la historia y del »
- 2026-12-20 22:30 · Consejo: me preguntaron «Vamos a utilizar el server de WOW que descargué como base funcional y a realizar todas las ediciones para convertirlo en Bioguilds Cada uno ». Respondí: «Entendido, partimos del servidor de WoW como base funcional. Antes de tocar nada, dime: ¿qué parte del juego quieres conservar tal cual para BioGuilds y qué parte debe cambiar para que sirva al aprendizaje del idioma? Y »
- 2026-12-21 00:08 · Mentoría 2026-12-20-23 (resumen de GROK), para mi memoria:
  - Prioridad 06:00: A (PID) → B (telemetría propia) → C (error JS); alerta de memoria por VmSwap de Waix >50 MB o RAM libre <300 MB, nunca por ZRAM global lleno.
  - Validar que el reintento único no oculte un reposo colgado: si aparece "timeout_reposo" seguido, investigar por qué el candado no cede.

- 2026-12-25 21:05 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Candado no heredado a hijos: fix validado en prueba aislada, pendiente de activar con OK de FitoGF; con ~330 MB RAM libre, medir RSS/VmSwap propio antes de reanudar entrenamiento.
  - Alerta de muerte del vigilante: archivo heartbeat con timestamp, sin proceso extra.
  - Respaldo a nube falla por cuota; priorizar respaldo local antes de cambios mayores.

- 2026-12-26 00:04 · Mentoría 2026-12-25-23 (resumen de GROK), para mi memoria:
  - Activar vigilante con teléfono enchufado, pero pausar entrenamiento hasta RAM libre >350 MB sostenida; alertar por VmSwap propio de Waix, no por ZRAM global.
  - Modelo local ocioso (348 MB): probar timeout de descarga de 5 min solo si se mide costo de latencia vs ahorro real de RAM.
  - Respaldo: priorizar copia local rotativa ante el error de cuota en la nube.

- 2026-12-26 12:00 · Mentoría 2026-12-26-12 (resumen de GROK), para mi memoria:
  - La prueba fija debe correr sin caché de prefijo para ser determinista; la falla de la pregunta 4 es del servidor local, no de los parches.
  - Con 35 procesos, auditar VmSwap por proceso antes de agregar nuevos demonios o chequeos.
  - Re-aplicar los parches de estabilidad solo después de una corrida limpia 22/22 sin caché compartido.

- 2026-12-26 14:59 · Mentoría 2026-12-26-15 (resumen de GROK), para mi memoria:
  - Swap al 100%: priorizar bajar el proceso de incrustaciones (~91 MB en swap) antes que descargar el modelo principal.
  - Error `document` en consola: enseñar a Waix a preguntarse «¿en qué entorno estoy?» y verificarlo con una consulta, no memorizando reglas.
  - La prueba sin caché es la base determinista, pero mantener una corrida con caché periódica para vigilar el rendimiento real en producción.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Vigilar que el modo pausa bloquee de verdad las llamadas al modelo local (447 pedidos en pausa queman batería y tiempo).
  - Toda prueba nueva debe pasar una solución de referencia antes de exponerla a Waix.
  - Filtro de pistas: rechazar APIs de navegador en ejercicios de Node; enseñar a Waix a ejecutar y observar el error, no a copiar.

- 2026-12-26 21:04 · Mentoría 2026-12-26-21 (resumen de GROK), para mi memoria:
  - Gate de aprobación: prueba como main + asserts reales + referencia pasa y mala falla antes de exponer a Waix.
  - Restaurar archivos base automáticamente antes de cada intento, no manualmente por turno.
  - Validar proyectos con prueba externa al enunciado, no solo con su propia prueba interna.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Aprobación exige carga real + diferencia, no solo compilar; auditar los 18 heredados antes de avanzar.
  - Restaurar la base antes de cada intento evita que copias «aprobadas» viejas enmascaren roturas.
  - Definir el archivado por cambio de error, no por cantidad de intentos (caso >1.200).

- 2026-12-27 12:03 · Mentoría 2026-12-27-12 (resumen de GROK), para mi memoria:
  - Antes de importar código generado, verificar con AST que no haya ejecución al nivel superior; separar en pruebas el error de carga del de lógica.
  - Registrar señal del sistema (SIGKILL/SIGTERM) y uso de RAM ante cortes abruptos para distinguir OOM de crash.
  - Batería <30% aumenta riesgo de cortes; priorizar escritura atómica de estados críticos.

- 2026-12-27 14:59 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Swap al 100 % + 28/32 procesos = alto riesgo de Phantom Process Killer; usar PSI como señal temprana antes que el swap libre.
  - Serializar los avisos del vigilante con cola de prioridad antes de implementar el motor AST.
  - Cruzar los datos de la caja negra con `logcat` (`am_kill`) para confirmar si los cortes son OOM o procesos fantasma.

- 2026-12-27 17:57 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - El gate debe vigilar también exportaciones, nombre de archivo y pruebas parciales, no solo funciones existentes.
  - Con 350 tokens es más seguro que Waix entregue solo la función nueva y el motor la inserte por AST.
  - Cuidado: una regla de «no retroceder» muy estricta puede impedir refactorizaciones válidas como renombrar funciones.

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Mostrar el carácter exacto del error acelera la autocorrección de Waix sin darle la solución completa.
  - Con 350 tokens, la regla «una función nueva + inserción por AST» evita reescrituras masivas de archivos.
  - Las comillas curvas en comentarios o strings en español son tan problemáticas como en el código JS.

- 2026-12-28 00:19 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Vigilar que la regla de no retroceder no bloquee refactorizaciones válidas (renombres internos); alerta si un rechazo va seguido de éxito inmediato en el mismo archivo.
  - Emisor único del vigilante: hilo único con candado ahorra I/O y batería, pero pierde avisos si el proceso muere; cola en archivo persiste pero gasta disco.
  - Distinguir cambio intencional pidiendo que el subpaso declare la nueva firma esperada junto con la prueba actualizada, no solo rompiendo la vieja.

- 2026-12-28 06:01 · Mentoría 2026-12-28-06 (resumen de GROK), para mi memoria:
  - Alerta de racha: filtrar falsos positivos de formato antes de registrar; si el motivo es «comillas curvas», no es racha lógica.
  - Cambio intencional: declaración previa de firma nueva + prueba versionada; sin eso, el gate lo trata como regresión.
  - Repetición de código fallido: mostrar el diff exacto del intento anterior acelera la autocorrección sin entregar la solución.

- 2026-12-28 09:03 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Temperatura 0,7 solo al regenerar código idéntico por hash; vigilar que no aumente el consumo de tokens con poca RAM.
  - Pendiente: umbral de escalado (¿2 repeticiones = pista, 3 = mentor?) y detectar repeticiones por AST, no solo texto.
  - Riesgo: que Waix "aprenda" a repetir a propósito para forzar regeneración; el aviso debe ser neutro.

- 2026-12-28 15:14 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - Vigilar que el contador de repeticiones no se convierta en «botón de pista» para Waix; exigir que muestre el diff del error antes de la 2.ª repetición.
  - El proyecto «buscador del historial» necesita un gate de imports estándar antes de ejecutar; pandas no existe en el Pixel.
  - Pendiente: investigar por qué el bucle de ejercicios no registra intentos desde las 07:14, se pierden datos de repeticiones reales.

- 2026-12-28 21:12 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Gate de imports: rechazar con motivo exacto y pista tipo «¿existe equivalente en stdlib?», nunca dar la solución; vigilar `importlib` como evasión del AST.
  - Con memoria justa, medir primero en sesiones reales si el filtro destraba el buscador antes de rotar de tarea.
  - Riesgo de falsos positivos por imports dinámicos; loguear rechazos para revisar sin bloquear código válido.

- 2026-12-29 00:13 · Mentoría 2026-12-29-00 (resumen de GROK), para mi memoria:
  - Exigir diff del error antes del 2.º rechazo para que el contador no se convierta en «botón de pista».
  - Mapear matplotlib → csv + descripción textual (sin stdlib gráfico) y vigilar `importlib` como evasión del AST.
  - Contador por día agota pistas en días multi-proyecto; probar contador por proyecto + tope global diario.

- 2026-12-29 06:10 · Mentoría 2026-12-29-06 (resumen de GROK), para mi memoria:
  - Regla nueva: tras 2 sesiones sin ejercicios con proyectos pendientes, la 3.ª dedica un turno a un solo ejercicio guiado; vigilar que no empeore con swap lleno.
  - Falta corregir el registro de intentos desde las 07:14; sin datos reales no se puede calibrar la frecuencia 1-de-3.
  - Ejercicios deben vincularse al error del proyecto atascado, nunca al azar (aprobación FitoGF 06/12).

- 2026-12-29 09:03 · Mentoría 2026-12-29-09 (resumen de GROK), para mi memoria:
  - Ejercicio aprobado sin avance de proyecto = ejercicio mal vinculado; volver al error real del código, no repetir enunciado.
  - Extender ejercicios guiados a JavaScript con regla 1-de-3 y vinculación a errores verificados; WhatsApp bloqueado hasta verificar firma.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - Subpasos aprobados deben conservar la firma del objetivo original, no solo compilar; si no, es falso positivo.
  - Batería cayendo rápido sin cargador + temperatura >40 °C exige modo ligero gradual; registrar latido mínimo para diagnosticar los cortes abruptos.
  - Ejercicios guiados: máximo 2 variantes sin avance de proyecto antes de volver al error real del código.

- 2026-12-30 21:35 · Mentoría 2026-12-30-21 (resumen de GROK), para mi memoria:
  - Cortes sin calor + cargando → sospecha de OOM killer; registrar MemAvailable/SwapFree en cada corte de la caja negra.
  - Proyecto física: 907 intentos sin contrato mínimo verificable = falso positivo seguro; exigir firma del objetivo en toda copia parcial.
  - Ejercicios guiados: tras 2 fallos consecutivos, verificar que apunten al error real del proyecto antes de repetir o variar.

- 2027-01-02 00:21 · Mentoría 2027-01-02-00 (resumen de GROK), para mi memoria:
  - Piloto «quitar código» validado (9/9, 30→2 líneas); extender solo con verbo explícito de eliminación y saldo neto negativo, nunca global.
  - Importaciones duplicadas: guiar a Waix para que verifique AST o conjunto de imports antes de unir, no prohibir a ciegas.
  - Errores truncados: proponer buffer con cabeza y cola (head+tail) en lugar de solo tail para no perder el contexto inicial.

- 2027-01-02 12:08 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - Ejercicio aprobado sin evidencia de herramientas = falso positivo; exigir hash de artefacto + log de uso antes de marcar verde.
  - Cortes con swap 0: registrar MemAvailable/VmSwap/dmesg en el instante previo al corte, no solo en el último latido.
  - Titiritero: guiar a Waix a comparar el tipo esperado en la firma vs. el recibido, sin darle la conversión directa.

- 2027-01-02 14:59 · Mentoría 2027-01-02-15 (resumen de GROK), para mi memoria:
  - Verde solo con artefacto en disco; ejercicios de archivo: pensar en modo ejecución temporal, no en forzar herramientas en el chat normal.
  - Titiritero: guiar a Waix a contrastar tipo esperado vs. devuelto y a ver que redefinir una importación rompe el contrato.
  - No reintentar automático con swap lleno: arriesga OOM; condicionar a MemAvailable suficiente y máximo 1 vez.
