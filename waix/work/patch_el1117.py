import os, shutil, time, py_compile
f=os.path.expanduser("~/waix/bin/entreno_local.py")
s=open(f,encoding="utf-8").read()
shutil.copy2(f, f+".bak-reglatarea-"+time.strftime("%Y%m%d%H%M%S"))
HELP='''
# reglatarea 17/11 21h (grok-bot): regla corta del diccionario según la forma de la tarea (errores repetidos del día)
_REGLAS_TAREA = [  # (lang o None, patrón en la tarea, nombre de la entrada, archivo de diccionario)
    ("python", r"dos tareas", "dos_tareas_un_programa", "diccionario.json"),
    ("bash", r"una por l[ií]nea.*cu[aá]ntas l[ií]neas", "archivo_lineas_contar", "diccionario_bash.json"),
    ("bash", r"may[uú]sculas", "palabras_mayusculas", "diccionario_bash.json"),
]
def _regla_tarea(tarea, lang, limite=380):
    out = []
    for lg, pat, nombre, arch in _REGLAS_TAREA:
        if lg and lg != lang: continue
        if not re.search(pat, tarea or "", re.I | re.S): continue
        try:
            for e in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), arch), encoding="utf-8")):
                if e.get("name") == nombre:
                    out.append(e["does"] + " Ejemplo: " + e.get("example", "")); break
        except Exception: pass
    t = " ".join(out)
    return t[:limite]

def ejercicio(sbx, cancelar=lambda: False):'''
old='\ndef ejercicio(sbx, cancelar=lambda: False):'
assert s.count(old)==1
s=s.replace(old, HELP, 1)
old2='''    if lang == "javascript": sysp += "\\nIMPORTANTE: responde SOLO JavaScript'''
assert s.count(old2)==1, s.count(old2)
s=s.replace(old2, '''    _rt = _regla_tarea(tarea, lang)
    if _rt: sysp += "\\nRegla para esta tarea (diccionario): " + _rt; meta = dict(meta, regla_tarea=True)
'''+old2, 1)
open(f,"w",encoding="utf-8").write(s)
py_compile.compile(f, doraise=True)
print("ok")
