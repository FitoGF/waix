#!/data/data/com.termux/files/usr/bin/python3
"""27/11 grok-bot: en do_POST 'sys' es local (hay un import sys más abajo); usar __import__."""
import os, shutil, re
PATH = os.path.expanduser("~/waix/bin/waix-api.py")
src = open(PATH, encoding="utf-8").read()
old = '                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n                import agente_mensajes as _am\n'
new = '                __import__("sys").path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n                import agente_mensajes as _am\n'
n = src.count(old)
print("bloques", n)
if n:
    dst = PATH + ".bak-msj1127c"
    if not os.path.exists(dst): shutil.copy2(PATH, dst); print("bak", dst)
    src = src.replace(old, new)
    tmp = PATH + ".tmp"; open(tmp, "w", encoding="utf-8").write(src); os.chmod(tmp, 0o600); os.replace(tmp, PATH)
    print("ok")
