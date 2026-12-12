#!/usr/bin/env python3
"""Parche reversible: detectar wifi real por interfaces, no por Termux:API ni Tailscale."""
from pathlib import Path
import shutil, time, py_compile, sys

BIN = Path.home() / "waix/bin"
TS = time.strftime("%Y%m%d-%H%M%S")

FN = r'''
def red_estado():
    """Wifi real vs datos móviles vs VPN (Tailscale). No trata la VPN como wifi.
    La consulta de wifi de Termux:API no está disponible en esta instalación."""
    wifi_api = False
    try:
        raw = subprocess.run(["termux-wifi-connectioninfo"], capture_output=True, text=True, timeout=10).stdout or ""
        if raw.strip().startswith("{"):
            w = json.loads(raw)
            wifi_api = w.get("supplicant_state") == "COMPLETED" or bool(w.get("ip") and w.get("ip") not in ("", "0.0.0.0"))
    except Exception:
        wifi_api = False
    text = ""
    for cmd in (["ifconfig"], ["toybox", "ifconfig"]):
        try:
            text = subprocess.run(cmd, capture_output=True, text=True, timeout=8).stdout or ""
            if text.strip():
                break
        except Exception:
            pass
    wifi_if = movil = vpn = False
    for blk in re.split(r"\n(?=\S)", text):
        if not blk.strip():
            continue
        name = re.split(r"[:\s]", blk.strip(), maxsplit=1)[0]
        m = re.search(r"inet (\d+\.\d+\.\d+\.\d+)", blk)
        ip = m.group(1) if m else ""
        if not ip or ip.startswith("127."):
            continue
        ln = name.lower()
        if ln.startswith("wlan") or ln.startswith("wlp") or re.match(r"ap\d+$", ln):
            wifi_if = True
        elif ln.startswith("rmnet") or ln.startswith("ccmni") or ln.startswith("wwan") or ln.startswith("pdp"):
            movil = True
        elif ln.startswith("tun"):
            vpn = True
    return {"wifi": bool(wifi_api or wifi_if), "movil": movil, "vpn": vpn}

'''

# cuerpo.py
cuerpo = BIN / "cuerpo.py"
t = cuerpo.read_text(encoding="utf-8")
if "def red_estado():" in t:
    print("cuerpo.py ya tiene red_estado")
else:
    if "def calor_alto():" not in t:
        sys.exit("no encuentro calor_alto en cuerpo.py")
    cuerpo.write_text(t.replace("def calor_alto():", FN + "def calor_alto():", 1), encoding="utf-8")
    print("cuerpo.py: agregué red_estado")

# entrenar.py — reemplazar condiciones()
ent = BIN / "entrenar.py"
t = ent.read_text(encoding="utf-8")
old = '''def condiciones():
    try: b = json.loads(sh("termux-battery-status") or "{}")
    except Exception: b = {}
    bat_ok = b.get("percentage", 0) > 50 or str(b.get("plugged", "")).startswith("PLUGGED")
    try: w = json.loads(sh("termux-wifi-connectioninfo") or "{}")
    except Exception: w = {}
    wifi = w.get("supplicant_state") == "COMPLETED" or bool(w.get("ip") and w.get("ip") != "0.0.0.0")
    return wifi, bat_ok, b.get("percentage"), b.get("plugged")
'''
new = '''def condiciones():
    try: b = json.loads(sh("termux-battery-status") or "{}")
    except Exception: b = {}
    bat_ok = b.get("percentage", 0) > 50 or str(b.get("plugged", "")).startswith("PLUGGED")
    try:
        import cuerpo as _CU
        r = _CU.red_estado()
        wifi = bool(r.get("wifi"))
        _red = r
    except Exception:
        wifi, _red = False, {}
    return wifi, bat_ok, b.get("percentage"), b.get("plugged"), _red
'''
if "import cuerpo as _CU" in t and "red_estado" in t:
    print("entrenar.py condiciones ya parcheada")
elif old not in t:
    sys.exit("no encuentro condiciones() original en entrenar.py")
else:
    t = t.replace(old, new, 1)
    # actualizar el unpack en main() y el log
    old_use = '''    wifi, bat, pct, plug = condiciones()
    if "--forzar" not in a and not (wifi and bat):
        log(f"omitido: wifi={wifi} bateria={pct}% {plug}"); return
'''
    new_use = '''    wifi, bat, pct, plug, _red = condiciones()
    if "--forzar" not in a and not (wifi and bat):
        log(f"omitido: wifi={wifi} movil={_red.get('movil')} vpn={_red.get('vpn')} bateria={pct}% {plug}"); return
'''
    if old_use not in t:
        sys.exit("no encuentro el uso de condiciones() en entrenar.py")
    t = t.replace(old_use, new_use, 1)
    ent.write_text(t, encoding="utf-8")
    print("entrenar.py: condiciones usa red_estado")

# device.py — fallback si Termux:API no devuelve JSON
dev = BIN / "device.py"
t = dev.read_text(encoding="utf-8")
old_w = '''def wifi_info():
    out = run(["termux-wifi-connectioninfo"])
    try:
        return json.loads(out) if out else {}
    except Exception:
        return {}
'''
new_w = '''def wifi_info():
    out = run(["termux-wifi-connectioninfo"])
    if out and out.strip().startswith("{"):
        try:
            return json.loads(out)
        except Exception:
            pass
    try:
        sys.path = sys.path  # noqa
        import cuerpo
        r = cuerpo.red_estado()
        return {"supplicant_state": "COMPLETED" if r.get("wifi") else "DISCONNECTED",
                "fuente": "ifaces", "wifi": r.get("wifi"), "movil": r.get("movil"), "vpn": r.get("vpn")}
    except Exception:
        return {}
'''
if "fuente\": \"ifaces\"" in t or "fuente': 'ifaces'" in t:
    print("device.py ya tiene fallback")
elif old_w not in t:
    sys.exit("no encuentro wifi_info() original en device.py")
else:
    # device.py may not import sys
    if "import sys" not in t:
        t = t.replace("import subprocess, json, os", "import subprocess, json, os, sys")
    t = t.replace(old_w, new_w, 1)
    # clean the useless sys.path line I left
    t = t.replace("        sys.path = sys.path  # noqa\n        import cuerpo\n", "        import cuerpo\n")
    dev.write_text(t, encoding="utf-8")
    print("device.py: fallback de wifi_info")

for f in (cuerpo, ent, dev):
    py_compile.compile(str(f), doraise=True)
    print("compile ok", f.name)

# prueba en vivo
import sys
sys.path.insert(0, str(BIN))
import importlib
import cuerpo
importlib.reload(cuerpo)
print("red_estado()", cuerpo.red_estado())
import entrenar
importlib.reload(entrenar)
c = entrenar.condiciones()
print("condiciones()", c)
