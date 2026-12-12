import os, re, shutil, py_compile
H = os.path.expanduser
G = ('\n# 27/11 (grok-bot, FitoGF: «Waix no está demostrando aprender del error»): patrones de una palabra común\n'
     '# (True, False, OK, error=, programa...) coincidían con casi cualquier fallo y daban pistas de OTROS proyectos.\n'
     'def _patron_basura(p):\n'
     '    p = p or ""\n'
     '    return len(p) < 12 and re.fullmatch(r"[\\w\\\\ =]+", p) is not None and not re.search(r"[A-Za-z]+(Error|Exception|Warning|Interrupt|Exit)\\b|importerror", p)\n')
def parchar(ruta, cambios, ancla):
    s = open(ruta, encoding="utf-8").read()
    if "_patron_basura" in s: print(ruta, "ya parchado"); return
    b = ruta + ".bak-1000_1127"
    if not os.path.exists(b): shutil.copy2(ruta, b)
    i = s.index(ancla); s = s[:i] + G + "\n" + s[i:]
    for a, n in cambios:
        assert s.count(a) == 1, (ruta, a); s = s.replace(a, n)
    open(ruta + ".tmp", "w", encoding="utf-8").write(s)
    py_compile.compile(ruta + ".tmp", doraise=True); os.replace(ruta + ".tmp", ruta); print(ruta, "OK")
parchar(H("~/waix/bin/hormiga.py"), [
    ("            pattern = entry.get('pattern', '')\n            if pattern:\n", "            pattern = entry.get('pattern', '')\n            if pattern and not _patron_basura(pattern):\n"),
    ("        if fuente.startswith('errores'):\n            if (e.get('cause', '') + ' ' + e.get('fix', '')) == texto:\n",
     "        if fuente.startswith('errores'):\n            if _patron_basura(e.get('pattern', '')): continue\n            if (e.get('cause', '') + ' ' + e.get('fix', '')) == texto:\n")],
    "def buscar(")
parchar(H("~/waix/bin/consulta.py"), [
    ("    for i, e in enumerate(L):\n        try:\n            if re.search(e[\"pattern\"], texto or \"\", re.I):\n",
     "    for i, e in enumerate(L):\n        try:\n            if _patron_basura(e.get(\"pattern\", \"\")): continue\n            if re.search(e[\"pattern\"], texto or \"\", re.I):\n")],
    "def error_pista(")
parchar(H("~/waix/modulos/enrutador.py"), [
    ("    if not titulo or not causa or not pista: return False\n    try: d = json.load(open(ruta, encoding=\"utf-8\"))\n",
     "    if not titulo or not causa or not pista: return False\n    if _patron_basura(titulo): return False  # 27/11: no aprender una palabra suelta como si fuera un error\n    try: d = json.load(open(ruta, encoding=\"utf-8\"))\n")],
    "def aprender(")
