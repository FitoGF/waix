def es_local_first(texto: str) -> bool:
    """
    Determina si el pedido debe ser resuelto por el modelo local.
    
    Regla:
    - True: Si el usuario NO pide explícitamente usar la colmena.
    - False: Solo si el usuario pide explícitamente usar la colmena.
    
    La colmena se identifica por la mención de "colmena" o el emoji 🐝.
    """
    texto_lower = texto.lower()
    
    # Verificar si se pide explícitamente la colmena
    if "colmena" in texto_lower or "🐝" in texto:
        return False
    
    # Por defecto, todo lo demás se resuelve localmente
    return True
