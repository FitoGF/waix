import parche as p
r='implementar.py'
a=p.reemplazar_bloque
print(a(r,'def respaldar(destino):\n','def respaldar(destino,sello):\n'),a(r,'bak = destino + ".bak"\n','bak = destino + ".bak-" + sello\n'),a(r,'        bak = respaldar(destino)\n','        bak = respaldar(destino,sello)\n'),p.insertar_despues(r,'import shutil\n','#'),a(r,'    for destino, bak in respaldos:\n        if bak is not None and os.path.exists(bak):\n            os.remove(bak)\n    \n    return True\n','    return True\n'))
