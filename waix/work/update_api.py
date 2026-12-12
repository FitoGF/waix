import os, sys

path = os.path.expanduser('~/waix/bin/waix-api.py')
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Sys path e import de casos
import_find = 'import json, os, re, urllib.error, subprocess, time, urllib.parse, urllib.request'
import_replace = '''import json, os, re, urllib.error, subprocess, time, urllib.parse, urllib.request
import sys
_bin_dir = os.path.expanduser('~/waix/bin')
if _bin_dir not in sys.path:
    sys.path.insert(0, _bin_dir)
try:
    import casos
except Exception as _e:
    casos = None'''

if import_find in content:
    content = content.replace(import_find, import_replace, 1)
    print("Import injected")
else:
    print("Import target not found, skipping or already done")

# 2. Local chat injection
local_target = '''def local_chat(text):'''
local_replace = '''def local_chat(text):
    cases_prefix = ""
    try:
        if 'casos' in globals() and casos is not None:
            res = casos.buscar(text, k=3)
            if res:
                lines = [f"- Problema: {c[1]}\n  Solución: {c[2][:600]}" for c in res]
                cases_prefix = "Casos parecidos resueltos antes:\n" + "\n".join(lines) + "\n\n"
    except Exception as e:
        print("Error buscando casos en local_chat:", e)'''

if local_target in content and 'cases_prefix = ""' not in content:
    content = content.replace(local_target, local_replace, 1)
    content = content.replace('{"role": "user", "content": text}', '{"role": "user", "content": cases_prefix + text}', 1)
    print("local_chat modified")

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
