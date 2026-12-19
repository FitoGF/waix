#!/usr/bin/env bash
set -uo pipefail

A="$GITHUB_WORKSPACE/artefactos"
mkdir -p "$A"
RES="$A/resumen.txt"
exec > >(tee -a "$A/prueba_android_ci.log") 2>&1

record_timeout() {
  local seconds=$1
  local label=$2
  shift 2
  timeout "$seconds" "$@"
  local rc=$?
  if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ]; then
    echo "TIMEOUT: ${label} (limite ${seconds}s, exit ${rc})" | tee -a "$RES"
  fi
  return "$rc"
}

T_LISTO=$(date +%s)
T_EMU_INICIO=$(cat "$RUNNER_TEMP/t_emu_inicio" 2>/dev/null || echo "$T_LISTO")
ARRANQUE=$(( T_LISTO - T_EMU_INICIO ))
{
  echo "== Arranque =="
  echo "tiempo_arranque_emulador_y_preparacion_s: $ARRANQUE"
  echo "ram_size_emulador: ${EMU_RAM:-desconocida}"
} | tee -a "$RES"

echo "== adb ==" | tee -a "$RES"
record_timeout 30 "adb devices" adb devices | tee -a "$RES"
record_timeout 60 "adb root" adb root || true
sleep 3
record_timeout 120 "adb wait-for-device" adb wait-for-device
record_timeout 60 "adb shell id" adb shell id | tee -a "$RES"
for p in ro.product.cpu.abi ro.build.version.sdk ro.build.type ro.product.model; do
  value=$(record_timeout 30 "adb shell getprop $p" adb shell getprop "$p" | tr -d '\r')
  echo "$p=$value" | tee -a "$RES"
done
record_timeout 60 "adb shell cat /proc/meminfo" adb shell cat /proc/meminfo |
  grep -E 'MemTotal|MemAvailable' | tee -a "$RES"
record_timeout 90 "adb shell dumpsys meminfo antes" adb shell dumpsys meminfo \
  > "$A/meminfo_antes.txt" 2>&1 || true
grep -E 'Total RAM|Free RAM|Used RAM|ZRAM' "$A/meminfo_antes.txt" |
  tee -a "$RES" || true

echo "== Termux x86_64 ==" | tee -a "$RES"
record_timeout 60 "descarga metadatos de Termux" curl -fsSL --max-time 50 \
  https://api.github.com/repos/termux/termux-app/releases/latest \
  -o "$A/termux_release.json"
REL=$(cat "$A/termux_release.json")
URL=$(printf '%s' "$REL" | python3 -c "import json,sys; d=json.load(sys.stdin); print(next((a['browser_download_url'] for a in d['assets'] if a['name'].endswith('x86_64.apk')), ''))")
TAG=$(printf '%s' "$REL" | python3 -c "import json,sys; print(json.load(sys.stdin).get('tag_name'))")
echo "termux_release: $TAG" | tee -a "$RES"
if [ -z "$URL" ]; then
  echo "FALLO: no hay APK x86_64 de Termux" | tee -a "$RES"
  exit 1
fi
record_timeout 180 "descarga APK Termux" curl -fsSL --max-time 170 \
  -o /tmp/termux.apk "$URL"
ls -l /tmp/termux.apk | tee -a "$RES"
T_TX=$(date +%s)
record_timeout 180 "adb install Termux" adb install -r /tmp/termux.apk 2>&1 |
  tee -a "$RES"
record_timeout 60 "iniciar Termux" adb shell am start -n \
  com.termux/.app.TermuxActivity 2>&1 | tee -a "$RES"

P=/data/data/com.termux/files/usr
APPUID=""
for i in $(seq 1 60); do
  if [ "$(record_timeout 15 "esperar bootstrap Termux" adb shell \
      "test -x $P/bin/bash && echo si" | tr -d '\r')" = "si" ]; then
    APPUID=$(record_timeout 15 "obtener UID Termux" adb shell \
      "stat -c %u /data/data/com.termux" | tr -d '\r')
    break
  fi
  sleep 5
done
ok=0
if [ -n "$APPUID" ]; then ok=1; fi
echo "bootstrap_termux_ok: $ok (espera $(( $(date +%s) - T_TX )) s)" |
  tee -a "$RES"
if [ "$ok" != 1 ]; then
  record_timeout 30 "listar archivos Termux" adb shell \
    ls -la /data/data/com.termux/files 2>&1 | tee -a "$RES"
  exit 1
fi
echo "uid_termux: $APPUID" | tee -a "$RES"
record_timeout 60 "dumpsys meminfo Termux antes" adb shell \
  dumpsys meminfo com.termux > "$A/meminfo_termux_antes.txt" 2>&1 || true

ENVTX="export PREFIX=$P HOME=/data/data/com.termux/files/home TMPDIR=$P/tmp LD_LIBRARY_PATH=$P/lib PATH=$P/bin:/system/bin; export DEBIAN_FRONTEND=noninteractive;"
NTX=0
TX_TIMEOUT=60
tx() {
  local command=$1
  NTX=$(( NTX + 1 ))
  local f="/tmp/tx_${NTX}.sh"
  {
    echo '#!/system/bin/sh'
    echo "$ENVTX"
    echo "$command"
  } > "$f"
  local push_output rc
  push_output=$(record_timeout 60 "adb push comando Termux ${NTX}" adb push "$f" \
    "/data/local/tmp/tx_${NTX}.sh" 2>&1) || {
    rc=$?
    printf '%s\n' "$push_output" >&2
    return "$rc"
  }
  record_timeout "$TX_TIMEOUT" "comando Termux ${NTX}" adb shell \
    "chmod 755 /data/local/tmp/tx_${NTX}.sh && su $APPUID /system/bin/sh /data/local/tmp/tx_${NTX}.sh"
}

