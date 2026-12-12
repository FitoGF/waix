# Waix · Wonderful Artificial Intelligence Xtreme — resumen compacto
## PRIORIDAD 1: WaixOS
Meta: el Pixel 3 (sin root, Android de fábrica) será la casa de Waix con su propio WaixOS (ideas de postmarketOS/LineageOS/Linux, filosofía TinyOS: mínimo, por eventos, piezas pequeñas y cambiables, bajo consumo, kernel Linux). El Pixel 4 XL queda para el banco. Hoy: WaixOS v1 (Alpine aarch64 + waix-init en sh con start/status/stop/restart, sin duplicados, 3,87 MB) pasó todas las pruebas en Kaggle; copiado al teléfono, no instalado. Flujo: GitHub → Nemotron prueba en Kaggle → extracto al teléfono.

## Arquitectura y restricciones de Waix · Wonderful Artificial Intelligence Xtreme
- Vive en un teléfono Android (Pixel, 8 núcleos, ~5,4 GB de RAM con la memoria casi llena y swap de 2 GB saturado) dentro de Termux, sin root.
- Cerebro local: llama-server con un modelo Qwen de 0,5B (GGUF) + adaptador LoRA propio (v38e2). Funciona sin internet (offline-first).
- Usa 7 de 8 núcleos (el núcleo 7 queda reservado para la app). Antes de usar el navegador propio (Chromium+Selenium) apaga el modelo local por la RAM.
- Conocimiento en diccionarios/módulos JSON (normas → lenguaje → general → capacidades → nube), con un enrutador local que elige el módulo antes de llamar al modelo; contexto máximo ~300 palabras.
- Sistema de proyectos: cada proyecto tiene pasos chiquitos (una función por paso) con un verificador automático (check); el paso aprobado desbloquea el siguiente; tope de 30 intentos por paso, luego pausa y rota.
- Mentores en la nube (GROK) dan pistas, nunca soluciones. Cada mejora se mide con una prueba fija local de 120 preguntas antes y después; si empeora se deshace.
- Internet solo para la "colmena" (APIs gratuitas de otras IA) y la mentoría; lo aprendido se guarda en los diccionarios para usar sin internet.
- App Android propia (WebView + servidor local) con chat, avatar, voz (Edge TTS), panel Consejo de mentores.
- Trabajos pesados (p. ej. compilar WaixOS) pueden ir a Kaggle; Waix no vive en la nube.

## Proyectos (136): 91 hechos, 20 en curso, 9 sin uso, 16 archivados
En curso / sin uso: acabado_apps (en curso, 0/3); boton_copiar_codigo (en curso, 2/3); interfaz_de_la_app_waix_buscador_en_el_h (en curso, 0/3); juego_ajedrez (en curso, 1/2); juego_damas (en curso, 0/2); juego_domino (en curso, 2/7); juego_monopolio (en curso, 0/2); juego_parchis (en curso, 0/2); mejora_detector_vr_2 (en curso, 0/3); mejora_generador_medios_2 (en curso, 2/3); mejora_gigu_copiloto_2 (en curso, 1/3); mejora_neuroevolucion_2 (en curso, 2/3); mejora_titiritero_apps_2 (en curso, 2/3); partituras_piano (en curso, 6/7); practica_err_modulenotfounderror (en curso, 0/1); practica_err_nameerror (en curso, 0/1); practica_err_otro (en curso, 0/1); practica_err_syntaxerror (en curso, 0/1); practica_err_typeerror (en curso, 0/1); practica_midi_naturales (en curso, 0/1); apps_contactos_calendario (sin uso, 4/4); detector_vr (sin uso, 4/4); gigu_copiloto (sin uso, 4/4); mejora_android_auto_2 (sin uso, 3/3); mejora_traductor_codigo_humano_2 (sin uso, 3/3); mejora_voz_garganta_2 (sin uso, 3/3); motor_rapido (sin uso, 5/5); neuroevolucion (sin uso, 6/6); titiritero_gpu_shaders (sin uso, 4/4)
Hechos (muestra): adaptarse_solo, android_auto, apple_basico, aprender_de_errores, archivos_seguros, audiolibro_wow_lore, auto_implementar, auto_obd, avatar_2, avatar_3d, backstage_completo, bases_3d, bash_exacto, bioguilds, bloques_primero, boton_reset, cola_cerca_terminar, contexto_corto, cpp_basico, crecer_modulos, cuenta_existente, deslizar_para_citar, dibujo_por_etapas, editar_parcial, errores_limpios, generador_medios, github_waix, hablar_sin_tailscale, idea_esencial, integrar_ahorro, jugar_ahorcado, lenguaje_pedido, local_first, lora_certero, motor_estudio, multilenguaje, pasos_validos, pedidos_a_proyecto, pedir_ayuda, pensar_hormiga, piano_apk, practica_android_manifest_agp8, practica_bash_archivo_lineas, practica_bash_saludo_archivo, practica_bloques_existentes, practica_cambiar_de_forma, practica_consultar_diccionario, practica_convertir_formatos, practica_convertir_video_audio…
Archivados: ahorro_bateria, aprender_de_verdad, aprender_del_error, aprender_seccion, audiolibro_cronica_fantasia, chat_local_primero, cola_auto_impl_recomendadas, contador_lineas_prueba_mentor_devuelva, contador_vocales_prueba_del_mentor, practica_etimologia, practica_extraer_audio, practica_forma_raiz, practica_significado_primero, proyectos_propuestos_chat_local_primero, razonamiento_claro, usar_implementar

