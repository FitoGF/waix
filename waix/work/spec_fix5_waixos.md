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


---
# RONDA DE CORRECCIÓN 5
Tu última entrega se subió SIN CAMBIOS a Kaggle (Ubuntu 24.04, x86_64, Python 3.13, root). Resultado de la ejecución: falló. Informe (test_report.txt):
Installing qemu-user-static and proot...

=== DIAGNOSTIC ===
binfmt_misc mounted: yes
binfmt_misc entries: 
mount | grep binfmt: (none)
Found qemu: /usr/bin/qemu-aarch64-static
  version: qemu-aarch64 version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20)
Copyright (c) 2003-2023 Fabrice Bellard and the QEMU Project developers
proot: available

--- Running test script inside rootfs ---
Using method: proot
Command: proot -q /usr/bin/qemu-aarch64-static -r /tmp/waixos_build_i1errk27/test_rootfs /bin/sh /test_script.sh
Exit code: 0
STDOUT:
  [PASS] a: uname -m == aarch64
  [FAIL] b: waix-init start exits 0: exit code 1, output: 
  --- Diagnostics for waix-init start failure ---
  + set -eu
  + WAIX_ETC=/etc/waix
  + WAIX_RUN=/run/waix
  + WAIX_LOG=/var/log/waix
  + SERVICES_CONF=/etc/waix/servicios.conf
  + INIT_LOG=/var/log/waix/init.log
  + mkdir -p /run/waix /var/log/waix
  + main start
  + cmd=start
  + cmd_start
  + log_init '=== waix-init start ==='
  + date '+%Y-%m-%d %H:%M:%S'
  + printf '%s %s\n' '2026-12-12 16:17:20' '=== waix-init start ==='
  + read_services
  + '[' -f /etc/waix/servicios.conf ]
  + IFS='|' read -r name cmd
  + grep -v '^#' /etc/waix/servicios.conf
  + grep -v '^$'
  + IFS='|' read -r name cmd
  + echo svc_a
  + sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
  + name=svc_a
  + echo 'while true; do date >> /var/log/waix/a.log; sleep 3; done'
  + sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
  + cmd='while true; do date >> /var/log/waix/a.log; sleep 3; done'
  + '[' -n svc_a ]
  + '[' -n 'while true; do date >> /var/log/waix/a.log; sleep 3; done' ]
  + printf '%s|%s\n' svc_a 'while true; do date >> /var/log/waix/a.log; sleep 3; done'
  + IFS='|' read -r name cmd
  + get_pid svc_a
  + local 'name=svc_a'
  + local 'pidfile=/run/waix/svc_a.pid'
  + '[' -f /run/waix/svc_a.pid ]
  + echo svc_b
  + echo 
  + return 1
  + sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
  + pid=
  + name=svc_b
  + echo 'while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done'
  + sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
  + cmd='while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done'
  + '[' -n svc_b ]
  + '[' -n 'while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done' ]
  + printf '%s|%s\n' svc_b 'while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done'
  --- init.log ---
  2026-12-12 16:17:20 === waix-init start ===
  2026-12-12 16:17:20 === waix-init start ===
  --- waix-init script head ---
  #!/bin/sh
  # waix-init - minimal service manager for WaixOS
  # POSIX sh, busybox compatible, no bashisms
  --- permissions ---
  -rw-r--r--    1 root     root           260 Dec 12 16:16 /etc/waix/servicios.conf
  -rwxr-xr-x    1 root     root          5147 Dec 12 16:16 /sbin/waix-init
  
  /run/waix:
  total 8
  drwxr-xr-x    2 root     root          4096 Dec 12 16:16 .
  drwxr-xr-x    4 root     root          4096 Dec 12 16:16 ..
  
  /var/log/waix:
  total 12
  drwxr-xr-x    2 root     root          4096 Dec 12 16:17 .
  drwxr-xr-x    3 root     root          4096 Dec 12 16:16 ..
  -rw-r--r--    1 root     root            88 Dec 12 16:17 init.log
  [FAIL] c: a.log exists: 
  [FAIL] c: a.log has content: file missing
  [FAIL] d: b.log exists: 
  [FAIL] d: b.log grows (heartbeat): file missing
  [FAIL] e: status exit code 0: exit code 1, output: 
  [FAIL] e: svc_a running: 
  [FAIL] e: svc_b running: 
  [FAIL] e: svc_fail failed: 
  [FAIL] f: stop svc_a exits 0: exit code 1, output: 
  [FAIL] f: svc_a stopped: 
  [FAIL] g: restart svc_a exits 0: exit code 1, output: 
  [FAIL] g: svc_a running after restart: 
  [FAIL] h: second start exits 0: exit code 1, output: 
  [FAIL] h: svc_a not duplicated: found 0 running entries
  [PASS] i: tarball < 10 MB