echo "== Instalar python y curl en Termux ==" | tee -a "$RES"
TX_TIMEOUT=360
tx "$(cat <<'TERMUX'
timeout 300 bash -c 'DEBIAN_FRONTEND=noninteractive apt-get update -y -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold" </dev/null'
TERMUX
)" \
  > "$A/termux_pkg.log" 2>&1
APT_UPDATE_RC=$?
if [ "$APT_UPDATE_RC" -eq 124 ] || [ "$APT_UPDATE_RC" -eq 137 ]; then
  echo "TIMEOUT/exit ${APT_UPDATE_RC}: apt-get update en Termux (limite interno 300s; limite runner 360s)" |
    tee -a "$RES"
fi
TX_TIMEOUT=660
tx "$(cat <<'TERMUX'
timeout 600 bash -c 'DEBIAN_FRONTEND=noninteractive apt-get install -y -o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold" python curl </dev/null'
TERMUX
)" \
  >> "$A/termux_pkg.log" 2>&1
APT_INSTALL_RC=$?
if [ "$APT_INSTALL_RC" -eq 124 ] || [ "$APT_INSTALL_RC" -eq 137 ]; then
  echo "TIMEOUT/exit ${APT_INSTALL_RC}: apt-get install en Termux (limite interno 600s; limite runner 660s)" |
    tee -a "$RES"
fi
TX_TIMEOUT=60
tx "python3 --version; curl --version | head -1; bash --version | head -1" 2>&1 |
  tr -d '\r' | tee -a "$RES"

echo "== /health de la puerta ==" | tee -a "$RES"
record_timeout 30 "health de la puerta" curl -sS --max-time 20 \
  -w '\nhealth_http=%{http_code} tiempo=%{time_total}s\n' \
  https://waix-dios.waxfitogf.workers.dev/health |
  tee "$A/health.json" | tee -a "$RES"

echo "== Clonar telefono-6gb desde Cloudflare dentro de Termux ==" | tee -a "$RES"
TX_TIMEOUT=900
tx "cd ~ && rm -f waix-clonar.sh && curl -fsSL 'https://waix-dios.waxfitogf.workers.dev/clonar?perfil=telefono-6gb' -o waix-clonar.sh && bash waix-clonar.sh --perfil telefono-6gb --destino ~/waix-dios-prueba" \
  > "$A/clonado.log" 2>&1
CLON_RC=$?
TX_TIMEOUT=60
tr -d '\r' < "$A/clonado.log" | tee -a "$RES"
echo "clonado_exit: $CLON_RC" | tee -a "$RES"
D=/data/data/com.termux/files/home/waix-dios-prueba

echo "== Verificacion SHA-256 independiente ==" | tee -a "$RES"
record_timeout 60 "descargar manifiesto SHA-256" curl -fsSL --max-time 50 \
  'https://waix-dios.waxfitogf.workers.dev/api/manifiesto?perfil=telefono-6gb' \
  -o "$A/manifiesto.json"
record_timeout 180 "adb pull clon para verificar SHA-256" adb pull "$D" \
  /tmp/clonado_pull > "$A/adb_pull.log" 2>&1
PULL_RC=$?
if [ "$PULL_RC" -ne 0 ]; then
  cat "$A/adb_pull.log" | tee -a "$RES"
fi
python3 - "$A" <<'PY' 2>&1 | tee -a "$RES"
import hashlib
import json
import os
import sys

artifact_dir = sys.argv[1]
manifest_path = os.path.join(artifact_dir, "manifiesto.json")
with open(manifest_path, encoding="utf-8") as source:
    manifest = json.load(source)
base = "/tmp/clonado_pull"
if os.path.isdir(os.path.join(base, "waix-dios-prueba")):
    base = os.path.join(base, "waix-dios-prueba")
print("perfil_seleccionado:", manifest.get("perfil_seleccionado"))
files = list(manifest.get("archivos") or [])
verified = 0
failed = False
for item in files:
    path = os.path.join(base, item["ruta"])
    if not os.path.isfile(path):
        print("FALTA", item["ruta"])
        failed = True
        continue
    with open(path, "rb") as source:
        digest = hashlib.sha256(source.read()).hexdigest()
    matches = digest == item["sha256"]
    verified += matches
    print(("OK   " if matches else "MAL  "), item["ruta"], digest)
    failed |= not matches
active_profile = os.path.join(base, "perfil_activo.json")
if os.path.isfile(active_profile):
    with open(active_profile, encoding="utf-8") as source:
        print("perfil_activo.json id:", json.load(source).get("id"))
print(f"sha256_verificados: {verified}/{len(files)}")
if not files or failed or verified != len(files):
    sys.exit(1)
PY
SHA_RC=${PIPESTATUS[0]}
echo "== Preparar el checkout waixbos/waix para probar los cambios del fork ==" |
  tee -a "$RES"
if ! record_timeout 30 "limpiar checkout anterior en emulador" adb shell \
  rm -rf /data/local/tmp/waix-dios ||
   ! record_timeout 90 "subir checkout del fork" adb push \
  "$GITHUB_WORKSPACE/waix-dios" /data/local/tmp/; then
  echo "FALLO: no se pudo subir el checkout" | tee -a "$RES"
  exit 1
