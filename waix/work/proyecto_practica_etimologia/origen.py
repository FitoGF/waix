import modulos.cargar as cargador

def origen(pregunta):
    try:
        diccionario = cargador.ruta_definicion(pregunta)
        return diccionario['etimología']
    except (KeyError, TypeError) as e:
        print(f"Error: {e}. Pista: Revisa la palabra por su etimología en el diccionaro.")
