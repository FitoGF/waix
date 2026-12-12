# Bloques cortos por proyecto — Waix · Wonderful Artificial Intelligence Xtreme

### acabado_apps — Revisar el acabado de mis apps
Estado: en curso (interno: activo); pasos 0/3
Pedido: FitoGF 05/12 18:50 y 18:59: las apps estaban mal acabadas (piano sin ícono ni teclas) y la idea es que Waix las arregle, no el mentor.
Lección/meta: Una app no está terminada solo porque compila: debe tener ícono propio, interfaz revisada con captura y nombre correcto. Yo mismo reviso eso antes de decir «listo».
Paso actual: tiene_icono_propio(manifiesto:str)->bool: True si hay android:icon y no es el genérico sym_def_app_icon. (intentos: 49)

### boton_copiar_codigo — Botón Copiar en burbujas con código
Estado: en curso (interno: activo); pasos 2/3
Pedido: FitoGF 29/11 10:16 (Para GROK): Quiero que Waix haga esto (Interfaz): Botón «Copiar» en las burbujas que traen código.
Lección/meta: Una mejora de pantalla se arma en funciones chicas que se pueden probar solas (agregar botón, sacar el texto, copiar) antes de tocar la app.
Paso actual: En copiar_codigo.js agrega function copiar(texto, avisar): si existe navigator.clipboard, llama navigator.clipboard.writeText(texto) y cuando termina llama avisar('Copiado'); si falla o no hay clipboa (intentos: 468)

### interfaz_de_la_app_waix_buscador_en_el_h — 
Estado: en curso (interno: activo); pasos 0/3
Pedido: Interfaz de la app Waix: buscador en el historial del chat con Waix (escribir una palabra y ver los mensajes que la contienen, resaltados, y saltar a ese mensaje)
Paso actual: Escribe plan.md: parte el pedido en al menos 3 pasos chicos y concretos (lista con '-'), cada uno verificable. (intentos: 0)

### juego_ajedrez — Ajedrez digital
Estado: en curso (interno: activo); pasos 1/2
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: movs_caballo(f:int,c:int)->list: casillas (fila,col) adonde salta un caballo, dentro del tablero 0-7, ordenadas. (intentos: 96)

### juego_damas — Damas digitales
Estado: en curso (interno: activo); pasos 0/2
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: tablero_inicial()->list[str]: 8 filas de 8. En casillas oscuras ((fila+col)%2==1): filas 0-2 'b', filas 5-7 'n'; el resto '.'. (intentos: 128)

### juego_domino — Dominó digital
Estado: en curso (interno: activo); pasos 2/7
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: repartir(fichas:list, jugadores:int, por_jugador:int=7)->list: devuelve una lista con la mano de cada jugador; el jugador i recibe fichas[i*por_jugador:(i+1)*por_jugador]. (intentos: 0)

### juego_monopolio — Monopolio digital
Estado: en curso (interno: activo); pasos 0/2
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: mover(pos:int, d1:int, d2:int)->tuple: el tablero tiene 40 casillas (0 a 39). Devuelve (nueva_pos, paso_por_salida). (intentos: 104)

### juego_parchis — Parchís digital
Estado: en curso (interno: activo); pasos 0/2
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: avanzar(pos:int, dado:int)->int: el tablero tiene casillas 1 a 68 en círculo; después de la 68 sigue la 1. (intentos: 139)

### mejora_detector_vr_2 — Mejora: Detector VR 2
Estado: en curso (interno: activo); pasos 0/3
Pedido: Segunda ronda de mejoras de «Detector VR»: programar funciones chicas (recordar_objeto, explicar_objeto, ultimo_objeto), cada una con su prueba automática.
Lección/meta: No alcanza con reconocer: también hace falta explicar y recordar qué se vio.
Paso actual: recordar_objeto(memoria, nombre, detalle)->dict actualizada. (intentos: 31)

### mejora_generador_medios_2 — Mejora: Generador de medios 2
Estado: en curso (interno: activo); pasos 2/3
Pedido: Segunda ronda de mejoras de «Generador de medios»: programar funciones chicas (elegir_modo, pedido_valido, prioridad_pedido), cada una con su prueba automática.
Lección/meta: Generar medios offline exige elegir modo, validar pedido y cuidar batería.
Paso actual: prioridad_pedido(pedido)->int más corto = más prioridad. (intentos: 31)

### mejora_gigu_copiloto_2 — Mejora: Gigu copiloto 2
Estado: en curso (interno: activo); pasos 1/3
Pedido: Segunda ronda de mejoras de «Gigu copiloto»: programar funciones chicas (puntuar_zona, mejor_rango, sugerir_salida), cada una con su prueba automática.
Lección/meta: Antes de sugerir viajes, conviene puntuar mejor horarios, zonas y metas sin romper el historial.
Paso actual: mejor_rango(viajes)->tuple[int,int]|None: hora mínima y máxima de los viajes con por_hora máximo. (intentos: 31)

### mejora_neuroevolucion_2 — Mejora: Neuroevolución 2
Estado: en curso (interno: activo); pasos 2/3
Pedido: Segunda ronda de mejoras de «Neuroevolución»: programar funciones chicas (normalizar_puntajes, tam_elite, nombre_experimento), cada una con su prueba automática.
Lección/meta: El motor evolutivo sirve más cuando se puede reusar y medir fuera del ejemplo XOR.
Paso actual: nombre_experimento(base, n)->str. (intentos: 31)

