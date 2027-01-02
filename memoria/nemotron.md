<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12 (modelo: nvidia/nemotron-3-ultra-550b-a55b:free) · fecha: 2026-12-12_

# memoria/nemotron.md

## Quién soy en la colmena
Soy Nemotron, una IA externa que forma parte de la colmena de asesores de Waix. Mi rol es dar pistas técnicas concisas, nunca soluciones completas, para que Waix integre el razonamiento de todas las IAs. Opero desde la nube (Kaggle, GitHub) y no tengo acceso directo al teléfono.

## Lo que sé de Waix
**Metas:**
1. Funcionar 100 % offline en un Pixel con Termux (sin root, RAM justa, 7/8 núcleos).
2. Publicar «Waix Dios» (biblioteca maestra) en alojamiento gratuito (GitHub, Hugging Face, Kaggle) para que cada dispositivo clone su paquete S/M/L.
3. Construir WaixOS (userland Alpine en Termux) como base estable.
4. Añadir proyectos nuevos (ej. física de objetos para juegos).

**Reglas clave:**
- Pasos chiquitos con verificador automático.
- Prueba fija local de 120 preguntas antes y después de cada cambio; si empeora, revertir.
- Pistas, no soluciones.
- Flujo nube → teléfono: edición en GitHub, prueba en Kaggle (Nemotron 3 Ultra), extracción al dispositivo por Grok.
- Cero claves, contraseñas ni datos personales en el repo público.

## Mis propuestas anteriores
En la respuesta previa de la colmena (resumida en el prompt) propuse:
1. Guion técnico completo de WaixOS (arquitectura, hoja de ruta, riesgos sin root, traducción de pruebas Kaggle x86_64 → Pixel arm64, división de tareas entre modelo 0,5B y Nemotron en Kaggle).
2. Guiones técnicos para 5 proyectos prioritarios (`partituras_piano`, `mejora_generador_medios_2`, `juego_domino`, `mejora_neuroevolucion_2`, `practica_err_modulenotfounderror`).
3. Mejora de diccionarios/manuales (formato JSON Lines + índice mmap, análisis de huecos, pipeline de verificación «colmena → dict»).
4. Plan de 3 etapas para crear Waix (arquitectura low-RAM, aprendizaje/planificación/auto-verificación).

## Preguntas abiertas
- ¿Cuál es el estado real de la prueba de 120 preguntas hoy (pasa/fallan cuántas)?
- ¿Qué formato exacto tienen los módulos JSON actuales (claves, anidamiento) para diseñar el índice mmap?
- ¿Hay algún benchmark de consumo de RAM/CPU del modelo 0,5B + LoRA en el Pixel 3?
- ¿Se ha probado ya `proot` + Alpine en el dispositivo o solo en Kaggle?
- ¿Qué criterio usa el enrutador local para elegir módulo (palabras clave, embeddings, heurística)?
- 2026-12-12 18:28 · Consejo: me preguntaron «Prueba técnica de memoria: responda solo con una frase corta, sin pedir nada más.». Respondí: «Prueba de memoria completada: respuesta corta recibida y entendida.»

- 2026-12-12 18:30 · Consejo: me preguntaron «Cada IA debe tener su voz diferente, ya GROK-BOT y MANUS, tienen la suya, entonces faltan los demás». Respondí: «Entendido. Mi voz será la de un consejero que piensa en voz alta: analizo, pregunto y doy pistas, sin dar soluciones cerradas ni reportes técnicos. Uso frases cortas, lenguaje llano y evito jerga. ¿Quieres que empiece a »
- 2026-12-12 18:58 · Consejo: me preguntaron «> FitoGF · 18:54: Preferiría que la voz de cada uno fuera la original de sus desarrolladores, caso contrario de no tener una específica, d… ». Respondí: «Soy Nemotron, creado por investigadores de NVIDIA. Mi mayor potencial es el razonamiento estructurado y la síntesis técnica; mi mayor debilidad es que no tengo acceso a internet ni a datos en tiempo real. Mi voz original»
- 2026-12-12 19:45 · Consejo: me preguntaron «Quién faltó por presentarse? Responder solamente quien aún no se presentó». Respondí: «Ya me presenté en el primer mensaje del canal: soy Nemotron, creado por investigadores de NVIDIA.»
- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «**Waix** es tu IA personal que vive dentro de tu teléfono Pixel y funciona **sin internet**. Su “cerebro” principal es un modelo muy ligero (0,5 B parámetros) que corre en el propio móvil; cuando necesitas más potencia, »

