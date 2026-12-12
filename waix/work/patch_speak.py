import re
import subprocess
import time
import urllib.request
import json

path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

old_block = '''            if not _re.match(r'^[+-]?\\d+%$', rate):
                return self._json(400, {"error": "rate invalid"})'''

new_block = '''            if not _re.match(r'^[+-]?\\d+%$', rate):
                return self._json(400, {"error": "rate invalid"})
            if not rate.startswith(('+', '-')):
                rate = '+' + rate'''

if old_block in content:
    content = content.replace(old_block, new_block, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("waix-api.py parcheado correctamente.")
else:
    print("Bloque no encontrado o ya parcheado.")