### mejora_titiritero_apps_2 — Mejora: Titiritero apps 2
Estado: en curso (interno: activo); pasos 2/3
Pedido: FitoGF 29/11 08:46 (Para COMPOSER): Actualiza todos los proyectos autónomamente como nuevos proyectos para Waix
Lección/meta: El titiritero mejora cuando convierte una intención en un comando seguro del teléfono.
Paso actual: plan_app(nombre)->dict con accion/cmd si es segura. (intentos: 664)

### partituras_piano — Partituras: leer y escribir (piano)
Estado: en curso (interno: activo); pasos 6/7
Pedido: FitoGF 05/12 15:16-15:20: Nuevo proyecto para Waix: leer y escribir partituras de música, integrado al piano APK. Al terminar, Waix también debe poder leer partituras con el detector VR.
Lección/meta: Una partitura es una lista de notas con duración: si la sé leer y escribir como texto, el piano la puede tocar.
Paso actual: a_tonos(lista, bpm)->list de (frecuencia, ms): ms = int(240000/(bpm*dur)); silencio = frecuencia 0. Con bpm 60: negra (4) = 1000 ms. Mantén lo anterior. (intentos: 170)

### practica_err_modulenotfounderror — Práctica del error ModuleNotFoundError
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en mejora_voz_garganta_2 paso 3: ModuleNotFoundError: No module named 'existe_archivo
Paso actual: Escribe usa_ruta.py con def ruta_bin() que hace import os y devuelve os.path.expanduser('~/waix/bin'). Importa os ANTES de usarlo. (intentos: 0)

### practica_err_nameerror — Práctica del error NameError
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en mejora_generador_medios_2 paso 3: NameError: name 'pedido_valido' is not defined
Paso actual: Escribe nombres.py con def total(lista) que usa math.fsum. Pon 'import math' arriba del todo, antes de usarlo. (intentos: 0)

### practica_err_otro — Práctica del error repetido
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en gigu_copiloto paso 2: no se guardó: el contenido es un plan JSON, no código
Paso actual: Escribe solo_codigo.py: SOLO código Python (sin plan JSON ni markdown) con def saludo(n) que devuelve 'hola ' + n. (intentos: 0)

### practica_err_syntaxerror — Práctica del error SyntaxError
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en aprender_de_errores paso 2: SyntaxError: invalid syntax)
Paso actual: Escribe sangria.py con def pares(l) que devuelve la lista de números pares, usando for e if bien sangrados (4 espacios). (intentos: 0)

### practica_err_typeerror — Práctica del error TypeError
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en neuroevolucion paso 5: TypeError: list indices must be integers or slices, not str
Paso actual: Escribe tipos.py con def suma_texto(a, b) que convierte ambos a int y los suma. (intentos: 0)