## Diccionarios: biblioteca_anatomia(10), biblioteca_cocina(12), biblioteca_cultura_general(6), biblioteca_fisica(16), biblioteca_matematica(6), biblioteca_medicamentos_basicos(14), biblioteca_medicina(7), biblioteca_medicina_natural(12), biblioteca_programacion(6), biblioteca_quimica(14), biblioteca_tecnologia(14), buenas_practicas_android(1), buenas_practicas_bash(9), buenas_practicas_cpp(4), buenas_practicas_html(5), buenas_practicas_javascript(7), buenas_practicas_json(3), buenas_practicas_powershell(3), buenas_practicas_python(12), buenas_practicas_zsh(3), caja_bloques(37), conectores_grok(25), diccionario(905), diccionario_arquitectura(3), diccionario_bash(152), diccionario_cpp(18), diccionario_javascript(48), diccionario_manual(25), diccionario_normas(20), diccionario_powershell(16), diccionario_zsh(18), errores(1267), errores_bash(225), errores_cpp(61), errores_javascript(199), errores_powershell(13), errores_zsh(20), lora_v2_preguntas(146), rastro(2), soluciones(367), indice(38), biblioteca(5), intenciones(4), retencion(95)
Formato común: entradas con nombre, módulo, palabras clave, qué hace/causa/pista; índice y enrutador local.


# Preguntas para ti (colmena de Waix · Wonderful Artificial Intelligence Xtreme)

## 1. PRIORIDAD: guion técnico COMPLETO de WaixOS
Contexto adicional: WaixOS v1 = rootfs Alpine aarch64 + /sbin/waix-init (POSIX sh) que lee /etc/waix/servicios.conf (nombre|comando), PIDs en /run/waix, logs en /var/log/waix; probado en Kaggle con qemu-user-static + chroot.
1. Arquitectura completa: capas (kernel/host Android, userland proot, init y supervisión, bus de eventos, servicios de Waix: llama-server, enrutador, diccionarios, voz, app/API, almacenamiento, red), formatos de configuración, registros, actualización y vuelta atrás.
2. Hoja de ruta por etapas, cada una con objetivo, componentes, pasos chiquitos, PRUEBAS y CRITERIO DE TERMINADO:
   - Etapa 1: userland en proot dentro de Termux (instalar v1, arrancarlo, waix-init funcionando en el teléfono).
   - Etapa 2: servicios y supervisión (reinicio con espera creciente, límites, eventos, watchdog, arranque con Termux:Boot, bajo consumo).
   - Etapa 3: integración de Waix (mover llama-server, API, diccionarios y app a servicios de WaixOS sin romper lo que ya funciona; convivencia y migración gradual).
   - Etapa 4 (solo opción futura, si el teléfono se desbloquea): camino hacia un arranque real (postmarketOS/kernel del Pixel 3 "blueline", initramfs, waix-init como PID 1, recuperación).
3. Riesgos por no tener root (proot lento, sin init real, Android mata procesos, sin acceso a hardware, almacenamiento) y cómo mitigarlos.
4. Cómo se traduce cada prueba de Kaggle (x86_64 + qemu + chroot) a una prueba equivalente en el teléfono (proot en Termux), qué diferencias hay y cómo hacer que la misma suite corra en ambos.
5. Qué partes puede escribir el modelo local de 0,5B (pasos chiquitos) y cuáles debe hacer Nemotron en Kaggle.
Responde en español neutro, con títulos claros.

## 2. Los otros proyectos
Elige los 5 proyectos en curso o sin uso más importantes y escribe para cada uno un guion técnico: objetivo, componentes, pasos chiquitos (una función ≤30 líneas, que un modelo de 0,5B pueda escribir con una pista), pruebas y criterio de terminado (incluye cómo lo usa FitoGF desde la app).
## 3. Diccionarios y manuales
¿Cómo los mejorarías (formato, entradas que faltan, cómo verificar lo aprendido de internet antes de guardarlo)?
## 4. Cómo crear a WAIX
Tu opinión general para un teléfono con poca RAM y un modelo de 0,5B sin internet: arquitectura, forma de aprender, de planear y de verificarse. Plan en 3 etapas (2 semanas, 2 meses, 6 meses).
## 5. Las 10 recomendaciones más importantes, en palabras simples (FitoGF no es programador).
Responde en español neutro.

## 6. Waix Dios (visión de FitoGF, 12/12/2026)
Un Waix MAESTRO en la nube, en alojamiento GRATIS; cada dispositivo se conecta y clona una versión adaptada a su capacidad (teléfono = modelo chico, PC = grande). El Waix del teléfono sigue funcionando sin internet. Regla: ediciones en GitHub → Nemotron prueba en Kaggle → GROK lleva el extracto al teléfono. Idea: paquetes S/M/L con manifiesto firmado, instalación atómica con prueba fija antes/después; solo suben lecciones verificadas, sin datos personales y con permiso de FitoGF. Límites verificados: GitHub Releases ≤2 GiB/archivo; HF Hub privado 100 GB; HF Spaces solo Static gratis; R2 10 GB; Oracle A1 quizá 2 OCPU/12 GB. Dime: ¿qué falla en este plan, qué papel darías a tu IA (Claude, ChatGPT, Gemini, Grok, Nemotron, Qwen 3.8), qué alojamiento gratis usarías y qué verificarías antes de publicar?