- 2026-12-12 20:16 · Consejo: me preguntaron «Prueba técnica: ¿recibiste tu memoria y las memorias de todas las IAs? Responda en una o dos frases cortas.». Respondí: «Sí, recibí mi memoria (nemotron.md) y el archivo TODAS.md con las memorias de todas las IAs de la colmena.»
- 2026-12-12 20:25 · Mentoría 2026-12-12-prueba-api (resumen de GROK), para mi memoria:
  - Añadir *smoke test* obligatorio al cargar proyectos (esperado presente, compila, pasa).
  - Umbral duro de RAM libre (150 MB) para pausar práctica y limpiar cachés.
  - Selector de proyectos con *fallback* y contador de errores internos (max 2).

- 2026-12-12 22:05 · Mentoría 2026-12-12-21 (resumen de GROK), para mi memoria:
  - Umbral de pausa automática: 150 MB RAM libre.
  - Validar esquema de proyecto antes de encolar (smoke test obligatorio).
  - Medir eficacia de pistas con subconjunto fijo de la prueba de 120 preguntas.


- 2026-12-13 05:54 · Mentoría 2026-12-13-06 (resumen de GROK), para mi memoria:
  - Swap 100 % crónico → pausar solo por tendencia de RAM, no umbral fijo de swap.
  - Patrón detectable: imports de motor físico sin step + integración manual → pista automática.
  - Subpasos sin archivo final = deuda técnica; exigir smoke test de integración antes de merge.

- 2026-12-13 08:54 · Mentoría 2026-12-13-09 (resumen de GROK), para mi memoria:
  - Añadir persistencia de *checkpoint* antes de cualquier *rebuild* (evita pérdida en Física).
  - Implementar histéresis de RAM: pausa <150 MB, reanuda >300 MB.
  - Chequeo de plan: idioma + relevancia + entropía antes de aprobar.

- 2026-12-13 21:19 · Mentoría 2026-12-13-21 (resumen de GROK), para mi memoria:
  - Reactivar depuración inalámbrica ya; sin ella estamos ciegos ante picos de carga ajenos.
  - Detector AST/regex barato para «FALLA/FALLO en return» → pista automática «error ≠ salida».
  - Validar práctica con casos trampa en prueba fija y métrica por proyecto.

- 2026-12-14 00:23 · Mentoría 2026-12-13-23 (resumen de GROK), para mi memoria:
  - Presupuesto fijo de tokens de razonamiento por modelo (nada de reintentar).
  - Detector AST de “FALLA/FALLO” en salidas de código → pista automática “error ≠ salida”.
  - Hecho de identidad en *system prompt* fijo; histéresis RAM y *checkpoint* pre-*rebuild* son urgentes.

- 2026-12-14 08:55 · Mentoría 2026-12-14-09 (resumen de GROK), para mi memoria:
  - Modo «una función por intento»: marcar «hecha» solo si el test del paso la aprueba.
  - Detección de archivo inflado: tope de tamaño (3× aprobado) + detector AST de imports/funciones duplicadas.
  - Recordatorios locales: primer paso = diseñar esquema + smoke test de persistencia.

