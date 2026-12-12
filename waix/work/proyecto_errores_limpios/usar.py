"""Usar errores_limpios (25/11): limpia una lista de errores de pruebas sobrantes (rutas del teléfono o 'sandbox').
Trabaja solo sobre una copia de prueba dentro de esta carpeta (se pisa cada vez); nunca toca los diccionarios reales."""
import sys, os, json
from limpiar_errores import limpiar
D = os.path.dirname(os.path.abspath(__file__))
ent = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
ejemplo = [{"pattern": "NameError", "pista": "¿Definiste la variable?"},
           {"pattern": "/data/data/com.termux/files/home/tmp/x.py", "pista": "basura de una prueba"},
           {"pattern": "sandbox: permiso denegado", "pista": "basura de una prueba"},
           {"pattern": "IndexError", "pista": "¿La lista tiene ese lugar?"}]
try:
    data = json.loads(ent) if ent else ejemplo
    if not isinstance(data, list) or not all(isinstance(x, dict) for x in data):
        raise ValueError
except Exception:
    print(json.dumps({"texto": "Escriba una lista JSON de errores, por ejemplo [{\"pattern\": \"NameError\"}], o deje vacío para ver el ejemplo."}, ensure_ascii=False)); sys.exit(0)
f = os.path.join(D, ".demo_errores.json")
json.dump(data, open(f, "w", encoding="utf-8"), ensure_ascii=False)
n = limpiar(f)
quedan = json.load(open(f, encoding="utf-8"))
txt = f"Quité {n} error(es) sobrantes de pruebas. Quedan {len(quedan)} útiles:\n" + "\n".join("- " + str(x.get("pattern", "?")) for x in quedan)
print(json.dumps({"texto": txt}, ensure_ascii=False))
