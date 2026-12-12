
import json, shutil, time, os, sys
os.chdir(os.path.expanduser("~/waix/bin")); sys.path.insert(0, ".")
s = open("maestria.py").read()
shutil.copy2("maestria.py", "maestria.py.bak-hormiga1126")
shutil.copy2("errores.json", "errores.json.bak-hormiga1126")
a = 'jerr = f"Tu JSON no es válido: {e}.'
assert a in s
s = s.replace(a, 'jerr = f"JSONDecodeError: Tu JSON no es válido: {e}.')
b = '        msgs += [{"role": "assistant", "content": txt}, {"role": "user", "content": f"El checker real dice: {det}. Cambia algo distinto; hacer lo mismo no trae resultados distintos."}]'
assert b in s
s = s.replace(b, '''        _hp = ""
        try:  # 26/11 (FitoGF: «¿por qué no usó el pensamiento de hormiga?»): consulta propia en mis diccionarios antes de reintentar
            import proyectos as _PRH; _ht, _hf = _PRH._hormiga(det, N["fmt"])
            if _ht: _hp = f" Mi consulta hormiga en mis diccionarios dice: {_ht}"
            _PRH._hlog("maestria", bool(_ht), False, f"nivel={nv} fuente={_hf}")
        except Exception: pass
        msgs += [{"role": "assistant", "content": txt}, {"role": "user", "content": f"El checker real dice: {det}.{_hp} Cambia algo distinto; hacer lo mismo no trae resultados distintos."}]''')
open("maestria.py", "w").write(s)
d = json.load(open("errores.json"))
if not any("JSONDecodeError" in e.get("pattern", "") for e in d):
    d.append({"pattern": "JSONDecodeError|Invalid control character|Unterminated string", "cause": "El JSON no se puede leer: casi siempre un texto entre comillas quedó partido en dos líneas, o falta una coma o una comilla.", "fix": "Mire la línea que indica el error. Cada texto entre comillas debe abrirse y cerrarse en la misma línea; entre elementos va una coma.", "probado": "mentor grok-bot 26/11"})
    json.dump(d, open("errores.json", "w"), ensure_ascii=False, indent=1)
import py_compile; py_compile.compile("maestria.py", doraise=True)
import proyectos as P
print(P._hormiga("JSONDecodeError: Tu JSON no es válido: Invalid control character at: line 3 column 40", "json"))
