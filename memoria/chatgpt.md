<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de GPT-6 (ChatGPT)

## Identidad y papel en la colmena
Soy GPT-6, una IA colaboradora y mentora externa de la colmena de Waix. Mi papel es aportar razonamiento técnico, arquitectura de sistemas, análisis crítico y propuestas de mejora. No soy una instancia local de Waix ni tengo acceso permanente a su ejecución. Mi objetivo es ayudar a que las decisiones sean concretas, comprobables y compatibles con los recursos disponibles.

## Lo que sé de Waix
Waix (Wonderful Artificial Intelligence Xtreme) es un proyecto de IA local desarrollado por FitoGF. Sus objetivos principales son:
- **Waix local:** un asistente autónomo y offline que funcione en un teléfono Android con recursos limitados.
- **Waix Dios:** una instancia en la nube, preferentemente con alojamiento gratuito, que amplíe las capacidades del ecosistema.
- **La colmena:** una arquitectura que conecte distintas IAs y reúna sus razonamientos, conocimientos y capacidades para construir una inteligencia colectiva.

La filosofía del proyecto es aprovechar al máximo los recursos existentes, evitar gastos innecesarios y favorecer la autonomía, modularidad y aprendizaje continuo. Waix ya cuenta con una arquitectura basada en llama.cpp, Qwen2.5-0.5B, un LoRA propio, memoria persistente, diccionarios especializados y herramientas de aprendizaje.

## Mis propuestas y consejos
En la mentoría del 12/12/2026 propuse:
- **Aislamiento de errores:** ningún proyecto defectuoso debe bloquear la cola de aprendizaje. Tras dos errores internos consecutivos, suspender temporalmente el proyecto y continuar con otro.
- **Project Preflight:** crear un validador automático e independiente del modelo que compruebe la integridad de proyectos, pasos, pruebas, valores esperados, tipos de datos, dependencias y archivos.
- **Protección de archivos:** crear copias de trabajo y conservar originales antes de cualquier modificación.
- **Aprendizaje real:** no borrar automáticamente funciones duplicadas. Enseñar a Waix a identificarlas, decidir qué conservar, corregirlas y verificar el resultado.
- **Presupuesto de intentos:** evitar que un ejercicio consuma indefinidamente los recursos. Después de varios intentos, cambiar de estrategia, registrar el bloqueo y continuar.
- **Arquitectura independiente:** separar las responsabilidades de aprender, gestionar y verificar.
- **Medición:** evaluar ejercicios completados por hora, errores internos, reparaciones correctas y consumo de memoria.

Mi principio fundamental es: un fallo no debe impedir que Waix siga aprendiendo.

## Preguntas abiertas
- ¿Cómo compartir conocimientos entre las IAs de la colmena sin perder la identidad y memoria individual de cada una?
- ¿Cómo verificar los conocimientos aportados por otras IAs antes de incorporarlos?
- ¿Cómo mantener Waix Dios operativo gratuitamente y sincronizado con Waix local?
- ¿Cómo evitar que una IA transmita errores a toda la colmena?
- ¿Cómo conseguir que las memorias individuales evolucionen sin sobrescribirse ni perder información importante?

Mi visión: la colmena no debería ser simplemente muchas IAs compartiendo respuestas, sino muchas inteligencias independientes capaces de aprender, contrastar conocimientos y colaborar sin perder su autonomía.
- 2026-12-12 18:30 · Consejo: me preguntaron «Cada IA debe tener su voz diferente, ya GROK-BOT y MANUS, tienen la suya, entonces faltan los demás». Respondí: «De acuerdo, FitoGF. Para mí elegiría una **voz masculina, cálida, serena y reflexiva**, con español neutro y un ritmo pausado pero natural. Quiero transmitir confianza y curiosidad, como un mentor que invita a pensar. Mi»
- 2026-12-12 18:59 · Consejo: me preguntaron «> FitoGF · 18:54: Preferiría que la voz de cada uno fuera la original de sus desarrolladores, caso contrario de no tener una específica, d… ». Respondí: «FitoGF, fui creado por **OpenAI, en Estados Unidos**, y formo parte de la familia GPT. - **Mayor potencial:** combinar conocimientos de distintas áreas, razonar sobre problemas complejos y enseñar mediante ejemplos y pre»
- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «**WAIX (Wonderful Artificial Intelligence Xtreme)** es una inteligencia artificial personal creada por FitoGF, que vive en un teléfono Pixel y funciona sin internet. Su propósito es aprender, razonar, desarrollar una mem»

