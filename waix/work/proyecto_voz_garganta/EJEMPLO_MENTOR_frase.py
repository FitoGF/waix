# Paso 3 — demo_cli.py (checker real)
# Guardá SOLO este estilo de código en demo_cli.py (nada de plan JSON).
import json, sys
from sintetizar import sintetizar

texto = sys.argv[1]
for p in sintetizar(texto):
    print(json.dumps(p, ensure_ascii=False))
