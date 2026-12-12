import os, re, shutil, time, py_compile
P = os.path.expanduser("~/waix/bin/proyectos.py")
bak = P + ".bak-1a-1116"; shutil.copy(P, bak)
s = open(P, encoding="utf-8").read(); o = s

# 1) prompt de parche
a1 = 'os.makedirs(PDIR, exist_ok=True)\n'
assert s.count(a1) == 1
s = s.replace(a1, a1 + '''# 1a 16/11 (OK FitoGF, Consejo 10:17): con archivo ya escrito y grande, o fallas por corte/plan JSON, pedir SOLO el parche
SYS_PARCHE = _Sys("Eres Waix trabajando en un proyecto propio, un paso por vez. El archivo ya existe: NO lo reescribas entero. Responde SOLO con uno o más parches, sin explicaciones, cada uno así: una línea <<<<<<< VIEJO, después las líneas EXACTAS del archivo actual que cambian (copiadas tal cual, pocas pero únicas), una línea =======, después las líneas nuevas que las reemplazan, y una línea >>>>>>> NUEVO. Para agregar código, en VIEJO pon la línea donde se inserta y en NUEVO esa misma línea más las nuevas. Código en {fmt}.")
_PARCHE_RE = re.compile(r"<<<<<<< ?VIEJO[^\\n]*\\n(.*?)\\n?=======[^\\n]*\\n(.*?)\\n?>>>>>>> ?NUEVO", re.S)
def _modo_parche(pa, actual):
    """True si conviene pedir parche: archivo existente no trivial y (grande, o el último fallo fue corte/plan JSON)."""
    a = actual or ""; u = pa.get("ult", "") or ""
    if not a.strip() or a.lstrip().startswith("# Archivo nuevo:"): return False
    return len(a) > 1500 or "cortada" in u or "plan JSON" in u
def _aplicar_parches(base, txt):
    """(texto_nuevo, n) si todos los parches VIEJO/NUEVO calzan exactos una sola vez; (None, motivo) si alguno no; (None, '') si no hay parches."""
    ps = _PARCHE_RE.findall(txt or "")
    if not ps: return None, ""
    t = base or ""
    for v, n in ps:
        c = t.count(v) if v.strip() else 0
        if c != 1: return None, ("parche: el bloque VIEJO no está tal cual en el archivo" if c == 0 else f"parche: el bloque VIEJO aparece {c} veces") + " (copiar las líneas exactas, con algo más de contexto)"
        t = t.replace(v, n, 1)
    return t, len(ps)
''', 1)

# 2) _escribir aplica parches
a2 = '    if _c: _GUARDA_ULT[0] = _c; _log_modo("guarda_cortada"); return _c\n'
assert s.count(a2) == 1
s = s.replace(a2, a2 + '''    if "<<<<<<<" in (txt or ""):  # 1a 16/11 (OK FitoGF): respuesta en parches VIEJO/NUEVO, sin reinyectar
        try:
            _t, _n = _aplicar_parches(base, txt)
            if _t is not None:
                open(f, "w").write(_t); _log_modo(f"parche_ok_{_n}")
                _m = guarda_codigo(f, _t)
                if _m: open(f, "w").write(base or ""); _GUARDA_ULT[0] = _m; _log_modo("parche_no_compila")
                return _GUARDA_ULT[0]
            if _n: _GUARDA_ULT[0] = "no se guardó: " + _n; _log_modo("parche_no_calza"); return _GUARDA_ULT[0]
        except Exception: pass
''', 1)

# 3) elegir prompt
a3 = '    _sysm = SYS.format(fmt=pa["fmt"])  # 04/11b'
assert s.count(a3) == 1
i = s.index(a3); j = s.index("\n", i) + 1
s = s[:j] + '''    try:  # 1a 16/11 (OK FitoGF): pedir solo el parche
        if _modo_parche(pa, actual): _sysm = SYS_PARCHE.format(fmt=pa["fmt"]); _log_modo("pide_parche")
    except Exception: pass
''' + s[j:]

# 4) pausa tras 3 fallas iguales
a4 = 'PAUSA_N = 20  #'
assert s.count(a4) == 1
s = s.replace(a4, 'PAUSA_N = 3  # 16/11 OK FitoGF (Consejo 10:17): pausa a las 3 fallas iguales, antes 20.', 1)
a5 = 'PAUSA_REACT = 10  #'
assert s.count(a5) == 1
s = s.replace(a5, 'PAUSA_REACT = 5  # 16/11 (con PAUSA_N=3) antes 10.', 1)

open(P, "w", encoding="utf-8").write(s)
try: py_compile.compile(P, doraise=True)
except Exception as e:
    shutil.copy(bak, P); print("REVERTIDO", e); raise SystemExit(1)
# prueba de _aplicar_parches
import importlib.util, sys
sys.path.insert(0, os.path.dirname(P))
ns = {}
src = s[s.index("_PARCHE_RE ="):s.index("# ---------- guarda 10/11") if False else s.index("def _modo_parche")]
exec("import re\n" + src + s[s.index("def _aplicar_parches"):s.index("\n'''", 0) if False else s.index("def _aplicar_parches")+900].split("\n# ")[0], ns)
b = "a = 1\nb = 2\nprint(a+b)\n"
r = "```\n<<<<<<< VIEJO\nb = 2\n=======\nb = 5\n>>>>>>> NUEVO\n```"
print("prueba:", ns["_aplicar_parches"](b, r))
print("prueba no calza:", ns["_aplicar_parches"](b, r.replace("b = 2", "c = 2", 1)))
print("OK compilado; bak:", bak)
