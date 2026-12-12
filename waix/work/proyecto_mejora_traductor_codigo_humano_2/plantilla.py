from intencion import detectar_intencion
def plantilla_explicacion(nombre, pasos):
    intencion = detectar_intencion(nombre)
    pasos_str = "; ".join(f"{i+1}. {p}" for i, p in enumerate(pasos))
    return f"{nombre} ({intencion}): {pasos_str}"

error='no se guardó: no compila (File "plantilla.py", line 3 | SyntaxError: invalid character \'«\' (U+00AB))'