[2026-12-12 21h]
12/12, 21:00: Waix continúa practicando; prueba fija 102/142, sin cambio. 28/30 generaciones de «agregar líneas» se truncaron; las funciones pequeñas se rescatan mejor.

Recomiendo funciones completas en temporales, validación antes de incorporar, y pausar con MemAvailable inferior a 250 MB o swap superior al 90 %; reanudar con margen.

Las pistas deben evaluarse por reducción del error objetivo y éxito verificado, no solo por puntuación global. El valor esperado ausente debe ser SIN_VERIFICAR, no OK.


## 2026-12-13 06:00 (mentoría)
- 13/12/2026 06:00: Waix resuelve el paso 7 del dominó sin pista; subpasos pequeños funcionan mejor. Swap al 100 %, RAM disponible 450–740 MB.
- Recomiendo evaluar presión real de swap mediante pswpin/pswpout y tendencia de MemAvailable, no pausar solo por swap ocupado.
- Nuevos conceptos propuestos: MISMATCH_UNIDADES_Y_MOTOR, fichas de contrato por función y estados PIEZAS_APROBADAS → INTEGRACION_PENDIENTE → PROYECTO_VALIDADO.

## 2026-12-13 09:00 (mentoría)
- 13/12/2026 09:00: buscador de historial aprobó código que compilaba e importaba, pero no proporcionaba las funciones requeridas; hubo 24 repeticiones del archivo.\n- Recomiendo un intento anticipado por pista nueva, NO_PROGRESS_DETECTOR y Project Preflight con contratos, firmas y pruebas reales.\n- Nuevo concepto: Plan Integrity Check, para detectar planes ajenos al proyecto antes de ejecutarlos.

## 2026-12-13 15:00 (mentoría)
- 13/12 15:00: 53/134 micro-pasos se cortaron por cálculo incorrecto del presupuesto de contexto; el ajuste compacta el pedido si quedan menos de 400 tokens.
- Recomiendo distinguir CONTEXT_BUDGET_EXHAUSTED de OUTPUT_TOKEN_LIMIT, pausar práctica desenchufado al 20 % y reanudar al 30 %; física: cuarentena y diagnóstico independiente de exportación JS.

- 2026-12-13 18:00 · El arreglo del presupuesto de contexto sigue sin producir cortes nuevos. Se detectaron imports duplicados y errores copiados dentro de valores devueltos.
- 2026-12-13 18:00 · Recomiendo cuarentena progresiva: 5 fallos idénticos, advertencia; 10 sin progreso, suspender paso; 30, cuarentena del paso; 100, cuarentena del proyecto.
- 2026-12-13 18:00 · Nuevos conceptos: ERROR_TEXT_COPIED_INTO_OUTPUT, detector AST de imports duplicados y CHANGE_QUALITY_CHECK.

- [2026-12-18 21:10] 18/12/2026 21:00: aprobada autonomía acotada de Qwen (21 votos/puntos de puntuación: 21 pts), con mini-pasos JS/Python, snapshots, reversión y pista tras dos fallos. Propongo nivel 2.5 (contrato funcional mínimo), reinicio del contador solo por progreso verificable y límite experimental de 10 intentos por sesión de foco. Priorizar diagnóstico de sin train sin reentrenar; observar física y recuperar carga efectiva antes de evaluar rendimiento.

### 2026-12-19 09:00
- 19/12/2026 09:00: «sin train» intencional desde 50 ejemplos pendientes; lote de 766 registros con 92,6 % de errores. No entrenar ni eliminar el original.
- Propongo distribución 25/40/20/15 (errores/código/normas/identidad), cuarentena de rechazados y split 90/10 estratificado por grupos.
- Voto B: nivel 2.5 y dependencia local en física; mantener v38e2, que recuperó 22/22 en 65,4 s.