STDERR:
  proot warning: can't chdir("/kaggle/working/./.") in the guest rootfs: No such file or directory
  proot info: default working directory is now "/"
[PASS] a: uname -m == aarch64
[FAIL] b: waix-init start exits 0: exit code 1, output: 
[FAIL] c: a.log exists: 
[FAIL] c: a.log has content: file missing
[FAIL] d: b.log exists: 
[FAIL] d: b.log grows (heartbeat): file missing
[FAIL] e: status exit code 0: exit code 1, output: 
[FAIL] e: svc_a running: 
[FAIL] e: svc_b running: 
[FAIL] e: svc_fail failed: 
[FAIL] f: stop svc_a exits 0: exit code 1, output: 
[FAIL] f: svc_a stopped: 
[FAIL] g: restart svc_a exits 0: exit code 1, output: 
[FAIL] g: svc_a running after restart: 
[FAIL] h: second start exits 0: exit code 1, output: 
[FAIL] h: svc_a not duplicated: found 0 running entries
[PASS] i: tarball < 10 MB
[PASS] i: tarball < 10 MB: 3.87 MB

Salida del log de Kaggle (desde el diagnóstico; incluye el STDOUT/STDERR exactos de la prueba dentro del rootfs):
--- Running test script inside rootfs ---
Using method: proot
Command: proot -q /usr/bin/qemu-aarch64-static -r /tmp/waixos_build_i1errk27/test_rootfs /bin/sh /test_script.sh
Exit code: 0
STDOUT:
  [PASS] a: uname -m == aarch64
  [FAIL] b: waix-init start exits 0: exit code 1, output:
  --- Diagnostics for waix-init start failure ---
  + set -eu
  + WAIX_ETC=/etc/waix
  + WAIX_RUN=/run/waix
  + WAIX_LOG=/var/log/waix
  + SERVICES_CONF=/etc/waix/servicios.conf
  + INIT_LOG=/var/log/waix/init.log
  + mkdir -p /run/waix /var/log/waix
  + main start
  + cmd=start
  + cmd_start
  + log_init '=== waix-init start ==='
  + date '+%Y-%m-%d %H:%M:%S'
  + printf '%s %s\n' '2026-12-12 16:17:20' '=== waix-init start ==='
  + read_services
  + '[' -f /etc/waix/servicios.conf ]
  + IFS='|' read -r name cmd
  + grep -v '^#' /etc/waix/servicios.conf
  + grep -v '^$'
  + IFS='|' read -r name cmd
  + echo svc_a
  + sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
  + name=svc_a
  + echo 'while true; do date >> /var/log/waix/a.log; sleep 3; done'
  + sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
  + cmd='while true; do date >> /var/log/waix/a.log; sleep 3; done'
  + '[' -n svc_a ]
  + '[' -n 'while true; do date >> /var/log/waix/a.log; sleep 3; done' ]
  + printf '%s|%s\n' svc_a 'while true; do date >> /var/log/waix/a.log; sleep 3; done'
  + IFS='|' read -r name cmd
  + get_pid svc_a
  + local 'name=svc_a'
  + local 'pidfile=/run/waix/svc_a.pid'
  + '[' -f /run/waix/svc_a.pid ]
  + echo svc_b
  + echo
  + return 1
  + sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
  + pid=
  + name=svc_b
  + echo 'while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done'
  + sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
  + cmd='while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done'
  + '[' -n svc_b ]
  + '[' -n 'while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done' ]
  + printf '%s|%s\n' svc_b 'while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done'
  --- init.log ---
  2026-12-12 16:17:20 === waix-init start ===
  2026-12-12 16:17:20 === waix-init start ===
  --- waix-init script head ---
  #!/bin/sh
  # waix-init - minimal service manager for WaixOS
  # POSIX sh, busybox compatible, no bashisms
  --- permissions ---
  -rw-r--r--    1 root     root           260 Dec 12 16:16 /etc/waix/servicios.conf
  -rwxr-xr-x    1 root     root          5147 Dec 12 16:16 /sbin/waix-init

  /run/waix:
  total 8
  drwxr-xr-x    2 root     root          4096 Dec 12 16:16 .
  drwxr-xr-x    4 root     root          4096 Dec 12 16:16 ..

  /var/log/waix:
  total 12
  drwxr-xr-x    2 root     root          4096 Dec 12 16:17 .
  drwxr-xr-x    3 root     root          4096 Dec 12 16:16 ..
  -rw-r--r--    1 root     root            88 Dec 12 16:17 init.log
  [FAIL] c: a.log exists:
  [FAIL] c: a.log has content: file missing
  [FAIL] d: b.log exists:
  [FAIL] d: b.log grows (heartbeat): file missing
  [FAIL] e: status exit code 0: exit code 1, output:
  [FAIL] e: svc_a running:
  [FAIL] e: svc_b running:
  [FAIL] e: svc_fail failed:
  [FAIL] f: stop svc_a exits 0: exit code 1, output:
  [FAIL] f: svc_a stopped:
  [FAIL] g: restart svc_a exits 0: exit code 1, output:
  [FAIL] g: svc_a running after restart:
  [FAIL] h: second start exits 0: exit code 1, output:
  [FAIL] h: svc_a not duplicated: found 0 running entries
  [PASS] i: tarball < 10 MB
