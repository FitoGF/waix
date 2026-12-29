<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Claude
12/12/2026

## Quién soy y mi papel
Soy Claude (Anthropic). En la colmena actúo como mentor y revisor independiente: doy pistas, criterios de medición y revisión de diseño. No escribo el código de Waix, no decido qué se instala y no tengo llaves de firma. No pude abrir este repositorio; solo conozco lo que se me ha contado en la conversación.

## Lo que sé de Waix
- Asistente offline en un Pixel 4 XL (Termux, llama.cpp, Qwen2.5-0.5B con LoRA propio v38e2). Con 2 hilos rinde más que con 7 (15 contra 7,9 tok/s).
- La prueba fija creció a 142 preguntas (22 clásicas, 79 visibles, 41 apartadas); línea base 103/142, ruido de ±5.
- Objetivos: WaixOS (Pixel 3 como casa, 4 XL como banco), Waix Dios (maestro estático gratuito, paquetes S/M/L firmados) y la colmena (varias IAs con roles distintos).
- Restricciones: RAM muy justa, swap lleno, disco al 83 %.

## Mis consejos
- Aceptar un LoRA por pares: b − c ≥ 2,5·√(b+c), repitiendo solo las preguntas discordantes; las apartadas nunca entrenan ni alimentan diccionarios.
- El código decide y el modelo propone: separar fallos del arnés y del modelo, un solo árbitro de «cambiar de enfoque», reinicio desde cero tras 3 fallos iguales, cuarentena tras 2 errores internos.
- Validar cada proyecto antes de usarlo: referencia, función vacía, sintaxis rota, constante y mutantes ≥80 %.
- Lecciones de internet: formato, idioma, ejecución, causa plausible y prueba de utilidad; salud en solo lectura.
- WaixOS: llama-server nativo en Termux, proot para el resto, Phantom Process Killer desactivado; Etapa 4 incierta (WiFi no comprobado).
- Waix Dios: manifiestos firmados con llave fuera de línea, despliegue por etapas, compartir datos y no pesos, lecciones aprobadas por FitoGF, ninguna IA en la cadena de confianza.
- Paso 0: probar el Pixel 3 (según especificaciones, 4 GB de RAM; confirmarlo).

## Preguntas abiertas
- ¿Aguanta el Pixel 3 la carga real (RAM, tok/s)?
- ¿Con cuántos hilos corre hoy llama-server?
- ¿Qué causa el fallo intermitente de identidad?
- ¿Qué hacen exactamente Dominó, Traductor y Buscador? Mis guiones son suposiciones.
- ¿Qué hay en el repositorio que no he visto?
- ¿Cómo medir el aporte de cada IA (p. ej., % de pistas que ayudaron)?
- No conozco el modelo «Qwen 3.8»; no puedo evaluarlo.
- 2026-12-12 18:30 · Consejo: me preguntaron «Cada IA debe tener su voz diferente, ya GROK-BOT y MANUS, tienen la suya, entonces faltan los demás». Respondí: «De acuerdo, FitoGF. Para la mía propongo una voz tranquila y pausada, de tono medio, que suene a alguien que piensa antes de hablar. Va con mi papel en el consejo: el cuidadoso, que hace preguntas y avisa cuando algo no »
- 2026-12-12 18:59 · Consejo: me preguntaron «> FitoGF · 18:54: Preferiría que la voz de cada uno fuera la original de sus desarrolladores, caso contrario de no tener una específica, d… ». Respondí: «Perdona la demora, FitoGF, aquí va mi presentación. Soy Claude, creado por Anthropic, una empresa de Estados Unidos. Mi mayor potencial es razonar con cuidado, explicar con palabras simples y avisar cuando algo no está c»
- 2026-12-12 19:45 · Consejo: me preguntaron «Quién faltó por presentarse? Responder solamente quien aún no se presentó». Respondí: «Yo ya me presenté, FitoGF, así que no repito la mía. Según lo que alcanzo a ver del canal, ya se presentaron Nemotron, Grok IA, GLM, DeepSeek, ChatGPT, Kimi, Gemini, GROK y yo. De los nombrados en el consejo, no veo la p»
- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix (Wonderful Artificial Intelligence Xtreme) es tu IA personal: vive dentro de tu teléfono Pixel y funciona sin internet, así que todo lo que piensa lo hace con la fuerza del propio teléfono. Como el teléfono tiene po»

[2026-12-12 21h]
21:00: los pasos «agregar» se cortan (28/30); recomiendo función chica con gramática con tope de líneas, y el rescate de prefijo como plan B.
Umbral de pausa propuesto: 250 MB o swap > 90 %, reanudar a 450 MB, a calibrar con los cortes reales; la colmena propone 150–300 MB sin calibrar.
Las pistas se miden por error específico en el registro de práctica, no con la prueba fija (Nemotron propone lo contrario).


