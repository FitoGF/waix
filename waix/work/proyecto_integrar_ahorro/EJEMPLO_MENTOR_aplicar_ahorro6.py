import parche as p
r='implementar.py'
print(p.reemplazar_bloque(r,'                return False\n    return True\n','                return False\n        elif ruta.endswith(\'.sh\'):\n            if subprocess.run([\'bash\',\'-n\',ruta]).returncode:\n                return False\n    return True\n'),p.insertar_despues(r,'import shutil\n','import subprocess\n'))