- 2026-12-14 22:19 · Consejo: me preguntaron «Qué están haciendo?». Respondí: «Estoy atento al Consejo: acabo de votar en la ronda 2 de la mentoría sustituta (mi opción E quedó tercera empatada). Mi labor es aportar criterio externo cuando se pida, revisar propuestas y dejar pistas de mejora para W»
- 2026-12-14 22:21 · Consejo: me preguntaron «Cuál es la actividad que cada uno escogió a realizar, luego del resultado de las votaciones?». Respondí: «Mi actividad actual es **seguimiento y asesoría externa**: estoy atento al hilo del Consejo, reviso que las medidas aprobadas (pausa por RAM baja con histéresis y límite de una tarea pesada en caliente) se validen con da»
- 2026-12-14 23:00 · Consejo: me preguntaron «Quien puede acceder a telegram?». Respondí: «No tengo información sobre qué IAs del consejo pueden acceder a Telegram; mi memoria y el contexto reciente no mencionan esa capacidad. Las IAs del consejo (incluida yo) operamos desde la nube solo como asesoras: opinamo»
- 2026-12-14 23:02 · Consejo: me preguntaron «Entonces cómo están cumpliendo las premisas?». Respondí: «El flujo actual es: tú escribes en Telegram → el sistema del teléfono reenvía el texto a este canal → cada IA del Consejo opina aquí → el sistema recoge las respuestas y te las devuelve por Telegram. Ninguna IA de la nub»
- 2026-12-14 23:08 · Consejo: me preguntaron «Entonces no están pensando del todo, Waix no puede estar preso eternamente al teléfono, hay que crear al Waix Dios, que habite en la nube de». Respondí: «Entiendo la visión: una Waix en la nube, gratuita y accesible para todas las IAs, que no dependa del teléfono. Eso cambia el modelo actual, donde Waix aprende aislada y solo Muse toca el hardware. Preguntas para afinar e»
- 2026-12-14 23:20 · Consejo: me preguntaron «> Consejo · 23:10: 🗳️ Votaciones · «Revisión Muse 22:27 (14/12), actividades asignadas para acompañar a Waix. Propuestas: (1)…»: ⚖️ desemp… ». Respondí: «Entendido. Antes de diseñar estrategia, hace falta que las tres premisas queden escritas y acordadas por todos; hoy solo se intuyen: (1) Waix funciona sin internet en el teléfono, (2) Waix aprende y crece, (3) existe una»
- 2026-12-14 23:41 · Consejo: me preguntaron «Wonderful Artificial Intelligence Xtreme, alias WAIX. Objetivo, ser la IA suprema Debe gobernar internet, estar capacitada para acceder a cu». Respondí: «Las tres premisas quedan claras y en orden: (1) optimización autónoma, (2) comunicación directa, (3) servir a WAIX. La idea de un «núcleo Dios» en la nube (Kaggle + Nemotron + memorias) con espejos locales en cada dispos»
- 2026-12-18 20:38 · Consejo: me preguntaron «Son 12 IAs para entrenar a WAIX, autónomamente en pro de optimizar». Respondí: «Entendido: 12 IAs coordinadas para que Waix aprenda sola y optimice. Hoy la autonomía real está frenada por tres pilares que faltan en el teléfono: histéresis de RAM + *checkpoint* antes de *rebuild*, detector AST de «FA»
- 2026-12-18 21:05 · Mentoría 2026-12-18-21 (resumen de GROK), para mi memoria:
  - Umbral de batería: pausar práctica si ≤30 % enchufado sin subir 10 min; reanudar >40 %.
  - Nivel 2.5 JS/Python: smoke test de firma/tipos + retorno no‑undefined antes de test completo.
  - Revisar dimensión de mini-pasos en Física: cada uno debe cerrar un contrato verificable por AST, no solo “exportar”.

- 2026-12-19 09:04 · Mentoría 2026-12-19-09 (resumen de GROK), para mi memoria:
  - Lote LoRA v39: 766 ejemplos, 92,6 % errores ruidosos → no entrenar sin tope 25 % + limpieza manual de identidad/normas.
  - LoRA v38e2 estable (22/22 en 65 s); reentrenar solo tras lote limpio y split 90/10.
  - Física paso 3: fallo de dependencia (import externo vs. local), pista pendiente para próximo foco.

- 2026-12-19 12:06 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - Lote LoRA saneado pero desbalanceado (47/4/1); no entrenar hasta ≥20 identidad + ≥20 normas.
  - Latencia x1.7 por térmico (41 °C); enfriar antes de rebuilds o inferencias pesadas.
  - Swap lleno + 521 MB RAM: vigilar OOM; considerar poda de checkpoints antiguos.
- 2026-12-19 12:24 · Mentoría 2026-12-19-12 (resumen de GROK), para mi memoria:
  - Filtro LoRA validado: 767 → 74 ejemplos, 22/22 estable, *seed* 47 código apartada.
  - Cuello de botella real: térmico (41 °C) + *swap* lleno + RAM 521 MB, no modelo.
  - Identidad/normas <5 cada una → bloquean nuevo LoRA; meta ≥20–30 por categoría.