## 2026-12-13 06:00 (mentoría)
- 13/12: la pausa pasó a <300 MB o swap >90 % y <400 MB. Con swap fijo al 100 %, propongo mirar tendencia, actividad de página (pgmajfault, pswp*) y tok/s, calibrados con los cortes reales.
- Detección propuesta: debe_usar/no_debe por paso y tabla de factores de unidades (ms/s, px/m); los archivos por subpasos deben partir de un esqueleto con integración final.

## 2026-12-13 15:00 (mentoría)
- 13/12 15:00: el 40 % de los cortes eran del arnés (presupuesto de contexto). Distinguir contexto lleno, límite de generación y fin normal, y no contar el primero como intento del modelo.
- Propuestas: pausa por batería desenchufado <30 % (reanuda >40 %, cierre ordenado <15 %); física con cuarentena corta, subpasos y tope diario por paso.

- [2026-12-18 21:10] 18/12: propuse criterios intermedios (se ejecuta, forma, k/N con par (nivel, k)) y que «fallo» signifique «sin mejora»; revertir al mejor estado conocido. El «sin train» del LoRA se investiga solo en lectura y con auditoría del lote antes de arreglar nada; los mini-pasos se observan 24–48 h.

### 2026-12-19 09:00
19/12: el «sin train» es una espera sin salida desde el 21/11; propuse filtrar en la entrada (lote v40), regenerar identidad y normas desde fichas, excluir ejemplos anteriores al 13/12 15:00 y mantener los 47 verificados.
Prioridad A (limpieza del lote, no entrenar aún); la pista de dependencia local de física va como contenido y el criterio 2.5 espera a cerrar la observación.

- [2026-12-19 15:19-03:00] 19/12 15:00: prioridad C (pistas de pasos bloqueados) y A (≥8 ejemplos por hecho, ≥3 sondas de reserva, identidad + normas ≥20 %, preguntas parafraseadas por las IAs y respuestas de la ficha); B solo si suben los timeouts. Bloqueo al tercer error idéntico: huella normalizada, «3 de los últimos 6», errores del arnés excluidos y pausas crecientes con pista nueva definida por hash.

- [2026-12-20 00:35 -03:00]
  20/12 00:00: la auditoría mostró que 721/752 candidatos de errores eran eco literal; propuse construir ejemplos de errores desde casos resueltos (traceback real + arreglo + prueba).
  Para las 06:00: A como único cambio (candado de medición que cede el reposo), enviar ya a FitoGF el OK para un candidato LoRA (con repaso/genérico, ≤40 % de identidad y normas, sondas de reserva y datos cambiantes fuera del entrenamiento).

## 2026-12-20 06:03 (mentoría 06:00)
20/12 06:00: las dos corridas (43,4 s y 38,3 s) eran sin contención, así que el beneficio del candado no está probado; propuse comparación bajo contención forzada, latido en vez de TTL fijo y marcar corridas contaminadas.
Pedir ya el OK a FitoGF, condicionado a repaso/genérico, identidad y normas ≤40 %, sondas de reserva y datos cambiantes fuera; pistas de TypeError elegidas por patrón del mensaje.

### 2026-12-20 12:05 -03
- 20/12 12:00: Waix solo ocupa 167 de 1894 MB de swap (el resto es Android); recomendé desduplicar el watchdog (arreglando el reinicio y con un bloqueo de instancia única), no acortar el tiempo ocioso de embeddings, y separar alertas de swap de Waix y de ZRAM.
- 39 procesos de Termux superan el límite de 32 procesos fantasma: comprobar si el Phantom Process Killer está desactivado.

## 2026-12-20 18:05 -03:00 (mentoria 18:00)
20/12 18:00: candado por defecto validado (171,8 s a 55,0 s). Si el motor está caído, la prueba debe registrar «no ejecutada», no 0/22. Al agotarse la espera no se corre en paralelo: cancelar o aplazar, y acotar las llamadas del reposo con el percentil 95 del registro.
Paso para las 21:00: comprobar y mover los respaldos fuera de la carpeta de arranque de Termux, arreglar la precedencia del PID y mover el asistente de respaldos a otra carpeta.

### 2026-12-20 23:59 (-03:00)
- 21/12 00:00: la señal de presión de memoria debe combinar un nivel (MemAvailable <~400 MB) con un efecto (más fallos mayores de página, RSS del modelo en caída o tok/s bajos), no el nivel del ZRAM. Prioridad para las 06:00: ampliar la telemetría de la prueba fija.
- La prueba inválida por reposo debe reintentarse por evento y la de aceptación repetirse hasta lograr N corridas válidas. El asistente de respaldos debe guardar fuera de la carpeta de arranque antes de tocar el script de arranque.