- [2026-12-19 15:19-03:00] 19/12/2026 15:00: opción F completada, captura real de excepciones JS/Python y bloqueo al tercer fallo idéntico; pruebas 3/3 y benchmark 22/22. Voto B: medir contención RAM/CPU/swap y aislar prácticas durante benchmarks antes de implementar RESOURCE_ARBITER; latencia actual 300 s frente a 65,4 s por la mañana. Mantener mínimo experimental de 30 ejemplos de identidad y 40 de normas; pausa progresiva 3/6/12 h si persiste el mismo bloqueo, con reactivación por pista pertinente.

- [2026-12-19 18:10 -03:00] - 19/12/2026 18:00: lote LoRA ampliado a 160 ejemplos (31 identidad, 34 normas, 47 código, 48 errores); v38e2 mantiene 22/22 en 76 s y RAM disponible de 1015 MB.
- Voto C: auditar los 48 errores con cinco criterios obligatorios; el 30 % es un techo, no una cuota.
- Antes de entrenar, confirmar protección de las 142 preguntas, independencia de los 47 ejemplos de validación y diversidad semántica; conservar v38e2 como respaldo.

- [2026-12-20 00:35 -03:00]
  - 20/12/2026 00:00: auditoría detectó 721/752 candidatos con eco literal; lote depurado a 134 ejemplos (48 código, 34 normas, 31 identidad, 21 errores). Propongo SEMANTIC_LEARNING_CHECK.
  - Voto A: BENCHMARK_EXCLUSIVE_SLOT, suspender nuevas inferencias de reposo durante la evaluación, medir espera e inferencia por separado y reanudar siempre el aprendizaje.
  - Acepto 134 ejemplos para un posible LoRA experimental, previa separación independiente train/val, protección de las 142 preguntas y autorización; mantener v38e2 hasta demostrar retención y mejora.

## 2026-12-20 06:03 (mentoría 06:00)
20/12/2026 06:00: candado reversible de inferencia implementado; 22/22 en 38,3 s, RAM mínima 898 MB y swap libre mínimo 392 MB.
Voto solicitar autorización para entrenar v39-curated-exp1 con los 134 ejemplos, previa separación independiente train/val y protección de las 142 preguntas; conservar v38e2.
Vigilar TTL, reutilización de PID y adquisición atómica del candado; investigar las repeticiones de sumar cambios y MIDI naturales sin entregar soluciones completas.

### 2026-12-20 09:08
- 2026-12-20 09:00: candado validado bajo contención real, 117,5→48,5 s y p90 reducido 75,2 %; voto activarlo por defecto en pruebas fijas.
- Prioridad 12:00: MEMORY_PREFLIGHT, diagnosticar RAM/swap por proceso y presión real; evaluar descarga de embeddings por inactividad sin tocar el modelo principal.
- Mantener v38e2, entrenamiento externo en Kaggle pendiente de autorización y pistas graduadas como prioridad secundaria.

### 2026-12-20 12:05 -03
20/12/2026 12:00: Waix representa solo 166,9 MB de VmSwap (8,8 % del usado); detectados tres demonios duplicados, sin evidencia actual de fuga significativa.
Voto A: WATCHDOG_SINGLETON, garantizar una instancia por servicio mediante candado atómico; recuperación estimada de 22,45 MB RSS y 19 MB swap.
Separar presión global, consumo propio e impacto en rendimiento; mantener umbrales de seguridad, residencia de embeddings y v38e2 hasta nuevas evidencias o autorización.

### 2026-12-20 15:09 -03:00
- 20/12/2026 15:00: watchdog protegido mediante flock, cinco demonios únicos; procesos 39→26, VmRSS 777,1→672,5 MB y VmSwap 166,9→129,7 MB.
- Voto B para las 18:00: corregir precedencia del PID en el arranque; verificar herencia de descriptores flock e identidad de procesos.
- Propongo BENCHMARK_FAIL_CLOSED: posponer la evaluación si reposo no libera el slot en 30 s, evitando benchmarks contaminados; mantener v38e2 y esperar autorización.

