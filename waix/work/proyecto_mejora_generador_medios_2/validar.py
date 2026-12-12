def pedido_valido(pedido):
    if len(str(pedido).strip()) == 0:
        return False
    else:
        return True