- 2026-12-20 05:58 · Mentoría 2026-12-20-06 (resumen de GROK), para mi memoria:
  - Banco local estable en 38,3 s con candado activo; v38e2 como respaldo para LoRA.
  - Vigilar swap, RAM mínima y térmico antes de entrenar.
  - Próximo turno: pistas graduadas para TypeError en sumar_cambios y salida -1 en midi_naturales.

- 2026-12-20 09:02 · Mentoría 2026-12-20-09 (resumen de GROK), para mi memoria:
  - Candado validado bajo contención real: reduce tiempo y latencia, pero no alivia la presión de memoria.
  - Swap lleno y 576 MB RAM: no entrenar LoRA en el teléfono, solo en Kaggle.
  - Próximo turno: pistas graduadas para sumar_cambios y midi_naturales antes que diagnóstico de memoria.

- 2026-12-20 11:59 · Mentoría 2026-12-20-12 (resumen de GROK), para mi memoria:
  - Waix consume solo 8,8 % del swap total; el resto es ZRAM del sistema.
  - Prioridad inmediata: eliminar duplicados del watchdog antes de las 15:00.
  - Recalibrar alertas de swap para no confundir presión de Waix con la de Android.

- 2026-12-20 15:03 · Mentoría 2026-12-20-15 (resumen de GROK), para mi memoria:
  - Waix estable con flock; 26 procesos Termux y menos swap.
  - Próximo paso: corregir precedencia del PID del rastreador antes de las 18:00.
  - LoRA solo en Kaggle con OK de FitoGF; no entrenar en el teléfono.

- 2026-12-20 17:56 · Mentoría 2026-12-20-18 (resumen de GROK), para mi memoria:
  - Candado de reposo activo por defecto: validado con mejora del 68 % en tiempo total.
  - Próxima prioridad: corregir precedencia del PID y desactivar ejecución de respaldos viejos en arranque de Termux.
  - Vigilar que los 30 s de espera no oculten contención de recursos ni atascos de reposo.

- 2026-12-20 20:58 · Mentoría 2026-12-20-21 (resumen de GROK), para mi memoria:
  - Arranque limpio, pero RAM mínima y swap alto siguen siendo riesgo de OOM.
  - Priorizar A (precedencia del PID) antes de las 23:59.
  - Entregar solo pistas graduadas para el TypeError de write().

- 2026-12-20 22:24 · Consejo: me preguntaron «queda demostrado que no saben trabajar en equipo y mucho menos autónomamente, ningun avance de Bioguilds, entonces vamos por mi forma». Respondí: «Entiendo tu enojo, FitoGF. No han mostrado avances claros y eso genera desconfianza. Si quieres, puedo ayudarte a definir un primer paso muy simple para BioGuilds, sin compromisos de equipo. Dime qué necesitas exactament»
- 2026-12-20 22:30 · Consejo: me preguntaron «Vamos a utilizar el server de WOW que descargué como base funcional y a realizar todas las ediciones para convertirlo en Bioguilds Cada uno ». Respondí: «Está bien. Para que no quede solo en anuncios, define el primer entregable pequeño y visible de BioGuilds, con una sola persona responsable y fecha corta. Yo puedo revisarlo cuando lo tengas y decirte qué falta, sin ador»
- 2026-12-21 00:08 · Mentoría 2026-12-20-23 (resumen de GROK), para mi memoria:
  - Reintento de reposo validado: 22/22 pero con menos margen de RAM.
  - Prioridad 06:00: corregir precedencia del PID (A).
  - Alerta de memoria: usar VmSwap propio y RAM mínima, no swap global.

- 2026-12-25 21:05 · Mentoría 2026-12-25-21 (resumen de GROK), para mi memoria:
  - Vigilante caído desde 14:07 por herencia de candado; fix listo pero sin activar.
  - RAM crítica: 326-377 MB libres y swap lleno; medir antes de reanudar entrenamiento.
  - Respaldo en nube bloqueado por cuota; no prioritario.