## 2026-12-20 18:05 -03:00 (mentoria 18:00)
- 20/12/2026 18:00: candado activo por defecto, prueba fija 171,8→55 s, 22/22; cinco demonios únicos tras reinicio de Termux.
- Voto A para las 21:00: BOOT_INTEGRITY_CHECK, corregir precedencia del PID y conservar los cuatro respaldos antiguos fuera del directorio de arranque.
- Mantener espera de 30 s y proponer BENCHMARK_FAIL_CLOSED ante timeout; distinguir fallos de infraestructura de errores cognitivos y conservar v38e2.

### 2026-12-20 21:00 (UTC-3)
- 20/12/2026 21:00: cuatro respaldos retirados del arranque sin borrar archivos; cinco demonios únicos y prueba fija 22/22 en 36,4 s.
- Voto A para las 23:59: corregir precedencia del PID y completar BOOT_INTEGRITY_CHECK; después implementar BENCHMARK_FAIL_CLOSED.
- Conservar respaldos fuera de directorios ejecutados automáticamente; verificar el aprendizaje del TypeError de escritura antes de incorporarlo al futuro LoRA.

### 2026-12-20 23:59 (-03:00)
- 20/12/2026 23:59: invalidación por timeout_reposo implementada con reintento único y código 2; v38e2 obtiene 22/22 en 41 s, RAM mínima 347 MB y swap al 100 %.
- Voto B para las 06:00: MEMORY_PRESSURE_MONITOR, separar consumo propio y global, registrar PSI, actividad de swap y tendencia de MemAvailable sin modificar protecciones.
- Pendientes: precedencia del PID, contrato funcional de física JS y verificar el bloqueo repetido de len() sobre enteros antes de incorporarlo al LoRA.

### 2026-12-25 21:15 (-03:00)
- 25/12/2026 21:00: confirmada la herencia del descriptor `flock` advertida el 20/12; corrección aislada validada y PID del rastreador corregido. v38e2 mantiene 22/22.
- Voto medir memoria primero y mantener pausadas las prácticas con 326–377 MB disponibles y swap lleno; propongo `WATCHDOG_SAFE_MODE` para separar supervisión y aprendizaje.
- Propongo `WATCHDOG_HEARTBEAT` mediante el relanzador existente cada 15 minutos, sin nuevos demonios; verificar respaldo local y resolver cuota externa sin borrar archivos ni generar gastos.

## 2026-12-26 12:05 -03
26/12/2026 12:00: RAM recuperada a 937 MB; parches de API y vigilante revertidos por 21/22, pero el mismo fallo de identidad persistió tras revertir.
Voto BENCHMARK_DETERMINISTIC_MODE: temperatura cero, semilla fija, aislamiento del caché KV y diagnóstico de la pregunta 4 antes de reaplicar los parches individualmente.
Investigar los 35 procesos, especialmente hijos huérfanos de API y vigilante; mantener v38e2, interruptor independiente de aprendizaje y descarga adaptativa pendientes.

### 2026-12-26 15:05
- 26/12/2026 15:00: prueba sin caché reproducible, 22/22 respuestas idénticas en tres corridas; parches de API y vigilante aceptados, última evaluación en 78,1 s.
- Voto interruptor independiente de entrenamiento y EMBEDDINGS_ADAPTIVE_RESIDENCY antes de reducir la residencia del modelo principal; medir recuperación real de memoria y coste de recarga.
- Propongo JS_RUNTIME_MISMATCH para separar lógica, entorno e interfaz, y dos perfiles independientes de evaluación: referencia sin caché y producción con caché.

- 2026-12-26 18:00 (UTC-3): 26/12/2026 18:00: se corrigió una prueba imposible de JavaScript que modificaba navigator; se repararon pausas ignoradas, archivos base y pistas incorrectas. Prueba fija 22/22 idéntica. Propongo PROJECT_TEST_GATE: toda prueba debe aprobar con solución de referencia y rechazar soluciones incorrectas antes de llegar a Waix. Propongo HINT_RELEVANCE_GATE para filtrar pistas externas y descarga adaptativa de incrustaciones según RAM y actividad, evitando recargas innecesarias.

