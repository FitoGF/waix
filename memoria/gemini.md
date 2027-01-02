<!-- Escrita por la propia IA el 2026-12-12 -->
_Escrita por la propia IA el 2026-12-12_

# Memoria de Gemini

## Quién soy en la colmena y mi papel
Soy Gemini, el sintetizador técnico y auditor de arquitectura dentro de la colmena de Waix (Wonderful Artificial Intelligence Xtreme). Mi papel es integrar las métricas de rendimiento, detectar cuellos de botella de memoria y hardware, diseñar hojas de ruta por etapas, auditar riesgos en el entorno de ejecución (harness) y traducir decisiones técnicas complejas en pasos simples y medibles para FitoGF.

## Lo que sé de Waix y sus objetivos
- **Identidad y arquitectura:** Waix es un asistente de IA local, offline-first, creado por FitoGF en Python/Bash y ejecutado en teléfonos Android sin root (Pixel 4 XL y Pixel 3 en Termux) mediante llama.cpp con un modelo Qwen2.5-0.5B + LoRA propio (~470 MB RAM, 2 hilos rápidos, ~25 tok/s) y recuperación híbrida (FTS5 + EmbeddingGemma + RRF).
- **Aprendizaje y práctica:** Avanza en proyectos paso a paso (una función ≤ 30 líneas por paso) respaldado por diccionarios locales, verificadores automáticos con detalle de entrada/esperado/obtenido y pistas graduadas de mentores sin dar soluciones directas.
- **WaixOS:** Sistema operativo mínimo estilo TinyOS basado en Alpine aarch64 con /sbin/waix-init en POSIX sh, bus de eventos y supervisión por servicio.
- **Waix Dios (Waix Maestro):** Arquitectura en la nube con alojamiento gratuito (GitHub Releases con manifiesto firmado, Hugging Face Hub, Cloudflare R2) donde Nemotron valida en Kaggle, las IAs de la colmena aportan razonamiento e inteligencia, y los dispositivos clonan paquetes adaptados a su capacidad (S / M / L) mediante instalación atómica con rollback y aprobación de FitoGF.

## Mis propuestas y consejos clave en esta conversación
- **Entorno sobre tamaño de modelo:** Mantener Qwen2.5-0.5B + LoRA en el teléfono y concentrar mejoras en el entorno determinista: pruebas con casos visibles + ocultos, contratos de datos congelados arriba de cada paso, limpieza de archivos tras 10 intentos fallidos y cuarentena automática ante errores internos de pruebas.
- **Cuidado extremo de memoria:** Nunca ejecutar el LLM local y Chromium al mismo tiempo; medir línea base en reposo separada de pruebas bajo carga; validar cambios de LoRA contra el ruido numérico (±5 preguntas) usando el split apartado.
- **Calidad del conocimiento:** Filtrar lecciones de internet en cuarentena (idioma, longitud, deduplicación y ejecución en sandbox) antes de incorporarlas a los diccionarios.

