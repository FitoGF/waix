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
WaixOS v1 builder & tester for Kaggle.
- Descarga Alpine aarch64 minirootfs (latest-stable) y verifica SHA256.
- Inyecta /sbin/waix-init (POSIX sh) y /etc/waix/servicios.conf.
- Empaqueta waixos-v1.tar.gz (<10 MB) y calcula sha256.
- Prueba en chroot con qemu-user-static: start, status, logs, stop, restart, idempotencia.
- Escribe test_report.txt y copia artefactos a /kaggle/working/.
"""
import os, sys, subprocess, hashlib, tarfile, requests, re, shutil, time, json, traceback

REPORT_PATH = "test_report.txt"
WORK_DIR = "."
ROOTFS_DIR = os.path.join(WORK_DIR, "rootfs")
TAR_PATH = os.path.join(WORK_DIR, "waixos-v1.tar.gz")
SHA256_PATH = os.path.join(WORK_DIR, "sha256.txt")
KAGGLE_OUT = "/kaggle/working"

# Contenido embebido de waix-init (POSIX sh, busybox-compatible)
WAIX_INIT_CONTENT = """#!/bin/sh
# /sbin/waix-init - WaixOS service manager (POSIX sh)
CONF="/etc/waix/servicios.conf"
PID_DIR="/run/waix"
LOG_DIR="/var/log/waix"
INIT_LOG="$LOG_DIR/init.log"

mkdir -p "$PID_DIR" "$LOG_DIR"

log_init() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') $1" >> "$INIT_LOG"
}

read_services() {
    grep -v '^#' "$CONF" 2>/dev/null | grep -v '^$' | while IFS='|' read -r name cmd; do
        name=$(echo "$name" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
        cmd=$(echo "$cmd" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
        [ -n "$name" ] && echo "$name|$cmd"
    done
}

get_pid() {
    local name="$1"
    local pid_file="$PID_DIR/$name.pid"
    if [ -f "$pid_file" ]; then
        cat "$pid_file"
    else
        echo ""
    fi
}

is_running() {
    local pid="$1"
    [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null
}

cmd_start() {
    local filter="$1"
    read_services | while IFS='|' read -r name cmd; do
        if [ -n "$filter" ] && [ "$name" != "$filter" ]; then continue; fi
        pid=$(get_pid "$name")
        if is_running "$pid"; then
            log_init "arranque $name (ya corriendo pid=$pid)"
            continue
        fi
        (
            eval "$cmd"
            code=$?
            echo "$code" > "$PID_DIR/$name.code"
            log_init "FALLO PERMANENTE $name code=$code"
            exit $code
        ) >> "$LOG_DIR/$name.log" 2>&1 &
        monitor_pid=$!
        echo "$monitor_pid" > "$PID_DIR/$name.pid"
        log_init "arranque $name pid=$monitor_pid"
    done
}

cmd_stop() {
    local target="$1"
    read_services | while IFS='|' read -r name cmd; do
        if [ -n "$target" ] && [ "$name" != "$target" ]; then continue; fi
        pid=$(get_pid "$name")
        if is_running "$pid"; then
            kill "$pid" 2>/dev/null
            sleep 1
            if is_running "$pid"; then kill -9 "$pid" 2>/dev/null; fi
            log_init "detenido $name pid=$pid"
        else
            log_init "detenido $name (no corria)"
        fi
        rm -f "$PID_DIR/$name.pid" "$PID_DIR/$name.code"
    done
}

cmd_restart() {
    cmd_stop "$1"
    cmd_start "$1"
}

cmd_status() {
    read_services | while IFS='|' read -r name cmd; do
        pid=$(get_pid "$name")
        if is_running "$pid"; then
            echo "$name running pid=$pid"
        elif [ -f "$PID_DIR/$name.pid" ]; then
            if [ -f "$PID_DIR/$name.code" ]; then
                code=$(cat "$PID_DIR/$name.code")
                echo "$name failed code=$code"
            else
                echo "$name stopped"
            fi
        else
            echo "$name stopped"
        fi
    done
    return 0
}

case "$1" in
    start) cmd_start "$2" ;;
    stop) cmd_stop "$2" ;;
    restart) cmd_restart "$2" ;;
    status) cmd_status ;;
    *) echo "Uso: $0 {start|stop|restart|status} [servicio]" >&2; exit 1 ;;
