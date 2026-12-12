def subir(archivo, validar, nube):
    try:
        if validar(archivo):
            return nube(archivo)
        else:
            return 'local_fallo'
    except Exception:
        return 'local_fallo'