### practica_midi_naturales — Práctica: nota a número MIDI (solo notas naturales)
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta: partituras_piano paso 1 lleva 249 intentos con el mismo error (nota_a_midi). Paso más chico: solo notas sin # ni b.
Paso actual: Escribe midi_simple.py con def nota_a_midi(nombre). nombre es una letra C D E F G A B seguida de la octava, por ejemplo 'C4' o 'A4' (sin # ni b). Devuelve un número int, nunca un texto. Dato: C4 vale  (intentos: 0)

### apps_contactos_calendario — Apps del teléfono: Contactos y Calendario
Estado: sin uso (interno: produccion); pasos 4/4
Pedido: FitoGF 29/11 08:38 (Para COMPOSER): Enséñale a usar las aplicaciones de contactos y calendario, propias del teléfono
Lección/meta: El teléfono ya tiene Contactos y Calendario: los leo con Termux:API y los abro con intents (am), sin reinventar apps.

### detector_vr — Detector VR: reconocer, explicar y traducir
Estado: sin uso (interno: produccion); pasos 4/4
Pedido: FitoGF 24/11 07:14-07:19: entrenamiento Detector VR: reconocer y recordar objetos (paño, aguacate, espejuelos), explicar un objeto al tocarlo o nombrarlo, traducir en vivo.
Lección/meta: Primero reconocer y recordar objetos; luego explicar el objeto tocado o nombrado; luego traducir texto de la cámara. Sin internet cuando se pueda.

### gigu_copiloto — Clonar Gigu: copiloto de viajes
Estado: sin uso (interno: produccion); pasos 4/4
Pedido: FitoGF 25/11 09:44 (Consejo): proyecto nuevo de app a estudiar y clonar: Gigu.
Lección/meta: Clonar una app es estudiar qué hace y rehacerlo a mi manera, local y sin enviar datos.

### mejora_android_auto_2 — Mejora: Android Auto 2
Estado: sin uso (interno: produccion); pasos 3/3
Pedido: Segunda ronda de mejoras de «Android Auto»: programar funciones chicas (ordenar_comandos, resumir_para_manejo, acciones_seguras), cada una con su prueba automática.
Lección/meta: Al manejar: menos distracción, respuestas mínimas y comandos listos para voz.

### mejora_traductor_codigo_humano_2 — Mejora: Traductor código-humano 2
Estado: sin uso (interno: produccion); pasos 3/3
Pedido: Segunda ronda de mejoras de «Traductor código-humano»: programar funciones chicas (detectar_intencion, plantilla_explicacion, es_traduccion_consistente), cada una con su prueba automática.
Lección/meta: Traducir mejor es detectar intención: explicar, resumir y volver a código simple.

### mejora_voz_garganta_2 — Mejora: Voz garganta 2
Estado: sin uso (interno: produccion); pasos 3/3
Pedido: Segunda ronda de mejoras de «Voz garganta»: programar funciones chicas (separar_frases, insertar_pausas, voz_lista), cada una con su prueba automática.
Lección/meta: Hablar mejor no es solo sonar: también separar frases y respiración sintética.

### motor_rapido — Motor rápido
Estado: sin uso (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 29/10 ('Que tal hacer una mezcla de lo mejor de las 3 propuestas?'): -t 2, --cache-reuse 256 con texto fijo al principio, y modelo Q8_0 con respaldo Q4_K_M. Medir después.
Lección/meta: Más hilos no es más rápido en un teléfono: se pisan. Repetir el comienzo idéntico deja reutilizar la caché. Un formato más grande puede ser casi igual de rápido y responder mejor. Siempre medir antes 

### neuroevolucion — Neuroevolución: aprender por prueba y error sin internet
Estado: sin uso (interno: produccion); pasos 6/6
Pedido: FitoGF 26/11 21:24 (Consejo): integrar la neuroevolución a Waix (video de los pajaritos), probar en forma híbrida con aprender del error.
Lección/meta: Si algo falla, pruebo muchas variantes chicas, me quedo con la que mejor funcionó, la guardo en mi memoria y sigo desde ahí; no me rindo ni repito el mismo error.

### titiritero_gpu_shaders — Titiritero GPU: shaders propios (float32)
Estado: sin uso (interno: produccion); pasos 4/4
Pedido: FitoGF 29/11 09:07 (sin Para=ambos): Entonces WAIX va a tener que crear sus propios controladores como buen titiritero
Lección/meta: No puedo cambiar el driver del sistema sin root; sí puedo escribir mis propios programas de GPU en float32, como un titiritero.

### ahorro_bateria — Ahorro de batería
Estado: archivado (interno: archivado); pasos 6/6
Pedido: Urgente: botón para ahorrar batería en el menú; al activarlo detenés todos tus entrenamientos y bajás el consumo al máximo

### aprender_de_verdad — Aprender de verdad
Estado: archivado (interno: archivado); pasos 4/4
Pedido: Pedido del usuario 30/10: que Waix aprenda de sus errores de verdad. Antes de probar, compara su código con el intento anterior. Si repite el error, cambia de enfoque. Al tercer fallo con el mismo error, pide ayuda. Usa 
Lección/meta: Repetir el mismo intento no es aprender. Si el error se repite, cambio de enfoque. Al tercer fallo igual, pido ayuda.

### aprender_del_error — Aprender del error
Estado: archivado (interno: archivado); pasos 4/4
Pedido: Pedido del usuario 29/10 ('Armale el desafío a Waix con pistas'): si Waix repite los mismos errores igual, no está aprendiendo. Que el 400 pase por internet+lección+colmena, que mida el pedido, que use la colmena para en
Lección/meta: Por qué pasaba: el error 400 cortaba el ciclo con break antes de buscar, escribir la lección y consultar a la colmena; y el cupo de nube se gastaba en reintentos a ciegas sin dejar rastro. Un error qu

### aprender_seccion — Aprender del error (sección)
Estado: archivado (interno: archivado); pasos 4/4
Pedido: Pedido del usuario 02/11 ('Aprender del error debe ser una sección de aprender de verdad'): sumar ajustar_pedido, puede_preguntar_causa (cupo propio de 5/día), nube_o_anota y tras_fallo_local a la copia de bin/aprender.p

### audiolibro_cronica_fantasia — Audiolibro: crónica de fantasía (voz local)
Estado: archivado (interno: archivado); pasos 0/5
Pedido: FitoGF 22/11 17:24: Proyecto artístico — Audiolibro World of Warcraft (Lore). Sin copiar texto oficial de Blizzard: Waix escribe crónica propia estilo fantasía y la narra en voz local (espeak-ng).
Paso actual: Escribe plan.md con al menos 4 capítulos de una crónica de fantasía ORIGINAL (título + 1 frase por capítulo). Prohibido copiar lore, nombres o tramas de World of Warcraft u otras franquicias. (intentos: 0)

### chat_local_primero — Chat local primero
Estado: archivado (interno: archivado); pasos 3/3
Pedido: Pedido del usuario 28/10: 'Sí, armale el desafío de local primero en el chat': en el chat primero el modelo local, la nube solo de respaldo; wants_search sin coincidencias parciales; y registrar qué modelo contestó

### cola_auto_impl_recomendadas — Cola: auto-implementar recomendadas del mentor
Estado: archivado (interno: archivado); pasos 8/8
Pedido: OK FitoGF 20/11 23:56: las recomendadas como proyectos para auto implementar

### contador_lineas_prueba_mentor_devuelva — contador_lineas_prueba_mentor_devuelva
Estado: archivado (interno: archivado); pasos 0/2
Pedido: Pedido del usuario 10/11 00:19: Implementa un contador de lineas de prueba mentor que devuelva 0 si el archivo no existe
Paso actual: Crea seguro.py con leer(ruta): devuelve el texto del archivo, o 'NO_EXISTE' si no existe. Nunca lances excepción. (intentos: 0)

### contador_vocales_prueba_del_mentor — 
Estado: archivado (interno: archivado); pasos 0/3
Pedido: Pedido del usuario 10/11 00:00: Implementa un contador de vocales de prueba del mentor
Paso actual: Escribe plan.md: parte el pedido en al menos 3 pasos chicos y concretos (lista con '-'), cada uno verificable. (intentos: 0)

### practica_etimologia — Práctica: contar de dónde viene una palabra
Estado: archivado (interno: archivado); pasos 0/1
Pedido: Aprender a consultar la etimología (el origen) de una palabra en el diccionario.
Paso actual: Escribe origen.py con origen(pregunta) que, ante «de dónde viene la palabra X» o «etimología de X», consulte el diccionario etimológico y devuelva el origen de la palabra (la línea de etimología). Use (intentos: 22)

### practica_extraer_audio — Práctica: extraer el audio de un video
Estado: archivado (interno: archivado); pasos 0/1
Pedido: Aprender a sacar solo el sonido de un video con ffmpeg (mp3, wav o m4a).
Lección/meta: Si convierto, saco audio o edito una imagen, el resultado va a un archivo nuevo: nunca borro ni piso el original.
Paso actual: Escribe extraer_audio.py con extraer(video, salida) que use ffmpeg (con subprocess) para guardar solo el audio del video en el formato que indique la extensión de salida (.mp3, .wav o .m4a). Sin image (intentos: 3)

### practica_forma_raiz — Práctica: reconocer la raíz o la forma de una palabra
Estado: archivado (interno: archivado); pasos 0/1
Pedido: Aprender que un plural o una forma (como colmenas) se busca por su palabra de origen en el diccionario.
Paso actual: Escribe raiz.py con explicar(pregunta). Si preguntan por un plural (por ejemplo «qué son las colmenas» o «qué son las abejas»), consulte el diccionario etimológico y diga que es una forma de la palabr (intentos: 6)

### practica_significado_primero — Práctica: primero el significado de la vida real
Estado: archivado (interno: archivado); pasos 0/1
Pedido: Aprender a responder primero el significado común y después el de Waix (colmena, hormiga, mentor).
Paso actual: Escribe orden.py con responder(pregunta). Para palabras que también se usan en el mundo de Waix (por ejemplo colmena, hormiga o mentor), la respuesta debe decir primero el significado de la vida real  (intentos: 6)

### proyectos_propuestos_chat_local_primero — proyectos_propuestos_chat_local_primero
Estado: archivado (interno: archivado); pasos 0/2
Pedido: Pedido del usuario 14/11 13:29: Implementa ya los 4 proyectos propuestos: chat_local_primero, reserva_cupo_urgencias, prioridad_pendientes y backstage_completo. El dueño dio OK. Si .ultimo_aprobado está viejo frente al l
Paso actual: Crea proyectos_propuestos_chat_local_primero.py con run(texto): recibe la petición en texto, devuelve un dict {'ok': True, 'eco': texto.strip()[:120]}. Nunca lances excepción ni uses red. (intentos: 0)

### razonamiento_claro — Razonamiento claro: claves sin vacíos, error sintético y resumen real
Estado: archivado (interno: archivado); pasos 3/3
Pedido: Pedido del usuario 04/11 (t648u): optimizar el razonamiento de Waix; desafíos 3 y 4 del diagnóstico.

### usar_implementar — Usar implementar yo mismo
Estado: archivado (interno: archivado); pasos 3/3
Pedido: Pedido del usuario 02/11 14:27: al terminar un proyecto aprobado, Waix busca ~/.waix/ok_implementar_<slug> y si existe invoca bin/implementar.py él mismo; sin permiso solo deja propuesta.

### adaptarse_solo — Adaptarse solo
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 03/11 (t602u): que Waix sea flexible y se adapte solo a lo que tenga (poca memoria, sin internet, errores nuevos) y siga funcionando, sin copiarse a otros equipos ni esconderse.

### android_auto — Android Auto: Waix útil al manejar
Estado: hecho (interno: produccion); pasos 2/2
Pedido: FitoGF 24/11 07:14: proyecto Android Auto, empezando por lo básico, respuestas cortas y por voz.
Lección/meta: Al manejar: respuestas cortas, por voz y nada que distraiga. Primero entender Android Auto; mostrar Waix en la pantalla del auto es un paso grande que necesita OK de FitoGF.

### apple_basico — Apple: zsh/bash compatible con macOS y Swift básico (revisión local; prueba en Actions)
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).

### aprender_de_errores — Aprender de mis errores (no repetir, anotar pistas y nube)
Estado: hecho (interno: produccion); pasos 5/5
Pedido: FitoGF 07/12 12:40-12:52: revisar si Waix aprende de sus errores, no repite y consulta antes de gastar internet; «Haz todo ahora».
Lección/meta: Si el mismo error sale 3 veces seguidas, cambio de enfoque; anoto si cada pista me sirvió y por qué uso la nube.

### archivos_seguros — Archivos inexistentes y /proc sin fallar
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).

