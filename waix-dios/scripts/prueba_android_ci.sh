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
  record_timeout 60 "adb push comando Termux ${NTX}" adb push "$f" \
    "/data/local/tmp/tx_${NTX}.sh" > /dev/null || return $?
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

echo "== prueba_fija.py dentro de Termux sin internet ==" | tee -a "$RES"
T_PF=$(date +%s%3N)
TX_TIMEOUT=300
tx "cd $D && WAIX_OFFLINE=1 python3 core/prueba_fija.py" \
  > "$A/prueba_fija.log" 2>&1
PF_RC=$?
TX_TIMEOUT=60
T_PF2=$(date +%s%3N)
tr -d '\r' < "$A/prueba_fija.log" | tee -a "$RES"
echo "prueba_fija_exit: $PF_RC (duracion_total_incl_adb $(( T_PF2 - T_PF )) ms)" |
  tee -a "$RES"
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

print("== Comparación con el Pixel real ==")
print("Pixel real de FitoGF: 5,3 GB totales; ~663 MB libres reales; 4,6 GB ocupados.")
print(f"RAM asignada al emulador: {os.environ.get('EMU_RAM') or 'desconocida'}.")
if pss_kb is None:
    print("PSS de com.termux (dumpsys meminfo): no disponible; no se puede determinar si cabe.")
else:
    pss_mb = pss_kb / 1024
    print(f"PSS de com.termux: {pss_kb} kB ({pss_mb:.1f} MB) frente a ~663 MB libres: "
          f"{'cabe' if pss_kb <= free_kb else 'no cabe'}.")
if rss_processes:
    rss_mb = rss_kb / 1024
    print(f"RSS agregado de procesos Termux/Python (ps): {rss_kb} kB ({rss_mb:.1f} MB) "
          f"frente a ~663 MB libres: {'cabe' if rss_kb <= free_kb else 'no cabe'}.")
else:
    print("RSS de procesos Termux/Python (ps): no disponible; no se puede determinar si cabe.")
print("El emulador vacío con 6 GB totales no representa la memoria libre real del Pixel.")
PY

echo "tiempo_total_job_hasta_fin_s: $(( $(date +%s) - $(cat "$RUNNER_TEMP/t_inicio" 2>/dev/null || date +%s) ))" |
  tee -a "$RES"
if [ "$CLON_RC" -ne 0 ] || [ "$PULL_RC" -ne 0 ] || [ "$SHA_RC" -ne 0 ] ||
   [ "$PF_RC" -ne 0 ] || [ "$APT_UPDATE_RC" -ne 0 ] ||
   [ "$APT_INSTALL_RC" -ne 0 ]; then
  exit 1
fi
