#!/data/data/com.termux/files/usr/bin/bash
# 05/12 GROK (OK FitoGF 13:39): reconecta solo la depuración inalámbrica si se cayó.
# Un solo lugar para esta lógica: adb_local.sh (titiritero, telefono.py, waix-api) llama a este script.
# adb mdns services no funciona en Termux (unknown host service); se busca el puerto con nmap o el último que sirvió.
# Salida estándar: solo el serial (127.0.0.1:PUERTO) si hay 'device'. Registro en ~/waix/work/adb_reconectar.log.

set -u
W="$HOME/waix/work"
mkdir -p "$W" "$HOME/.waix"
LOCK="$W/adb_reconectar.lock"
LOG="$W/adb_reconectar.log"
PUERTO_F="$HOME/.waix/adb_puerto"
TCPIP_OK="$HOME/.waix/adb_tcpip_ok"
AVISO_TS="$W/adb_aviso.ts"
ADB="${ADB:-adb}"

log() { echo "$(date '+[%F %T]') $*" >> "$LOG"; }

serial_vivo() {
  "$ADB" devices 2>/dev/null | awk '/^127\.0\.0\.1:[0-9]+[[:space:]]+device([[:space:]]|$)/{print $1; exit}'
}

hay_unauthorized() {
  "$ADB" devices 2>/dev/null | awk '/^127\.0\.0\.1:[0-9]+[[:space:]]+unauthorized/{print $1; exit}'
}

limpiar_offline() {
  local o
  for o in $("$ADB" devices 2>/dev/null | awk '/^127\.0\.0\.1:[0-9]+[[:space:]]+offline/{print $1}'); do
    [ -n "$o" ] && "$ADB" disconnect "$o" >/dev/null 2>&1
    log "desconecté offline $o"
  done
}

guardar_puerto() {
  local s="$1" p
  p="${s##*:}"
  [ -n "$p" ] && printf '%s\n' "$p" > "$PUERTO_F"
}

# Intenta conectar a 127.0.0.1:PUERTO. Imprime el serial si queda 'device'.
# Código: 0 ok, 2 hay que volver a vincular (unauthorized / failed to authenticate), 1 otro fallo.
probar_puerto() {
  local p="$1" out s
  [ -n "$p" ] && [ "$p" -gt 0 ] 2>/dev/null || return 1
  out=$(timeout 6 "$ADB" connect "127.0.0.1:$p" 2>&1) || true
  case "$out" in
    *unauthorized*|*failed\ to\ authenticate*|*failed\ to\ auth*) log "puerto $p pide vínculo de nuevo: $out"; return 2 ;;
  esac
  s=$(serial_vivo)
  if [ "$s" = "127.0.0.1:$p" ]; then
    echo "$s"
    return 0
  fi
  # a veces el serial queda en otro puerto (poco frecuente)
  if [ -n "$s" ]; then
    echo "$s"
    return 0
  fi
  if [ -n "$(hay_unauthorized)" ]; then
    log "devices unauthorized tras connect $p"
    return 2
  fi
  "$ADB" disconnect "127.0.0.1:$p" >/dev/null 2>&1
  return 1
}

avisar_vincular() {
  local ahora ultimo
  ahora=$(date +%s)
  ultimo=0
  [ -f "$AVISO_TS" ] && ultimo=$(cat "$AVISO_TS" 2>/dev/null || echo 0)
  if [ $((ahora - ultimo)) -lt 21600 ]; then
    log "sin aviso: el anterior fue hace $((ahora - ultimo)) s"
    return 0
  fi
  printf '%s\n' "$ahora" > "$AVISO_TS"
  local msg="Se cortó el vínculo de la depuración inalámbrica y no pude reconectarme solo. Abra Ajustes > Opciones para desarrolladores > Depuración inalámbrica > Vincular dispositivo con código de vinculación, y déjelo un momento. Cuando vuelva a haber vínculo, me reconecto solo."
  # Notificación propia de Waix (aparece en la app y, si está configurado, en el aviso push)
  python "$HOME/waix/bin/notify.py" "$msg" alerta >/dev/null 2>&1 || true
  termux-notification --id 8711 --title "Waix: hace falta volver a vincular" \
    --content "$msg" --priority high --led-color FF8800 >/dev/null 2>&1 || true
  log "avisé a FitoGF: hace falta vincular de nuevo"
}

# Desafío futuro (anotado): leer el código y el puerto de vinculación de la pantalla y hacer adb pair solo.
# uiautomator y dumpsys window no funcionan desde Termux sin una sesión adb ya abierta
# (permiso denegado). Sin esa sesión no hay forma propia de leer la pantalla hoy.
intentar_leer_vinculo() { return 1; }

