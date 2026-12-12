def empaquetar(n, nbytes=4, orden="little"):
    return n.to_bytes(nbytes, byteorder=orden, signed=False)


def desempaquetar(b, orden="little"):
    return int.from_bytes(b, byteorder=orden, signed=False)


def mensaje(campos, orden="little"):
    resultado = bytearray()
    for valor, nbytes in campos:
        resultado.extend(empaquetar(valor, nbytes, orden))
    return bytes(resultado)


def leer_mensaje(data, forma, orden="little"):
    valores = []
    offset = 0
    for nbytes in forma:
        chunk = data[offset:offset + nbytes]
        if len(chunk) < nbytes:
            raise ValueError("Datos insuficientes para la forma especificada")
        valores.append(desempaquetar(chunk, orden))
        offset += nbytes
    return valores
