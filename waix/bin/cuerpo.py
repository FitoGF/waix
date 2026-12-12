#!/usr/bin/env python3
"""Controlador de salud en espacio de usuario (sin root, solo lectura). Cuida el cuerpo de Waix: Pixel 4 XL.
Uso: cuerpo.py estado | cuerpo.py vigilar (guarda historial y avisa al admin si hay riesgo)."""
import os, sys, json, time, re, shutil, subprocess
H = os.path.expanduser; HIST = H("~/.waix/cuerpo.jsonl"); AV = H("~/waix/work/cuerpo.aviso")
DISENO_MAH = 3700  # capacidad de fábrica del Pixel 4 XL
CALOR_ALTO, CALOR_CRIT = 40.0, 45.0
def _cat(p):
    try: return open(p).read().strip()
    except Exception: return None
def leer():
    try: b = json.loads(subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=20).stdout or "{}")
    except Exception: b = {}
    mi = _cat("/proc/meminfo") or ""
    g = lambda k: int(re.search(k + r":\s+(\d+)", mi).group(1)) // 1024 if re.search(k + r":\s+(\d+)", mi) else None
    du = shutil.disk_usage(H("~"))
    cpu = {f"cpu{c}": {"max_mhz": int(_cat(f"/sys/devices/system/cpu/cpu{c}/cpufreq/cpuinfo_max_freq") or 0) // 1000,
                       "actual_mhz": int(_cat(f"/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_cur_freq") or 0) // 1000} for c in (0, 4, 7)}
    pct = b.get("percentage"); cc = b.get("charge_counter")
    cap = round(cc / 1000 / (pct / 100)) if cc and pct and pct >= 30 else None
    return dict(t=round(time.time()), bat_pct=pct, bat_temp=b.get("temperature"), bat_salud=b.get("health"), cargando=b.get("plugged", "UNPLUGGED") != "UNPLUGGED",
                corriente_ma=round((b.get("current") or 0) / 1000), cap_est_mah=cap, desgaste_pct=round(100 - cap * 100 / DISENO_MAH) if cap else None,
                ram_libre_mb=g("MemAvailable"), swap_libre_mb=g("SwapFree"), disco_libre_gb=round(du.free / 1e9, 1), disco_uso_pct=round(du.used * 100 / du.total), cpu=cpu)
def riesgos(s):
    r = []
    t = s.get("bat_temp") or 0
    if t >= CALOR_CRIT: r.append(f"🔥 batería a {t}°C (crítico): pausa cargas/juegos y saca la funda")
    elif t >= CALOR_ALTO: r.append(f"🌡️ batería a {t}°C (alto)")
    p = s.get("bat_pct")
    if p is not None and p <= 15 and not s["cargando"]: r.append(f"🔋 batería {p}%: conecta el cargador")
    if p is not None and p >= 95 and s["cargando"]: r.append(f"🔌 {p}% y cargando: desconecta cerca de 80% para alargar la vida de la batería")
    if s.get("bat_salud") not in (None, "GOOD"): r.append(f"⚠️ salud de batería: {s['bat_salud']}")
    if (s.get("ram_libre_mb") or 9999) < 300: r.append(f"🧠 RAM libre {s['ram_libre_mb']} MB")
    if s.get("disco_uso_pct", 0) >= 92: r.append(f"💾 disco al {s['disco_uso_pct']}%")
    return r
def consejos(s):
    c = ["Carga entre 20 % y 80 %: los ciclos parciales desgastan menos el Li-ion que ir de 0 a 100."]
    if s.get("desgaste_pct") and s["desgaste_pct"] > 20: c.append(f"Capacidad estimada {s['cap_est_mah']} mAh de {DISENO_MAH} (≈{s['desgaste_pct']}% de desgaste, estimación por charge_counter): un cambio de batería alargaría mucho la vida del equipo.")
    if (s.get("swap_libre_mb") or 999) < 300: c.append("Swap casi llena: cerrar apps pesadas en segundo plano libera RAM real.")
    return c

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

def calor_alto():
    try: return (leer().get("bat_temp") or 0) >= CALOR_ALTO
    except Exception: return False
def estado():
    s = leer(); s["riesgos"] = riesgos(s); s["consejos"] = consejos(s); return s
def vigilar():
    s = estado()
    os.makedirs(os.path.dirname(HIST), exist_ok=True)
    open(HIST, "a").write(json.dumps({k: v for k, v in s.items() if k != "consejos"}, ensure_ascii=False) + "\n")
    if s["riesgos"]:
        ult = float(_cat(AV) or 0)
        if time.time() - ult > 3 * 3600:  # máximo un aviso cada 3 h
            open(AV, "w").write(str(time.time()))
            try: subprocess.run(["python", H("~/waix/bin/telegram.py"), "--enviar", "Waix · salud del cuerpo:\n" + "\n".join(s["riesgos"])], timeout=60)
            except Exception: pass
    return s
if __name__ == "__main__":
    print(json.dumps(vigilar() if "vigilar" in sys.argv else estado(), ensure_ascii=False, indent=1))
