#!/usr/bin/env bash
set -euo pipefail

# Valores inyectables por la puerta Cloudflare (/clonar) o variables de entorno
PUERTA="${WAIX_PUERTA_DEFAULT:-https://waix-dios.waxfitogf.workers.dev}"
PERFIL="${WAIX_PERFIL_DEFAULT:-}"
DESTINO="${WAIX_DESTINO_DEFAULT:-./waix-local}"
MANIFEST_LOCAL=""
FORZAR_RAW=0
RAW_BASE="https://raw.githubusercontent.com/FitoGF/waix/master/waix-dios"

uso() {
  cat <<'EOF'
Uso: clonar.sh [opciones]
  --perfil <nombre>          telefono-6gb | pc-cpu | pc-gpu | nube (si se omite, autodetecta)
  --destino <directorio>     Carpeta destino (por defecto: ./waix-local)
  --puerta <url>             URL base del Worker de Waix Dios
  --manifest-local <ruta>    Usar un archivo manifest JSON local (pruebas / espejo)
  --forzar-raw               Usar GitHub raw directamente sin pasar por el Worker
  -h, --help                 Mostrar esta ayuda
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --perfil) PERFIL="${2:-}"; shift 2 ;;
    --destino) DESTINO="${2:-}"; shift 2 ;;
    --puerta) PUERTA="${2:-}"; shift 2 ;;
    --manifest-local) MANIFEST_LOCAL="${2:-}"; shift 2 ;;
    --forzar-raw) FORZAR_RAW=1; shift ;;
    -h|--help) uso; exit 0 ;;
    *) echo "Opción desconocida: $1" >&2; uso >&2; exit 2 ;;
  esac
done

command -v python3 >/dev/null 2>&1 || { echo "Error: se requiere python3." >&2; exit 1; }
command -v curl >/dev/null 2>&1 || { echo "Error: se requiere curl." >&2; exit 1; }

detectar_hardware() {
  local os_val="linux"
  local ram_gb=8
  local gpu_gb=0

  if [[ -n "${PREFIX:-}" && "${PREFIX}" == *"com.termux"* ]] || [[ -d "/system/app" ]]; then
    os_val="android"
  else
    case "$(uname -s | tr '[:upper:]' '[:lower:]')" in
      darwin*) os_val="macos" ;;
      mingw*|msys*|cygwin*) os_val="windows" ;;
      *) os_val="linux" ;;
    esac
  fi

  if [[ -r /proc/meminfo ]]; then
    local mem_kb
    mem_kb="$(awk '/^MemTotal:/ {print $2}' /proc/meminfo 2>/dev/null || echo 8388608)"
    ram_gb="$(( (mem_kb + 524288) / 1048576 ))"
  fi

  if command -v nvidia-smi >/dev/null 2>&1; then
    local vram_mb
    vram_mb="$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits 2>/dev/null | head -n1 | tr -dc '0-9' || echo 0)"
    if [[ -n "$vram_mb" && "$vram_mb" -gt 0 ]]; then
      gpu_gb="$(( (vram_mb + 512) / 1024 ))"
    fi
  fi

  echo "${os_val} ${ram_gb} ${gpu_gb}"
}

mkdir -p "$DESTINO"
DESTINO="$(cd "$DESTINO" && pwd)"
STAGING="${DESTINO}/.staging.$$"
BACKUP_DIR=""
SWAP_HECHO=0
SYNC_REEMPLAZADO=0

limpiar_y_revertir() {
  local codigo=$?
  if [[ $codigo -ne 0 ]]; then
    echo "[Waix Dios] Fallo detectado (código $codigo). Ejecutando rollback automático..." >&2
    if [[ $SWAP_HECHO -eq 1 && -n "$BACKUP_DIR" && -d "$BACKUP_DIR" ]]; then
      local rollback_rc=0
      local -a elementos=(core profiles perfil_activo.json manifest_instalado.json)
      if [[ $SYNC_REEMPLAZADO -eq 1 ]]; then
        elementos+=(sync.sh)
      fi
      for item in "${elementos[@]}"; do
        rm -rf "${DESTINO}/${item}" || rollback_rc=1
        if [[ -e "${BACKUP_DIR}/${item}" || -L "${BACKUP_DIR}/${item}" ]]; then
          cp -a "${BACKUP_DIR}/${item}" "${DESTINO}/${item}" || rollback_rc=1
        fi
      done
      if [[ $rollback_rc -eq 0 ]]; then
        echo "[Waix Dios] Rollback completado desde ${BACKUP_DIR}. La instalación previa y datos_locales quedaron intactos." >&2
      else
        echo "[Waix Dios] ERROR: el rollback no pudo restaurar todos los archivos desde ${BACKUP_DIR}." >&2
      fi
    elif [[ $SWAP_HECHO -eq 0 ]]; then
      echo "[Waix Dios] La instalación previa quedó intacta; el intercambio no había comenzado." >&2
    fi
  fi
  if [[ $codigo -ne 0 && $SWAP_HECHO -eq 0 && -n "$BACKUP_DIR" ]]; then
    rm -rf "$BACKUP_DIR"
  fi
  rm -rf "$STAGING"
  exit $codigo
}
trap limpiar_y_revertir EXIT

