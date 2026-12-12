# Ejercicio 1: Imprimir el factorial de 5 (120)

def calcular_factorial(n):
    if n == 0:
        return 1
    else:
        return n * calcular_factorial(n-1)

n = 5
print(calcular_factorial(n))

# Ejercicio 2: Imprimir la palabra waix al revés (xiaw)

revesado_palabra = "waix"[::-1]
print(revesado_palabra)
