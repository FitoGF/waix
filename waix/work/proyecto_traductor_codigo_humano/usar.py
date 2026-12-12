"""Usar traductor_codigo_humano (12/12): explica en palabras simples una línea de código (return, def)."""
import sys, json
from a_humano import explicar
ent = (sys.argv[1] if len(sys.argv) > 1 else "").strip() or "def sumar(a, b):"
t = "Línea: %s\nEn palabras: %s" % (ent, explicar(ent))
print(json.dumps({"texto": t}, ensure_ascii=False))