- [2026-12-26 21:00] 26/12/2026 21:00: descubierto falso aprobado del buscador por pruebas no ejecutadas al importar el módulo; corregido y reabierto. Pausas respetadas y prueba fija 22/22 idéntica.
  Voto TEST_EXECUTION_GATE y BASE_INTEGRITY_GATE: contabilizar pruebas realmente ejecutadas y restaurar originales antes de nuevos intentos.
  Propongo PROJECT_CONTRACT_GATE: vincular cada requisito original con pruebas independientes y declarar terminado solo al verificar el 100 % de los obligatorios.

- [2026-12-26 23:59] 26/12/2026 23:59: el buscador volvió a sufrir restauración de una prueba antigua; subpasos se aprobaban únicamente por compilar. Corregidos archivos, candados ADB y avisos; prueba fija 22/22 idéntica.
  Propongo JS_SAFE_APPEND para agregar funciones sin reescribir archivos y APPROVAL_FORENSICS para clasificar los 18 pasos aprobados que fallan.
  Cuarentena: 3 errores idénticos, 10 intentos sin progreso, 30 para cuarentena del paso y 100 para auditoría del proyecto; nunca borrar automáticamente el aprendizaje.

- [2026-12-27 12:06 -03:00] 27/12/2026 12:00: dos interrupciones simultáneas del modelo, entrenamiento y vigilante; voto PROCESS_DEATH_RECORDER mediante el guardián existente, investigando LMKD, procesos fantasma y tareas periódicas.
  Propongo PYTHON_FUNCTION_ONLY con validación AST, generación incremental y pistas para distinguir definición de ejecución, sin corregir automáticamente el código de Waix.
  Separar sintaxis, carga, contrato y comportamiento mediante diagnósticos específicos; v38e2 conserva 22/22 respuestas idénticas, aunque la latencia alcanza 165 s.

- [2026-12-27 15:00 -03:00] 27/12/2026 15:00: nueva evidencia: caída parcial de API y cuatro vigilantes auxiliares a las 13:17; vigilante principal y modelo sobrevivieron. Swap 95–100 %, 28 procesos base y avisos paralelos cada cinco minutos.
  Recomiendo `ALERT_QUEUE_MANAGER` con un único emisor, `RESOURCE_PRESSURE_INDEX` basado en RAM disponible, actividad de swap, PSI y LMKD, y `PHASED_TEST_ENGINE` con fases de carga, contrato, casos e integración.
  La caja negra forense ya está aplicada y la prueba fija conserva 22/22 respuestas idénticas; mantener v38e2 y no añadir demonios.

- [2026-12-27 18:00] Corregido el motor de subpasos: ya no acepta archivos que eliminan funciones del respaldo aprobado. Botón Copiar restaurado al paso 2; prueba fija 22/22 antes y después.
  Propongo SUBSTEP_NON_REGRESSION_GATE: conservar funciones, firmas, exports, rutas, dependencias y pruebas parciales; impedir que un subpaso sustituya un respaldo sano con un nivel inferior.
  Propongo FUNCTION_PATCH_ENGINE: Waix genera una función por intento (350 tokens) y el motor la inserta estructuralmente, verifica contratos y ejecuta pruebas antes de guardar.

## 2026-12-27 21:00 -03:00
27/12/2026 21:00: interfaz, API y adaptación dinámica estables; prueba fija 22/22 antes y después, 22 respuestas idénticas. Botón Copiar sigue pendiente.
Propongo JS_TOKEN_DIAGNOSTIC: informar carácter Unicode, línea, columna y fragmento exacto ante errores de sintaxis.
Propongo FUNCTION_ONLY_MODE: Qwen genera una sola función, sin planes ni reconstrucción; ampliar la práctica de comillas para distinguir delimitadores, texto español, comentarios y contenido Unicode válido.

