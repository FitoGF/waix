def ordenar_comandos(comandos):  # returns list[str]
    return sorted(comandos, key=lambda x: (len(x), x))
