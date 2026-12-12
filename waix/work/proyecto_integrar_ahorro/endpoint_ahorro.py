import ahorro

def manejar(on, ruta_flag, apagar_modelo, reposo_off, reposo_on):
    if on:
        ahorro.activar(ruta_flag, apagar_modelo, reposo_off)
        return "Modo ahorro activado: entrenamientos pausados y consumo reducido."
    else:
        ahorro.desactivar(ruta_flag, reposo_on)
        return "Modo ahorro desactivado: sistema normalizado."