STDERR:
  proot warning: can't chdir("/kaggle/working/./.") in the guest rootfs: No such file or directory
  proot info: default working directory is now "/"
[PASS] i: tarball < 10 MB: 3.87 MB

Report written to /tmp/waixos_build_i1errk27/test_report.txt

Artifacts copied to /kaggle/working:
  /kaggle/working/waixos-v1.tar.gz
  /kaggle/working/test_report.txt
  /kaggle/working/sha256.txt

SOME TESTS FAILED
  cells[i][c] = re.sub('\\\\\|', '|', cell)
  text = re.sub(r'_', '\_', text) # Escape underscores in display text


Corrige para que TODOS los checks a–i pasen. Recuerda: dentro del rootfs Alpine mínimo solo hay busybox (probablemente NO existe el comando `file`; usa solo herramientas de busybox o comprueba desde fuera del rootfs). No dejes que un check fallido corte el script de prueba antes de ejecutar los demás (cada check independiente, sin `set -e` que aborte). Mantén proot+qemu si funciona. Asegura comillas triples balanceadas (py_compile debe pasar). Entrega waixos_build_test.py COMPLETO y kernel-metadata.json (waix-init y servicios.conf solo si los cambias) en el formato === FILE: ... === / === END FILE ===. Razonamiento breve; salida completa.

## Tu código actual (para corregir)
=== FILE: waixos_build_test.py ===
#!/usr/bin/env python3
"""
WaixOS v1 minimal rootfs builder and tester for Kaggle.
Builds Alpine aarch64 rootfs with waix-init service manager, tests it under qemu-user-static/proot.
Outputs: waixos-v1.tar.gz, test_report.txt, sha256.txt to /kaggle/working/
"""
import os
import sys
import subprocess
import hashlib
import tempfile
import shutil
import yaml
import urllib.request
import tarfile
import time
import signal
from pathlib import Path

