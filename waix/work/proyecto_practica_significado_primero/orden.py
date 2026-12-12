def responder(pregunta):
    if pregunta == "colmena":
        return "La vida real de FitoGF (FitoGF)'s colmena es un asistente que revisa mi trabajo y me deja pistas."
    elif pregunta == "hormiga":
        return "La vida real de FitoGF (FitoGF)'s hormiga es una IA que corre en el teléfono de FitoGF, dentro del Pixel 4 XL."
    else:
        return f"No respondo sobre {pregunta}. Pista: Responder primero con la vida real de FitoGF (FitoGF)."

print(responder("colmena"))
