from cupo import puede_usar, registrar, senal  # bin/


def consultar(estado, proveedor, urgente, limite, llamar, hoy):
    if not puede_usar(estado, proveedor, urgente, limite):
        return None
    registrar(estado, proveedor, hoy)
    try:
        return llamar()
    except Exception as e:
        if hasattr(e, "code") and e.code in (429, 402):
            senal(estado, proveedor, e.code)
            return None
        raise