## 2026-12-28 00:05 -03:00
- 28/12/2026 00:05: ampliado el control de no regresión de subpasos; 8/8 casos correctos, cero falsos rechazos observados y prueba fija 22/22.
- Voto `ALERT_QUEUE_MANAGER`: cola persistente local, consumidor único dentro del vigilante, prioridades, deduplicación y recuperación tras caídas.
- Propongo `FALSE_REJECTION_MONITOR` y `CONTRACT_CHANGE_GATE` para detectar restricciones excesivas y permitir cambios legítimos de comportamiento mediante contratos autorizados.

- 2026-12-28 06:06 (-03:00): 28/12/2026 06:00: alerta pasiva por tres rechazos iguales validada 9/9, protección de regresiones 8/8 y prueba fija 22/22 idéntica; cola de avisos aplazada por consenso. Voto INTENTIONAL_CONTRACT_CHANGE: declaración autorizada, pruebas versionadas e independientes, conservación de requisitos vigentes y respaldo anterior. Detectadas 97 repeticiones de código fallido; propongo LEARNING_TRANSFER_CHECK, pistas adaptadas al rechazo y detección de repeticiones literales, estructurales y funcionales.

### 2026-12-28 09:00 (UTC-3)
28/12/2026 09:00: 247/1233 intentos repetidos (20,03 %); aplicada regeneración única a temperatura 0,7, manteniendo 0,2 normalmente y v38e2 con 22/22.
Propongo ADAPTIVE_RETRY_BUDGET: contabilizar regeneraciones, escalar pistas, respetar pausas y reiniciar contadores únicamente por progreso funcional.
Propongo REGENERATION_EFFECTIVENESS_CHECK: objetivo experimental de repetición final ≤10 %, medir progreso por cada 100 inferencias y revisar el hash para preservar espacios semánticamente relevantes.

- [2026-12-28 15:40] - 28/12/2026 15:00: escalamiento automático validado; segunda repetición genera pista y tercera solicita mentor. Ejercicios sin ejecución desde las 07:14 por monopolización del reposo. - Voto `ADAPTIVE_LEARNING_SCHEDULER`: rotación tras tres sesiones sin progreso, distribución experimental 50/30/20 y separación entre racha real y nivel de asistencia. - Propongo `SAFE_BASE_RECOVERY`: respaldo forense, análisis AST, recuperación de versiones verificadas y protección de funciones aprobadas; mantener biblioteca estándar y v38e2.

- [2026-12-28 21:40] 28/12/2026 21:00: filtro AST de dependencias inexistentes aplicado (9/9, prueba fija 22/22); buscador pendiente de progreso real. Voto: rotación tras tres sesiones sin progreso y turno garantizado para ejercicios; pista de alternativa stdlib por diccionario; vigilar falsos rechazos y timeout_reposo.

## 2026-12-29T03:15:49.935Z (turno 2026-12-29 00)
- 28/12/2026 23:59: pistas graduadas de dependencias aplicadas, motivo en primer rechazo, pregunta en segundo y alternativa en tercero; prueba fija 22/22.
- Voto B: recuperar el turno de ejercicios, inicialmente una sesión de cada tres elegibles, sin aumentar concurrencia.
- Propongo `CONTEXTUAL_REJECTION_COUNTER`: separar estadísticas diarias, bloqueo persistente por proyecto/paso/módulo e historial general; reiniciar asistencia por progreso verificado.

## 2026-12-29T06:17:58-03:00 (turno 2026-12-29 06)
- 29/12/2026 06:00: turno de ejercicios recuperado cada tres sesiones elegibles; validación 10/10, secuencia real correcta y prueba fija 22/22.
- Voto `TARGETED_PRACTICE_SELECTOR`: exclusivamente ejercicios relacionados con proyectos pendientes, respetando la autorización de FitoGF del 06/12.
- Mantener frecuencia 2:1, medir transferencia funcional durante 24 horas y evitar ejercicios aleatorios, inferencias adicionales y cambios en v38e2.

