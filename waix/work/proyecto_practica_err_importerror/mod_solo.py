# mod_solo.py

def doble(x):
    return x * 2

if __name__ == "__main__":
    try:
        print(doble(3))
    except TypeError as e:
        print(e)
