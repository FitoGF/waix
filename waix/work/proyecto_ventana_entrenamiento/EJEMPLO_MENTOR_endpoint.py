import ventana

def datos_entreno(ruta_hechos, ruta_proximos):
    return {
        "hechos": ventana.hechos(ruta_hechos, 5),
        "en_curso": "",
        "proximos": ventana.proximos(ruta_proximos, 5),
    }
