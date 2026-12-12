# maximo.py con la función maximo(nums) que devuelva el mayor número de la lista.
def maximo(nums):
    if not nums:
        return None
    
    return max(nums)

if __name__ == "__main__":
    print(maximo([1, 2, 3]))