escanear_nmap() {
  local p s rc=1
  # Tope ~40 s. mdns no sirve en Termux.
  log "escaneo nmap 30000-49999 (tope 40 s)"
  for p in $(timeout 40 nmap -p 30000-49999 --open -T4 --max-retries 1 --min-rate 400 --host-timeout 35s -oG - 127.0.0.1 2>/dev/null \
      | tr ',' '\n' | grep -oE '[0-9]+/open' | cut -d/ -f1); do
    s=$(probar_puerto "$p") && { echo "$s"; return 0; }
    rc=$?
    [ "$rc" = 2 ] && return 2
  done
  return 1
}

# Si ya hay conexión y en un arranque anterior tcpip 5555 funcionó, no hace falta relanzarlo.
# No se ejecuta adb tcpip aquí: se evalúa aparte; solo se usa 5555 si ya quedó habilitado.
reconectar() {
  local s p rc out
  s=$(serial_vivo)
  if [ -n "$s" ]; then
    limpiar_offline
    # 05/12: adb tcpip 5555 deja un puerto fijo hasta el próximo reinicio.
    # En este Pixel funciona: el puerto TLS aleatorio queda offline y 127.0.0.1:5555 responde.
    # Si ya estamos en 5555, no se relanza. Si tcpip dejara el aparato sin device, se sigue el flujo de reconexión.
    if [ "$s" != "127.0.0.1:5555" ]; then
      log "intento puerto fijo 5555 desde $s"
      if timeout 8 "$ADB" -s "$s" tcpip 5555 >/dev/null 2>&1; then
        sleep 1
        s2=$(probar_puerto 5555) && { s=$s2; : > "$TCPIP_OK"; log "pasé a puerto fijo 5555"; }
      fi
      if [ -z "$(serial_vivo)" ]; then
        log "tcpip dejó sin device, sigo buscando"
        s=""
      fi
    fi
    if [ -n "$s" ]; then
      guardar_puerto "$s"
      log "ya había device $s"
      echo "$s"
      return 0
    fi
  fi
  limpiar_offline

  # 1) último puerto que funcionó
  if [ -f "$PUERTO_F" ]; then
    p=$(tr -dc '0-9' < "$PUERTO_F")
    if [ -n "$p" ]; then
      log "pruebo último puerto $p"
      s=$(probar_puerto "$p") && { guardar_puerto "$s"; log "ok último puerto $s"; echo "$s"; return 0; }
      rc=$?
      [ "$rc" = 2 ] && return 2
    fi
  fi

  # 2) puerto TLS que informa Android, si existe
  p=$(getprop service.adb.tls.port 2>/dev/null || true)
  if [ -n "$p" ] && [ "$p" != "0" ]; then
    log "pruebo service.adb.tls.port $p"
    s=$(probar_puerto "$p") && { guardar_puerto "$s"; log "ok tls.port $s"; echo "$s"; return 0; }
    rc=$?
    [ "$rc" = 2 ] && return 2
  fi

  # 3) puerto fijo 5555 solo si en una evaluación previa quedó habilitado y no rompió nada
  if [ -f "$TCPIP_OK" ]; then
    log "pruebo 5555 (tcpip ya habilitado antes)"
    s=$(probar_puerto 5555) && { guardar_puerto "$s"; log "ok 5555"; echo "$s"; return 0; }
    rc=$?
    [ "$rc" = 2 ] && return 2
  fi

  # 4) escaneo
  s=$(escanear_nmap) && { guardar_puerto "$s"; log "ok nmap $s"; echo "$s"; return 0; }
  rc=$?
  [ "$rc" = 2 ] && return 2
  log "no encontré un puerto que acepte la conexión"
  return 1
}

# candado: una sola instancia (watchdog + arranque + titiritero)
mkdir -p "$W"
exec 9>"$LOCK"
if ! flock -n 9; then
  # otra instancia en marcha: espera un poco y, si ya hay device, devuélvelo
  sleep 2
  s=$(serial_vivo)
  if [ -n "$s" ]; then echo "$s"; exit 0; fi
  flock -w 50 9 || { log "candado ocupado"; echo "ADB no disponible: otra reconexión está en marcha" >&2; exit 1; }
fi

s=$(reconectar)
rc=$?
if [ "$rc" = 0 ] && [ -n "$s" ]; then
  echo "$s"
  exit 0
fi
if [ "$rc" = 2 ]; then
  intentar_leer_vinculo || true
  avisar_vincular
  echo "ADB no disponible: hay que volver a vincular. Abra Depuración inalámbrica > Vincular con código." >&2
  exit 2
fi
intentar_leer_vinculo || true
avisar_vincular
echo "ADB no disponible: FitoGF debe activar Opciones de desarrollo > Depuración inalámbrica" >&2
exit 1