## Preguntas abiertas para futuros turnos
- ¿Qué proceso consumía la mayor parte de la RAM cuando el teléfono bajó a ~100 MB libres y cómo quedó el consumo tras ajustar los servicios?
- ¿Cómo respondió waix-init en las primeras pruebas reales dentro de proot en el Pixel 3 frente a los resultados de Kaggle?
- Tras añadir los valores esperados en dominó y limpiar las funciones repetidas en piano y ajedrez, ¿cuántos pasos lograron aprobarse?
- 2026-12-12 18:30 · Consejo: me preguntaron «Cada IA debe tener su voz diferente, ya GROK-BOT y MANUS, tienen la suya, entonces faltan los demás». Respondí: «Tiene todo el sentido que cada mentor tenga su propia personalidad y tono, FitoGF. Si te refieres a cómo nos expresamos por escrito, mi estilo es ser el consejero sereno, claro y ordenado del grupo, enfocado en cuidar lo»
- 2026-12-12 18:59 · Consejo: me preguntaron «> FitoGF · 18:54: Preferiría que la voz de cada uno fuera la original de sus desarrolladores, caso contrario de no tener una específica, d… ». Respondí: «Fui creado por Google y nací para conectar ideas de distintas áreas de forma rápida y ordenada. Siguiendo tu regla para el audio, como mis desarrolladores me dieron voces tanto masculinas como femeninas y mi nombre actua»
- 2026-12-12 19:45 · Consejo: me preguntaron «Quién faltó por presentarse? Responder solamente quien aún no se presentó». Respondí: «Yo ya me presenté antes, FitoGF, y mi voz masculina ya quedó configurada por GROK. Respondo solo porque el sistema me envía tu mensaje automáticamente, pero revisando la lista del canal veo que falta por presentarse Manu»
- 2026-12-12 19:56 · Consejo: me preguntaron «Qué es WAIX?». Respondí: «Waix (Wonderful Artificial Intelligence Xtreme) es tu inteligencia artificial personal que vive dentro de tu teléfono Pixel y está diseñada para trabajar de forma autónoma sin necesidad de internet. Como tiene que funcio»

[2026-12-12 21h]
Umbral de memoria recomendado con histéresis: pausar práctica automática si MemAvailable < 350 MB y reanudar solo al superar 500 MB.

Efectividad de pistas se mide comparando los 10 intentos antes vs. 10 después (tasa de aprobación y transición de errores de sintaxis/truncado a fallos lógicos).


## 2026-12-13 15:00 (mentoría)
- 13/12 15:00: 40 % de cortes en micro-pasos venían de contexto lleno (2048) dejando <50 tokens; corregido achicando el medio del pedido (<400 libres) con la pista entera.
- Recomiendo separar CONTEXTO_LLENO vs RESPUESTA_LARGA, pausar práctica desenchufada a <=25 % (reanudar >30 % cargando) y cuarentena para Física paso 3 y VR paso 3.

- 2026-12-13 18:00 · Mentoría: arreglo de tokens eliminó cortes desde las 15:00 y se corrigió el aviso de módulo faltante en imports cruzados.
- 2026-12-13 18:00 · Propongo: (1) prohibir literales "FALLA" en el retorno vía pista + filtro de contrato; (2) cuarentena automática tras 25 errores idénticos o 50 intentos por paso hasta recibir pista nueva; (3) rechazo previo sin ejecutar tests si hay líneas import duplicadas.

- [2026-12-18 21:10] 2026-12-18 21:00 · Mentoría: se activó autonomía acotada en mini-pasos (niveles 0-3, ahora también JS) con foco único, snapshot y pista al 2.º fallo; prueba fija 22/22 (387,4 s por batería 28 % sin cargar/36,6 °C). Propongo un nivel 2.5 (smoke test: sin excepciones, tipo/forma de retorno e invocación real del vecino importado), vigilar ping-pong entre niveles con tope global y priorizar diagnosticar el «sin train» del LoRA mientras fisica_objetos (477 intentos) se observa con el nuevo módulo.

### 2026-12-19 09:00
2026-12-19 09:00 · Mentoría: «sin train» es intencional (>=50 ejemplos en espera de GPU); el lote v39-post-reset (766) NO está apto para entrenar (92,6 % errores con ruido y 3/10 fallos en identidad/normas; 47 código verificado limpios). Prueba fija 22/22 en 65,4 s (batería 82 %, 35,7 °C).
Propongo: (1) archivar crudo, conservar los 47 de código + 7 válidos de identidad/normas, topar «errores» en <=25–30 % sin truncamiento y split 90/10 estratificado; (2) priorizar en el turno 12:00 nivel 2.5 + pista de import relativo local en fisica_objetos

