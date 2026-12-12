# voz_garganta paso 3
Escribí demo_cli.py así (código puro, sin plan JSON):

```python
import json, sys
from sintetizar import sintetizar
for p in sintetizar(sys.argv[1]):
    print(json.dumps(p, ensure_ascii=False))
```

Verificación: `python demo_cli.py sol` → 3 líneas.
