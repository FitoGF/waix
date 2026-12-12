from garganta import fonema_a_params

def sintetizar(texto):
    out = []
    for ch in str(texto or ""):
        if ch.isalpha():
            out.append(fonema_a_params(ch.lower()))
    return out
