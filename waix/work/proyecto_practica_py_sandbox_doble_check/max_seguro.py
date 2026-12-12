# max_seguro.py

def max_seguro(xs):
    if not xs:
        return None
    else:
        return max(xs)

print(max_seguro([3, -1, 9]))
print(max_seguro([]))
