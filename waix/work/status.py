import datetime
import json
import subprocess

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

try:
    res = subprocess.run(["termux-battery-status"], capture_output=True, text=True, check=True)
    bat = json.loads(res.stdout)
    pct = bat.get("percentage", "?")
    status = bat.get("status", "desconocido")
    plugged = bat.get("plugged", "desconocido")
    bat_str = f"{pct}% (Estado: {status}, Fuente: {plugged})"
except Exception as e:
    bat_str = f"No disponible ({e})"

print(f"Hora: {now}")
print(f"Batería: {bat_str}")
