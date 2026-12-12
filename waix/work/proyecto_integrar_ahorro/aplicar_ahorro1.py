import parche, os
r = "telegram.py"
v = "        time.sleep(1)"
n = "        time.sleep(30 if ahorro.activo(os.path.expanduser('~/waix/work/ahorro.json')) else 1)"
a = "import time"
t = "try:\n    import ahorro\nexcept ImportError:\n    pass"
print(parche.reemplazar_bloque(r, v, n), parche.insertar_despues(r, a, t))
