"""Usar juego_domino (12/12): fichas del domino y cuáles se pueden jugar contra un extremo."""
import sys, json
from domino import fichas, puede_jugar
ent = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
todas = fichas()
if ent.isdigit() and 0 <= int(ent) <= 6:
    e = int(ent)
    ok = [f for f in todas if puede_jugar(f, e)]
    t = "Con el extremo %d se pueden jugar %d de %d fichas: %s" % (e, len(ok), len(todas), " ".join("[%d|%d]" % f for f in ok))
else:
    t = "El domino tiene %d fichas. Escriba un número del 0 al 6 (extremo de la mesa) para ver cuáles se pueden jugar." % len(todas)
print(json.dumps({"texto": t}, ensure_ascii=False))
