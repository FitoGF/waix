#!/data/data/com.termux/files/usr/bin/python3
"""telefono.py (25/11/2026, GROK): Waix abre pantallas de Ajustes y lista Wi-Fi abiertas. Solo abre o lee; nunca cambia nada solo.
Uso: telefono.py sim | bluetooth | wifi | wifi_abiertas"""
import subprocess, sys, re
PANTALLAS = {
    "sim": "android.settings.NETWORK_OPERATOR_SETTINGS",  # SIM/eSIM y datos móviles
    "bluetooth": "android.settings.BLUETOOTH_SETTINGS",   # aparatos cercanos
    "wifi": "android.settings.WIFI_SETTINGS",
}
def abrir(que):
    r = subprocess.run(["am", "start", "-a", PANTALLAS[que]], capture_output=True, text=True, timeout=15)
    ok = r.returncode == 0 and "Error" not in (r.stdout + r.stderr)
    if not ok and que == "sim":
        r = subprocess.run(["am", "start", "-a", "android.settings.WIRELESS_SETTINGS"], capture_output=True, text=True, timeout=15)
        ok = r.returncode == 0 and "Error" not in (r.stdout + r.stderr)
    return ("Abrí Ajustes de " + que + ". El cambio lo hace FitoGF ahí.") if ok else ("No pude abrir Ajustes de " + que + ": " + (r.stderr or r.stdout).strip()[:200])
def wifi_abiertas():
    s = subprocess.run(["bash", "-c", "~/waix/bin/adb_local.sh"], capture_output=True, text=True, timeout=120)
    serial = s.stdout.strip()
    if not serial:
        return "No puedo escanear Wi-Fi: hace falta la Depuración inalámbrica activa (Termux solo no puede)."
    r = subprocess.run(["adb", "-s", serial, "shell", "cmd", "wifi", "list-scan-results"], capture_output=True, text=True, timeout=30)
    abiertas = []
    for l in r.stdout.splitlines()[1:]:
        if "[" not in l: continue
        caps = l[l.index("["):]
        if not re.search(r"WPA|WEP|SAE|PSK|EAP|OWE", caps):
            partes = l[:l.index("[")].split()
            ssid = " ".join(partes[4:]) if len(partes) > 4 else "(oculta)"
            abiertas.append(ssid or "(oculta)")
    if not abiertas:
        return "No hay Wi-Fi abiertas cerca."
    return "Wi-Fi abiertas (sin clave): " + ", ".join(sorted(set(abiertas))) + ". Ojo: ninguna red abierta es segura; no entrar a bancos ni poner claves en ellas."
if __name__ == "__main__":
    q = (sys.argv[1] if len(sys.argv) > 1 else "").lower()
    if q in PANTALLAS: print(abrir(q))
    elif q == "wifi_abiertas": print(wifi_abiertas())
    else: print(__doc__)
