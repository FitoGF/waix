def cara_para(texto: str) -> str:
    texto_lower = texto.lower()
    if any(palabra in texto_lower for palabra in ["gracias", "genial"]):
        return "feliz"
    if any(palabra in texto_lower for palabra in ["lo siento", "error"]):
        return "triste"
    if any(palabra in texto_lower for palabra in ["wow", "increíble"]):
        return "sorprendido"
    if any(palabra in texto_lower for palabra in ["pensando", "un momento"]):
        return "pensando"
    return "neutral"
