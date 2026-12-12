"""Usar verificar_acciones (25/11): Waix revisa que un código Python o JSON esté bien antes de darlo por hecho.
Escribe solo en un archivo de prueba dentro de esta carpeta (se pisa cada vez). Sin red."""
import sys, os, json
from verificar import archivo, compila
ent = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
if not ent:
    ent = 'def saludar(nombre):\n    return "Hola " + nombre\n'
es_json = ent[:1] in "[{"
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".demo_verificar" + (".json" if es_json else ".py"))
open(f, "w", encoding="utf-8").write(ent)
ok1, m1 = archivo(f)
ok2, m2 = compila(f) if ok1 else (False, m1)
tipo = "JSON" if es_json else "Python"
if ok2:
    txt = f"✅ Verificado: el {tipo} está bien escrito. Recién ahora lo doy por hecho."
else:
    det = str(m2).replace(f, "su código").strip().splitlines()
    txt = f"❌ No lo doy por hecho: el {tipo} tiene un problema.\nDetalle: " + " ".join(x.strip() for x in det if x.strip())[:300]
print(json.dumps({"texto": txt}, ensure_ascii=False))