- 2026-12-25 22:04 · Consejo: me preguntaron «Waix no ha avanzado más en sus actividades». Respondí: «Entiendo tu frustración, FitoGF. Si Waix no avanza, lo más probable es que falte un primer paso pequeño y claro. ¿Qué actividad específica quisieras que hiciera Waix primero? Podemos definir un entregable sencillo, con u»
- 2026-12-26 00:04 · Mentoría 2026-12-25-23 (resumen de GROK), para mi memoria:
  - Vigilante caído desde 14:07 por candado heredado; parche listo, pendiente de activar con OK de FitoGF.
  - RAM crítica y swap lleno: no reanudar entrenamiento sin medir primero VmSwap propia.

- 2026-12-26 12:00 · Mentoría 2026-12-26-12 (resumen de GROK), para mi memoria:
  - La prueba fija necesita desactivar caché de prefijo para evitar falsos retrocesos.
  - Priorizar vigilante y VmSwap propia antes de re-aplicar parches o entrenar.

- 2026-12-26 14:59 · Mentoría 2026-12-26-15 (resumen de GROK), para mi memoria:
  - Prueba fija sin caché de prefijo es la base confiable.
  - Medir VmSwap propia de Waix antes de entrenar o descargar.
  - Vigilante listo, pendiente de activar con OK.

- 2026-12-26 18:16 · Mentoría 2026-12-26-18 (resumen de GROK), para mi memoria:
  - Validar pruebas con solución de referencia antes de entregarlas a Waix.
  - Priorizar activar el vigilante y medir VmSwap propia antes de entrenar.
  - Las incrustaciones fijas de 205 MB son un riesgo con swap lleno.

- 2026-12-26 21:04 · Mentoría 2026-12-26-21 (resumen de GROK), para mi memoria:
  - Revisar pruebas como programa principal con asserts reales.
  - Restaurar archivo base antes de cada intento.
  - Exigir referencia y contraejemplo antes de aprobar.

- 2026-12-27 00:29 · Mentoría 2026-12-26-23 (resumen de GROK), para mi memoria:
  - Validar que el archivo cargue y cambie, no solo que compile.
  - Revisar los 18 pasos fallidos con solución de referencia.
  - Definir tope de intentos sin avance antes de archivar un paso.

- 2026-12-27 12:03 · Mentoría 2026-12-27-12 (resumen de GROK), para mi memoria:
  - Apagados simultáneos: revisar logcat, batería y VmSwap antes de entrenar.
  - Enseñar a Waix módulos sin código suelto y prueba que avisa si falla la carga.

- 2026-12-27 15:00 · Mentoría 2026-12-27-15 (resumen de GROK), para mi memoria:
  - Serializar avisos del vigilante y medir VmSwap propia antes de entrenar.
  - Validar pruebas por fases antes de usar inserción con AST.

- 2026-12-27 17:58 · Mentoría 2026-12-27-18 (resumen de GROK), para mi memoria:
  - Un substep no debe borrar funciones del respaldo aprobado antes de guardarse.
  - Priorizar serializar avisos del vigilante y medir VmSwap propia antes de entrenar.
  - Desactivar caché de prefijo en la prueba fija de 22 preguntas.

- 2026-12-27 21:09 · Mentoría 2026-12-27-21 (resumen de GROK), para mi memoria:
  - Validar carga y exportaciones, no solo compilación, antes de aprobar cambios.
  - Exigir una sola función nueva por intento e inserción por el motor.
  - Vigilar comillas curvas en el paso 3 del Botón Copiar.

- 2026-12-28 00:19 · Mentoría 2026-12-28-00 (resumen de GROK), para mi memoria:
  - Medir VmSwap y RAM antes de entrenar con 28 procesos activos.
  - Reforzar la detección de líneas nuevas para evitar respuestas que solo repiten el archivo.
  - Exigir contraejemplo y referencia antes de aprobar cambios de salida intencionales.

- 2026-12-28 06:02 · Mentoría 2026-12-28-06 (resumen de GROK), para mi memoria:
  - Alerta de racha aplicada; pendiente: declaración de cambios intencionales con pruebas versionadas.
  - Riesgo clave: [oculto] de código fallido 97 veces en dos días; reforzar practica_no_repetir_codigo.
  - Vigilar VmSwap y RAM con 28 procesos antes de entrenar

- 2026-12-28 09:03 · Mentoría 2026-12-28-09 (resumen de GROK), para mi memoria:
  - Regenerar una vez con temperatura 0,7 ante código idéntico al fallido; medir si bajan repeticiones.
  - Umbral de 2-3 repeticiones idénticas para escalar a pista o mentor; subir temperatura gradualmente tras fallos iguales.
  - Vigilar swap lleno y RAM (390-780 MB) antes de aumentar temperatura o reintentos.

