with open('datos.txt', encoding='utf-8') as _f:
    texto = _f.read()
print(len(texto.split()))
mas_larga = max(texto.split(), key=len)
print(mas_larga)
