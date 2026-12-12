# maximo.py (practica_emergencia_py_max/1): maximo(nums) — Escribe maximo.py con una función maximo(nums) que devuelva el mayor número de la lista.

def maximo(nums):
    if not nums:
        return None
    
    return max(nums)

if __name__ == "__main__":
    print(maximo([7, 23, -45, 10]))  # Output: 23
