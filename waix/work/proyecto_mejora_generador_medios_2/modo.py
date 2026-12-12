def elegir_modo(pedido: str) -> str:
    texto = pedido.lower()
    if any(p in texto for p in ("voz", "habla", "di ", "dime", "pronuncia")):
        return "voz"
    if any(p in texto for p in ("imagen", "foto", "dibuja", "genera una imagen", "crea una imagen")):
        return "imagen"
    if any(p in texto for p in ("audio", "sonido", "música", "canción", "reproduce")):
        return "audio"
    return "voz"
