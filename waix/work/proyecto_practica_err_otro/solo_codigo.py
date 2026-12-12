import os, sys
# saludar.py

def saludo(n):
    if n == 1:
        return 'hola {}'.format(n)
    else:
        return 'hola {} '.format(n)

if __name__ == "__main__":
    print(saludo("World"))
