#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DESTINO="$SCRIPT_DIR"
PUERTA="${WAIX_PUERTA_DEFAULT:-https://waix-dios.waxfitogf.workers.dev}"
PERFIL=""
FORZAR=0
MANIFEST_LOCAL=""
RAW_BASE="https://raw.githubusercontent.com/FitoGF/waix/master/waix-dios"

uso() {
  cat <<'EOF'
Uso: sync.sh [opciones]
  --destino <directorio>     Carpeta de la instalación local (por defecto: carpeta del script)
  --puerta <url>             URL del Worker de Waix Dios
  --perfil <nombre>          Perfil a sincronizar (por defecto: el de perfil_activo.json)
  --manifest-local <ruta>    Manifiesto JSON local (pruebas / espejo)
  --forzar                   Sincronizar aunque coincida la versión
  -h, --help                 Mostrar ayuda
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --destino) DESTINO="${2:-}"; shift 2 ;;
    --puerta) PUERTA="${2:-}"; shift 2 ;;
    --perfil) PERFIL="${2:-}"; shift 2 ;;
    --manifest-local) MANIFEST_LOCAL="${2:-}"; shift 2 ;;
    --forzar) FORZAR=1; shift ;;
    -h|--help) uso; exit 0 ;;
    *) echo "Opción desconocida: $1" >&2; uso >&2; exit 2 ;;
  esac
done

DESTINO="$(cd "$DESTINO" && pwd)"

if [[ -z "$PERFIL" && -f "${DESTINO}/perfil_activo.json" ]]; then
  PERFIL="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["id"])' "${DESTINO}/perfil_activo.json")"
fi
PERFIL="${PERFIL:-pc-cpu}"

TMP_MAN="$(mktemp)"
CLONAR_TMP=""
limpiar_temporales() {
  rm -f "$TMP_MAN"
  if [[ -n "$CLONAR_TMP" ]]; then
    rm -f "$CLONAR_TMP"
  fi
}
trap limpiar_temporales EXIT

if [[ -n "$MANIFEST_LOCAL" ]]; then
  if ! cp "$MANIFEST_LOCAL" "$TMP_MAN"; then
    echo "[Waix Dios sync] Error leyendo el manifiesto local." >&2
    exit 1
  fi
else
  if ! curl -fsSL --connect-timeout 10 --max-time 25 "${PUERTA%/}/api/manifiesto?perfil=${PERFIL}" -o "$TMP_MAN"; then
    if ! curl -fsSL --connect-timeout 10 --max-time 25 "${RAW_BASE}/manifest.json" -o "$TMP_MAN"; then
      echo "[Waix Dios sync] Error descargando el manifiesto desde la puerta y FitoGF/waix." >&2
      exit 1
    fi
  fi
fi

if ! VER_REMOTA="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8")).get("version",""))' "$TMP_MAN")"; then
  echo "[Waix Dios sync] Error: el manifiesto no es JSON válido." >&2
  exit 1
fi
if [[ -z "$VER_REMOTA" ]]; then
  echo "[Waix Dios sync] Error: el manifiesto no incluye una versión." >&2
  exit 1
fi
if [[ "$PERFIL" == "telefono-6gb" ]] &&
  ! python3 - "$TMP_MAN" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as source:
    manifest = json.load(source)
entries = manifest.get("archivos") or manifest.get("core") or []
sys.exit(0 if any(
    isinstance(item, dict) and item.get("ruta") == "core/memoria_guardarrail.py"
    for item in entries
) else 1)
PY
then
  if [[ -n "$MANIFEST_LOCAL" ]]; then
    echo "[Waix Dios sync] Error: el manifiesto local del perfil teléfono no incluye el guardarraíl." >&2
    exit 1
  fi
  echo "[Waix Dios sync] El manifiesto de teléfono no incluye el guardarraíl; usando manifest.json de FitoGF/waix." >&2
  if ! curl -fsSL --connect-timeout 10 --max-time 25 \
    "${RAW_BASE}/manifest.json" -o "$TMP_MAN"; then
    echo "[Waix Dios sync] Error descargando el manifiesto de respaldo desde FitoGF/waix." >&2
    exit 1
  fi
  if ! VER_REMOTA="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8")).get("version",""))' "$TMP_MAN")" ||
    [[ -z "$VER_REMOTA" ]]; then
    echo "[Waix Dios sync] Error: el manifiesto de respaldo no contiene una versión válida." >&2
    exit 1
  fi
