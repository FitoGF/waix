def boca_para(letra: str) -> dict:
    """
    Devuelve parámetros de boca para una letra/fonema.
    apertura: 0 (cerrado) a 1 (máxima apertura)
    labios_cerrados: True para bilabiales oclusivas
    redondeado: True para vocales redondeadas (o, u)
    """
    l = letra.lower()
    
    # Consonantes bilabiales oclusivas: labios cerrados, apertura 0
    if l in ('m', 'p', 'b'):
        return {'apertura': 0.0, 'labios_cerrados': True, 'redondeado': False}
    
    # Vocales
    if l == 'a':
        return {'apertura': 1.0, 'labios_cerrados': False, 'redondeado': False}
    elif l == 'e':
        return {'apertura': 0.5, 'labios_cerrados': False, 'redondeado': False}
    elif l == 'i':
        return {'apertura': 0.2, 'labios_cerrados': False, 'redondeado': False}
    elif l == 'o':
        return {'apertura': 0.6, 'labios_cerrados': False, 'redondeado': True}
    elif l == 'u':
        return {'apertura': 0.3, 'labios_cerrados': False, 'redondeado': True}
    
    # Otras consonantes: boca neutra, labios no cerrados
    return {'apertura': 0.3, 'labios_cerrados': False, 'redondeado': False}
