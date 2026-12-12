import os, sys

def maximo(nums):
    if not nums:
        return None
    
    return max(nums)

if __name__ == "__main__":
    try:
        num_list = [int(x) for x in input("Enter a list of numbers separated by spaces: ").split()]
        print(maximo(num_list))
    except Exception as e:
        print(e)
