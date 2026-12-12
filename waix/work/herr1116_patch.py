import os, shutil, time
H = os.path.expanduser("~/waix/bin/waix-api.py"); W = os.path.expanduser("~/waix/www/index.html")
shutil.copy(H, H + ".bak-herr1116"); shutil.copy(W, W + ".bak-herr1116")
s = open(H).read()
assert "_herr_estado" not in s
FUNCS = r'''
# 16/11 (pedido de FitoGF): caja de herramientas del teléfono (usa adb local si la depuración inalámbrica está activa)
_HERR_ABRIR = {
    "dev": ["-a", "android.settings.APPLICATION_DEVELOPMENT_SETTINGS"],
    "info": ["-a", "android.settings.DEVICE_INFO_SETTINGS"],
    "wifi": ["-a", "android.settings.WIFI_SETTINGS"],
    "bateria": ["-a", "android.intent.action.POWER_USAGE_SUMMARY"],
    "ajustes": ["-a", "android.settings.SETTINGS"],
    "app_waix": ["-a", "android.settings.APPLICATION_DETAILS_SETTINGS", "-d", "package:com.waix.body"],
}
_HERR_PASOS = "Para encenderlas de nuevo: Ajustes > Acerca del teléfono > tocar 7 veces «Número de compilación». Luego Ajustes > Sistema > Opciones de desarrollo > encender «Depuración inalámbrica»."
def _herr_adb(buscar=False):
    import subprocess as _sp
    def _ver():
        try: out = _sp.run(["adb", "devices"], capture_output=True, text=True, timeout=8).stdout
        except Exception: return None
        for l in out.splitlines():
            p = l.split("\t")
            if len(p) == 2 and p[0].startswith("127.0.0.1:") and p[1] == "device": return p[0]
        return None
    s = _ver()
    if s or not buscar: return s
    try:
        r = _sp.run([os.path.expanduser("~/waix/bin/adb_local.sh")], capture_output=True, text=True, timeout=150)
        return r.stdout.strip() or None
    except Exception: return None
def _herr_sh(serial, args, t=15):
    import subprocess as _sp
    r = _sp.run(["adb", "-s", serial, "shell"] + args, capture_output=True, text=True, timeout=t)
    return (r.stdout or "").strip()
def _herr_estado():
    s = _herr_adb()
    if not s: return {"ok": True, "adb": False, "dev": None, "msg": "Sin conexión de control: las opciones de desarrollo o la depuración inalámbrica están apagadas (o falta buscar la conexión)."}
    try:
        dev = _herr_sh(s, ["settings", "get", "global", "development_settings_enabled"])
        wifi = _herr_sh(s, ["settings", "get", "global", "adb_wifi_enabled"])
    except Exception as e:
        return {"ok": False, "adb": False, "msg": "No pude leer el estado: " + str(e)[:80]}
    return {"ok": True, "adb": True, "dev": dev == "1", "depuracion": wifi == "1",
            "msg": "Opciones de desarrollo: " + ("encendidas" if dev == "1" else "apagadas") + " · Depuración inalámbrica: " + ("encendida" if wifi == "1" else "apagada")}
def _herr_accion(a):
    import subprocess as _sp
    if a == "conectar":
        s = _herr_adb(True)
        return {"ok": bool(s), "msg": "Conectado: Waix ya puede controlar el teléfono." if s else "No encontré la conexión. Revise que la depuración inalámbrica esté encendida. " + _HERR_PASOS}
    if a == "dev_off":
        s = _herr_adb()
        if not s: return {"ok": False, "msg": "Ya parecen apagadas (no hay conexión de control)."}
        try:
            _herr_sh(s, ["settings put global development_settings_enabled 0; settings put global adb_enabled 0; settings put global adb_wifi_enabled 0"], 20)
        except Exception: pass  # la conexión se corta sola al apagar la depuración
        evlog("info", "Herramientas: FitoGF apagó las opciones de desarrollo desde el panel") if "evlog" in globals() else None
        return {"ok": True, "msg": "Listo: opciones de desarrollo y depuración apagadas. Sus otras apps ya deberían abrir. " + _HERR_PASOS}
    if a == "reactivar":
        s = _herr_adb()
        if s: return {"ok": True, "msg": "Ya están encendidas y Waix tiene control."}
        try: _sp.run(["am", "start"] + _HERR_ABRIR["info"], capture_output=True, timeout=10)
        except Exception: pass
        return {"ok": True, "msg": "Intenté abrir «Acerca del teléfono». Si no se abrió, ábralo usted. " + _HERR_PASOS + " Después toque «Buscar conexión»."}
    if a.startswith("abrir_") and a[6:] in _HERR_ABRIR:
        s = _herr_adb(); ex = _HERR_ABRIR[a[6:]]
        try:
            if s: _herr_sh(s, ["am", "start"] + ex)
            else: _sp.run(["am", "start"] + ex, capture_output=True, timeout=10)
        except Exception as e:
            return {"ok": False, "msg": "No pude abrir esa pantalla: " + str(e)[:80]}
        return {"ok": True, "msg": "Abierto." if s else "Intenté abrirlo (sin conexión de control puede no abrirse)."}
    return {"ok": False, "msg": "Acción desconocida."}

'''
s = s.replace("\ndef _json_fallo(m):", FUNCS + "\ndef _json_fallo(m):", 1)
g = "    def do_GET(self):\n"
s = s.replace(g, g + '        if self.path.startswith("/api/herramientas"):  # 16/11 caja de herramientas (FitoGF)\n            return self._json(200, _herr_estado())\n', 1)
p = '        if self.path.startswith("/api/optimizar"):'
s = s.replace(p, '        if self.path.startswith("/api/herramientas"):  # 16/11 caja de herramientas (FitoGF)\n            return self._json(200, _herr_accion(str(body.get("a", ""))))\n' + p, 1)
open(H, "w").write(s)
w = open(W).read()
assert "bsHerr" not in w
old = '<button class="chip" id="btnOptimizar" onclick="optimizarTel()">⚡ Optimizar</button>'
assert old in w
w = w.replace(old, old + '<button class="chip" id="btnHerr" onclick="herrToggle()">🧰 Herramientas</button>', 1)
old2 = '  <div id="bsRecursos"'
w = w.replace(old2, '''  <div id="bsHerr" style="display:none; padding:8px 12px; background:var(--card); border-bottom:1px solid var(--border); font-size:0.75rem; line-height:1.4;">
    <div id="herrEstado" style="opacity:.8; margin-bottom:6px;">Revisando…</div>
    <div style="display:flex; flex-wrap:wrap; gap:6px;">
      <button class="chip" onclick="herrAcc('dev_off', '¿Apagar las opciones de desarrollo? Waix perderá el control del teléfono hasta que las encienda de nuevo.')">🔴 Apagar opciones de desarrollo</button>
      <button class="chip" onclick="herrAcc('reactivar')">🟢 Reactivar</button>
      <button class="chip" onclick="herrAcc('conectar')">🔎 Buscar conexión</button>
      <button class="chip" onclick="herrAcc('abrir_dev')">🛠️ Opciones de desarrollo</button>
      <button class="chip" onclick="herrAcc('abrir_wifi')">📶 Wi-Fi</button>
      <button class="chip" onclick="herrAcc('abrir_bateria')">🔋 Batería</button>
      <button class="chip" onclick="herrAcc('abrir_app_waix')">📱 App Waix</button>
      <button class="chip" onclick="herrAcc('abrir_ajustes')">⚙️ Ajustes</button>
    </div>
    <div id="herrRes" style="margin-top:6px; opacity:.85;"></div>
  </div>
''' + old2, 1)
js = '''
// 16/11 (pedido de FitoGF): caja de herramientas del teléfono
async function herrEstado() {
  try { const d = await api('/api/herramientas'); document.getElementById('herrEstado').textContent = d.msg || ''; } catch (e) { document.getElementById('herrEstado').textContent = 'No pude revisar el estado.'; }
}
function herrToggle() {
  const p = document.getElementById('bsHerr'); const on = p.style.display === 'none';
  p.style.display = on ? 'block' : 'none'; if (on) herrEstado();
}
async function herrAcc(a, pregunta) {
  if (pregunta && !confirm(pregunta)) return;
  const o = document.getElementById('herrRes'); o.textContent = a === 'conectar' ? 'Buscando conexión (puede tardar hasta 2 minutos)…' : 'Un momento…';
  try {
    const r = await fetch('/api/herramientas', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({a: a})});
    const d = await r.json(); o.textContent = d.msg || d.error || 'Hecho.';
  } catch (e) { o.textContent = 'No se pudo hacer ahora.'; }
  herrEstado();
}
'''
k = "// 16/11 (pedido de FitoGF): botón Optimizar en el Backstage"
assert k in w
w = w.replace(k, js.strip() + "\n" + k, 1)
open(W, "w").write(w)
print("ok")
