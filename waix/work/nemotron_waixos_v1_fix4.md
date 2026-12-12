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

Supuestos y riesgos:
1. Se asume que el entorno de Kaggle tiene acceso a internet para descargar el minirootfs de Alpine y para instalar qemu-user-static y proot vía apt.
2. Se asume que busybox sh en el rootfs Alpine soporta `sleep 1` (segundos enteros) y que `date '+%Y-%m-%d %H:%M:%S'` funciona; si el formato de date falla, el log_init podría escribir líneas vacías pero no romper el script.
3. Riesgo: el test_script.sh usa `mktemp` en la versión anterior pero en la nueva no; se eliminó para simplificar. Si `sh -x` produce mucha salida, el informe podría ser muy largo, pero eso ayuda a depurar.