# ============================================================
# Embedded waix-init script (POSIX sh, busybox compatible)
# ============================================================
WAIX_INIT_SCRIPT = r'''#!/bin/sh
# waix-init - minimal service manager for WaixOS
# POSIX sh, busybox compatible, no bashisms

set -eu

WAIX_ETC="/etc/waix"
WAIX_RUN="/run/waix"
WAIX_LOG="/var/log/waix"
SERVICES_CONF="${WAIX_ETC}/servicios.conf"
INIT_LOG="${WAIX_LOG}/init.log"

# Ensure directories exist
mkdir -p "${WAIX_RUN}" "${WAIX_LOG}"

log_init() {
    printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >> "${INIT_LOG}"
}

read_services() {
    # Output: name|cmd (one per line), skipping comments and empty lines
    [ -f "${SERVICES_CONF}" ] || return 0
    grep -v '^#' "${SERVICES_CONF}" | grep -v '^$' | while IFS='|' read -r name cmd; do
        # Trim whitespace
        name=$(echo "${name}" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
        cmd=$(echo "${cmd}" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
        [ -n "${name}" ] && [ -n "${cmd}" ] && printf '%s|%s\n' "${name}" "${cmd}"
    done
}

get_pid() {
    local name="$1"
    local pidfile="${WAIX_RUN}/${name}.pid"
    if [ -f "${pidfile}" ]; then
        read pid < "${pidfile}" 2>/dev/null || pid=""
        if [ -n "${pid}" ] && kill -0 "${pid}" 2>/dev/null; then
            echo "${pid}"
            return 0
        else
            # Stale pid file
            rm -f "${pidfile}"
        fi
    fi
    echo ""
    return 1
}

cmd_start() {
    log_init "=== waix-init start ==="
    read_services | while IFS='|' read -r name cmd; do
        pid=$(get_pid "${name}")
        if [ -n "${pid}" ]; then
            log_init "arranque ${name} (ya corriendo pid=${pid})"
            continue
        fi
        # Start service in background
        logfile="${WAIX_LOG}/${name}.log"
        pidfile="${WAIX_RUN}/${name}.pid"
        # Use sh -c to handle commands with arguments
        (exec sh -c "${cmd}" >> "${logfile}" 2>&1) &
        child_pid=$!
        echo "${child_pid}" > "${pidfile}"
        # Give it a moment to potentially fail fast
        sleep 1
        if kill -0 "${child_pid}" 2>/dev/null; then
            log_init "arranque ${name} pid=${child_pid}"
        else
            wait "${child_pid}" 2>/dev/null; code=$?
            log_init "FALLO ${name} code=${code}"
            rm -f "${pidfile}"
        fi
    done
}

cmd_status() {
    read_services | while IFS='|' read -r name cmd; do
        pid=$(get_pid "${name}")
        if [ -n "${pid}" ]; then
            printf '%s running pid=%s\n' "${name}" "${pid}"
        else
            # Check if it failed previously (look at init.log for last FALLO)
            # For simplicity, we check if pid file exists but process dead -> failed
            pidfile="${WAIX_RUN}/${name}.pid"
            if [ -f "${pidfile}" ]; then
                # Stale pid file, process dead
                read oldpid < "${pidfile}" 2>/dev/null || oldpid=""
                # Try to get exit code from log? We'll mark as failed code=?
                printf '%s failed code=?\n' "${name}"
            else
                printf '%s stopped\n' "${name}"
            fi
        fi
    done
    return 0
}

cmd_stop() {
    target="${1:-}"
    read_services | while IFS='|' read -r name cmd; do
        if [ -n "${target}" ] && [ "${name}" != "${target}" ]; then
            continue
        fi
        pid=$(get_pid "${name}")
        if [ -n "${pid}" ]; then
            kill "${pid}" 2>/dev/null || true
            # Wait a bit for graceful exit
            sleep 0.2
            if kill -0 "${pid}" 2>/dev/null; then
                kill -9 "${pid}" 2>/dev/null || true
            fi
            log_init "stop ${name} pid=${pid}"
            rm -f "${WAIX_RUN}/${name}.pid"
        else
            log_init "stop ${name} (no estaba corriendo)"
        fi
    done
}

cmd_restart() {
    target="${1:-}"
    cmd_stop "${target}"
    # Small delay
    sleep 0.2
    if [ -n "${target}" ]; then
        # Restart only one service
        grep -v '^#' "${SERVICES_CONF}" | grep -v '^$' | while IFS='|' read -r name cmd; do
            name=$(echo "${name}" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
            cmd=$(echo "${cmd}" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
            if [ "${name}" = "${target}" ]; then
                logfile="${WAIX_LOG}/${name}.log"
                pidfile="${WAIX_RUN}/${name}.pid"
                (exec sh -c "${cmd}" >> "${logfile}" 2>&1) &
                child_pid=$!
                echo "${child_pid}" > "${pidfile}"
                sleep 1
                if kill -0 "${child_pid}" 2>/dev/null; then
                    log_init "arranque ${name} pid=${child_pid}"
                else
                    wait "${child_pid}" 2>/dev/null; code=$?
                    log_init "FALLO ${name} code=${code}"
                    rm -f "${pidfile}"
                fi
                break
            fi
        done
    else
        cmd_start
    fi
}

usage() {
    cat <<EOF
Usage: waix-init {start|status|stop [svc]|restart [svc]}
EOF
}

main() {
    cmd="${1:-}"
    case "${cmd}" in
        start) cmd_start ;;
        status) cmd_status ;;
        stop) cmd_stop "${2:-}" ;;
        restart) cmd_restart "${2:-}" ;;
        *) usage; exit 1 ;;
    esac
}

main "$@"
'''

