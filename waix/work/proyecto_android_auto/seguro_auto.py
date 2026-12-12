def es_seguro_en_auto(accion: str) -> bool:
    """Devuelve True si la acción es segura mientras se conduce."""
    seguras = {"musica", "llamar", "navegar", "responder_voz"}
    return accion in seguras
