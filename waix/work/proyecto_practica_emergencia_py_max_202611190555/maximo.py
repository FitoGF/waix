# maximo.py con la función maximo(nums) que devuelve el mayor número de la lista.
def maximo(nums):
    if not nums:
        return None
    else:
        return max(nums)

# suma.py con la función suma(nums) que reciba una lista de números y devuelva su total.
def suma(nums):
    if len(nums) == 0:
        return 0
    else:
        return sum(nums)

# total.py con la función total(nums), que calcula el resultado de la suma de los elementos de una lista.
import math

def total(nums):
    if not nums:
        return None
    else:
        return sum(math.floor(num) for num in nums)