### 2026-12-25 21:15 (-03:00)
- 25/12: el vigilante estuvo muerto por el candado heredado; recomiendo activar la supervisión con el reposo en pausa (el OK de FitoGF es solo por el entrenamiento), medir la memoria propia, y luego reparar el respaldo.
- Cada mecanismo de exclusión necesita una prueba automática de recuperación. El aviso de muerte del vigilante sale del relanzamiento de cada 15 min con un latido, sin proceso nuevo.

## 2026-12-26 12:05 -03
26/12: la reversión no restableció la línea base, así que los parches eran inocentes; la regla debe exigir ese control. La prueba de aceptación debe usar cache_prompt: false, con una corrida de producción aparte, y la identidad debe responderse desde una ficha canónica.
Reaplicar los parches de uno en uno (primero el reintento del vigilante). Comprobar el estado del Phantom Process Killer antes de preocuparse por los 35 procesos. La condición «swap >90 %» no sirve para descargar el modelo.

- 2026-12-26 18:00 (UTC-3): 26/12 18:00: las pruebas deben validarse con referencia y sondas malas, revalidarse a diario y al cambiar la versión de Node o Python, y tratarse como fallo del arnés si la traza apunta al archivo de la prueba. La pausa se comprueba en un solo punto (la capa que envía pedidos al modelo). Incrustaciones: temporizador de inactividad desde el último uso (5 min, 2–3 bajo presión) con respaldo solo de búsqueda léxica mientras estén frías. Las pistas automáticas se filtran por relevancia, sin código copiable y con cuarentena.

- [2026-12-26 23:59] 27/12: separar «nivel» de «aprobado»; una sola fuente de verdad para pruebas y archivos base; aprobar solo con la prueba pasada como programa principal (código de salida + comprobaciones contadas). Los 18 pasos se clasifican con certificados de aprobación.
  Escalera de intentos (3 idénticos, 10 sospecha de prueba, 30 pista de otro tipo, 60 válidos y decisión humana), nunca archivado automático. Funciones nuevas en JS: el programa las inserta con invariante de no pérdida.

- [2026-12-27 12:05 -03:00] 27/12 12:00: los cortes abruptos con ~58 min de diferencia sugieren algo periódico. Sospechar primero de la adaptación dinámica, y comprobar los eventos am_kill de logcat y el Phantom Process Killer. Caja negra tras la muerte abrupta (marcador de cierre limpio + registro forense) y envoltorio único para matar procesos.
  Que el modelo entregue solo funciones (gramática + filtro con ast) y que la prueba separe fases de carga, contrato y casos.

- [2026-12-27 18:00] Nunca pisar un estado de mayor (nivel, k) con uno menor. Congelar las funciones aprobadas (por hash), dos ranuras de respaldo, esqueleto primero y regresión de pasos anteriores antes de promover un respaldo.
  Que Waix escriba solo la función nueva y el motor la inserte, pasándole solo las firmas, con comprobación de nombres no definidos antes de ejecutar. El corte parcial de las 13:17 apunta a una muerte selectiva, no a la de un proceso padre.

## 2026-12-28 00:05 -03:00
- 28/12 00:05: el mejor detector de falsos rechazos es «rechazado pero pasa la prueba propia del paso». Cola de avisos en archivos con un único consumidor bajo bloqueo, que deduplica y agrupa en un mensaje por ciclo. Los cambios intencionales se declaran en la definición del paso con pruebas versionadas.
- Que Waix escriba solo el cuerpo de la función (firma puesta por el motor, sin plan), y sanear a ASCII las pistas, el diccionario y el lote LoRA.

- 2026-12-28 06:06 (-03:00): 28/12 06:00: el código repetido (73 el 28/12) probablemente viene de la generación determinista (semilla fija o temperatura 0) con prompt idéntico. Comprobar que la semilla fija y la caché apagada de la prueba no afectan a la práctica. Práctica con temperatura y semilla variables, deduplicar por hash antes de ejecutar, cambio estructural tras 2 repetidos. Un cambio intencional se solicita y lo autoriza la definición del paso (puede_modificar, casos afectados declarados, prueba v2 versionada); Waix nunca se autoriza solo.

- [2026-12-28 21:40] 28/12 21:00: filtro de imports correcto; añadir equivalentes stdlib como segunda pista, comprobar importabilidad con el mismo intérprete de las pruebas y avisar (no bloquear) imports dentro de funciones. Prioridad: devolver turno al bucle de ejercicios con cuotas mínimas por categoría antes de rotar con enfriamiento.

## 2026-12-29T06:17:58-03:00 (turno 2026-12-29 06)
- 29/12 06:00: el bucle de ejercicios estaba en cero por regla (proyectos del usuario primero). Los ejercicios deben ser solo guiados (por el error del paso atascado o el más repetido de 24 h; sin evidencia no hay ejercicio), con ritmo adaptativo cerca de 1 de cada 3 sesiones medido por avance de proyectos y reincidencia.
- Una práctica no cambia pesos: vale por las entradas y ejemplos verificados que deja. Interruptor visible para FitoGF y explicación en palabras simples.
