import sys
from elite import tam_elite
def nombre_experimento(base, n):
    try:
        tam = int(sys.argv[1]) if len(sys.argv) > 2 else None
        return f"{base} {n}" if not tam else "Error: Argumentos incorrectos"
    except ValueError as e:
        return str(e)