fi
TX_TIMEOUT=60
if ! tx "cp -R /data/local/tmp/waix-dios/core/. '$D/core/' && cp -R /data/local/tmp/waix-dios/profiles/. '$D/profiles/' && cp /data/local/tmp/waix-dios/profiles/telefono-6gb.json '$D/perfil_activo.json'"; then
  echo "FALLO: no se pudo copiar el checkout a Termux" | tee -a "$RES"
  exit 1
fi
TX_TIMEOUT=60
CHECKOUT_PULL=$(mktemp -d)
if ! record_timeout 90 "recuperar core probado" adb pull "$D/core" "$CHECKOUT_PULL/core" ||
   ! record_timeout 30 "recuperar perfil probado" adb pull "$D/perfil_activo.json" "$CHECKOUT_PULL/perfil_activo.json" ||
   ! record_timeout 30 "recuperar asignador probado" adb pull /data/local/tmp/waix-dios/scripts/presion_memoria_android.py "$CHECKOUT_PULL/presion_memoria_android.py"; then
  echo "FALLO: no se pudo recuperar el checkout probado" | tee -a "$RES"
  rm -rf "$CHECKOUT_PULL"
  exit 1
fi
python3 - "$GITHUB_WORKSPACE/waix-dios" "$CHECKOUT_PULL" <<'PY' | tee "$A/checkout_sha256.txt" | tee -a "$RES"
import hashlib
import sys
from pathlib import Path

source, copied = map(Path, sys.argv[1:])
expected = {p.name for p in (source / "core").iterdir() if p.is_file()}
actual = {p.name for p in (copied / "core").iterdir() if p.is_file()}
failed = expected != actual
if failed:
    print("FALLO: archivos core distintos:", sorted(expected ^ actual))
for name in sorted(expected):
    a, b = source / "core" / name, copied / "core" / name
    expected_hash = hashlib.sha256(a.read_bytes()).hexdigest()
    actual_hash = hashlib.sha256(b.read_bytes()).hexdigest() if b.is_file() else "FALTA"
    print(f"{'OK' if expected_hash == actual_hash else 'FALLO'} core/{name}: checkout={expected_hash} probado={actual_hash}")
    failed |= expected_hash != actual_hash
a, b = source / "profiles/telefono-6gb.json", copied / "perfil_activo.json"
for label, a, b in (
    ("perfil_activo.json", a, b),
    ("presion_memoria_android.py", source / "scripts/presion_memoria_android.py", copied / "presion_memoria_android.py"),
):
    expected_hash = hashlib.sha256(a.read_bytes()).hexdigest()
    actual_hash = hashlib.sha256(b.read_bytes()).hexdigest()
    print(f"{'OK' if expected_hash == actual_hash else 'FALLO'} {label}: checkout={expected_hash} probado={actual_hash}")
    failed |= expected_hash != actual_hash
print("checkout_sha256:", "FAIL" if failed else "PASS")
sys.exit(1 if failed else 0)
PY
CHECKOUT_RC=${PIPESTATUS[0]}
rm -rf "$CHECKOUT_PULL"
if [ "$CHECKOUT_RC" -ne 0 ]; then
  echo "FALLO: la instalación probada no coincide con el checkout" | tee -a "$RES"
  exit 1
fi
record_timeout 60 "dumpsys meminfo Termux clonado" adb shell \
  dumpsys meminfo com.termux > "$A/meminfo_termux_clonado.txt" 2>&1 || true

echo "== Cortar la red del emulador ==" | tee -a "$RES"
record_timeout 30 "desactivar Wi-Fi" adb shell svc wifi disable || true
record_timeout 30 "desactivar datos móviles" adb shell svc data disable || true
record_timeout 30 "activar modo avión" adb shell \
  cmd connectivity airplane-mode enable || true
sleep 5
ping_result=$(record_timeout 15 "ping desde emulador" adb shell \
  'ping -c 1 -W 3 8.8.8.8 >/dev/null 2>&1 && echo CON_RED || echo SIN_RED' |
  tr -d '\r')
echo "ping_desde_emulador: $ping_result" | tee -a "$RES"
TX_TIMEOUT=20
termux_network=$(tx \
  'curl -sS -m 8 https://waix-dios.waxfitogf.workers.dev/health >/dev/null 2>&1 && echo CON_RED || echo SIN_RED' |
  tr -d '\r')
TX_TIMEOUT=60
echo "curl_desde_termux: $termux_network" | tee -a "$RES"
RED_OFFLINE_RC=0
if [ "$ping_result" != "SIN_RED" ] || [ "$termux_network" != "SIN_RED" ]; then
  RED_OFFLINE_RC=1
fi
echo "red_desactivada_para_sync: $([ "$RED_OFFLINE_RC" -eq 0 ] && echo PASS || echo FAIL)" |
  tee -a "$RES"

echo "== Preparar manifiestos locales file:// para probar sync sin red ==" | tee -a "$RES"
record_timeout 30 "recuperar manifiesto instalado inicial" adb pull \
  "$D/manifest_instalado.json" "$A/manifest_instalado_inicial.json"
python3 - "$GITHUB_WORKSPACE/waix-dios/manifest.json" \
  "$A/manifest_instalado_inicial.json" "$A" "${GITHUB_RUN_ID:-local}" <<'PY'
import json
import sys
from pathlib import Path

source_path, installed_path, output_dir, run_id = sys.argv[1:]
source = json.loads(Path(source_path).read_text(encoding="utf-8"))
installed = json.loads(Path(installed_path).read_text(encoding="utf-8"))
manifest = json.loads(json.dumps(source))
for entry in manifest.get("core", []):
    entry["url"] = f"file:///data/local/tmp/waix-dios/{entry['ruta']}"
