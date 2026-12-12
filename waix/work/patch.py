import re,os,shutil,time
B=os.path.expanduser("~/waix/bin/")
# device.py: timeouts + location safe
d=open(B+"device.py").read(); shutil.copy(B+"device.py",B+"device.py.bak-mentor")
d=d.replace('def run(cmd):\n    try:\n        return subprocess.run(cmd, capture_output=True, text=True, timeout=10)','def run(cmd, timeout=10):\n    try:\n        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)')
d=d.replace('out = run(["termux-location", "-p", "gps"])','out = run(["termux-location", "-p", "network", "-r", "once"], timeout=25)')
d=d.replace('def vibrate(pattern: str = "100"):\n','def vibrate(pattern: str = "100"):\n    pattern = str(max(50, min(int(pattern) if str(pattern).isdigit() else 100, 2000)))\n')
open(B+"device.py","w").write(d)
p=B+"waix-api.py"; s=open(p).read(); shutil.copy(p,p+".bak-mentor")
old_red='    s = re.sub(r"\\b(cvv|cvc|pin|clave|contrase(?:ñ|n)a|password)\\s*[:=]?\\s*\\S+", r"\\1=****", s, flags=re.IGNORECASE)\n'
assert old_red in s
new_red='''    s = re.sub(r"\\b\\d{8,10}:[A-Za-z0-9_-]{30,}\\b", "«token»", s)
    s = re.sub(r"(AIza[0-9A-Za-z_-]{20,}|gsk_[0-9A-Za-z]{20,}|sk-[0-9A-Za-z_-]{20,}|gh[pousr]_[0-9A-Za-z]{20,})", "«clave»", s)
    s = re.sub(r"(?i)\\b(api[_-]?key|token|secret|password|passwd|contrase(?:ñ|n)a|clave)(\\s*[:=]\\s*)[\\"']?([^\\s\\"']{12,})", lambda m: m.group(1) + m.group(2) + "****" if re.search(r"\\d", m.group(3)) or len(m.group(3)) >= 20 else m.group(0), s)
    s = re.sub(r"(?i)\\b(cvv|cvc)(\\s*[:=]\\s*)\\d{3,4}\\b", r"\\1\\2****", s)
    s = re.sub(r"(?i)\\b(pin)(\\s*[:=]\\s*)\\d{4,8}\\b", r"\\1\\2****", s)
'''
s=s.replace(old_red,new_red)
# tool doc
s=s.replace('- revertir {}: deshacer la última modificación.\n','- revertir {}: deshacer la última modificación.\n- dispositivo {"accion": info|battery|wifi|location|torch|vibrate, "on": true/false, "ms": 100}: sensores/acciones del Pixel (Termux:API). torch y vibrate SOLO si el usuario lo pidió explícitamente en este mensaje.\n',1)
s=s.replace('    if n == "revertir": return tool_revert()\n    return "Herramienta desconocida."','''    if n == "revertir": return tool_revert()
    if n == "dispositivo": return json.dumps(device_action(t.get("accion") or a or "info", t, PHYS_OK[0]), ensure_ascii=False)[:3000]
    return "Herramienta desconocida."
def device_action(acc, t, allow_act=True):
    import device as _d
    acc = str(acc).lower()
    if acc in ("battery", "bateria"): return _d.battery()
    if acc == "wifi": return _d.wifi_info()
    if acc in ("location", "ubicacion"): return _d.location() or {"error": "sin ubicación (timeout o permiso)"}
    if acc in ("torch", "linterna", "vibrate", "vibrar"):
        if not allow_act: return {"error": "acción física solo con pedido explícito del usuario"}
        if acc in ("torch", "linterna"): return _d.torch(bool(t.get("on", True)) and str(t.get("on", True)).lower() not in ("false", "off", "0"))
        return _d.vibrate(str(t.get("ms", 100)))
    if acc == "info": return {"battery": _d.battery(), "wifi": _d.wifi_info()}
    return {"error": "acción desconocida: " + acc}''',1)
# GET endpoint
s=s.replace('        if self.path.startswith("/api/vault/status"):','''        if self.path.startswith("/api/device/"):
            acc = self.path.split("?")[0].rstrip("/").split("/")[-1]
            if acc not in ("info", "battery", "wifi", "location"): return self._json(405, {"error": "usar POST para " + acc})
            try: return self._json(200, {"ok": True, "accion": acc, "data": device_action(acc, {}, False)})
            except Exception as e: return self._json(500, {"error": str(e)[:200]})
        if self.path.startswith("/api/vault/status"):''',1)
s=s.replace('        if self.path.startswith("/api/cuentas/"):\n            return self._cuentas_post','''        if self.path.startswith("/api/device/"):
            acc = self.path.split("?")[0].rstrip("/").split("/")[-1]
            if acc not in ("torch", "vibrate"): return self._json(400, {"error": "POST solo torch|vibrate"})
            try: return self._json(200, {"ok": True, "accion": acc, "data": device_action(acc, body, True)})
            except Exception as e: return self._json(500, {"error": str(e)[:200]})
        if self.path.startswith("/api/cuentas/"):
            return self._cuentas_post''',1)
assert s.count("device_action")==4, s.count("device_action")
old='    publish_ok = bool(re.search(r"publi(c|qu)", text.lower()))\n'
assert old in s
s=s.replace(old, old+'    PHYS_OK[0] = bool(re.search(r"linterna|torch|vibr|flash", text.lower()))\n',1)
s=s.replace("LAST_ERR = [\"\"]\n","LAST_ERR = [\"\"]\nPHYS_OK = [False]\n",1)
open(p,"w").write(s); print("ok")
