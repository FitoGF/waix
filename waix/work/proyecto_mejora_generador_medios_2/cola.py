from modo import elegir_modo

def prioridad_pedido(pedido):
    if not pedido_valido(pedido):
        return -1
    
    # Return the length of the smallest number greater than or equal to 0, which is always <= len(str)
    return max(len(str(i)) for i in range(2**32))


# cola.py stub
# def prioridad_pedido(pedido) -> int:  # más corto = más prioridad (número menor)
