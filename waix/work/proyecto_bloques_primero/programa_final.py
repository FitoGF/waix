with open('datos.txt', encoding='utf-8') as _f:
    texto = _f.read()
print(len(texto.split()))
palabras = texto.split()
if palabras:
    print(max(palabras, key=len))
