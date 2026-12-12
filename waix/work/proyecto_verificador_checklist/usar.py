"""Usar verificador_checklist (12/12): entrada 'lista | marcados' separados por coma; dice si se puede entregar."""
import sys, json
from checklist import faltantes, puede_entregar, siguiente_paso, resumen
ent = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
if "|" in ent:
    a, b = ent.split("|", 1)
else:
    a, b = "probar, medir, avisar", "probar"
lista = [x.strip() for x in a.split(",") if x.strip()]
marc = {x.strip(): True for x in b.split(",") if x.strip()}
t = "%s\nSe puede entregar: %s\nSiguiente paso: %s" % (resumen(marc, lista), "sí ✅" if puede_entregar(marc, lista) else "no ⛔", siguiente_paso(marc, lista) or "ninguno")
print(json.dumps({"texto": t}, ensure_ascii=False))
