def armar(usuario, extra='') -> list:
    if not usuario.startswith('t'):
        return [{'role': 'system', 'content': SISTEMA}, {'role': 'user', 'content': (extra + '\n\n' if extra else '') + usuario}]
    
# Contexto real
SISTEMA = "constante str con tus reglas e identidad, siempre igual"
armar("Que tal hacer una mezcla de lo mejor de las 3 propuestas?", "t")
