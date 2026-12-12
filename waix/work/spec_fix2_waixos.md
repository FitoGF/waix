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
# RONDA DE CORRECCIÓN 2 (última)
Tu entrega corregida (ronda 1) se subió SIN CAMBIOS a Kaggle (Ubuntu 24.04 noble, x86_64, Python 3.13, ejecutando como root, qemu-user-static 1:8.2.2 instalado con apt) y ahora corre, descarga y verifica el Alpine, construye waixos-v1.tar.gz (3.87 MB, check i OK), pero TODOS los checks dentro del chroot fallan con código 126 ("no se puede ejecutar"): `chroot rootfs /bin/sh -c "uname -m"` devuelve vacío y exit 126. Es decir, el kernel del notebook no sabe ejecutar binarios aarch64 vía binfmt_misc (en contenedores el registro automático de qemu-user-static no ocurre) aunque copiaste qemu-aarch64-static al rootfs.

Informe actual de la prueba:
Installing qemu-user-static...

--- Test a: Architecture ---
[FAIL] a: uname -m == aarch64: got ''
[FAIL] a: /bin/sh is aarch64: got ''

--- Test b: waix-init start ---
[FAIL] b: waix-init start exits 0: exit code 126

--- Test c: a.log exists and has content ---
[FAIL] c: a.log exists

--- Test d: b.log heartbeat ---
[FAIL] d: b.log exists

--- Test e: status output ---
status output:

[FAIL] e: status exit code 0: exit code 126
[FAIL] e: svc_a running
[FAIL] e: svc_b running
[FAIL] e: svc_fail failed

--- Test f: stop service ---
[FAIL] f: stop svc_a exits 0: exit code 126
status after stop:

[FAIL] f: svc_a stopped

--- Test g: restart service ---
[FAIL] g: restart svc_a exits 0: exit code 126
status after restart:

[FAIL] g: svc_a running after restart

--- Test h: idempotent start ---
[FAIL] h: second start exits 0: exit code 126
status after second start:

[FAIL] h: svc_a not duplicated: found 0 running entries

--- Test i: tarball size ---
[PASS] i: tarball < 10 MB: 3.87 MB

Corrige el método de ejecución para que las pruebas funcionen en ese entorno. Opciones (elige la que mejor funcione, o combina con fallback automático): (1) intentar montar binfmt_misc y registrar qemu-aarch64 manualmente (si el contenedor lo permite), (2) ejecutar con qemu explícito: `chroot rootfs /usr/bin/qemu-aarch64-static /bin/sh -c ...` para el primer exec y asegurar que los procesos hijos también pasen por qemu, (3) usar proot con `-q qemu-aarch64-static` (apt-get install -y proot), o (4) usar `qemu-aarch64-static -L rootfs` sin chroot. El script debe además volcar al test_report.txt un bloque de DIAGNÓSTICO (id, ls /proc/sys/fs/binfmt_misc, mount | grep binfmt, cuál método se probó y su salida/exit code) para que podamos depurar si aún falla. Los checks a-i de la especificación siguen igual. Asegúrate de que la cadena embebida y todas las comillas triples estén balanceadas (python3 -m py_compile debe pasar). Entrega waixos_build_test.py COMPLETO (y kernel-metadata.json, y waix-init / servicios.conf solo si los cambias) con el mismo formato === FILE: ... === / === END FILE ===. Razonamiento breve; salida completa.

## Tu entrega anterior (para corregir)
=== FILE: kernel-metadata.json ===
{
  "id": "fitogf/waixos-rootfs-v1",
  "title": "waixos-rootfs-v1",
  "code_file": "waixos_build_test.py",
  "language": "python",
  "kernel_type": "script",
  "is_private": true,
  "enable_gpu": false,
  "enable_internet": true,
  "dataset_sources": [],
  "competition_sources": [],
  "kernel_sources": []
}
=== END FILE ===