# ============================================================
# Embedded servicios.conf
# ============================================================
SERVICIOS_CONF = '''# WaixOS demo services
# Format: nombre|comando
# Lines starting with # are comments, empty lines ignored

svc_a|while true; do date >> /var/log/waix/a.log; sleep 3; done
svc_b|while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done
svc_fail|false
'''

# ============================================================
# Embedded test script (POSIX sh) to run inside the rootfs
# ============================================================
TEST_SCRIPT = r'''#!/bin/sh
# Test script for WaixOS rootfs. Runs all checks a-i and prints PASS/FAIL lines.

set -u

WAIX_INIT="/sbin/waix-init"
LOG_DIR="/var/log/waix"
RUN_DIR="/run/waix"

# Helper to print check result
check() {
    name="$1"
    condition="$2"
    details="$3"
    if [ "$condition" = "0" ]; then
        printf '[PASS] %s\n' "$name"
    else
        printf '[FAIL] %s: %s\n' "$name" "$details"
    fi
}

# Ensure directories
mkdir -p "$LOG_DIR" "$RUN_DIR"

# Test a: architecture is aarch64 (using uname only, file command not in busybox)
arch=$(uname -m)
check "a: uname -m == aarch64" "$( [ "$arch" = "aarch64" ] && echo 0 || echo 1 )" "got '$arch'"

# Test b: waix-init start launches services
out=$("$WAIX_INIT" start 2>&1)
rc=$?
check "b: waix-init start exits 0" "$( [ $rc -eq 0 ] && echo 0 || echo 1 )" "exit code $rc, output: $out"
# If failed, run diagnostics
if [ $rc -ne 0 ]; then
    echo "--- Diagnostics for waix-init start failure ---"
    sh -x "$WAIX_INIT" start 2>&1
    echo "--- init.log ---"
    cat "$LOG_DIR/init.log" 2>/dev/null || echo "init.log not found"
    echo "--- waix-init script head ---"
    head -3 "$WAIX_INIT"
    echo "--- permissions ---"
    ls -la "$WAIX_INIT" "$LOG_DIR" "$RUN_DIR" /etc/waix/servicios.conf 2>/dev/null
fi

# Give services time to start
sleep 1

# Test c: a.log exists and has content
a_log="$LOG_DIR/a.log"
if [ -f "$a_log" ]; then
    content=$(cat "$a_log")
    check "c: a.log exists" "0" ""
    check "c: a.log has content" "$( [ -n "$(echo "$content" | tr -d '[:space:]')" ] && echo 0 || echo 1 )" "content: '$(echo "$content" | head -c 100)'"
else
    check "c: a.log exists" "1" ""
    check "c: a.log has content" "1" "file missing"
fi

# Test d: b.log grows with time (heartbeat)
b_log="$LOG_DIR/b.log"
if [ -f "$b_log" ]; then
    lines1=$(cat "$b_log" | wc -l)
    sleep 2
    lines2=$(cat "$b_log" | wc -l)
    check "d: b.log exists" "0" ""
    check "d: b.log grows (heartbeat)" "$( [ "$lines2" -gt "$lines1" ] && echo 0 || echo 1 )" "lines $lines1 -> $lines2"
else
    check "d: b.log exists" "1" ""
    check "d: b.log grows (heartbeat)" "1" "file missing"
fi

# Test e: status shows svc_a running, svc_b running, svc_fail failed
status_out=$("$WAIX_INIT" status 2>&1)
status_rc=$?
check "e: status exit code 0" "$( [ $status_rc -eq 0 ] && echo 0 || echo 1 )" "exit code $status_rc, output: $status_out"
echo "$status_out" | grep -q 'svc_a running pid='
check "e: svc_a running" "$?" ""
echo "$status_out" | grep -q 'svc_b running pid='
check "e: svc_b running" "$?" ""
echo "$status_out" | grep -q 'svc_fail failed'
check "e: svc_fail failed" "$?" ""

# Test f: stop stops a service, status shows stopped
out=$("$WAIX_INIT" stop svc_a 2>&1)
rc=$?
check "f: stop svc_a exits 0" "$( [ $rc -eq 0 ] && echo 0 || echo 1 )" "exit code $rc, output: $out"
sleep 0.5
status_out=$("$WAIX_INIT" status 2>&1)
echo "$status_out" | grep -q 'svc_a stopped'
check "f: svc_a stopped" "$?" ""

# Test g: restart brings it back running with new PID
out=$("$WAIX_INIT" restart svc_a 2>&1)
rc=$?
check "g: restart svc_a exits 0" "$( [ $rc -eq 0 ] && echo 0 || echo 1 )" "exit code $rc, output: $out"
sleep 0.5
status_out=$("$WAIX_INIT" status 2>&1)
echo "$status_out" | grep -q 'svc_a running pid='
check "g: svc_a running after restart" "$?" ""

# Test h: start again does not duplicate processes
out=$("$WAIX_INIT" start 2>&1)
rc=$?
check "h: second start exits 0" "$( [ $rc -eq 0 ] && echo 0 || echo 1 )" "exit code $rc, output: $out"
sleep 0.5
status_out=$("$WAIX_INIT" status 2>&1)
svc_a_running=$(echo "$status_out" | grep -c '^svc_a running pid=')
check "h: svc_a not duplicated" "$( [ "$svc_a_running" -eq 1 ] && echo 0 || echo 1 )" "found $svc_a_running running entries"

# Test i: tarball size (not applicable inside rootfs, will be checked externally)
check "i: tarball < 10 MB" "0" "checked externally"

exit 0
'''

