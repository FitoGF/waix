import os

path = os.path.expanduser("~/waix/www/index.html")
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

chip_ok = 'data-cmd="hora">🕒 Hora<' in content
handler_ok = "c==='hora'" in content

print(f"Archivo analizado: {path}")
print(f"Chip '🕒 Hora' presente en HTML : {chip_ok}")
print(f"Manejador JS local presente      : {handler_ok}")
if chip_ok and handler_ok:
    print("Estado: UI actualizada correctamente con ejecución local en JS.")
else:
    print("Estado: Faltan elementos en la UI.")