=== FILE: waixos_build_test.py ===
#!/usr/bin/env python3
"""
WaixOS v1 minimal rootfs builder and tester for Kaggle.
Builds Alpine aarch64 rootfs with waix-init service manager, tests it under qemu-user-static.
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
        sleep 0.1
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
                sleep 0.1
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

def test_rootfs(rootfs_tar, workdir, report_path):
    """Test the rootfs using qemu-user-static chroot. Write report to report_path."""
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

    # Install qemu-user-static
    log("Installing qemu-user-static...")
    run(["apt-get", "update"], check=False)
    run(["apt-get", "install", "-y", "qemu-user-static"], check=False)

    # Copy qemu-aarch64-static into rootfs
    qemu_src = Path("/usr/bin/qemu-aarch64-static")
    qemu_dst = test_rootfs / "usr" / "bin" / "qemu-aarch64-static"
    if qemu_src.exists():
        shutil.copy2(qemu_src, qemu_dst)
    else:
        # Try alternative location
        alt = Path("/usr/bin/qemu-aarch64")
        if alt.exists():
            shutil.copy2(alt, qemu_dst)
        else:
            log("[FAIL] qemu-aarch64-static not found after install")
            all_passed = False

    # Helper to run commands in chroot
    def chroot_run(cmd, capture=True, check=False, timeout=30):
        full_cmd = ["chroot", str(test_rootfs), "/bin/sh", "-c", cmd]
        try:
            result = subprocess.run(full_cmd, capture_output=capture, text=True, check=check, timeout=timeout)
            return result
        except subprocess.TimeoutExpired as e:
            return type('obj', (object,), {'returncode': -1, 'stdout': e.stdout or '', 'stderr': str(e)})()

    # Test a: architecture is aarch64
    log("\n--- Test a: Architecture ---")
    res = chroot_run("uname -m")
    arch = res.stdout.strip() if res.stdout else ""
    all_passed &= check("a: uname -m == aarch64", arch == "aarch64", f"got '{arch}'")

    # Also check file architecture
    res = chroot_run("file /bin/sh")
    all_passed &= check("a: /bin/sh is aarch64", "aarch64" in (res.stdout or ""), f"got '{res.stdout}'")

    # Test b: waix-init start launches services
    log("\n--- Test b: waix-init start ---")
    res = chroot_run("waix-init start")
    all_passed &= check("b: waix-init start exits 0", res.returncode == 0, f"exit code {res.returncode}")

    # Give services time to start
    time.sleep(1)

    # Test c: a.log exists and has content
    log("\n--- Test c: a.log exists and has content ---")
    a_log = test_rootfs / "var" / "log" / "waix" / "a.log"
    all_passed &= check("c: a.log exists", a_log.exists(), "")
    if a_log.exists():
        content = a_log.read_text()
        all_passed &= check("c: a.log has content", len(content.strip()) > 0, f"content: '{content[:100]}'")

    # Test d: b.log grows with time (heartbeat)
    log("\n--- Test d: b.log heartbeat ---")
    b_log = test_rootfs / "var" / "log" / "waix" / "b.log"
    all_passed &= check("d: b.log exists", b_log.exists(), "")
    if b_log.exists():
        lines1 = len(b_log.read_text().strip().splitlines())
        time.sleep(2)
        lines2 = len(b_log.read_text().strip().splitlines())
        all_passed &= check("d: b.log grows (heartbeat)", lines2 > lines1, f"lines {lines1} -> {lines2}")

    # Test e: status shows svc_a running, svc_b running, svc_fail failed
    log("\n--- Test e: status output ---")
    res = chroot_run("waix-init status")
    status_out = res.stdout.strip() if res.stdout else ""
    log(f"status output:\n{status_out}")
    all_passed &= check("e: status exit code 0", res.returncode == 0, f"exit code {res.returncode}")
    all_passed &= check("e: svc_a running", "svc_a running pid=" in status_out, "")
    all_passed &= check("e: svc_b running", "svc_b running pid=" in status_out, "")
    all_passed &= check("e: svc_fail failed", "svc_fail failed" in status_out, "")

    # Test f: stop stops a service, status shows stopped
    log("\n--- Test f: stop service ---")
    res = chroot_run("waix-init stop svc_a")
    all_passed &= check("f: stop svc_a exits 0", res.returncode == 0, f"exit code {res.returncode}")
    time.sleep(0.5)
    res = chroot_run("waix-init status")
    status_out = res.stdout.strip() if res.stdout else ""
    log(f"status after stop:\n{status_out}")
    all_passed &= check("f: svc_a stopped", "svc_a stopped" in status_out, "")

    # Test g: restart brings it back running with new PID
    log("\n--- Test g: restart service ---")
    # Get old PID if any (should be stopped)
    res = chroot_run("waix-init restart svc_a")
    all_passed &= check("g: restart svc_a exits 0", res.returncode == 0, f"exit code {res.returncode}")
    time.sleep(0.5)
    res = chroot_run("waix-init status")
    status_out = res.stdout.strip() if res.stdout else ""
    log(f"status after restart:\n{status_out}")
    all_passed &= check("g: svc_a running after restart", "svc_a running pid=" in status_out, "")

    # Test h: start again does not duplicate processes
    log("\n--- Test h: idempotent start ---")
    res = chroot_run("waix-init start")
    all_passed &= check("h: second start exits 0", res.returncode == 0, f"exit code {res.returncode}")
    time.sleep(0.5)
    res = chroot_run("waix-init status")
    status_out = res.stdout.strip() if res.stdout else ""
    log(f"status after second start:\n{status_out}")
    # Count running svc_a lines
    svc_a_running = sum(1 for line in status_out.splitlines() if line.startswith("svc_a running"))
    all_passed &= check("h: svc_a not duplicated", svc_a_running == 1, f"found {svc_a_running} running entries")

    # Test i: tarball size
    log("\n--- Test i: tarball size ---")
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

=== FILE: waix-init ===
#!/bin/sh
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
        sleep 0.1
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
                sleep 0.1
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
=== END FILE ===

=== FILE: servicios.conf ===
# WaixOS demo services
# Format: nombre|comando
# Lines starting with # are comments, empty lines ignored

svc_a|while true; do date >> /var/log/waix/a.log; sleep 3; done
svc_b|while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done
svc_fail|false
=== END FILE ===

Supuestos: 1) El notebook de Kaggle tiene internet para descargar Alpine y paquetes apt; 2) qemu-user-static proporciona /usr/bin/qemu-aarch64-static funcional para chroot aarch64 en x86_64; 3) busybox sh en Alpine soporta las construcciones POSIX usadas (read, kill -0, wait, trap implícito). Riesgos: 1) Cambios en la estructura de latest-releases.yaml de Alpine romperían la detección dinámica; 2) qemu-user-static en el entorno de Kaggle podría tener bugs o faltar, impidiendo el chroot; 3) La prueba de "b.log crece" depende de timing y podría ser flaky bajo carga alta.
