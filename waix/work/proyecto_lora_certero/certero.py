def valida(pregunta, respuesta):
    if len(respuesta) < 10:
        return False
    r = respuesta.lower()
    if 'qwen' in r:
        return False
    if 'openai' in r:
        return False
    if 'alibaba' in r:
        return False
    if 'modelo de lenguaje' in r:
        return False
    return True

def ejemplo(pregunta, respuesta):
    if valida(pregunta, respuesta):
        return {
            'messages': [
                {'role': 'user', 'content': pregunta},
                {'role': 'assistant', 'content': respuesta}
            ],
            'activo': False
        }
    return None
