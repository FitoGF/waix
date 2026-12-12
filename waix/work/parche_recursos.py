import os,re,shutil
H=os.path.expanduser("~/waix")
api=H+"/bin/waix-api.py"; idx=H+"/www/index.html"
shutil.copy(api, api+".bak-recursos1116"); shutil.copy(idx, idx+".bak-recursos1116")
s=open(api,encoding="utf-8").read()
ancla='        if self.path.startswith("/api/status"):\n'
assert s.count(ancla)==1
nuevo='''        if self.path.startswith("/api/recursos"):  # 16/11 (pedido de FitoGF): barra de uso de recursos en el Backstage
            import subprocess as _sp, time as _t
            r = {"ts": _t.time()}
            try:
                mi = {}
                for _l in open("/proc/meminfo"):
                    _k, _v = _l.split(":", 1); mi[_k] = int(_v.split()[0])
                r["ram_pct"] = round(100 * (1 - mi["MemAvailable"] / mi["MemTotal"]))
                r["ram_txt"] = "%.1f / %.1f GB" % ((mi["MemTotal"] - mi["MemAvailable"]) / 1048576, mi["MemTotal"] / 1048576)
                if mi.get("SwapTotal"):
                    r["swap_pct"] = round(100 * (1 - mi["SwapFree"] / mi["SwapTotal"]))
                    r["swap_txt"] = "%.1f / %.1f GB" % ((mi["SwapTotal"] - mi["SwapFree"]) / 1048576, mi["SwapTotal"] / 1048576)
            except Exception: pass
            try:
                _u = _sp.run(["uptime"], capture_output=True, text=True, timeout=3).stdout
                _la = float(_u.split("load average:")[1].split(",")[0])
                _n = os.cpu_count() or 8
                r["cpu_pct"] = min(100, round(100 * _la / _n)); r["cpu_txt"] = "carga %.1f de %d núcleos" % (_la, _n)
            except Exception: pass
            try:
                _d = shutil.disk_usage(os.path.expanduser("~"))
                r["disco_pct"] = round(100 * _d.used / _d.total); r["disco_txt"] = "%.0f GB libres" % (_d.free / 1e9)
            except Exception: pass
            try:
                _c = globals().get("_BAT_CACHE")
                if not _c or _t.time() - _c[0] > 60:
                    _b = json.loads(_sp.run(["termux-battery-status"], capture_output=True, text=True, timeout=6).stdout)
                    _c = (_t.time(), _b); globals()["_BAT_CACHE"] = _c
                r["bateria_pct"] = _c[1].get("percentage"); r["bateria_carga"] = _c[1].get("plugged", "") != "UNPLUGGED"
                r["temp"] = _c[1].get("temperature")
            except Exception: pass
            return self._json(200, r)
'''
s=s.replace(ancla, nuevo+ancla)
open(api,"w",encoding="utf-8").write(s)
if "import shutil" not in s and "\nimport shutil" not in s:
    print("AVISO: shutil no importado")
# UI
h=open(idx,encoding="utf-8").read()
a1='''  <div id="bs-log" style="flex:1; overflow-y:auto; padding:12px; display:flex; flex-direction:column; gap:6px;"></div>'''
assert h.count(a1)==1
barra='''  <div id="bsRecursos" style="display:grid; grid-template-columns:1fr 1fr; gap:6px 12px; padding:8px 12px; background:var(--card); border-bottom:1px solid var(--border); font-size:0.75rem;"><span style="opacity:.7">Cargando uso de recursos…</span></div>
'''
h=h.replace(a1, barra+a1)
a2='// Backstage polling & rendering\n'
assert h.count(a2)==1
js='''// 16/11 (pedido de FitoGF): barra de uso de recursos en el Backstage
function _recBar(nom, pct, txt) {
  if (pct === undefined || pct === null) return '';
  const c = pct >= 90 ? '#ef4444' : (pct >= 70 ? '#f59e0b' : '#22c55e');
  return '<div title="' + escapeHtml(txt || '') + '"><div style="display:flex;justify-content:space-between"><span>' + nom + '</span><b>' + pct + '%</b></div>'
    + '<div style="height:6px;background:var(--border);border-radius:3px;overflow:hidden"><div style="height:100%;width:' + Math.min(100, pct) + '%;background:' + c + ';transition:width .5s"></div></div>'
    + '<div style="opacity:.6;font-size:0.68rem">' + escapeHtml(txt || '') + '</div></div>';
}
async function pollRecursos() {
  if (!backstage.classList.contains('on')) return;
  try {
    const r = await api('/api/recursos');
    let bat = '';
    if (r.bateria_pct !== undefined && r.bateria_pct !== null) bat = (r.bateria_carga ? 'cargando' : 'sin cargar') + (r.temp ? ' · ' + Math.round(r.temp) + ' °C' : '');
    document.getElementById('bsRecursos').innerHTML =
      _recBar('🧠 Procesador', r.cpu_pct, r.cpu_txt) + _recBar('💾 Memoria', r.ram_pct, r.ram_txt) +
      _recBar('🔁 Memoria extra', r.swap_pct, r.swap_txt) + _recBar('📦 Espacio', r.disco_pct, r.disco_txt) +
      (bat ? _recBar('🔋 Batería', r.bateria_pct, bat) : '');
  } catch (e) {}
}
setInterval(pollRecursos, 5000);

'''
h=h.replace(a2, js+a2)
a3="  if (isOpen) bsLog.scrollTop = bsLog.scrollHeight;\n"
assert h.count(a3)==1
h=h.replace(a3, a3+"  if (isOpen) pollRecursos();\n")
open(idx,"w",encoding="utf-8").write(h)
print("ok")
