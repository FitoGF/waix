def que_hago(fallos_iguales):
    if fallos_iguales < 3:
        return "repetir"
    elif fallos_iguales >= 3 and fallos_iguales <= 9:
        return "cambiar"
    else:
        return "pedir_ayuda"