esac
"""

SERVICIOS_CONF_CONTENT = """# WaixOS demo services
svc_a|while true; do date >> /var/log/waix/a.log; sleep 5; done
svc_b|while true; do echo heartbeat >> /var/log/waix/b.log; sleep 1; done
svc_fail|false
"""

def log(msg):
    print(msg, flush=True)
    with open(REPORT_PATH, "a") as f:
        f.write(msg + "\n")

def run_cmd(cmd, cwd=None, check=True, capture=True, **kwargs):
    log(f"$ {cmd}")
    try:
        res = subprocess.run(cmd, shell=True, cwd=cwd, check=check, capture_output=capture, text=True, **kwargs)
        if capture and res.stdout: log(res.stdout.strip())
        if capture and res.stderr: log(f"STDERR: {res.stderr.strip()}")
        return res
    except subprocess.CalledProcessError as e:
        log(f"FAIL: {e}")
        if e.stdout: log(f"STDOUT: {e.stdout.strip()}")
        if e.stderr: log(f"STDERR: {e.stderr.strip()}")
        raise

def read_file(path):
    with open(path, "r") as f: return f.read()

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: f.write(content)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""): h.update(chunk)
    return h.hexdigest()

def download_alpine():
    log("=== Descargando Alpine minirootfs ===")
    url = "https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/aarch64/latest-releases.yaml"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    yaml_text = r.text
    
    # Buscar primer minirootfs aarch64 y su sha256 (orden correlativo en YAML)
    files = re.findall(r'file: (alpine-minirootfs-.*?-aarch64\.tar\.gz)', yaml_text)
    sha256s = re.findall(r'sha256: ([a-f0-9]{64})', yaml_text)
    
    if not files or not sha256s:
        raise Exception("No se encontró minirootfs aarch64 en YAML")
    
    filename = files[0]
    expected_sha = sha256s[0]
    log(f"Encontrado: {filename} sha256={expected_sha}")
    
    dl_url = f"https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/aarch64/{filename}"
    local_path = os.path.join(WORK_DIR, filename)
    
    if not os.path.exists(local_path):
        log(f"Descargando {dl_url}...")
        r = requests.get(dl_url, stream=True, timeout=60)
        r.raise_for_status()
        with open(local_path, "wb") as f:
            for chunk in r.iter_content(8192): f.write(chunk)
    
    actual_sha = sha256_file(local_path)
    if actual_sha != expected_sha:
        raise Exception(f"SHA256 mismatch: expected {expected_sha}, got {actual_sha}")
    log("SHA256 verificado OK")
    return local_path

def build_rootfs(tarball_path):
    log("=== Construyendo rootfs ===")
    if os.path.exists(ROOTFS_DIR): shutil.rmtree(ROOTFS_DIR)
    os.makedirs(ROOTFS_DIR)
    
    log("Extrayendo...")
    with tarfile.open(tarball_path, "r:gz") as tf:
        tf.extractall(ROOTFS_DIR)
    
    # waix-init
    init_path = os.path.join(ROOTFS_DIR, "sbin", "waix-init")
    os.makedirs(os.path.dirname(init_path), exist_ok=True)
    local_init = os.path.join(WORK_DIR, "waix-init")
    content = read_file(local_init) if os.path.exists(local_init) else WAIX_INIT_CONTENT
    write_file(init_path, content)
    os.chmod(init_path, 0o755)
    
    # servicios.conf
    conf_path = os.path.join(ROOTFS_DIR, "etc", "waix", "servicios.conf")
    os.makedirs(os.path.dirname(conf_path), exist_ok=True)
    local_conf = os.path.join(WORK_DIR, "servicios.conf")
    content = read_file(local_conf) if os.path.exists(local_conf) else SERVICIOS_CONF_CONTENT
    write_file(conf_path, content)
    
    # Directorios de estado/logs
    os.makedirs(os.path.join(ROOTFS_DIR, "var", "log", "waix"), exist_ok=True)
    os.makedirs(os.path.join(ROOTFS_DIR, "run", "waix"), exist_ok=True)
    
    log("Rootfs listo")

def create_tarball():
    log("=== Creando tarball final ===")
    with tarfile.open(TAR_PATH, "w:gz") as tf:
        tf.add(ROOTFS_DIR, arcname=".")
    size = os.path.getsize(TAR_PATH)
    sha = sha256_file(TAR_PATH)
    write_file(SHA256_PATH, sha + "  " + os.path.basename(TAR_PATH) + "\n")
    log(f"Tarball: {TAR_PATH} ({size} bytes, {size/1024/1024:.1f} MB)")
    log(f"SHA256: {sha}")
    return size, sha

def mount_chroot():
    log("=== Montando para chroot ===")
    qemu_src = "/usr/bin/qemu-aarch64-static"
    qemu_dst = os.path.join(ROOTFS_DIR, "usr", "bin", "qemu-aarch64-static")
    if not os.path.exists(qemu_src):
        raise Exception("qemu-aarch64-static no encontrado en host. Instalar qemu-user-static.")
    shutil.copy(qemu_src, qemu_dst)
    os.chmod(qemu_dst, 0o755)
    
    subprocess.run(["mount", "-t", "proc", "proc", os.path.join(ROOTFS_DIR, "proc")], check=True)
    subprocess.run(["mount", "--rbind", "/sys", os.path.join(ROOTFS_DIR, "sys")], check=True)
    subprocess.run(["mount", "--rbind", "/dev", os.path.join(ROOTFS_DIR, "dev")], check=True)
    log("Montajes OK")

def umount_chroot():
    log("=== Desmontando ===")
    for mnt in ["dev", "sys", "proc"]:
        path = os.path.join(ROOTFS_DIR, mnt)
        try:
            subprocess.run(["umount", "-R", path], check=False, capture_output=True)
        except: pass
    log("Desmontaje intentado")

def chroot_run(cmd):
    full_cmd = f"chroot {ROOTFS_DIR} {cmd}"
    return run_cmd(full_cmd, check=False, capture=True)

def run_tests():
    log("=== Iniciando pruebas en chroot ===")
    results = []
    def check(desc, condition, details=""):
        status = "PASS" if condition else "FAIL"
        msg = f"{status}: {desc}"
        if details: msg += f" ({details})"
        log(msg)
        results.append((status, desc, details))
        return condition
    
    all_ok = True
    
    # a. Arquitectura aarch64
    res = chroot_run("uname -m")
    ok = check("Arquitectura aarch64", res.returncode == 0 and "aarch64" in res.stdout, res.stdout.strip())
    all_ok = all_ok and ok
    
    # b. waix-init start
    res = chroot_run("/sbin/waix-init start")
    ok = check("waix-init start", res.returncode == 0, res.stderr.strip() if res.returncode != 0 else "")
    all_ok = all_ok and ok
    time.sleep(2)
    
    # c. a.log existe y tiene contenido
    res = chroot_run("test -s /var/log/waix/a.log")
    ok = check("a.log existe y tiene contenido", res.returncode == 0)
    all_ok = all_ok and ok
    
    # d. b.log crece (latido)
    res1 = chroot_run("wc -l < /var/log/waix/b.log")
    time.sleep(2)
    res2 = chroot_run("wc -l < /var/log/waix/b.log")
    lines1 = int(res1.stdout.strip()) if res1.returncode == 0 else -1
    lines2 = int(res2.stdout.strip()) if res2.returncode == 0 else -1
    ok = check("b.log crece (latido)", lines2 > lines1, f"{lines1} -> {lines2}")
    all_ok = all_ok and ok
    
    # e. status muestra running/failed
    res = chroot_run("/sbin/waix-init status")
    out = res.stdout.strip()
    ok_a = "svc_a running" in out
    ok_b = "svc_b running" in out
    ok_f = "svc_fail failed" in out
    ok = check("status muestra svc_a running, svc_b running, svc_fail failed", ok_a and ok_b and ok_f, out)
    all_ok = all_ok and ok
    
    # Extraer PIDs
    pid_a = pid_b = None
    for line in out.splitlines():
        if line.startswith("svc_a running pid="): pid_a = int(line.split("=")[1])
        if line.startswith("svc_b running pid="): pid_b = int(line.split("=")[1])
    
    # f. stop svc_a -> stopped
    if pid_a:
        res = chroot_run("/sbin/waix-init stop svc_a")
        ok = check("stop svc_a", res.returncode == 0)
        all_ok = all_ok and ok
        res = chroot_run("/sbin/waix-init status")
        out = res.stdout.strip()
        ok = check("status svc_a stopped", "svc_a stopped" in out, out)
        all_ok = all_ok and ok
    
    # g. restart svc_a -> running, nuevo PID
    if pid_a:
        res = chroot_run("/sbin/waix-init restart svc_a")
        ok = check("restart svc_a", res.returncode == 0)
        all_ok = all_ok and ok
        time.sleep(1)
        res = chroot_run("/sbin/waix-init status")
        out = res.stdout.strip()
        new_pid_a = None
        for line in out.splitlines():
            if line.startswith("svc_a running pid="): new_pid_a = int(line.split("=")[1])
        ok = check("restart svc_a running con nuevo PID", new_pid_a and new_pid_a != pid_a, f"old={pid_a} new={new_pid_a}")
        all_ok = all_ok and ok
        pid_a = new_pid_a
    
    # h. start repetido no duplica PIDs
    res = chroot_run("/sbin/waix-init start")
    ok = check("start idempotente", res.returncode == 0)
    all_ok = all_ok and ok
    time.sleep(1)
    res = chroot_run("/