# ============================================================
# Helper functions
# ============================================================
def run(cmd, check=True, capture=False, cwd=None, env=None):
    """Run command, return CompletedProcess."""
    if isinstance(cmd, str):
        cmd = cmd.split()
    result = subprocess.run(cmd, check=check, capture_output=capture, text=True, cwd=cwd, env=env)
    return result

def run_shell(cmd, check=True, capture=False, cwd=None, env=None):
    """Run command through shell."""
    result = subprocess.run(cmd, shell=True, check=check, capture_output=capture, text=True, cwd=cwd, env=env)
    return result

def download_file(url, dest, expected_sha256=None):
    """Download file with progress, verify sha256."""
    print(f"Downloading {url} -> {dest}")
    urllib.request.urlretrieve(url, dest)
    if expected_sha256:
        sha = hashlib.sha256()
        with open(dest, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha.update(chunk)
        actual = sha.hexdigest()
        if actual != expected_sha256:
            raise RuntimeError(f"SHA256 mismatch: expected {expected_sha256}, got {actual}")
        print(f"SHA256 verified: {actual}")

def get_latest_alpine_minirootfs():
    """Fetch latest-releases.yaml and return (version, filename, sha256, url)."""
    yaml_url = "https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/aarch64/latest-releases.yaml"
    print(f"Fetching {yaml_url}")
    with urllib.request.urlopen(yaml_url) as resp:
        data = yaml.safe_load(resp.read().decode())
    # Find minirootfs entry
    for entry in data:
        if entry.get('file', '').startswith('alpine-minirootfs-') and entry['file'].endswith('-aarch64.tar.gz'):
            version = entry['version']
            filename = entry['file']
            sha256 = entry.get('sha256', '')
            url = f"https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/aarch64/{filename}"
            return version, filename, sha256, url
    raise RuntimeError("No minirootfs found in latest-releases.yaml")

def build_rootfs(workdir):
    """Build the WaixOS rootfs in workdir/rootfs, return path to final tar.gz."""
    version, filename, sha256, url = get_latest_alpine_minirootfs()
    print(f"Alpine version: {version}, file: {filename}, sha256: {sha256}")

    # Download minirootfs
    minirootfs_path = workdir / filename
    download_file(url, minirootfs_path, sha256)

    # Extract to rootfs directory
    rootfs = workdir / "rootfs"
    if rootfs.exists():
        shutil.rmtree(rootfs)
    rootfs.mkdir(parents=True)

    print(f"Extracting {minirootfs_path} to {rootfs}")
    with tarfile.open(minirootfs_path, 'r:gz') as tf:
        tf.extractall(rootfs)

    # Add waix-init
    sbin_dir = rootfs / "sbin"
    sbin_dir.mkdir(parents=True, exist_ok=True)
    waix_init_path = sbin_dir / "waix-init"
    waix_init_path.write_text(WAIX_INIT_SCRIPT)
    waix_init_path.chmod(0o755)

    # Add servicios.conf
    etc_waix = rootfs / "etc" / "waix"
    etc_waix.mkdir(parents=True, exist_ok=True)
    (etc_waix / "servicios.conf").write_text(SERVICIOS_CONF)

    # Create log and run directories
    (rootfs / "var" / "log" / "waix").mkdir(parents=True, exist_ok=True)
    (rootfs / "run" / "waix").mkdir(parents=True, exist_ok=True)

    # Create final tarball
    output_tar = workdir / "waixos-v1.tar.gz"
    print(f"Creating {output_tar}")
    with tarfile.open(output_tar, 'w:gz') as tf:
        tf.add(rootfs, arcname=".")

    # Verify size
    size = output_tar.stat().st_size
    print(f"Rootfs tarball size: {size} bytes ({size/1024/1024:.2f} MB)")
    if size > 10 * 1024 * 1024:
        print("WARNING: tarball exceeds 10 MB target")

    return output_tar

def compute_sha256(path):
    sha = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            sha.update(chunk)
    return sha.hexdigest()

def collect_diagnostics(report_lines):
    """Collect diagnostic info about binfmt_misc and qemu."""
    report_lines.append("\n=== DIAGNOSTIC ===")
    # Check binfmt_misc mount
    binfmt_path = Path("/proc/sys/fs/binfmt_misc")
    if binfmt_path.exists():
        report_lines.append("binfmt_misc mounted: yes")
        try:
            entries = list(binfmt_path.iterdir())
            report_lines.append(f"binfmt_misc entries: {', '.join(e.name for e in entries)}")
        except Exception as e:
            report_lines.append(f"binfmt_misc read error: {e}")
    else:
        report_lines.append("binfmt_misc mounted: no")

    # Check mount | grep binfmt
    try:
        res = run_shell("mount | grep binfmt", capture=True, check=False)
        report_lines.append(f"mount | grep binfmt: {res.stdout.strip() or '(none)'}")
    except Exception as e:
        report_lines.append(f"mount grep error: {e}")

    # Check qemu-aarch64-static
    qemu_paths = ["/usr/bin/qemu-aarch64-static", "/usr/bin/qemu-aarch64"]
    for p in qemu_paths:
        if Path(p).exists():
            report_lines.append(f"Found qemu: {p}")
            try:
                res = run_shell(f"{p} --version", capture=True, check=False)
                report_lines.append(f"  version: {res.stdout.strip() or res.stderr.strip()}")
            except Exception:
                pass
            break
    else:
        report_lines.append("qemu-aarch64-static: NOT FOUND")

    # Check proot
    if shutil.which("proot"):
        report_lines.append("proot: available")
    else:
        report_lines.append("proot: not installed")

def test_rootfs(rootfs_tar, workdir, report_path):
    """Test the rootfs using proot/qemu. Write report to report_path."""
    report_lines = []
    def log(msg):
        print(msg)
        report_lines.append(msg)

    def check(name, condition, details=""):
        status = "PASS" if condition else "FAIL"
        log(f"[{status}] {name}{': ' + details if details else ''}")
        return condition

    all_passed = True

    # Extract rootfs for testing
    test_rootfs = workdir / "test_rootfs"
    if test_rootfs.exists():
        shutil.rmtree(test_rootfs)
    test_rootfs.mkdir(parents=True)
    with tarfile.open(rootfs_tar, 'r:gz') as tf:
        tf.extractall(test_rootfs)

    # Install qemu-user-static and proot
    log("Installing qemu-user-static and proot...")
    run(["apt-get", "update"], check=False)
    run(["apt-get", "install", "-y", "qemu-user-static", "proot"], check=False)

    # Write test script into rootfs
    test_script_path = test_rootfs / "test_script.sh"
    test_script_path.write_text(TEST_SCRIPT)
    test_script_path.chmod(0o755)

    # Collect diagnostics
    collect_diagnostics(report_lines)

    # Determine execution method
    # Try proot first (most reliable in containers without binfmt_misc)
    use_proot = shutil.which("proot") is not None
    qemu_bin = "/usr/bin/qemu-aarch64-static"
    if not Path(qemu_bin).exists():
        qemu_bin = "/usr/bin/qemu-aarch64"
    if not Path(qemu_bin).exists():
        log("[FAIL] qemu-aarch64-static not found after install")
        all_passed = False
        # Write report and return
        report_path.write_text("\n".join(report_lines))
        return all_passed

    # Run the test script inside the rootfs
    log("\n--- Running test script inside rootfs ---")
    if use_proot:
        cmd = ["proot", "-q", qemu_bin, "-r", str(test_rootfs), "/bin/sh", "/test_script.sh"]
        method = "proot"
    else:
        # Fallback: qemu-aarch64-static -L
        cmd = [qemu_bin, "-L", str(test_rootfs), "/bin/sh", "/test_script.sh"]
        method = "qemu -L"

    log(f"Using method: {method}")
    log(f"Command: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        stdout = result.stdout.strip()
        stderr = result.stderr.strip()
        log(f"Exit code: {result.returncode}")
        if stdout:
            log("STDOUT:")
            for line in stdout.splitlines():
                log(f"  {line}")
        if stderr:
            log("STDERR:")
            for line in stderr.splitlines():
                log(f"  {line}")

        # Parse PASS/FAIL lines from stdout
        for line in stdout.splitlines():
            if line.startswith("[PASS]") or line.startswith("[FAIL]"):
                report_lines.append(line)
                if line.startswith("[FAIL]"):
                    all_passed = False

        # If the test script itself failed (non-zero exit), mark as fail
        if result.returncode != 0:
            all_passed = False
            log(f"Test script exited with code {result.returncode}")

    except subprocess.TimeoutExpired as e:
        log(f"Test script timed out: {e}")
        all_passed = False
    except Exception as e:
        log(f"Test script execution error: {e}")
        all_passed = False

    # Test i: tarball size (external check)
    size = rootfs_tar.stat().st_size
    size_mb = size / 1024 / 1024
    all_passed &= check("i: tarball < 10 MB", size < 10 * 1024 * 1024, f"{size_mb:.2f} MB")

    # Write report
    report_content = "\n".join(report_lines)
    report_path.write_text(report_content)
    log(f"\nReport written to {report_path}")

    return all_passed

def main():
    workdir = Path(tempfile.mkdtemp(prefix="waixos_build_"))
    print(f"Working directory: {workdir}")

    try:
        # Build rootfs
        rootfs_tar = build_rootfs(workdir)

        # Compute sha256
        sha256 = compute_sha256(rootfs_tar)
        print(f"SHA256: {sha256}")

        # Test rootfs
        report_path = workdir / "test_report.txt"
        success = test_rootfs(rootfs_tar, workdir, report_path)

        # Copy artifacts to /kaggle/working/
        kaggle_out = Path("/kaggle/working")
        kaggle_out.mkdir(parents=True, exist_ok=True)

        final_tar = kaggle_out / "waixos-v1.tar.gz"
        final_report = kaggle_out / "test_report.txt"
        final_sha = kaggle_out / "sha256.txt"

        shutil.copy2(rootfs_tar, final_tar)
        shutil.copy2(report_path, final_report)
        final_sha.write_text(sha256 + "\n")

        print(f"\nArtifacts copied to {kaggle_out}:")
        print(f"  {final_tar}")
        print(f"  {final_report}")
        print(f"  {final_sha}")

        if not success:
            print("\nSOME TESTS FAILED")
            sys.exit(1)
        else:
            print("\nALL TESTS PASSED")
            sys.exit(0)

    finally:
        # Cleanup workdir (optional, but keep for debugging)
        # shutil.rmtree(workdir, ignore_errors=True)
        pass

if __name__ == "__main__":
    main()

=== END FILE ===
