#!/data/data/com.termux/files/usr/bin/bash
# pedir_permiso.sh <tipo> "<motivo>" [paquete]  (07/12 FitoGF: cartel que lleva al ajuste)
# tipos: archivos | bateria | superponer | microfono | camara | app
tipo="${1:-app}"; motivo="${2:-Waix necesita un permiso}"; pkg="${3:-com.termux}"
case "$tipo" in
  archivos)   accion="android.settings.MANAGE_APP_ALL_FILES_ACCESS_PERMISSION";;
  bateria)    accion="android.settings.REQUEST_IGNORE_BATTERY_OPTIMIZATIONS";;
  superponer) accion="android.settings.action.MANAGE_OVERLAY_PERMISSION";;
  *)          accion="android.settings.APPLICATION_DETAILS_SETTINGS";;
esac
marca=~/.waix/permiso_${tipo}_${pkg}.ultimo
ahora=$(date +%s); prev=$(cat "$marca" 2>/dev/null || echo 0)
if [ $((ahora - prev)) -lt 21600 ] && [ -z "$FORZAR" ]; then echo "ya pedido hace menos de 6 h"; exit 0; fi
echo "$ahora" > "$marca"
python3 - "$motivo" "$accion" "$pkg" <<'EOF'
import json,os,sys,time
f=os.path.expanduser("~/.waix/notify.jsonl")
with open(f,"a",encoding="utf-8") as h:
    h.write(json.dumps({"t":time.time(),"tipo":"permiso","texto":sys.argv[1],"accion":sys.argv[2],"paquete":sys.argv[3]},ensure_ascii=False)+"\n")
EOF
echo "$(date -Iseconds) $tipo $pkg $motivo" >> ~/.waix/permisos_pedidos.log
echo pedido