fi
VER_LOCAL=""
if [[ -f "${DESTINO}/manifest_instalado.json" ]]; then
  VER_LOCAL="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8")).get("version",""))' "${DESTINO}/manifest_instalado.json" 2>/dev/null || true)"
fi

if [[ $FORZAR -eq 0 && -n "$VER_LOCAL" && "$VER_LOCAL" == "$VER_REMOTA" ]]; then
  echo "[Waix Dios sync] Ya está al día (versión ${VER_LOCAL}, perfil ${PERFIL})."
  exit 0
fi

if [[ "$PERFIL" == "telefono-6gb" ]]; then
  PERFIL_ACTIVO="${DESTINO}/perfil_activo.json"
  GUARDARRAIL="${DESTINO}/core/memoria_guardarrail.py"
  if [[ ! -f "$PERFIL_ACTIVO" || ! -f "$GUARDARRAIL" ]]; then
    echo "[Waix Dios sync] AVISO: no se pudo ejecutar el guardarraíl del perfil teléfono; actualización cancelada sin modificar la instalación." >&2
    exit 1
  fi
  echo "[Waix Dios sync] Comprobando memoria antes de actualizar el perfil teléfono..."
  if ! python3 "$GUARDARRAIL" --perfil "$PERFIL_ACTIVO"; then
    echo "[Waix Dios sync] AVISO: actualización cancelada por el guardarraíl; no se modificó ningún archivo ni se terminó ningún proceso." >&2
    exit 1
  fi
fi

echo "[Waix Dios sync] Actualizando de '${VER_LOCAL:-ninguna}' a '${VER_REMOTA}' (perfil ${PERFIL}, memoria local protegida)..."

CLONAR_TMP="$(mktemp)"
if [[ -f "${SCRIPT_DIR}/clonar.sh" ]]; then
  if ! cp "${SCRIPT_DIR}/clonar.sh" "$CLONAR_TMP"; then
    echo "[Waix Dios sync] Error preparando clonar.sh del checkout." >&2
    exit 1
  fi
else
  if ! curl -fsSL --connect-timeout 10 --max-time 25 "${RAW_BASE}/clonar.sh" -o "$CLONAR_TMP"; then
    echo "[Waix Dios sync] Error descargando clonar.sh desde FitoGF/waix; la instalación no se modificó." >&2
    exit 1
  fi
fi

if ! python3 - "$TMP_MAN" "$CLONAR_TMP" <<'PY'
import hashlib
import json
import sys

manifest_path, clonar_path = sys.argv[1:]
with open(manifest_path, encoding="utf-8") as source:
    manifest = json.load(source)
entries = []
for key in ("archivos", "core", "scripts"):
    value = manifest.get(key, [])
    if isinstance(value, list):
        entries.extend(value)
profiles = manifest.get("perfiles", {})
if isinstance(profiles, dict):
    entries.extend(profiles.values())

expected = next(
   (item.get("sha256") for item in entries
    if isinstance(item, dict) and item.get("ruta") == "clonar.sh"),
   None,
)
if expected is None:
    print("[Waix Dios sync] El manifiesto no publica hash de clonar.sh; no es posible verificar ese auxiliar.", file=sys.stderr)
else:
    with open(clonar_path, "rb") as source:
        actual = hashlib.sha256(source.read()).hexdigest()
    if actual != expected:
        print(
            f"[Waix Dios sync] SHA-256 inválido en clonar.sh: "
            f"esperado={expected} real={actual}. No se modificó la instalación.",
            file=sys.stderr,
        )
        sys.exit(1)
    print("[Waix Dios sync] SHA-256 de clonar.sh verificado.")
PY
then
  exit 1
fi

ARGS=(--perfil "$PERFIL" --destino "$DESTINO" --puerta "$PUERTA")
ARGS+=(--manifest-local "$TMP_MAN")
bash "$CLONAR_TMP" "${ARGS[@]}"