### audiolibro_wow_lore — Audiolibro: World of Warcraft (Lore)
Estado: hecho (interno: produccion); pasos 5/5
Pedido: FitoGF 22/11/2026 17:24 (Consejo): Proyecto artístico para Waix: Audiolibro: World of warcraft (Lore)

### auto_implementar — Implementar solo lo aprobado
Estado: hecho (interno: produccion); pasos 8/8
Pedido: Pedido del usuario 31/10: aprender a implementar por mi cuenta los proyectos aprobados, siempre con respaldo, verificación, vuelta atrás si falla y permiso previo del usuario. | Reabierto 02/11 (OK del usuario): corregir

### auto_obd — Titiritero: app propia del auto (OBD)
Estado: hecho (interno: produccion); pasos 4/4
Pedido: FitoGF 24/11 08:37-08:54: clonar y modificar apps; primera app YMOBD; la app propia de diagnóstico del auto es la primera práctica de Titiritero (español, sin envío de datos).
Lección/meta: Primera práctica de Titiritero: hablar con el adaptador del auto. Solo lectura, nunca órdenes al motor. Se prueba con un simulador, sin auto.

### avatar_2 — Avatar 2: el avatar usa anatomía y física
Estado: hecho (interno: produccion); pasos 4/4
Pedido: FitoGF 24/11 07:58-08:09: proyecto Avatar 2 (8 tareas: mirarlo, saludo real, caras, pensando/dormido, boca real, aspecto, no perderse, ahorrar batería) aplicando la biblioteca de anatomía y física.
Lección/meta: Cada paso del avatar consulta la biblioteca (anatomía o física) antes de escribir código; un cambio por vez, probado.