for entry in manifest.get("perfiles", {}).values():
    entry["url"] = f"file:///data/local/tmp/waix-dios/{entry['ruta']}"

current = json.loads(json.dumps(manifest))
current["version"] = installed.get("version") or manifest["version"]
(Path(output_dir) / "sync_sin_cambios_manifest.json").write_text(
    json.dumps(current, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

update = json.loads(json.dumps(manifest))
update["version"] = f"sync-ci-{run_id}"
(Path(output_dir) / "sync_actualizacion_manifest.json").write_text(
    json.dumps(update, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

corrupt = json.loads(json.dumps(update))
corrupt["version"] = f"sync-ci-corrupto-{run_id}"
corrupt["core"][0]["sha256"] = "0" * 64
(Path(output_dir) / "sync_rollback_corrupto_manifest.json").write_text(
    json.dumps(corrupt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("version_sin_cambios:", current["version"])
print("version_actualizacion:", update["version"])
print("version_rollback_corrupto:", corrupt["version"])
PY
FIXTURE_RC=$?
if [ "$FIXTURE_RC" -eq 0 ] && [ "$RED_OFFLINE_RC" -eq 0 ]; then
  if ! record_timeout 30 "crear carpeta de manifiestos locales" adb shell \
      mkdir -p /data/local/tmp/waix-dios/.sync-ci ||
     ! record_timeout 60 "subir manifiestos locales" adb push \
      "$A/sync_sin_cambios_manifest.json" \
      "$A/sync_actualizacion_manifest.json" \
      "$A/sync_rollback_corrupto_manifest.json" \
      /data/local/tmp/waix-dios/.sync-ci/ 2>&1 | tee -a "$RES"; then
    FIXTURE_RC=1
  fi
else
  echo "FALLO: no se pudieron preparar los manifiestos locales de sync" | tee -a "$RES"
fi

PRESS_STATE="$D/presion_estado.json"
PRESS_RELEASE="$D/presion_liberar"
PRESS_LOG="$D/presion_memoria.log"
echo "== Presión de memoria Android: objetivo ~663 MB disponibles ==" | tee -a "$RES"
PRESS_PID=""
presion_iniciada=1
LIBERACION_RC=1
liberar_presion() {
  if [ "${presion_iniciada:-0}" -eq 1 ]; then
    TX_TIMEOUT=30
    tx "touch '$PRESS_RELEASE'" >/dev/null 2>&1 || true
    for _ in $(seq 1 10); do
      status=$(tx "python3 -c \"import json; print(json.load(open('$PRESS_STATE')).get('status', ''))\"" 2>/dev/null | tr -d '\r' | tail -1)
      [ "$status" = "released" ] || [ "$status" = "failed" ] || { sleep 1; continue; }
      if [[ "${PRESS_PID:-}" =~ ^[0-9]+$ ]]; then
        activo=$(tx "if [ -r /proc/$PRESS_PID/cmdline ] && grep -q 'presion_memoria_android.py' /proc/$PRESS_PID/cmdline; then echo ACTIVO; else echo TERMINADO; fi" 2>/dev/null | tr -d '\r' | tail -1)
        [ "$activo" = "TERMINADO" ] && break
      fi
      sleep 1
    done
    if [ "${activo:-}" != "TERMINADO" ] &&
       [[ "${PRESS_PID:-}" =~ ^[0-9]+$ ]]; then
      tx "if [ -r /proc/$PRESS_PID/cmdline ] && grep -q 'presion_memoria_android.py' /proc/$PRESS_PID/cmdline; then kill -TERM '$PRESS_PID'; fi" \
        >/dev/null 2>&1 || true
    fi
    record_timeout 30 "estado de presión final" adb shell cat "$PRESS_STATE" |
      tr -d '\r' > "$A/presion_memoria_estado_final.json"
    record_timeout 30 "meminfo tras liberar presión" adb shell cat /proc/meminfo |
      tr -d '\r' > "$A/proc_meminfo_liberado.txt"
    if [ "${status:-}" = "released" ] && [ "${activo:-}" = "TERMINADO" ] &&
       python3 - "$A/presion_memoria_estado_final.json" "$A/proc_meminfo_liberado.txt" <<'PY' | tee -a "$RES"
import json
import re
import sys
try:
    with open(sys.argv[1], encoding="utf-8") as source:
        state = json.load(source)
    with open(sys.argv[2], encoding="utf-8") as source:
        match = re.search(r"^MemAvailable:\s+(\d+)\s+kB", source.read(), re.MULTILINE)
    assert state["status"] == "released" and isinstance(state["available_after_release_mb"], int)
    assert match
    print("memavailable_tras_liberar_mb:", int(match.group(1)) // 1024)
    print("memavailable_informada_por_asignador_mb:", state["available_after_release_mb"])
except (OSError, ValueError, KeyError, AssertionError) as exc:
    print("FALLO: no se pudo comprobar la memoria liberada:", exc)
    sys.exit(1)
PY
    then
      LIBERACION_RC=0
    fi
    echo "liberacion_presion: $([ "$LIBERACION_RC" -eq 0 ] && echo PASS || echo FAIL) (estado=${status:-desconocido}, proceso=${activo:-desconocido})" |
      tee -a "$RES"
    presion_iniciada=0
    TX_TIMEOUT=60
  fi
}
trap liberar_presion EXIT

TX_TIMEOUT=30
tx "rm -f '$PRESS_STATE' '$PRESS_RELEASE' '$PRESS_LOG' && { nohup python3 /data/local/tmp/waix-dios/scripts/presion_memoria_android.py --target-mb 663 --floor-mb 576 --max-allocate-mb 4096 --max-hold-seconds 900 --state '$PRESS_STATE' --release-file '$PRESS_RELEASE' > '$PRESS_LOG' 2>&1 < /dev/null & printf 'WAIX_PRESS_PID=%s\n' \"\$!\"; }" \
  > "$A/presion_inicio.log" 2>&1
PRESS_START_RC=$?
PRESS_PID=$(tr -d '\r' < "$A/presion_inicio.log" |
  sed -n 's/^WAIX_PRESS_PID=\([0-9][0-9]*\)$/\1/p')
printf '%s\n' "$PRESS_PID" > "$A/presion_pid.txt"
TX_TIMEOUT=60
if [ "$PRESS_START_RC" -ne 0 ] || ! [[ "$PRESS_PID" =~ ^[1-9][0-9]*$ ]]; then
  echo "FALLO: no se pudo iniciar la presión o capturar su PID" | tee -a "$RES"
  exit 1
fi

TX_TIMEOUT=180
PRESION_ESTADO=$(tx "for i in \$(seq 1 170); do [ -s '$PRESS_STATE' ] && break; sleep 1; done; cat '$PRESS_STATE' 2>/dev/null || true")
TX_TIMEOUT=60
printf '%s\n' "$PRESION_ESTADO" | tr -d '\r' > "$A/presion_memoria_estado.json"
PRESION_STATUS=$(printf '%s' "$PRESION_ESTADO" |
  python3 -c 'import json,sys; print(json.load(sys.stdin).get("status", "missing"))' 2>/dev/null || echo missing)
echo "presion_memoria_status: $PRESION_STATUS" | tee -a "$RES"
echo "$PRESION_ESTADO" | python3 -c \
  'import json,sys; d=json.load(sys.stdin); print("memavailable_inicial_mb:", d.get("available_before_mb")); print("memoria_reservada_mb:", d.get("allocated_mb")); print("memavailable_objetivo_mb:", d.get("available_at_target_mb"))' \
  2>&1 | tee -a "$RES" || true

PRESION_RC=1
GUARD_RC=1
PF_RC=1
SYNC_SIN_CAMBIOS_RC=1
SYNC_ACTUALIZACION_RC=1
SYNC_ROLLBACK_CORRUPTO_RC=1
INSTALACION_INTACTA_RC=1
RSS_PICO_MB=""

fingerprint_instalacion() {
  TX_TIMEOUT=60
  tx "python3 - '$D' <<'PY'
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
paths = []
for name in ('core', 'profiles'):
    base = root / name
    if base.exists():
        paths.extend(path for path in base.rglob('*') if path.is_file())
for name in ('perfil_activo.json', 'manifest_instalado.json', 'sync.sh'):
    path = root / name
    if path.is_file():
        paths.append(path)
result = {}
for path in sorted(set(paths)):
    result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
print(json.dumps(result, sort_keys=True, separators=(',', ':')))
PY"
  local rc=$?
  TX_TIMEOUT=60
  return "$rc"
}

prueba_fija_10de10() {
  local report=$1 values
  values=$(python3 - "$report" <<'PY'
import json
import sys
try:
    with open(sys.argv[1], encoding="utf-8") as source:
        report = json.load(source)
    aprobadas = report.get("aprobadas", 0)
    total = report.get("total", 0)
    print(f"{aprobadas}/{total}")
    sys.exit(0 if aprobadas == 10 and total == 10 else 1)
except (OSError, ValueError, AttributeError):
    print("0/0")
    sys.exit(1)
PY
)
  local rc=$?
  echo "prueba_fija_${report##*/}: $values" | tee -a "$RES"
  return "$rc"
}

ejecutar_sync_local() {
  local label=$1 manifest=$2
  TX_TIMEOUT=600
  tx "bash /data/local/tmp/waix-dios/sync.sh --perfil telefono-6gb --destino '$D' --manifest-local '/data/local/tmp/waix-dios/.sync-ci/$manifest'" \
    > "$A/${label}.log" 2>&1
  local rc=$?
  TX_TIMEOUT=60
  tr -d '\r' < "$A/${label}.log" | tee -a "$RES"
  return "$rc"
}

capturar_memavailable() {
  local label=$1 available
  record_timeout 30 "MemAvailable durante ${label}" adb shell cat /proc/meminfo |
    tr -d '\r' > "$A/memavailable_${label}.txt" || return 1
  available=$(awk '/^MemAvailable:/ {print int($2/1024); exit}' \
    "$A/memavailable_${label}.txt")
  echo "memavailable_${label}_mb: ${available:-no_disponible}" | tee -a "$RES"
  [[ "${available:-0}" -ge 512 && "${available:-999999}" -le 663 ]]
}

if [ "$PRESION_STATUS" = ready ]; then
  DUMPSYS_RC=0
  record_timeout 90 "dumpsys meminfo bajo presión" adb shell dumpsys meminfo \
    > "$A/meminfo_bajo_presion.txt" 2>&1 || DUMPSYS_RC=1
  record_timeout 90 "dumpsys meminfo Termux bajo presión" adb shell \
    dumpsys meminfo com.termux > "$A/meminfo_termux_bajo_presion.txt" 2>&1 ||
    DUMPSYS_RC=1
  record_timeout 30 "meminfo bajo presión" adb shell cat /proc/meminfo |
    grep -E 'MemTotal|MemAvailable' | tr -d '\r' |
    tee "$A/proc_meminfo_bajo_presion.txt" | tee -a "$RES"
  record_timeout 30 "procesos durante la presión" adb shell \
    "ps -A -o PID,RSS,NAME | grep -Ei 'termux|python' " |
    tr -d '\r' | tee "$A/procesos_bajo_presion.txt" | tee -a "$RES" || true

  echo "== Guardarraíl del perfil bajo presión ==" | tee -a "$RES"
  TX_TIMEOUT=60
  tx "python3 $D/core/memoria_guardarrail.py --perfil $D/perfil_activo.json" \
    > "$A/guardarrail_bajo_presion.log" 2>&1
  GUARD_RC=$?
  TX_TIMEOUT=60
  tr -d '\r' < "$A/guardarrail_bajo_presion.log" | tee -a "$RES"

  echo "== prueba_fija.py del fork, offline y bajo presión ==" | tee -a "$RES"
  T_PF=$(date +%s%3N)
  TX_TIMEOUT=300
  tx "cd $D && WAIX_OFFLINE=1 python3 core/prueba_fija.py --json" \
    > "$A/prueba_fija_presion.json" 2>&1
  PF_RC=$?
  TX_TIMEOUT=60
  T_PF2=$(date +%s%3N)
  tr -d '\r' < "$A/prueba_fija_presion.json" | tee -a "$RES"
  echo "prueba_fija_bajo_presion_exit: $PF_RC (duracion_total_incl_adb $(( T_PF2 - T_PF )) ms)" |
    tee -a "$RES"

  if [ "$FIXTURE_RC" -eq 0 ]; then
    echo "== sync sin cambios bajo presión, sin red ==" | tee -a "$RES"
    FP_SIN_CAMBIOS_ANTES=$(fingerprint_instalacion)
    FP_SIN_CAMBIOS_RC=$?
    ejecutar_sync_local sync_sin_cambios sync_sin_cambios_manifest.json
    SYNC_SIN_CAMBIOS_EXIT=$?
    FP_SIN_CAMBIOS_DESPUES=$(fingerprint_instalacion)
    FP_SIN_CAMBIOS_DESPUES_RC=$?
    printf '%s\n' "$FP_SIN_CAMBIOS_ANTES" > "$A/sync_sin_cambios_hashes_antes.json"
    printf '%s\n' "$FP_SIN_CAMBIOS_DESPUES" > "$A/sync_sin_cambios_hashes_despues.json"
    TX_TIMEOUT=300
    tx "cd '$D' && WAIX_OFFLINE=1 python3 core/prueba_fija.py --json" \
      > "$A/prueba_fija_sync_sin_cambios.json" 2>&1
    PF_SIN_CAMBIOS_EXIT=$?
    TX_TIMEOUT=60
    prueba_fija_10de10 "$A/prueba_fija_sync_sin_cambios.json"
    PF_SIN_CAMBIOS_OK=$?
    capturar_memavailable sync_sin_cambios
    MEM_SIN_CAMBIOS_OK=$?
    if [ "$SYNC_SIN_CAMBIOS_EXIT" -eq 0 ] &&
       [ "$FP_SIN_CAMBIOS_RC" -eq 0 ] &&
       [ "$FP_SIN_CAMBIOS_DESPUES_RC" -eq 0 ] &&
       [ "$FP_SIN_CAMBIOS_ANTES" = "$FP_SIN_CAMBIOS_DESPUES" ] &&
       [ "$PF_SIN_CAMBIOS_EXIT" -eq 0 ] && [ "$PF_SIN_CAMBIOS_OK" -eq 0 ] &&
       [ "$MEM_SIN_CAMBIOS_OK" -eq 0 ] &&
       [ "$RED_OFFLINE_RC" -eq 0 ]; then
      SYNC_SIN_CAMBIOS_RC=0
    fi

    echo "== sync actualización local válida bajo presión, sin red ==" |
      tee -a "$RES"
    ejecutar_sync_local sync_actualizacion sync_actualizacion_manifest.json
    SYNC_ACTUALIZACION_EXIT=$?
    TX_TIMEOUT=60
    EXPECTED_SYNC_VERSION="sync-ci-${GITHUB_RUN_ID:-local}"
    INSTALLED_SYNC_VERSION=$(tx "python3 -c 'import json; print(json.load(open(\"$D/manifest_instalado.json\", encoding=\"utf-8\")).get(\"version\", \"\"))'" 2>/dev/null |
      tr -d '\r')
    TX_TIMEOUT=60
    TX_TIMEOUT=300
    tx "cd '$D' && WAIX_OFFLINE=1 python3 core/prueba_fija.py --json" \
      > "$A/prueba_fija_sync_actualizacion.json" 2>&1
    PF_ACTUALIZACION_EXIT=$?
    TX_TIMEOUT=60
    prueba_fija_10de10 "$A/prueba_fija_sync_actualizacion.json"
    PF_ACTUALIZACION_OK=$?
    capturar_memavailable sync_actualizacion
    MEM_ACTUALIZACION_OK=$?
    if [ "$SYNC_ACTUALIZACION_EXIT" -eq 0 ] &&
       [ "$INSTALLED_SYNC_VERSION" = "$EXPECTED_SYNC_VERSION" ] &&
       [ "$PF_ACTUALIZACION_EXIT" -eq 0 ] &&
       [ "$PF_ACTUALIZACION_OK" -eq 0 ] &&
       [ "$MEM_ACTUALIZACION_OK" -eq 0 ] &&
       [ "$RED_OFFLINE_RC" -eq 0 ]; then
      SYNC_ACTUALIZACION_RC=0
    fi

    echo "== sync rollback de SHA corrupto bajo presión, sin red ==" |
      tee -a "$RES"
    FP_ROLLBACK_ANTES=$(fingerprint_instalacion)
    FP_ROLLBACK_ANTES_RC=$?
    ejecutar_sync_local sync_rollback_corrupto sync_rollback_corrupto_manifest.json
    SYNC_ROLLBACK_EXIT=$?
    FP_ROLLBACK_DESPUES=$(fingerprint_instalacion)
    FP_ROLLBACK_DESPUES_RC=$?
    printf '%s\n' "$FP_ROLLBACK_ANTES" > "$A/sync_rollback_hashes_antes.json"
    printf '%s\n' "$FP_ROLLBACK_DESPUES" > "$A/sync_rollback_hashes_despues.json"
    TX_TIMEOUT=300
    tx "cd '$D' && WAIX_OFFLINE=1 python3 core/prueba_fija.py --json" \
      > "$A/prueba_fija_tras_sync_rollback.json" 2>&1
    PF_ROLLBACK_EXIT=$?
    TX_TIMEOUT=60
    prueba_fija_10de10 "$A/prueba_fija_tras_sync_rollback.json"
    PF_ROLLBACK_OK=$?
    capturar_memavailable sync_rollback_corrupto
    MEM_ROLLBACK_OK=$?
    if [ "$SYNC_ROLLBACK_EXIT" -ne 0 ] &&
       grep -q 'rollback automático' "$A/sync_rollback_corrupto.log" &&
       grep -q 'instalación previa quedó intacta' "$A/sync_rollback_corrupto.log" &&
       [ "$MEM_ROLLBACK_OK" -eq 0 ] &&
       [ "$RED_OFFLINE_RC" -eq 0 ]; then
      SYNC_ROLLBACK_CORRUPTO_RC=0
    fi
    if [ "$FP_ROLLBACK_ANTES_RC" -eq 0 ] &&
       [ "$FP_ROLLBACK_DESPUES_RC" -eq 0 ] &&
       [ "$FP_ROLLBACK_ANTES" = "$FP_ROLLBACK_DESPUES" ] &&
       [ "$PF_ROLLBACK_EXIT" -eq 0 ] && [ "$PF_ROLLBACK_OK" -eq 0 ]; then
      INSTALACION_INTACTA_RC=0
    fi
  fi

  PRESSURE_AVAILABLE=$(grep '^MemAvailable:' "$A/proc_meminfo_bajo_presion.txt" |
    awk '{print int($2/1024)}' | tail -1)
  REPORT_VALUES=$(python3 - "$A/prueba_fija_presion.json" <<'PY'
import json
import sys
try:
    report = json.load(open(sys.argv[1], encoding="utf-8"))
    print(report.get("aprobadas", 0), report.get("total", 0),
          report.get("ram_rss_pico_mb", ""))
except (OSError, ValueError):
    print("0 0 ")
PY
)
  read -r PF_APPROVED PF_TOTAL RSS_PICO_MB <<< "$REPORT_VALUES"
  if [ "$DUMPSYS_RC" -eq 0 ] && [ -s "$A/meminfo_bajo_presion.txt" ] &&
     [ -s "$A/meminfo_termux_bajo_presion.txt" ] &&
     [ "$PF_RC" -eq 0 ] && [ "$GUARD_RC" -eq 0 ] &&
     [ "${PRESSURE_AVAILABLE:-0}" -ge 512 ] &&
     [ "${PRESSURE_AVAILABLE:-999999}" -le 663 ] &&
     [ "$PF_APPROVED" = "$PF_TOTAL" ] && [ "$PF_TOTAL" = 10 ] &&
     [ -n "$RSS_PICO_MB" ] &&
     awk -v rss="$RSS_PICO_MB" 'BEGIN {exit !(rss <= 663)}'; then
    PRESION_RC=0
  fi
  echo "== Resultado contra el techo real del Pixel ==" | tee -a "$RES"
  echo "pixel_ram_total_gb: 5.3" | tee -a "$RES"
  echo "pixel_memavailable_objetivo_mb: 663" | tee -a "$RES"
  echo "memavailable_medida_bajo_presion_mb: ${PRESSURE_AVAILABLE:-no_disponible}" |
    tee -a "$RES"
  echo "dumpsys_meminfo_bajo_presion: $([ "$DUMPSYS_RC" -eq 0 ] && echo capturado || echo fallo)" |
    tee -a "$RES"
  echo "prueba_fija_aprobadas_bajo_presion: ${PF_APPROVED:-0}/${PF_TOTAL:-0}" |
    tee -a "$RES"
  echo "rss_pico_prueba_fija_bajo_presion_mb: ${RSS_PICO_MB:-no_disponible}" |
    tee -a "$RES"
  echo "pixel_techo_resultado: $([ "$PRESION_RC" -eq 0 ] && echo PASS || echo FAIL)" |
    tee -a "$RES"
else
  echo "pixel_techo_resultado: FAIL (no se pudo alcanzar de forma segura ~663 MB libres)" |
    tee -a "$RES"
fi

echo "sync_sin_cambios: $([ "$SYNC_SIN_CAMBIOS_RC" -eq 0 ] && echo PASS || echo FAIL)" |
  tee -a "$RES"
echo "sync_actualizacion: $([ "$SYNC_ACTUALIZACION_RC" -eq 0 ] && echo PASS || echo FAIL)" |
  tee -a "$RES"
echo "sync_rollback_corrupto: $([ "$SYNC_ROLLBACK_CORRUPTO_RC" -eq 0 ] && echo PASS || echo FAIL)" |
  tee -a "$RES"
echo "instalacion_intacta_tras_rollback: $([ "$INSTALACION_INTACTA_RC" -eq 0 ] && echo PASS || echo FAIL)" |
  tee -a "$RES"

liberar_presion
TX_TIMEOUT=30
tx "cat '$PRESS_LOG' 2>/dev/null || true" |
  tr -d '\r' | tee "$A/presion_memoria.log" | tee -a "$RES"
TX_TIMEOUT=60

TX_TIMEOUT=120
tx "cd $D && WAIX_OFFLINE=1 python3 core/waix_core.py estado" \
  > "$A/waix_estado.log" 2>&1
ESTADO_RC=$?
TX_TIMEOUT=60
echo "waix_core_estado_exit: $ESTADO_RC" | tee -a "$RES"
head -c 400 "$A/waix_estado.log" | tr -d '\r' |
  tr '\n' ' ' | tee -a "$RES"
echo | tee -a "$RES"

record_timeout 90 "dumpsys meminfo despues" adb shell dumpsys meminfo \
  > "$A/meminfo_despues.txt" 2>&1 || true
record_timeout 90 "dumpsys meminfo Termux despues" adb shell \
  dumpsys meminfo com.termux > "$A/meminfo_termux_despues.txt" 2>&1 || true
echo "== Memoria despues ==" | tee -a "$RES"
grep -E 'Total RAM|Free RAM|Used RAM|ZRAM' "$A/meminfo_despues.txt" |
  tee -a "$RES" || true
for f in meminfo_termux_antes meminfo_termux_clonado meminfo_termux_despues; do
  echo "$f: $(grep -E 'TOTAL PSS|TOTAL:' "$A/$f.txt" 2>/dev/null |
    head -2 | tr -s ' ' | tr '\n' ' ' | tr -d '\r')" | tee -a "$RES"
done
record_timeout 30 "meminfo del emulador despues" adb shell cat /proc/meminfo |
  grep -E 'MemTotal|MemAvailable' | tee -a "$RES"
record_timeout 30 "ps Termux y Python" adb shell \
  "ps -A -o PID,RSS,NAME | grep -Ei 'termux|python' " |
  tr -d '\r' | tee "$A/procesos_termux.txt" | tee -a "$RES" || true

python3 - "$A" <<'PY' | tee -a "$RES"
import os
import re
import sys

artifact_dir = sys.argv[1]
free_kb = 663 * 1024
meminfo_path = os.path.join(artifact_dir, "meminfo_termux_despues.txt")
try:
    with open(meminfo_path, encoding="utf-8", errors="replace") as source:
        meminfo = source.read()
except OSError:
    meminfo = ""
pss_values = re.findall(r"TOTAL PSS:\s*([\d,]+)", meminfo)
pss_kb = int(pss_values[-1].replace(",", "")) if pss_values else None

rss_kb = 0
rss_processes = 0
try:
    with open(os.path.join(artifact_dir, "procesos_termux.txt"),
              encoding="utf-8", errors="replace") as source:
        for line in source:
            columns = line.split()
            if len(columns) >= 3 and columns[1].isdigit():
                rss_kb += int(columns[1])
                rss_processes += 1
except OSError:
    pass

print("== Control de memoria después de la prueba (sin presión) ==")
print("Pixel real de FitoGF: 5,3 GB totales; ~663 MB libres reales; 4,6 GB ocupados.")
print(f"RAM asignada al emulador: {os.environ.get('EMU_RAM') or 'desconocida'}.")
if pss_kb is None:
    print("PSS de com.termux en reposo (dumpsys meminfo): no disponible.")
else:
    pss_mb = pss_kb / 1024
    print(f"PSS de com.termux en reposo: {pss_kb} kB ({pss_mb:.1f} MB); "
          f"referencia Pixel libre: {free_kb // 1024} MB.")
if rss_processes:
    rss_mb = rss_kb / 1024
    print(f"RSS agregado Termux/Python en reposo: {rss_kb} kB ({rss_mb:.1f} MB).")
else:
    print("RSS agregado Termux/Python en reposo: no disponible.")
print("La medición de aceptación se hace en presion_memoria.log y meminfo_bajo_presion.txt.")
PY

echo "tiempo_total_job_hasta_fin_s: $(( $(date +%s) - $(cat "$RUNNER_TEMP/t_inicio" 2>/dev/null || date +%s) ))" |
  tee -a "$RES"
if [ "$CLON_RC" -ne 0 ] || [ "$PULL_RC" -ne 0 ] || [ "$SHA_RC" -ne 0 ] ||
   [ "$PF_RC" -ne 0 ] || [ "$PRESION_RC" -ne 0 ] || [ "$LIBERACION_RC" -ne 0 ] ||
   [ "$GUARD_RC" -ne 0 ] || [ "$APT_UPDATE_RC" -ne 0 ] ||
   [ "$APT_INSTALL_RC" -ne 0 ] || [ "$FIXTURE_RC" -ne 0 ] ||
   [ "$RED_OFFLINE_RC" -ne 0 ] ||
   [ "$SYNC_SIN_CAMBIOS_RC" -ne 0 ] ||
   [ "$SYNC_ACTUALIZACION_RC" -ne 0 ] ||
   [ "$SYNC_ROLLBACK_CORRUPTO_RC" -ne 0 ] ||
   [ "$INSTALACION_INTACTA_RC" -ne 0 ]; then
  exit 1
fi