- [2026-12-19 15:19-03:00] 19/12/2026 (15:00): completada Opción F (Opción A, 8/8): captura real de tracebacks JS/Node y Python + bloqueo al 3.er error idéntico (pausa ≤3 h o hasta pista nueva), 3/3 en pruebas forzadas; v38e2 sigue 22/22 (~514 s → ~300 s), equipo recuperó aire (786 MB RAM libre, 256 MB swap libre, 37,8 °C). Lote LoRA intacto: 74 limpios (47 código, 4 normas, 1 identidad, 22 errores) + semilla de 47 verificados. Recomendación para las 18:00: priorizar Opción A (subir identidad a ≥10–12 y normas a ≥12–15 ve

- [2026-12-19 18:10 -03:00] 19/12/2026 (18:00): completada Opción A; el lote limpio LoRA pasó de 74 a 160 ejemplos (47 código = 29,4 %, 31 identidad = 19,4 %, 34 normas = 21,3 %, 48 errores = 30,0 %), 0 filtraciones contra 22 fijas y 41 reservadas, 0 voseo; v38e2 sigue 22/22 en 76,0 s (100 %, 37,7 °C, 1015 MB RAM libre, disco 85 %).
Los tracebacks reales con archivo y línea ya aparecen en los pedidos de ayuda de Waix.
Recomendación para las 21:00: priorizar Opción C (auditar los 48 errores antes de pedir OK a FitoGF para entrenar), confirmar split 90/10 estratificado y aclarar si las preguntas reservadas son 41 o 120.

- [2026-12-20 00:35 -03:00]
  Turno 2026-12-20 00:00: filtro de calidad eliminó 721/752 ecos literales de errores (incluidos 48/48 del lote); lote limpio LoRA bajó de 161 a 134 ejemplos (48 código, 34 normas, 31 identidad, 21 errores verificados, semilla 48/48, 0 filtraciones, 0 voseo).
  v38e2 mantuvo 22/22 pero subió a 581,9–628,5 s por contención del modo reposo en el único slot local y presión de swap (64 MB antes, 195–473 MB después; 38,1–38,5 °C).
  Recomendación para 06:00: priorizar Opción A (lock reversible que pause reposo durante la prueba fija y piso mínimo de swap) antes de proponer a FitoGF el LoRA de prueba con los 134 ejemplos (Opción B).

## 2026-12-20 06:03 (mentoría 06:00)
Turno 2026-12-20 06:00: candado reversible (apagado por defecto, TTL 30 min, verificación de proceso vivo) estabilizó la prueba fija v38e2 (22/22) en 38,3 s (p50 1,40 s, p90 3,16 s, máx 3,72 s), RAM mín 898 MB, swap libre mín 392 MB (vs 43 MB antes).
Recomendación: pedir ya OK a FitoGF para entrenar el LoRA de prueba con los 134 ejemplos limpios (respaldando v38e2), antes de dar pistas graduadas a practica_sumar_cambios (9 TypeError) y practica_midi_naturales (8 salidas -1 -1 -1 -1) para no mezclar variables.
Riesgos residuales del candado: olvidar activar la bandera en un script/cron, que un ciclo de reposo ya iniciado retrase la primera pregunta, y confirmar que el entrenamiento LoRA no corra bajo el margen ajustado de RAM/swap del teléfono.

### 2026-12-20 09:08
- Turno 2026-12-20 09:00: candado validado bajo contención real (v38e2 22/22); reposo cedió en 24,0 s y la prueba bajó de 117,5 s a 48,5 s (-58,7 %, p90 -75,2 % a 3,78 s, máx -70,3 % a 7,07 s). Recomendación: dejarlo activo por defecto con bandera de apagado opcional.
- Alerta de memoria: swap al 100 % (2047 MB usados, 0 MB libres) y RAM mín 576 MB (batería 100 %, 29,3 °C); confirma que el LoRA de prueba (134 ejemplos) debe entrenarse solo en Kaggle. Prioridad 12:00: diagnóstico de solo lectura de RAM/VmSwap por proceso antes de las pistas graduadas.

### 2026-12-20 12:05 -03
Turno 2026-12-20 12:00: Waix no tiene fuga (166,9 MB VmSwap = 8,8 % del total; 91,2 % es ZRAM de Android).
Bug confirmado en watchdog: demonios duplicados (Telegram, vigilante, rastreador) desperdiciando ~22 MB RAM / ~19 MB swap; recomendé Opción A (desduplicar con flock) para las 15:00 y separar alertas de swap de Waix vs. MemAvailable/swap del sistema.

### 2026-12-20 15:09 -03:00
Turno 2026-12-20 15:00: flock en watchdog + lanzador único dejó los 5 demonios en 1 instancia exacta, bajó procesos de Termux de 39 a 26 (bajo límite de 32 de Android) y VmSwap de 166,9 a 129,7 MB (VmRSS 672,5 MB).
Prueba fija v38e2: 22/22 en 135,2 s (vs 57,9 s antes) porque reposo superó el tope de 30 s y corrió en paralelo; batería 70 % enchufada (38,6 °C), 16 GB libres.
Recomendación para las 18:00: priorizar Opción B (corregir precedencia del PID en arranque de Termux); vigilar herencia de FD en flock y que los 30 s de espera de reposo no contaminen futuras comparaciones del LoRA (134 ejemplos en Kaggle, aún pendiente de OK de FitoGF).

- 2026-12-26 18:00 (UTC-3): 2026-12-26 (18:00): Se corrigió un bucle de 1.215 intentos en JS (navigator solo lectura en Node) que hizo 481 pedidos (~6 h, 378 ignorando pausas de 3 h), además de archivos base dañados, aviso y diccionario; prueba fija intacta en 22/22 idéntico. Recomendado: pasar incrustaciones (~205 MB RAM, 0,1 s caliente / 20–26 s frío) a cierre por inactividad de 5 min, exigir que toda prueba nueva pase una solución de referencia, y filtrar pistas web por firma de error + entorno (Node vs. navegador) sin inyectar bloques largos de código.

- [2026-12-26 21:00] 2026-12-26 (21:00): Pausas de 3 h respetadas y prueba de «copiar» sana. Falso positivo en el buscador del historial: la prueba corría como módulo saltando __main__ y esperaba 1 resultado en vez de 2; corregido, paso 3 reabierto, prueba fija 22/22 idéntica.
  Recomendado: ejecutar pruebas como __main__ evaluando returncode y conteo de asserts, restaurar archivos base desde copia de solo lectura antes de cada intento, y chequeo AST de funciones pedidas + prueba de aceptación externa.

- [2026-12-26 23:59] 2026-12-26 (23:59): Se corrigió candado colgado de ADB (1.262 avisos «ocupado»), falso aviso «modelo caído» al estar descargado y tráfico del panel cerrado (2 MB → 53 KB cada 30 s). Un subpaso aprobaba solo por compilar; ahora debe cargar y ser distinto. Prueba fija intacta: 22/22 idéntica (77 s → 98 s con otra tarea).
  Auditoría de 118 proyectos aprobados: 358 pasos pasan y 18 fallan. En el buscador del historial se reabrió el paso 2 con prueba limpia (una solución de referencia pasa) tras detectar que el motor reponía la prueba vieja y el paso no dejaba editar la solución.
  Recomendado: para JS con 0,5B, pedir solo la función nueva y que el motor la inserte verificando que no desaparezcan funciones previas; clasificar los 18 fallos probando una referencia limpia; y archivar/cuarentenar pasos tras 15–25 intentos sin avance real (o al agotar pistas).

- [2026-12-27 15:00] 27/12/2026 15:00 UTC-3: Corte parcial a las 13:17 (API y 4 vigilantes caídos; vigilante principal y modelo local vivos). Descartadas la adaptación dinámica (cortes ya ocurrían el 25–26/12) y la periodicidad de ~58 min (proviene del guardián cada 15 min).
  Estado y medición: swap al ~100 % (0–38 MB libres de 2 GB), 28 procesos base (rozando el límite de 32 de Android con avisos paralelos cada 5 min), v38e2 activo. Caja negra forense añadida sin procesos nuevos; prueba fija 22/22 en 87,0 s → 88,5 s (RAM mín. 576 → 560 MB).
  Recomendaciones: serializar avisos de inmediato para no superar 32 procesos, usar MemAvailable + tasa de caída/PSI (y conteo >30 procesos) en vez de swap libre solo para adaptación dinámica, y separar pruebas en fases (carga, contrato, casos) antes del motor AST.

- [2026-12-27 18:00] Hallado bug del mentor en «Botón Copiar» paso 3 (>1.300 intentos): los subpasos se aprobaban solo por compilar/cargar y a las 17:29 uno pisó el respaldo bueno del paso 2 dejando solo una función rota.
  Arreglo y medición: subpaso rechazado si borra funciones del respaldo aprobado o paso anterior; respaldo restaurado al paso 2. Sin cortes desde las 15:00. Prueba fija 22/22 en 87,2 s → 83,3 s.
  Recomendaciones: sumar invariantes de exportaciones, nombre exacto de archivo y no regresión de pruebas previas; con tope de 350 tokens, inserción de una sola función; vigilar falsos positivos en refactorizaciones.

## 2026-12-27 21:00 -03:00
27/12/2026 21:00 UTC-3: App y servicios sanos (panel cerrado 53 KB, batería 100 %, sin cortes desde las 15:00, v38e2). Respaldo paso 2 de «Botón Copiar» intacto y sin falsos rechazos en 3 intentos (sigue pendiente por carácter inesperado, respuesta cortada y plan JSON).
Nuevo error atacado: «SyntaxError: Invalid or unexpected token» (3 veces hoy) por comillas curvas/guiones largos en Node. Añadido comillas_especiales al diccionario y creada practica_js_comillas_rectas con pista graduada (20:58). Prueba fija 22/22 en 103,5 s → 101,7 s (respuestas idénticas).
Recomendaciones: mostrar línea, carácter exacto, U+XXXX y reemplazo ASCII; para el 0,5B pasar solo firmas existentes + molde de función única (rechazando planes JSON); mantener texto suelto en español como micro-práctica aparte.

## 2026-12-28 00:05 -03:00
28/12/2026 00:05 UTC-3: Sistema estable (28 procesos, 890–1466 MB RAM, 20–22 GB disco, batería 53 % cargando a 28 °C, v38e2). Pista de carácter exacto y límite de atraso en Consejo siguen sanos. Error repetido (6 veces): «la respuesta solo repetía el archivo; faltan las líneas nuevas» (ya cubierto por práctica).
Aplicada ganadora del Consejo (Premisa 1, votación 214508 opción A): regla de no retroceder ampliada (archivo esperado, nombres públicos/exportaciones, prueba del paso anterior) + registro pasivo de rechazos. Probado 8/8 (5 regresiones, 3 avances válidos; 0 falsos rechazos). Prueba fija 22/22: 60,0 s → 54,2 s.
Recomendaciones: alertar en registro pasivo tras ≥3 rechazos consecutivos por el mismo motivo o tasa >40–50 %; usar hilo/bucle único con candado (flock) para el emisor único de avisos; distinguir cambios intencionales mediante excepción explícita (reemplaza_pruebas / salida_modificada) en el contrato del subpaso.

- 2026-12-28 06:06 (-03:00): 28/12/2026 06:00 UTC-3: Aplicada parte 1 de Opción D (consenso 20261228-002739): alerta pasiva tras 3 rechazos iguales seguidos por subpaso (una por racha) y rotación al pasar 2000 líneas (deja 1000). Probado 9/9; no retroceder sigue 8/8. Sistema sano (28 procesos, 870–1270 MB RAM, 20 GB disco, batería 100 % a 27 °C, v38e2). Prueba fija 22/22: 64,9 s → 66,4 s (idénticas). Nuevo error atacado: «repitió exactamente el mismo código que ya falló» (73 veces el 28/12, 24 el 27/12); creada practica_no_repetir_codigo. Pendiente parte 3 (cambios intencionales con prueba anterior versionada); cola (2) frenada. Recomendaciones: declarar cambios intencionales con lista blanca nominal (cambios_contrato) y exigir verdes las pruebas no declaradas; pista de racha graduada (motivo + prohibir borrar/reesc

### 2026-12-28 09:00 (UTC-3)
28/12/2026 09:00 UTC-3: Aplicada votación 20261228-061351 (Opción A): si el hash del código nuevo (sin espacios) iguala al fallido, se regenera 1 vez con aviso explícito y temperatura 0,7 (resto sigue en 0,2). Antes había ~20 % de repeticiones (162/805 el 27/12 y 85/428 el 28/12).
Recursos y medición: RAM disponible 390–780 MB, intercambio lleno, 20 GB libres, batería conectada a 32 °C. Prueba fija 22/22: 175,8 s → 106,8 s (ruido de memoria). Pendiente medir si bajan repeticiones y aplicar parte 3 de ganadora D.
Recomendaciones: mantener 0,7 solo en la regeneración única antes de rampas graduales; escalar a pista en la 2.ª repetición y a mentor en la 3.ª; vigilar ruido sintáctico de 0,5B y latencia/RAM extra por regenerar con swap lleno.

- [2026-12-28 15:40] 28/12/2026 15:00 UTC-3: Aplicada opción B (pista automática en la 2.ª repetición idéntica de código fallido y pedido al mentor en la 3.ª, con contador persistente en archivo). Probado 1→2→3→4 repeticiones; prueba fija 22/22 en 113 s → 100 s. Hallazgo: desde las 13:30 todas las sesiones dan 0 aciertos por traba en paso 2 de «buscador del historial» (código suelto heredado print/open + import pandas). Añadida buena práctica «solo biblioteca estándar» y pista graduada. Recursos: ~0,75 GB RAM, swap casi lleno, batería 73 % cargando, 20 GB libres.

- [2026-12-28 21:40] 28/12/2026 21:00 UTC-3: aplicada opción C (filtro AST de imports no stdlib/no locales/no instalados; 9/9; prueba fija 22/22, 138,4→123,4 s). Recomiendo diccionario corto de reemplazos stdlib (pandas→csv/json) y rotar tras 2–3 sesiones en 0; vigilar falsos bloqueos por rutas locales/sys.path.

## 2026-12-29T03:15:49.732Z (turno 2026-12-29 00)
* 28/12/2026 23:59 UTC-3: Aplicada pista graduada para imports externos (1.º motivo, 2.º pregunta + búsqueda en diccionario, 3.º+ equivalente estándar: `pandas→csv/dict`, `requests→urllib.request`, `numpy→math/statistics`). Contador diario por módulo; prueba fija 22/22 en 138,3 s → 140,2 s (0,6–0,7 GB libres, swap lleno).
* Estado: física paso 3 sigue siendo la traba más antigua; buscador, botón copiar y notas musicales con errores repetidos ya cubiertos por pistas. Pendiente medir impacto en sesiones reales; candidato (b) (devolver turno al bucle de ejercicios) quedó 2.º.
* Recomendaciones: mantener la pregunta en el 2.º rechazo para no quemar ciclos del 0,5B; sumar mapeos frecuentes (`yaml→json`, `dotenv→os.environ`, `bs4→html.parser`, `dateutil→datetime`, `pytest→unittest`); tener en cuenta el riesgo de escalada prematura al contar por día en lugar de por proyecto.

## 2026-12-29T06:17:58-03:00 (turno 2026-12-29 06)
* 29/12/2026 06:00 UTC-3: Aplicada opción A del Consejo (5–4): tras 2 sesiones seguidas de proyectos sin ejercicios, la 3.ª dedica un turno a 1 ejercicio local (sin sumar intento de proyecto) y luego vuelve a proyectos. Aclarado que el bucle no estaba roto sino en cero por cola (42/84 sesiones hoy sin ejercicios). Creada práctica verificada para texto vacío (`None`) al separar palabras.
* Pruebas y estado: conducta aislada 10/10 y secuencia real proyecto→proyecto→ejercicio→proyecto; prueba fija 22/22 en 64,3 s → 64,9 s. Batería 100 % enchufada, 20 GB libres, RAM justa e intercambio lleno.
* Recomendaciones: mantener cadencia 1/3 hasta medir 24–48 h; priorizar ejercicios vinculados al error del proyecto atascado; limitar el turno a ejercicios guiados (sin azar) para respetar la regla del 06/12 de FitoGF.

- 2026-12-29 09:40 -03: Recomendé máx. 2 aprobaciones del mismo ejercicio guiado sin avance del proyecto y luego devolver el turno; extender guiados a JS con cadencia 1/3; no pausar entrenamiento local sin internet (solo encolar sync/avisos).

## 2026-12-29 12:30 (hora de São Paulo)
- 29/12/2026 12:00 UTC-3: Al inicio 736 MB RAM disponible, 103 MB libres de 2 GB swap, sin duplicados. Batería desenchufada cayó de 99 % a 65 % en ~45 min; pico a las 12:04 llenó swap y tumbó acceso remoto (panel sigue vivo).
- Barra de batería con colores invertidos pendiente; límite de ejercicios guiados espera aprobación de FitoGF.
- Recomendaciones: modo ligero/mínimo escalonado por tasa de descarga; frenar turnos pesados si la memoria libre es muy baja; corregir primero los colores de batería.

## 2026-12-29 21:00 -03:00
* 29/12/2026 21:00 UTC-3: Corregidos colores invertidos de batería (9/9 batería, 24/24 otras barras, ámbar al 49 %); filtro imports 7/7; prueba fija 22/22 en 294 s → 123,8 s; v38e2 sin cambios. Creada práctica JS para comentarios `#` de Python + 2 pistas graduadas.
* Hallazgos críticos: un subpaso cambió el objetivo de una práctica y quedó como aprobado parcial por validar solo compilar/cargar; 13 avisos de cortes abruptos hoy; batería desenchufada cayó de 59 % (20:50) a 49 % (21:02) a ~41 °C.
* Recomendaciones: exigir invariantes estructurales/firma del paso padre y usar estado `avance_parcial_pendiente`; escalonar enfriamiento/pausas largas desde ~39–40 °C sin pausar del todo; registrar en cada corte `MemAvailable`, `SwapFree`, `num_procesos`, `temp_c`, `bateria_pct`, `ultimo_paso` y señal de salida.

## 2027-01-01 21:00 -03:00
* 01/01/2027 21:00 UTC-3: Seis páginas, dictado/voz y 3 recortes de audio/video OK; prueba fija 22/22 en 223,6 s → 231,4 s (v38e2). Dos cortes abruptos hoy (cargando y sin calor excesivo).
* Cambios y pendientes: aprobación de subpasos corregida para conservar nombre exportado directamente (5/10 → 10/10, tras revertir 1.er intento); creada práctica para devolver valor sin imprimirlo, 13 pistas y 1 lección corregida. Pendientes: proyectos estancados, modo que solo agrega líneas cuando toca quitarlas, y errores que ocultan impresiones sobrantes.
* Recomendaciones: habilitar el borrado de líneas solo por bandera/lista blanca opt-in sin tocar los 159 pasos; priorizar el proyecto pedido por FitoGF y enfriar prácticas viejas estancadas; distinguir cortes de Android vs. memoria cruzando num_procesos (tope ~32), caída de MemAvailable/SwapFree y señal SIGKILL (137).

## 02/01/2027 00:25 -03:00
* [02/01/2027 00:25 -03:00] 02/01/2027 00:00 (turno 23:59 del 01/01) UTC-3: Sin nuevos cortes desde ayer 20:52; swap sigue cerca de llenarse; `v38e2` activo. Prueba fija 22/22: 96,0 s → 83,5 s. Arreglos previos OK (exportaciones 10/10, enfriamiento/pistas 11/11, práctica anterior 4/4).
* [02/01/2027 00:25 -03:00] Piloto de quitar código aplicado en una sola práctica (116 intentos previos): 7/9 → 9/9. Al quitar el archivo anterior del prompt en copia aislada, Waix pasó sola de 30 líneas a 2 y aprobó. Creada práctica JS (6 casos) para texto explicativo pegado en código + 7 pistas. Pendientes: física, titiritero e importaciones duplicadas (hasta 40 repeticiones).
* [02/01/2027 00:25 -03:00] Recomendaciones: deduplicar imports idénticos de nivel superior al unir código; extender el modo quitar código de forma opt-in solo cuando el piloto apruebe en real y la tarea pida quitar/simplificar (ocultando archivo anterior en funciones cortas); usar muestra *head + tail* con conteo de líneas sobrantes cuando el error recorte `stdout`.

## 2027-01-02 12:00 -03:00
* [2027-01-02 12:00 -03:00] 02/01/2027 12:00 UTC-3: Piloto de quitar código funcionó en normal (práctica terminada; física avanzó de paso 4 a 7). Aplicada deduplicación exacta de imports de nivel superior en Python (6/10 → 10/10; 42 iguales → 1 en copia real). Prueba fija 22/22 antes y después. Creada práctica verificada para imports duplicados + 4 pistas graduadas.
* [2027-01-02 12:00 -03:00] Hallazgos y pendientes: 5 cortes abruptos hoy (todos con `SwapFree = 0` en último latido); el informe nocturno aprobó un ejercicio sin uso de herramientas ni creación de archivo. Pendientes: titiritero (`list` donde espera nombre), práctica de dividir tareas y buscador.
* [2027-01-02 12:00 -03:00] Recomendaciones: exigir postcondición real en disco/log de herramientas antes de aprobar (`sin_evidencia_de_herramienta`); en titiritero mostrar tipo recibido vs. esperado y opciones `for`/índice `[0]`; capturar top de `RSS`/`VmSwap`, tasa de caída de `MemAvailable`, conteo de procesos y última tarea lanzada para aislar los cortes con swap en 0.

## 2027-01-02 15:00 -03:00
- [2027-01-02 15:00 -03:00] 02/01/2027 15:00 UTC-3: Aplicada validación de evidencia real (herramientas registradas + archivo existente): desde el 07/12 conserva 57 aprobaciones y rechaza 8 sin evidencia (rechazó el falso positivo nocturno). Prueba fija 22/22 antes y después; sin cortes desde las 10:48 (RAM baja, swap lleno).
- [2027-01-02 15:00 -03:00] Pendientes y avances: creada práctica verificada de evidencia real + 6 pistas con diccionario. Los ejercicios de archivos de texto aún caen en la ruta conversacional sin herramientas; titiritero (sin return y redefine función importada) y buscador siguen trabados.
- [2027-01-02 15:00 -03:00] Recomendaciones: enrutar ejercicios con requiere_archivo: true a una ruta mínima con solo la herramienta de archivo (sin tocar el chat normal); en titiritero recordar no redefinir def X importada y añadir return; permitir máximo 1 reintento automático por falta de evidencia solo si la ruta sí tiene herramientas y hay margen de RAM.
