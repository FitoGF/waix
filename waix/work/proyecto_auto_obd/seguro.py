def comando_seguro(cmd: str) -> bool:
    """
    Verifica si un comando OBD es seguro (solo lectura).
    
    Args:
        cmd: Comando OBD a verificar
        
    Returns:
        True si el comando es seguro (modos 01, 03, 09 o comandos AT permitidos),
        False en caso contrario (incluye modo 04 que borra fallas)
    """
    if not cmd:
        return False
    
    # Normalizar: quitar espacios y convertir a mayúsculas
    cmd_limpio = cmd.replace(" ", "").upper()
    
    # Comandos AT permitidos (inicialización/configuración)
    comandos_at_permitidos = {"ATZ", "ATE0", "ATSP0", "ATRV"}
    if cmd_limpio in comandos_at_permitidos:
        return True
    
    # Verificar modos OBD permitidos (01, 03, 09)
    # Los comandos OBD empiezan con el modo (2 dígitos hex)
    if len(cmd_limpio) >= 2:
        modo = cmd_limpio[:2]
        if modo in {"01", "03", "09"}:
            return True
    
    return False