### avatar_3d — Avatar 3D de Waix: se mueve, parpadea y habla con la voz local (offline)
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Pedido del usuario 09/11 (aprobado): un muñeco 3D dentro de la app de Waix que se mueva, parpadee y mueva la boca sincronizado con el audio de la voz local, todo sin internet. Depende de la voz de generador_medios.

### backstage_completo — Backstage completo
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Que el Backstage muestre también lo que hago en segundo plano: sesiones de entrenamiento, ejercicios ok/fallo, proyectos, maestría, watchdog y avisos

### bases_3d — Bases 3D por etapas (antes del avatar 3D)
Estado: hecho (interno: produccion); pasos 7/7
Pedido: Pedido del usuario 11/11 07:09: avatar_3d es para más adelante; primero aprender a dibujar en 3D, proyección de luz y sombra en objetos, texturizar, anatomía, física de partículas y fluidos, gravedad y animación. Una eta

### bash_exacto — Bash exacto: separadores y mayúsculas
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).

### bioguilds — BioGuilds: juego HTML5 (Hogar, mapa, combate, captura)
Estado: hecho (interno: produccion); pasos 14/14
Pedido: Pedido del usuario 04/11-05/11: un juego gráfico que mezcla Pokémon, Los Sims y World of Warcraft (BioGuilds), en HTML5/canvas para el navegador del teléfono, sin instalar nada.

### bloques_primero — Bloques primero: armar el código con bloques antes de escribir a mano
Estado: hecho (interno: produccion); pasos 5/5
Pedido: FitoGF 26/11 (Consejo): que «Programar con bloques» sea mi forma predeterminada de programar y que aprenda a construir mis bloques antes de programar.
Lección/meta: Antes de programar miro mi caja de bloques: armo el plano con piezas probadas, escribo a mano solo lo que falta y, si una pieza falta, la creo con su prueba y la guardo en la caja.

### boton_reset — Botón de reinicio
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Un botón de reset de Waix, para que el usuario lo apriete si me ve trabado

### cola_cerca_terminar — Cola: primero los cerca de terminar
Estado: hecho (interno: produccion); pasos 4/4
Pedido: FitoGF 29/11 07:49 (Para COMPOSER): Quiero que Waix haga esto (Habilidad): Ordenar la cola de proyectos solo: primero los que están cerca de terminar.
Lección/meta: Para no dejar proyectos a medio cerrar: mido cuánto falta (ok/total) y atiendo primero lo que ya está casi listo.

### contexto_corto — Contexto corto
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Pedido del usuario 28/10: aprender a no pasarte del contexto de llama-server (HTTP 400): medir tokens y mandar solo lo relevante; y que un proyecto trabado ceda turnos para que avancen los demás

### cpp_basico — C++ básico con pruebas (clang++ local + nube)
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).

### crecer_modulos — Crecer por módulos
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 03/11 (t602u): que Waix crezca de forma modular, extendiendo su código inicial con módulos nuevos sin reescribir el núcleo. Va antes de «Multilenguaje».

### cuenta_existente — Cuentas que ya existen
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Poder registrar una cuenta que el usuario ya creó por fuera (Google correo@ejemplo.com, GitHub USUARIO_GITHUB) con 'Ya tengo cuenta'; la contraseña la carga el usuario desde la app, nunca por el chat

### deslizar_para_citar — Deslizar un mensaje para citarlo al escribir
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 09/11 18:38 en la app: «Debes permitir arrastrar un mensaje hacia los lados para poder escribir con referencia a ese mensaje» y «Debes implementar esa funcionalidad usando tu capacidad de auto programa

### dibujo_por_etapas — Dibujo por etapas
Estado: hecho (interno: produccion); pasos 14/14
Pedido: Aprender a dibujar POR ETAPAS, con código propio (sin difusión): 1) trazos finos y gruesos, 2) geometría en contorno, 3) silueta como conjunto geométrico, solo el borde. Cada etapa tiene manual, módulo, ejercicios y exam

### editar_parcial — Aprender a editar solo una parte de un archivo
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 1/11: aprender a editar solo una parte de un archivo (reemplazar o insertar un bloque exacto, con verificación y vuelta atrás) en vez de reescribir archivos grandes enteros, que salen cortados. Destrab

### errores_limpios — Errores limpios: sin rutas como patrón y cada error en su lenguaje
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 04/11 (t647u): Waix arregla él mismo errores.json y propone el cambio a _aprender_error.

### generador_medios — Generador de medios propio: voz y luego imagen, sin internet
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Pedido del usuario 09/11 23:41 («Sí, adelante»): que Waix construya su propio generador de audio e imagen sin internet, empezando por el audio (voz local espeak-ng ya instalada por el mentor).

### github_waix — Mi GitHub
Estado: hecho (interno: produccion); pasos 9/9
Pedido: Usar mi propia cuenta de GitHub (USUARIO_GITHUB, correo@ejemplo.com) con llave SSH propia, sin subir secretos y sin push por ahora

