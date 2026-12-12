# Encargo: WaixOS v1 mínimo (Alpine aarch64 + gestor de servicios) y su prueba en Kaggle

Eres el diseñador e implementador. Entrega ARCHIVOS COMPLETOS y ejecutables; no los resumas ni dejes "..." ni TODO.

## Contexto
WaixOS es un mini sistema para un Pixel 3 (aarch64, Android, Termux, sin root, sin flashing). Waix es un asistente que vive en Termux. Hoy hay un gestor de servicios de prueba en Python (servicios.json con lista de {nombre, cmd}; lanza cada servicio, registra "arranque X" y "FALLO PERMANENTE X code=N" en init.log). Queremos una primera versión real: un rootfs Alpine aarch64 con un init propio en POSIX sh, construido y probado en un notebook de Kaggle (CPU x86_64, con internet) usando qemu-user-static (o proot si prefieres), sin tocar el teléfono.

## Requisitos
1. Descargar el Alpine minirootfs aarch64 estable más reciente desde https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/aarch64/ (leer latest-releases.yaml para hallar el nombre de archivo exacto y verificar sha256). Hoy la última es alpine-minirootfs-3.25.0-aarch64.tar.gz (~4 MB), pero resuélvelo dinámicamente.
2. Agregar al rootfs:
   - /sbin/waix-init: script POSIX sh (/bin/sh de busybox, sin bashismos) que:
     * lee /etc/waix/servicios.conf (formato texto simple, una línea por servicio: nombre|comando; # comentarios, líneas vacías ignoradas; sin JSON),
     * comandos: `waix-init start` (arranca todos los servicios en segundo plano, guarda PIDs en /run/waix/<svc>.pid, escribe logs en /var/log/waix/<svc>.log y un resumen en /var/log/waix/init.log con "arranque X" y "FALLO X code=N" si termina con error), `waix-init status` (imprime una línea por servicio: "<svc> running pid=N" o "<svc> stopped" o "<svc> failed code=N"; código de salida 0), `waix-init stop [svc]`, `waix-init restart [svc]`.
     * Debe ser idempotente (start dos veces no duplica procesos) y no depender de nada fuera de busybox.
   - /etc/waix/servicios.conf con 2 servicios demo: svc_a (escribe una línea con fecha en /var/log/waix/a.log cada pocos segundos, o al menos una vez al arrancar y luego se queda vivo) y svc_b (latido: escribe "heartbeat" cada 1 s en b.log), y un tercero svc_fail (comando `false`) para probar la detección de fallos.
   - Directorios /var/log/waix y /run/waix.
3. Empaquetar el resultado como waixos-v1.tar.gz (rootfs final; objetivo < 10 MB) y calcular su sha256.
4. Script de prueba (POSIX sh o bash, para correr en el notebook de Kaggle bajo Ubuntu): instalar qemu-user-static (apt-get install -y qemu-user-static), entrar al rootfs aarch64 con chroot (o proot) y verificar, imprimiendo PASS/FAIL por check y escribiendo todo en test_report.txt:
   a. el rootfs es aarch64 (file/uname en el chroot),
   b. waix-init start arranca los servicios,
   c. a.log existe y tiene contenido,
   d. b.log crece con el tiempo (latido),
   e. status muestra svc_a running y svc_b running y svc_fail failed,
   f. stop detiene un servicio y status lo marca stopped,
   g. restart lo vuelve a poner running con otro PID,
   h. start repetido no duplica procesos,
   i. el tamaño del tar final.
   Debe salir con código ≠ 0 si algún check falla pero SIEMPRE dejar en /kaggle/working/: waixos-v1.tar.gz, test_report.txt y sha256.txt.
5. Notebook de Kaggle: entrega kernel-metadata.json (id "fitogf/waixos-rootfs-v1", title "waixos-rootfs-v1", code_file, language "python" o "bash" según tu diseño, kernel_type "script" preferido o "notebook", is_private "true", enable_gpu "false", enable_internet "true", dataset_sources [], competition_sources [], kernel_sources []) y el código del kernel (un script .py que ejecute los pasos con subprocess y salga con error si falla algo, o un .sh si usas language bash). Nota: dentro del kernel se tiene root.

## Formato de respuesta (obligatorio)
Responde SOLO con los archivos, cada uno así, sin texto extra entre ellos:

=== FILE: ruta/relativa/nombre ===
(contenido completo del archivo)
=== END FILE ===

Archivos esperados: kernel-metadata.json, el código del kernel (p. ej. waixos_build_test.py), y cualquier archivo auxiliar (por ejemplo waix-init y servicios.conf como archivos separados si prefieres que el kernel los copie; si los incrustas en el código, también está bien). Al final, 3 líneas con supuestos y riesgos.
