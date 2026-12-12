def decodificar_dtc(dos_bytes: str) -> str:
    partes = dos_bytes.split()
    if len(partes) != 2:
        raise ValueError("Se esperan dos bytes separados por espacio")
    b1 = int(partes[0], 16)
    b2 = int(partes[1], 16)

    letra_codigo = (b1 >> 6) & 0x03
    letras = ['P', 'C', 'B', 'U']
    letra = letras[letra_codigo]

    primer_digito = (b1 >> 4) & 0x03

    resto = ((b1 & 0x0F) << 8) | b2
    resto_hex = f"{resto:03X}"

    return f"{letra}{primer_digito}{resto_hex}"
