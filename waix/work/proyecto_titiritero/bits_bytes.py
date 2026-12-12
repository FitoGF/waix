def a_bin(n, bits=8):
    return format(int(n), "0{}b".format(bits))

def a_hex(n):
    return format(int(n), "x")

def de_bin(s):
    return int(str(s), 2)

def de_hex(s):
    return int(str(s), 16)

def texto_a_bytes(t):
    return list(str(t).encode("utf-8"))

def bytes_a_texto(bs):
    return bytes(bs).decode("utf-8")