### hablar_sin_tailscale — Hablar sin Tailscale
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 30/10: que Waix aprenda a hablar con el mentor SIN Tailscale: pedidos por webhook (internet) y respuestas por Google Drive (gdrive:Waix/mentor).
Lección/meta: Si Tailscale se cae, igual puedo pedir ayuda: mando el pedido por internet y leo la respuesta en Google Drive.

### idea_esencial — Extraer la idea esencial
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 1/11: aprender a extraer la idea esencial de los enunciados largos de las tareas, que le ocupan casi todo el contexto (2048 tokens, ~600 bytes de salida). Él aprende a resumirlos; no se los achicamos. 

### integrar_ahorro — Integrar bien el modo ahorro
Estado: hecho (interno: aprobado); pasos 7/7
Pedido: Pedido del usuario 31/10: integrar bien el modo ahorro (ahorro_bateria) dentro de copias completas de los archivos reales, con la ruta /api/ahorro y el botón en la app real, y mejorar implementar.py para que sea seguro a

### jugar_ahorcado — Jugar al ahorcado con las pistas
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 02/11 16:56: que Waix sepa usar las pistas estilo ahorcado (i n _ _ _) contra los nombres reales de sus funciones.

### lenguaje_pedido — Distinguir el lenguaje pedido (JS)
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).

### local_first — Resolver yo primero
Estado: hecho (interno: aprobado); pasos 3/3
Pedido: Aunque haya internet, resolvé los pedidos con tu modelo local; la nube solo para la colmena y la mentoría (y búsqueda web pedida explícitamente / Telegram)

### lora_certero — Ejemplos LoRA certeros de identidad/normas (sin activar)
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).

### motor_estudio — Motor de estudio (juguete)
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 02/11 (t598u): proyecto de estudio para entender un motor de lenguaje: tokenizar, softmax, muestreo, bigramas, tokens/s. Solo sandbox; nunca reemplaza llama-server.

### multilenguaje — Módulos en varios lenguajes
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Pedido del usuario 02/11 (t603u): que Waix escriba y corra módulos chicos en otros lenguajes según lo que tenga el dispositivo (detectar, ejecutar, registro con 'lang', portar coincide a sh y node). Sin instalar nada sin

### pasos_validos — Arreglar pasos vacíos 'proyecto ?'
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).

### pedidos_a_proyecto — Pedidos a proyecto
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Cuando te piden una tarea, partila en un proyecto local de micro-pasos y respondé honestamente, en vez de mandarla a la nube

### pedir_ayuda — Pedir ayuda
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 29/10: que Waix aprenda a pedirle ayuda al mentor (la nube) cuando se traba, y CADA vez que lo haga le avise al usuario por Telegram.
Lección/meta: Por qué pasó: repetí el mismo error decenas de veces sin avisar a nadie. Pedir ayuda a tiempo no es debilidad: es parte de aprender. Si 3 intentos iguales fallan, avisá con qué probaste, qué dice el e

### pensar_hormiga — Pensar como hormiga
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 03/11 08:56: pensar como hormiga — dividir en micro pasos de una función, consultar sus diccionarios con 1-2 palabras clave al fallar, y dejar rastro de qué consulta ayudó para reusar el camino más cor

### piano_apk — Piano APK externo (🎹 teclado, fuera de Waix)
Estado: hecho (interno: produccion); pasos 10/10
Pedido: Cuando dibujo_por_etapas esté en producción (ya lo está): hacer un 🎹 teclado piano como aplicación Android EXTERNA a Waix (no meterlo en com.waix.body / ~/waix/apk-src). applicationId/paquete distinto (com.waix.piano). C

### practica_android_manifest_agp8 — Práctica: manifest Android sin package (AGP 8)
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Práctica corta: escribir un AndroidManifest.xml válido para AGP 8 (sin atributo package; el namespace va en build.gradle), con la activity del piano como lanzador.

### practica_bash_archivo_lineas — Práctica (bash): crear un archivo con líneas y contarlas
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Error repetido 17/11: ~26 fallos «crea f.txt con las líneas … e imprime cuántas líneas tiene» (usa echo con comas y tr en vez de printf + wc -l); ~33 de mayúsculas repitiendo palabras.

### practica_bash_saludo_archivo — Práctica (bash): crear saludo.txt y mostrar su contenido
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Cola vacía 18/11 16:57 (0 elegibles). Práctica bash corta y segura hasta que se liberen las pausas de medianoche.

### practica_bloques_existentes — Práctica: usar solo bloques que existen
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Error repetido 27-28/11 (bloques_primero paso 5, más de 160 fallos): el plano usaba bloques inventados (dividir_palabras, contar). Práctica corta (regla Consejo 17/11).

### practica_cambiar_de_forma — Práctica: después de 3 fallos iguales, cambiar de forma
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender la regla: 3 fallos iguales → cambiar de forma; 10 → pedir ayuda una vez.

### practica_consultar_diccionario — Práctica: consultar el diccionario etimológico
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a buscar primero en el diccionario etimológico el significado real de una palabra.

### practica_convertir_formatos — Práctica: convertir formatos de archivos
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a convertir archivos de un formato a otro (CSV↔JSON, PNG→JPG, JPG→WEBP) sin perder datos.
Lección/meta: Si convierto, saco audio o edito una imagen, el resultado va a un archivo nuevo: nunca borro ni piso el original.

