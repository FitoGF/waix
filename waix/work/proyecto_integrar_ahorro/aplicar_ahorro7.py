import parche as p
r='implementar.py'
print(p.reemplazar_bloque(r,'    respaldos = []\n','    respaldos = []  # size guard\n'),p.insertar_despues(r,'    respaldos = []  # size guard\n','    for origen,destino in plan_list:\n        if os.path.exists(destino) and os.path.getsize(origen)<os.path.getsize(destino)/2:\n            return False\n'))