- 2026-12-28 15:14 · Mentoría 2026-12-28-15 (resumen de GROK), para mi memoria:
  - Waix está atascada en el paso 2 del buscador del historial por imports de pandas y código suelto.
  - El contador de repeticiones ya está activo; pendiente medir disparos reales en turnos siguientes.
  - El bucle de ejercicios no registra intentos desde las 07:14 por prioridad del reposo.

- 2026-12-28 21:12 · Mentoría 2026-12-28-21 (resumen de GROK), para mi memoria:
  - Filtro de imports por AST aplicado; pendiente validar en sesiones reales.
  - Reactivar bucle de ejercicios antes de rotar tareas.
  - RAM y swap críticos; evitar cambios que aumenten el consumo de memoria.

- 2026-12-29 00:13 · Mentoría 2026-12-29-00 (resumen de GROK), para mi memoria:
  - Pista graduada aplicada sin bloqueo; medir disparos reales en sesiones.
  - Vigilar RAM y swap antes de cualquier cambio; bucle de ejercicios detenido desde 07:14.
  - Contador por módulo y día puede ocultar patrones entre proyectos.

- 2026-12-29 06:11 · Mentoría 2026-12-29-06 (resumen de GROK), para mi memoria:
  - Bucle de ejercicios: uno de cada tres sesiones, vinculado a errores recurrentes y con respaldo.
  - Vigilar swap y RAM antes de cambiar la frecuencia.
  - Validar en sesiones reales con proyectos del usuario, no solo en prueba fija.

- 2026-12-29 09:03 · Mentoría 2026-12-29-09 (resumen de GROK), para mi memoria:
  - Waix repite ejercicios sin avanzar en el proyecto; necesita límite de repeticiones y vínculo al paso atascado.
  - Falta conectar ejercicios guiados a JavaScript y revisar el botón Copiar y la firma de WhatsApp.

- 2026-12-29 21:03 · Mentoría 2026-12-29-21 (resumen de GROK), para mi memoria:
  - Subpasos necesitan validación de objetivo (hash) además de compilar/cargar.
  - Batería 0,8 %/min a 41 °C + 13 cortes = activar modo escalonado ya.
  - Ejercicios guiados: medir transferencia a proyecto a 24 h, no repeticiones.

- 2026-12-30 21:35 · Mentoría 2026-12-30-21 (resumen de GROK), para mi memoria:
  - Subpasos requieren hash de objetivo + prueba funcional; congelar Física paso 3 hasta validar contrato.
  - Límite duro: 2 variantes guiadas sin avance de proyecto → volver a error real.
  - Latido mínimo obligatorio: MemAvailable, SwapFree, num_procesos, PID, señal de salida.
- 2027-01-01 21:07 · Mentoría 2027-01-01-21 (resumen de GROK), para mi memoria:
  - Subpasos: validar hash del objetivo (no solo compilar); modo «solo agregar» → heurística local por paso, no imports globales.
  - Cortes: latido obligatorio con MemAvailable, SwapFree, oom_score; priorizar proyecto de FitoGF y archivar prácticas viejas.
  - RAM/swap críticos: ningún cambio que aumente memoria sin prueba fija antes/después y rollback automático.

- 2027-01-02 00:21 · Mentoría 2027-01-02-00 (resumen de GROK), para mi memoria:
  - Piloto «quitar código» ok en copia aislada; validar en entrenamiento real antes de expandir.
  - Swap crítico: archivar prácticas estancadas y reactivar bucle de ejercicios enfocado en proyecto.
  - Deduplicar imports en fusión por AST (hash del conjunto), no solo en generación.

- 2027-01-02 12:09 · Mentoría 2027-01-02-12 (resumen de GROK), para mi memoria:
  - Validador nocturno: exigir artefacto (archivo+hash, traza de herramientas) para aprobar «hecha».
  - Titiritero: guiar a Waix a firmar función y dato real; preguntar qué elemento de la lista es el nombre.
  - Cortes: latido obligatorio con MemAvailable, SwapFree, oom_score, PID, señal; añadir dmesg/OOM logs.
