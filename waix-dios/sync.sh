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
trap 'rm -f "$TMP_MAN"' EXIT

if [[ -n "$MANIFEST_LOCAL" ]]; then
  cp "$MANIFEST_LOCAL" "$TMP_MAN"
else
  if ! curl -fsSL --connect-timeout 10 --max-time 25 "${PUERTA%/}/api/manifiesto?perfil=${PERFIL}" -o "$TMP_MAN"; then
    curl -fsSL --connect-timeout 10 --max-time 25 "${RAW_BASE}/manifest.json" -o "$TMP_MAN"
  fi
fi

VER_REMOTA="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("version",""))' "$TMP_MAN")"
VER_LOCAL=""
if [[ -f "${DESTINO}/manifest_instalado.json" ]]; then
  VER_LOCAL="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("version",""))' "${DESTINO}/manifest_instalado.json" 2>/dev/null || true)"
fi

if [[ $FORZAR -eq 0 && -n "$VER_LOCAL" && "$VER_LOCAL" == "$VER_REMOTA" ]]; then
  echo "[Waix Dios sync] Ya está al día (versión ${VER_LOCAL}, perfil ${PERFIL})."
  exit 0
fi

echo "[Waix Dios sync] Actualizando de '${VER_LOCAL:-ninguna}' a '${VER_REMOTA}' (perfil ${PERFIL}, memoria local protegida)..."

CLONAR_TMP="$(mktemp)"
trap 'rm -f "$TMP_MAN" "$CLONAR_TMP"' EXIT
if ! curl -fsSL --connect-timeout 10 --max-time 25 "${RAW_BASE}/clonar.sh" -o "$CLONAR_TMP"; then
  echo "[Waix Dios sync] Error descargando clonar.sh." >&2
  exit 1
fi

ARGS=(--perfil "$PERFIL" --destino "$DESTINO" --puerta "$PUERTA")
if [[ -n "$MANIFEST_LOCAL" ]]; then
  ARGS+=(--manifest-local "$MANIFEST_LOCAL")
fi
bash "$CLONAR_TMP" "${ARGS[@]}"
