def generar(pedido: str) -> str:
    p = pedido.lower()
    if ('suma' in p or 'sume' in p) and ('función' in p or 'funcion' in p):
        return "def suma(a, b):\n    return a + b\n"
    if 'hola' in p:
        return 'def hola():\n    return "hola"\n'
    return '# no se como'