mkdir -p "$STAGING/core" "$STAGING/profiles"
MANIFEST_TMP="${STAGING}/manifest_descargado.json"

read -r OS_DET RAM_DET GPU_DET <<< "$(detectar_hardware)"

if [[ -n "$MANIFEST_LOCAL" ]]; then
  cp "$MANIFEST_LOCAL" "$MANIFEST_TMP"
elif [[ $FORZAR_RAW -eq 0 ]]; then
  local_url=""
  if [[ -n "$PERFIL" ]]; then
    local_url="${PUERTA%/}/api/manifiesto?perfil=${PERFIL}"
  else
    local_url="${PUERTA%/}/api/manifiesto?ram_gb=${RAM_DET}&os=${OS_DET}&gpu_gb=${GPU_DET}"
  fi
  echo "[Waix Dios] Consultando puerta: ${local_url}"
  if ! curl -fsSL --connect-timeout 10 --max-time 25 "$local_url" -o "$MANIFEST_TMP"; then
    echo "[Waix Dios] Puerta no disponible; usando respaldo directo en GitHub raw..." >&2
    curl -fsSL --connect-timeout 10 --max-time 25 "${RAW_BASE}/manifest.json" -o "$MANIFEST_TMP"
  fi
else
  echo "[Waix Dios] Descargando manifiesto desde GitHub raw..."
  curl -fsSL --connect-timeout 10 --max-time 25 "${RAW_BASE}/manifest.json" -o "$MANIFEST_TMP"
fi

if [[ -z "$MANIFEST_LOCAL" ]] && python3 - "$MANIFEST_TMP" "$PERFIL" "$OS_DET" "$RAM_DET" <<'PY'
import json, sys

with open(sys.argv[1], encoding="utf-8") as source:
    manifest = json.load(source)
perfil = manifest.get("perfil_seleccionado") or sys.argv[2]
if not perfil:
    perfil = "telefono-6gb" if sys.argv[3] in ("android", "termux") or 0 < int(sys.argv[4]) <= 6 else "otro"
archivos = manifest.get("archivos") or manifest.get("core") or []
sys.exit(0 if perfil == "telefono-6gb" and not any(
    item.get("ruta") == "core/memoria_guardarrail.py" for item in archivos) else 1)
PY
then
  echo "[Waix Dios] El manifiesto de teléfono no incluye el guardarraíl; consultando el repositorio principal FitoGF/waix." >&2
  if [[ -z "$PERFIL" ]]; then
    PERFIL="$(python3 - "$MANIFEST_TMP" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as source:
    print(json.load(source).get("perfil_seleccionado") or "")
PY
)"
  fi
  curl -fsSL --connect-timeout 10 --max-time 25 \
    "${RAW_BASE}/manifest.json" -o "$MANIFEST_TMP"
fi

# Extraer perfil y lista de archivos (soporta tanto manifiesto filtrado del Worker como manifest.json completo)
LISTA_ARCHIVOS="${STAGING}/archivos.tsv"
PERFIL_FINAL="$(python3 - "$MANIFEST_TMP" "$PERFIL" "$OS_DET" "$RAM_DET" "$GPU_DET" "$RAW_BASE" "$LISTA_ARCHIVOS" <<'PY'
import json, sys

m_path, perfil_arg, os_det, ram_det, gpu_det, raw_base, out_tsv = sys.argv[1:8]
ram_gb = int(ram_det)
gpu_gb = int(gpu_det)

with open(m_path, "r", encoding="utf-8") as fh:
    m = json.load(fh)

archivos = []
if "archivos" in m and isinstance(m["archivos"], list):
    perfil = m.get("perfil_seleccionado") or perfil_arg or "pc-cpu"
    archivos = m["archivos"]
else:
    perfil = perfil_arg
    if not perfil:
        if os_det in ("android", "termux") or (ram_gb > 0 and ram_gb <= 6):
            perfil = "telefono-6gb"
        elif gpu_gb >= 8 and ram_gb >= 12:
            perfil = "pc-gpu"
        else:
            perfil = "pc-cpu"
    archivos.extend(m.get("core", []))
    perfiles = m.get("perfiles", {})
    if perfil not in perfiles:
        sys.stderr.write(f"Perfil inválido: {perfil}\n")
        sys.exit(2)
    archivos.append(perfiles[perfil])
    archivos.extend(m.get("scripts", []))

base_url = m.get("base_raw_url") or raw_base
with open(out_tsv, "w", encoding="utf-8") as out:
    for item in archivos:
        if not isinstance(item, dict):
            raise SystemExit("Entrada de archivo inválida en el manifiesto")
        ruta = item.get("ruta")
        sha = item.get("sha256")
        if (not isinstance(ruta, str) or not ruta or "\t" in ruta or "\n" in ruta
                or ruta.startswith("/") or "\\" in ruta
                or any(part in ("", ".", "..") for part in ruta.split("/"))):
            raise SystemExit(f"Ruta de archivo inválida en el manifiesto: {ruta!r}")
        if (not isinstance(sha, str) or len(sha) != 64
                or any(c not in "0123456789abcdef" for c in sha)):
            raise SystemExit(f"SHA-256 inválido en el manifiesto para {ruta}")
        url = item.get("url") or f"{base_url.rstrip('/')}/{ruta}"
        if not isinstance(url, str) or "\t" in url or "\n" in url:
            raise SystemExit(f"URL inválida en el manifiesto para {ruta}")
        out.write(f"{ruta}\t{sha}\t{url}\n")