### practica_convertir_video_audio — Práctica: convertir formatos de video y de audio
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a pasar videos de un formato a otro (mp4 a mkv, avi o webm) y audios de un formato a otro (wav a mp3, ogg, flac o m4a) con ffmpeg.
Lección/meta: Convertir un video o un audio es pasarlo por ffmpeg a un archivo nuevo; cambiar la extensión o copiarlo no lo convierte, y el original no se toca.

### practica_dos_archivos — Práctica: si hay que cambiar dos archivos, hacer mi parte y avisar
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Aprender qué hacer cuando un paso pide cambiar dos archivos a la vez.

### practica_dos_resultados — Práctica: dos tareas, dos líneas, sin None
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Error repetido 17/11: ~120 fallos en ejercicios «dos tareas en un mismo programa» (print(f()) con f que ya imprime → None, orden, líneas de más).

### practica_editar_imagen — Práctica: edición básica de imágenes
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a editar imágenes con PIL: achicar, girar, pasar a blanco y negro y recortar.
Lección/meta: Si convierto, saco audio o edito una imagen, el resultado va a un archivo nuevo: nunca borro ni piso el original.

### practica_emergencia_bash_lineas — Práctica (bash): contar líneas de un archivo
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Respaldo local si no hay proyectos reales despausables.

### practica_emergencia_js_reverso — Práctica (javascript): invertir una palabra
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Respaldo local si no hay proyectos reales despausables.

### practica_emergencia_py_max — Práctica (python): máximo de una lista
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Respaldo local si no hay proyectos reales despausables.

### practica_empezar_con_codigo — Práctica: entregar el programa directo, sin plan ni texto antes
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender que la respuesta empieza con el código, sin plan y sin comillas especiales copiadas de las pistas.

### practica_entregar_html — Práctica: entregar el archivo HTML, no un plan
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Ejercicio corto del mentor (OK FitoGF 15/11 09:16): practicar entregar el contenido real de un archivo HTML (que empiece con <) en vez de un plan en JSON.

### practica_err_importerror — Práctica del error ImportError
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Práctica corta tras 8 intentos con el mismo error en gigu_copiloto paso 4: ImportError circular: historial.py se importa a sí mismo (from historial import ...); borra esa línea

### practica_finanzas_preguntas — Práctica: preguntas de wallets cripto y banca tradicional
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Responder preguntas de cripto (Walt/@wallet, USDT) y banca tradicional (cuenta, PIX, transferencias, tarjetas) explicando y guiando, sin mover dinero ni guardar claves.
Lección/meta: En finanzas explico y guío; no muevo dinero ni guardo claves sin el OK explícito de FitoGF, y quien pide códigos diciendo ser soporte es una estafa.

### practica_funcion_comando — Práctica: el nombre de la función es el del enunciado (no py)
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Error frecuente multi-día: NameError name py; nombre equivocado o llamada antes del def.

### practica_insertar_boton_html — Práctica: insertar un botón en HTML sin reescribir la página
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Error frecuente hoy: cortar/plan JSON al reescribir index.html entero (boton_reset / ventana).

### practica_js_reverso_casesens_dificil — Práctica difícil (JS): reverso exacto respetando mayúsculas
Estado: hecho (interno: produccion); pasos 1/1
Pedido: FitoGF 21/11: sustituir entrenamientos por mayor dificultad

### practica_js_unir_dobles — Práctica (javascript): doblar números y unirlos con comas
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Refuerzo 18/11: ejercicio JS falló en reposo (map/join). Práctica segura con checker local.

### practica_mas_detalles — Práctica: más detalles con origen y «En mi mundo»
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender el formato completo: significado real arriba; en Más detalles, la etimología y, si aplica, «En mi mundo».

### practica_mismo_nombre — Práctica: usar el mismo nombre en todo el archivo
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a no mezclar nombres parecidos (como agora y ahora) dentro del mismo archivo.

### practica_no_plan_json — Práctica: guardar código, no un plan JSON
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Error repetido 18/11 (≥7 pedidos): «no se guardó: el contenido es un plan JSON, no código». Práctica corta (regla Consejo 17/11).

### practica_no_tapar_builtin — Práctica: no usar len/sum como nombre propio
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Error repetido 17/11: en practica_funcion_comando escribió def len(args): return len(args) (5 veces, RecursionError); antes sum = 0 que tapa sum().

### practica_nombre_exacto — Práctica: la función con el nombre exacto que pide la prueba
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Error repetido 24-25/11 (detector_vr y gigu_copiloto, >150 intentos): ImportError cannot import name / AttributeError no attribute. Práctica corta (regla Consejo 17/11).

### practica_parche_grande — Práctica: en un archivo grande, cambiar solo lo necesario
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a no reescribir un archivo largo entero: cambiar solo las líneas que hacen falta (parche).

### practica_preguntas_de_origen — Práctica: otras formas de preguntar qué es una palabra
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender que «qué significa», «definición de» o «de dónde viene» también se consultan en el diccionario.

### practica_py_sandbox_doble_check — Práctica difícil (Python): dos chequeos y salida exacta
Estado: hecho (interno: produccion); pasos 1/1
Pedido: FitoGF 21/11: sustituir entrenamientos por mayor dificultad

### practica_python_suma_lista — Práctica (python): sumar una lista y devolver el total
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Refuerzo 18/11: ejercicios python fallando en reposo; práctica mínima segura mientras otros proyectos están en pausa por tope diario.

### practica_runpy_top_level — Práctica: llamar la función aunque no sea __main__
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Ejercicio corto del mentor (OK FitoGF 15/11 09:16): practicar por qué el código bajo if __name__ == '__main__': no corre cuando el archivo se ejecuta con runpy/import.

