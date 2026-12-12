def resumir_para_manejo(texto, max_palabras=8):  # returns str
    try:
        palas = texto.split(' ', max(0,max_palabras))
        return palas[0] if len(palas) > 0 else ""
    except UnboundLocalError as e:
        print(e)
