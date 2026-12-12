import re

def explicar(linea: str) -> str:
    linea = linea.strip()
    
    # Verificar si es 'return X'
    if linea.startswith('return '):
        x = linea[7:].strip()
        # X puede ser un número o un nombre (identificador)
        # Asumimos que si queda algo después de 'return ', es X
        if x:
            return f"Devuelve {x}."
    
    # Verificar si es 'def nombre(...):'
    if linea.startswith('def '):
        # Buscar el nombre de la función
        # Formato esperado: def nombre(...):
        match = re.match(r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(', linea)
        if match:
            nombre = match.group(1)
            return f"Define la función {nombre}."
    
    # Si no reconocés, devolvé 'No entiendo esa línea.'
    return "No entiendo esa línea."