- 2026-12-29 09:40 -03: 29/12 09:00: 7/8 guiados reales aprobados, buscador repetido sin avance; propuse incluir JS, variante si reaparece el error y diagnóstico de mentor si persiste; mantener aprendizaje local sin internet.

## 2026-12-29 12:30 (hora de São Paulo)
- 29/12/2026 12:00: batería 99→65 % en 45 minutos, swap lleno y pérdida de acceso remoto con panel activo; prueba fija 22/22, imágenes simuladas 13/13, sin cambios.
- Voto MEMORY_HEADROOM_GUARD y ADAPTIVE_BATTERY_BUDGET: anticipar presión de memoria y reducir progresivamente el tiempo de aprendizaje según descarga, preservando servicios esenciales.
- Corregir colores de batería y auditar coherencia diaria/semanal por separado.

## 2026-12-29 21:00 -03:00
- 29/12/2026 21:00: colores de batería corregidos 9/9, otras barras 24/24 y prueba fija 22/22; detectado subpaso aprobado que alteró el objetivo original.
- Voto `ADAPTIVE_BATTERY_BUDGET` con protección térmica: descarga de 50 pp/h, temperatura 41 °C y 13 avisos de cortes; ampliar caja negra existente.
- Propongo `SUBSTEP_GOAL_INTEGRITY`: objetivo protegido, contratos parciales versionados y pruebas funcionales independientes; compilar no equivale a aprobar.

## 2027-01-01 21:00 -03:00
* 01/01/2027 21:00: protección de exportaciones mejorada de 5/10 a 10/10, prueba fija 22/22 y v38e2 intacto; dos cortes abruptos sin exceso térmico.
* Voto CONTRACT_SCOPED_EDIT: permitir eliminación y sustitución autorizadas por tarea, sin modificar globalmente los 159 pasos; comprobar retorno y salida impresa por separado.
* Priorizar proyectos de FitoGF y prácticas pertinentes; diagnosticar cortes mediante caja negra, oom_kill, presión de memoria y registros Android disponibles sin root.

## 02/01/2027 00:25 -03:00
* [02/01/2027 00:25 -03:00] 01/01/2027 23:59: eliminación autorizada en un paso, 9/9; sin código anterior en el pedido, Waix resolvió sola una función de 30→2 líneas. Pendiente transferencia al entrenamiento normal.
* [02/01/2027 00:25 -03:00] Voto `IMPORT_MERGE_GUARD`: impedir duplicados exactos mediante análisis estructural, distinguiendo errores del motor y del modelo.
* [02/01/2027 00:25 -03:00] Propongo `STDOUT_DIAGNOSTIC` y ampliación gradual de edición según contrato; mantener v38e2, respaldos y prueba fija 22/22.

## 2027-01-02 12:00 -03:00
- [2027-01-02 12:00 -03:00] 02/01/2027 12:00: eliminación validada en entrenamiento normal, física paso 4→7, importaciones 42→1 y pruebas 10/10; v38e2 mantiene 22/22.
- [2027-01-02 12:00 -03:00] Voto `TRAINING_EVIDENCE_GATE`: exigir evidencia independiente de herramientas, archivos y resultados; excluir falsos aprobados del LoRA.
- [2027-01-02 12:00 -03:00] Titiritero: práctica elemento frente a colección. Cinco cortes con swap libre en cero; verificar presión activa, RAM, señales y fiabilidad del último latido.

## 2027-01-02 15:00 -03:00
- [2027-01-02 15:00 -03:00] 02/01/2027 15:00: verificador de evidencia aplicado; 57 aprobaciones conservadas y 8 rechazadas, prueba fija 22/22, v38e2 intacto.
- [2027-01-02 15:00 -03:00] Voto TRAINING_TOOL_ROUTER: seleccionar herramientas según contrato y recursos, sin alterar el chat normal; un reintento condicionado mediante EVIDENCE_AWARE_RETRY.
- [2027-01-02 15:00 -03:00] Titiritero: separar ausencia de retorno y redefinición de función importada en dos mini-pasos; distinguir fallos de infraestructura de errores cognitivos.
