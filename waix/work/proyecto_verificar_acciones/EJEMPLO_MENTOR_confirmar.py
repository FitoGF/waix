# Agregar AL FINAL de verificar.py (no reescribir el archivo entero).
# No borrar archivo/compila/comando.

def confirmar(accion, resultado, registro='~/.waix/verificaciones.jsonl'):
    import time as _t
    ok, motivo = resultado
    ruta = os.path.expanduser(registro)
    base = os.path.dirname(ruta)
    if base:
        os.makedirs(base, exist_ok=True)
    with open(ruta, 'a', encoding='utf-8') as f:
        f.write(json.dumps({"t": _t.time(), "accion": accion, "ok": bool(ok), "motivo": motivo}, ensure_ascii=False) + "\n")
    if ok:
        return "hecho: " + str(motivo)
    return "NO verificado: " + str(motivo)
