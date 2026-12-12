from collections import defaultdict

def contar_repetidos(errores:list):
    if not errores:
        return {}
    
    errors_dict = defaultdict(int)
    for error in errores:
        errors_dict[error] += 1
    
    return dict(errors_dict)


def debe_cambiar(errores:list, n=3)->bool:
    if len(errores) < n:
        return False
    return len(set(errores[-n:])) == 1
