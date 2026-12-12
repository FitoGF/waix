"""soluciones 04/11 (OK usuario): diccionario de soluciones aprobadas. Por paso aprobado guarda SOLO firmas de funciones
(nombre, parámetros) y una línea de qué hacen; nunca el código. para_tarea() devuelve lo que coincide, con tope de bytes."""
import os, re, json, ast, glob
H = os.path.expanduser
PROY = H("~/.waix/entrenamiento/proyectos"); RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "soluciones.json")
_RX = {"js": r"function\s+(\w+)\s*\(([^)]*)\)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\(([^)]*)\)\s*=>",
       "sh": r"^\s*(?:function\s+)?(\w+)\s*\(\)\s*\{()", "cpp": r"^[\w:<>,\s\*&]+?\s(\w+)\s*\(([^)]*)\)\s*\{",
       "swift": r"func\s+(\w+)\s*\(([^)]*)\)", "ps1": r"function\s+([\w-]+)\s*(?:\(([^)]*)\))?"}
_EXT = {".js": "js", ".sh": "sh", ".bash": "sh", ".zsh": "sh", ".cpp": "cpp", ".swift": "swift", ".ps1": "ps1"}
def _desc(nombre, doc, tarea):
    if doc: return doc.strip().splitlines()[0][:90]
    fr = [x.strip() for x in re.split(r"(?<=[.;])\s+", tarea or "") if re.search(rf"\b{re.escape(nombre)}\b", x)]
    fr = sorted(fr, key=lambda x: f"{nombre}(" not in x)
    return fr[0][:90] if fr else ""
def firmas(path, tarea=""):
    try: src = open(path, errors="ignore").read()
    except Exception: return []
    out = []
    if path.endswith(".py"):
        try: t = ast.parse(src)
        except SyntaxError: return []
        for n in t.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = n.args; ps = [x.arg for x in a.posonlyargs + a.args]
                d = len(a.defaults); ps = [p + ("=" + ast.unparse(a.defaults[i - (len(ps) - d)]) if i >= len(ps) - d else "") for i, p in enumerate(ps)]
                if a.vararg: ps.append("*" + a.vararg.arg)
                out.append(f"{n.name}({', '.join(ps)})" + (f" — {_desc(n.name, ast.get_docstring(n), tarea)}" if _desc(n.name, ast.get_docstring(n), tarea) else ""))
            elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id.isupper():
                out.append(f"{n.targets[0].id} (constante)")
    else:
        k = _EXT.get(os.path.splitext(path)[1])
        if k:
            for m in re.finditer(_RX[k], src, re.M):
                g = [x for x in m.groups()]; nom = g[0] or (g[2] if len(g) > 2 else None); par = (g[1] if g[0] else (g[3] if len(g) > 3 else "")) or ""
                if nom and nom not in ("if", "for", "while", "switch", "main", "return"):
                    ds = _desc(nom, "", tarea); out.append(f"{nom}({' '.join(par.split())})" + (f" — {ds}" if ds else ""))
    if not out and not path.endswith(".py"):  # script sin funciones: llamadas reales que usa (sin el código)
        us = []
        for x in re.findall(r"\b[A-Za-z_]\w*\.[A-Za-z_]\w*(?:\.\w+)?(?=\s*\(|\[|\b)", src):
            if x not in us and not re.match(r"^\d", x): us.append(x)
        cm = [w for w in re.findall(r"^\s*([a-z][\w-]+)\b", src, re.M) if w not in ("if", "then", "fi", "else", "for", "do", "done", "const", "let", "var", "return", "echo")]
        us += [w for w in dict.fromkeys(cm) if w not in us]
        if us: out.append("script sin funciones; usa: " + ", ".join(us[:10]))
    return out[:12]
def construir():
    D = {}
    for f in sorted(glob.glob(os.path.join(PROY, "*.json"))):
        try: pr = json.load(open(f))
        except Exception: continue
        wd = H(f"~/waix/work/proyecto_{pr['slug']}")
        for pa in pr.get("pasos", []):
            if pa.get("estado") != "ok": continue
            a = pa["archivo"]; p = os.path.join(wd, a)
            for cand in (f"{p}.aprobado_paso{pa['id']}", p):
                if os.path.exists(cand): p = cand; break
            fs = firmas(p if not p.endswith(f".aprobado_paso{pa['id']}") else p, pa.get("tarea", "")) if not p.endswith(f".aprobado_paso{pa['id']}") else _firmas_copia(p, a, pa.get("tarea", ""))
            if fs: D[f"{pr['slug']}/{pa['id']}"] = dict(archivo=a, fmt=pa.get("fmt", ""), tarea=pa.get("tarea", "")[:300], firmas=fs)
    json.dump(D, open(RUTA, "w"), ensure_ascii=False, indent=0); return D
def _firmas_copia(p, archivo, tarea):  # la copia .aprobado_pasoN no tiene la extensión real
    import tempfile, shutil
    d = tempfile.mkdtemp(); q = os.path.join(d, os.path.basename(archivo)); shutil.copy(p, q)
    try: return firmas(q, tarea)
    finally: shutil.rmtree(d, ignore_errors=True)
_STOP = set("que con los las del una por para como sin cada the and with que este esta paso archivo crear crea devuelve imprime".split())
def _pal(t): return {w for w in re.findall(r"[a-záéíóúñ_]{4,}", (t or "").lower()) if w not in _STOP}
def para_tarea(tarea, archivo="", slug="", maxb=350):
    try: D = json.load(open(RUTA))
    except Exception: return ""
    q = _pal(tarea); sc = []
    for k, v in D.items():
        s = len(q & _pal(v["tarea"] + " " + " ".join(v["firmas"]))) + (4 if archivo and v["archivo"] == archivo else 0) + (2 if slug and k.startswith(slug + "/") else 0)
        if s >= 5: sc.append((s, k, v))
    out, tam = [], 0
    for s, k, v in sorted(sc, key=lambda x: -x[0]):
        b = f"{v['archivo']} ({k}): " + "; ".join(v["firmas"])
        r = maxb - tam - 1
        while len(b.encode()) > r and b: b = b[:-1]
        if len(b) < 40: break
        out.append(b); tam += len(b.encode()) + 1
    return "\n".join(out)
if __name__ == "__main__":
    D = construir(); print(len(D), "pasos;", sum(len(json.dumps(v)) for v in D.values()), "bytes")