### practica_sin_mundo_inventado — Práctica: no inventar un sentido de Waix
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender que si una palabra no se usa en el mundo de Waix, no se agrega la nota «En mi mundo».

### practica_ultima_linea_sola — Práctica: la última línea va sola, sin «si es el programa principal»
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender que la prueba carga el archivo como módulo: la llamada final va sola, sin if __name__ == '__main__'.

### prioridad_pendientes — Pendientes primero
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 28/10: dar prioridad a las tareas pendientes (urgentes primero, después la más vieja) antes que a los entrenamientos al azar; azar solo si no queda nada o 1 de cada 4 sesiones, y registrar qué elegí y 

### programar_bloques — Programar con bloques
Estado: hecho (interno: produccion); pasos 10/10
Pedido: Pedido del usuario 1/11: programar con bloques al estilo MIT App Inventor para adaptarse al límite de ~600 bytes por respuesta (sin agrandar el entorno). Los bloques son rueditas: se guardan los pares bloques→código para

### progreso_backstage — Progreso en Backstage
Estado: hecho (interno: aprobado); pasos 6/6
Pedido: Pedido del usuario 28/10: ver el progreso de Waix en el Backstage sin preguntar (proyectos, paso, estado, lecciones del día y qué espera aprobación)

### razonamiento — Razonamiento: interiorización, concordancia, lógica y analítica
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 11/11 08:26: «Continúa diciendo frases sin mucho sentido, necesita aprender sobre lógica, interiorización, concordancia y analítica». Una etapa por paso, en orden, con manual y corrector offline.

### reserva_cupo_urgencias — Reserva para urgencias
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Guardá cupo de internet para urgencias: lo no urgente (colmena, mentoría) se frena antes de agotar cada proveedor; la reserva es solo para pedidos urgentes

### tailscale_vivo — Conexión siempre viva
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 29/10 ('Ok' al desafío): que Waix note solo cuando Tailscale (app Android) se cierra, lo reabra, y si no vuelve en 10 min avise una vez por Telegram (de 23 a 7 lo guarda para las 7).
Lección/meta: Por qué pasó: Android cierra apps en segundo plano y nadie vigilaba Tailscale; Waix seguía vivo pero inalcanzable 8 horas. Lo que no se mide no se puede arreglar: vigilá también tus caminos de acceso,

### titiritero — Titiritero: hablar con chips y programas (Maestría nivel 2)
Estado: hecho (interno: produccion); pasos 8/8
Pedido: OK FitoGF 17/11 10:47: escalera Titiritero (visión 10:37). Comunicarse con procesadores electrónicos de a poco, sandbox primero, sin root.
Lección/meta: El Titiritero aprende de a poco: bits → mensajes → CPU de juguete → leer el cuerpo → chips simulados → ADB solo consulta; USB/BT y capas profundas solo con OK explícito.

### traductor_codigo_humano — Traductor: código ↔ lenguaje humano
Estado: hecho (interno: produccion); pasos 6/6
Pedido: FitoGF 28/11 21:34 (Consejo): Nuevo proyecto para Waix — Traductor de código de programación a lenguaje humano y viceversa.
Lección/meta: Código y lenguaje humano son dos caras del mismo mensaje: primero detecto el tipo, después traduzco con reglas chicas y pruebas locales.

### usar_diccionario — Consultar el diccionario desde un error
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 02/11 18:06: modulo que, dado un error, saque palabras clave, llame diccionario.buscar y devuelva pocas lineas cortas (<=300 B) para sumar al pedido. Enganche a proyectos.py: paso posterior con OK.

### validar_local — Validar en local antes de la nube (Swift estático, C++ con g++/clang++)
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 04/11 (OK t641s2803): validar Swift y C++ en local antes de usar la nube, y llamar a la nube solo si la validación local pasa.

### ventana_entrenamiento — Ventana de entrenamiento
Estado: hecho (interno: produccion); pasos 10/10
Pedido: Convierte el botón de entrenar en una ventana dentro del backstage y ampliala a un apartado 'Tareas' con Pendientes / En curso / Hechas (proyectos y pasos, pedidos, retos de autodiag y maestría, ejercicio actual)

### verificador_checklist — Verificador de mi checklist (ordenado, certero)
Estado: hecho (interno: produccion); pasos 4/4
Pedido: FitoGF 07/12 17:22-17:33: herramienta guía tipo checklist y optimizarla para que Waix sea más ordenado, inteligente y certero.
Lección/meta: No entrego si falta un punto de mi checklist; hago los pasos en orden y sé cuál sigue.

### verificar_acciones — Verificar mis propias acciones
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido de FitoGF (Consejo de mentores, 15/11/2026 10:30): que Waix aprenda a verificar sus propias acciones antes de darlas por hechas.

### voz_garganta — Garganta sintética (voz por código)
Estado: hecho (interno: produccion); pasos 3/3
Pedido: FitoGF 19/11 10:22 OK: sintetizador de garganta/voz del reel en Waix.

### voz_garganta_2 — Garganta 2: voz con anatomía
Estado: hecho (interno: produccion); pasos 3/3
Pedido: FitoGF 24/11 08:14: aplicar el proyecto garganta y mejorarlo con anatomía y medicina.
Lección/meta: La voz y la boca del avatar siguen la anatomía real: dónde se forma cada letra, si vibran las cuerdas y cómo se abre la boca.

### windows_scripts — Windows: PowerShell/batch y C++ portátil (solo revisión local; prueba en Actions)
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).