print(perfil)
PY
)"

echo "[Waix Dios] Perfil seleccionado: ${PERFIL_FINAL}"
echo "[Waix Dios] Descargando núcleo y perfil en carpeta temporal..."

while IFS=$'\t' read -r ruta sha_esperado url; do
  [[ -z "$ruta" ]] && continue
  destino_archivo="${STAGING}/${ruta}"
  mkdir -p "$(dirname "$destino_archivo")"
  curl -fsSL --connect-timeout 10 --max-time 30 "$url" -o "$destino_archivo"
done < "$LISTA_ARCHIVOS"

echo "[Waix Dios] Verificando hashes SHA-256..."
python3 - "$STAGING" "$LISTA_ARCHIVOS" <<'PY'
import hashlib, sys
from pathlib import Path

staging = Path(sys.argv[1])
tsv = Path(sys.argv[2])
verificados = 0

for linea in tsv.read_text(encoding="utf-8").splitlines():
    if not linea.strip():
        continue
    ruta, sha_esperado, _ = linea.split("	")
    f = staging / ruta
    if not f.exists():
        sys.stderr.write(f"Falta archivo descargado: {ruta}\n")
        sys.exit(3)
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    if h != sha_esperado:
        sys.stderr.write(f"SHA-256 inválido en {ruta}: esperado={sha_esperado} real={h}\n")
        sys.exit(4)
    verificados += 1

print(f"[Waix Dios] SHA-256 verificado en {verificados}/{verificados} archivos.")
PY

cp "${STAGING}/profiles/${PERFIL_FINAL}.json" "${STAGING}/perfil_activo.json"
cp "$MANIFEST_TMP" "${STAGING}/manifest_instalado.json"

if [[ ! -f "${STAGING}/sync.sh" && -z "$MANIFEST_LOCAL" ]]; then
  curl -fsSL --connect-timeout 8 --max-time 15 \
    "${RAW_BASE}/sync.sh" -o "${STAGING}/sync.sh" 2>/dev/null &&
    chmod +x "${STAGING}/sync.sh" || true
fi

if [[ -f "${STAGING}/sync.sh" ]]; then
  chmod +x "${STAGING}/sync.sh"
  SYNC_REEMPLAZADO=1
fi

echo "[Waix Dios] Ejecutando prueba fija offline en staging..."
if [[ "$PERFIL_FINAL" == "telefono-6gb" ]]; then
  if [[ ! -f "${STAGING}/core/memoria_guardarrail.py" ]]; then
    echo "[Waix Dios] Error: el manifiesto no incluye el guardarraíl de memoria; no se inicia la prueba del teléfono." >&2
    exit 1
  fi
  python3 "${STAGING}/core/memoria_guardarrail.py" \
    --perfil "${STAGING}/profiles/${PERFIL_FINAL}.json"
fi
WAIX_OFFLINE=1 python3 "${STAGING}/core/prueba_fija.py"

# Respaldar instalación previa si existe (NUNCA tocar datos_locales/)
TS_BAK="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="${DESTINO}/.bak.${TS_BAK}.$$"
mkdir -p "$BACKUP_DIR"
elementos=(core profiles perfil_activo.json manifest_instalado.json)
if [[ $SYNC_REEMPLAZADO -eq 1 ]]; then
  elementos+=(sync.sh)
fi
for item in "${elementos[@]}"; do
  if [[ -e "${DESTINO}/${item}" || -L "${DESTINO}/${item}" ]]; then
    cp -a "${DESTINO}/${item}" "${BACKUP_DIR}/${item}"
  fi
done
echo "[Waix Dios] Respaldo previo guardado en ${BACKUP_DIR} (datos_locales intacto)."

SWAP_HECHO=1
for item in "${elementos[@]}"; do
  rm -rf "${DESTINO}/${item}"
done
mv "${STAGING}/core" "${DESTINO}/core"
mv "${STAGING}/profiles" "${DESTINO}/profiles"
mv "${STAGING}/perfil_activo.json" "${DESTINO}/perfil_activo.json"
mv "${STAGING}/manifest_instalado.json" "${DESTINO}/manifest_instalado.json"
if [[ $SYNC_REEMPLAZADO -eq 1 ]]; then
  mv "${STAGING}/sync.sh" "${DESTINO}/sync.sh"
fi

echo "[Waix Dios] Validando instalación final offline..."
WAIX_OFFLINE=1 python3 "${DESTINO}/core/prueba_fija.py"

echo "[Waix Dios] Clon listo en: ${DESTINO} (perfil: ${PERFIL_FINAL})."
echo "[Waix Dios] Ejecute: python3 "${DESTINO}/core/waix_core.py" estado"
