from sintetizar import sintetizar_resumen

#!/usr/bin/env python3
import json, sys
from sintetizar import sintetizar

def main():
    if len(sys.argv) < 2:
        print("Uso: demo_cli.py TEXTO", file=sys.stderr)
        return 2
    for p in sintetizar(sys.argv[1]):
        print(json.dumps(p, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
