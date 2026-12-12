"""Bloques de Waix: programar armando piezas probadas (pedido FitoGF 26/11: «bloques primero»).
- traducir(lista): los 5 bloques de edición de siempre (leer, buscar, reemplazar, insertar_despues, guardar). Sin cambios.
- Caja de bloques (datos, no núcleo): caja_bloques.json con {nombre, lenguaje, descripcion, plantilla, parametros, palabras, prueba}.
  La caja crece con agregar() sin tocar este archivo. Plantillas con {{param}}; los valores de varias líneas se sangran solos.
- armar(plano, lenguaje): plano = [{"bloque": "leer_archivo", "ruta": "datos.txt", "var": "texto"}, ...] -> código.
  Un parámetro puede ser otro plano (lista) y se arma adentro con la sangría correcta.
- probar(bloque): genera el código de la prueba, lo corre (python3/bash) y compara la salida.
Uso: python3 bloques.py --lista | --probar [nombre] | --armar plano.json [python|bash] | --buscar texto"""
import json, os, re, sys, time, shutil, tempfile, subprocess, shlex


def traducir(lista):
    lineas = []
    for b in lista:
        if b['b'] == 'leer':
            lineas.append(f"t = open({b['ruta']!r}).read()")
        elif b['b'] == 'buscar':
            lineas.append(f"print({b['texto']!r} in t)")
        elif b['b'] == 'reemplazar':
            lineas.append(f"t = t.replace({b['viejo']!r}, {b['nuevo']!r}, 1)")
        elif b['b'] == 'insertar_despues':
            lineas.append(f"t = t.replace({b['ancla']!r}, {b['ancla']!r} + {b['texto']!r}, 1)")
        elif b['b'] == 'guardar':
            lineas.append(f"open({b['ruta']!r}, 'w').write(t)")
    return "\n".join(lineas)


# ---------- caja de bloques (27/11 GROK, pedido FitoGF) ----------
_BD = os.path.dirname(os.path.abspath(__file__))
CAJA = os.environ.get("WAIX_CAJA") or os.path.join(_BD, "caja_bloques.json")
LENGUAJES = ("python", "bash")
_ALIAS = {"py": "python", "python3": "python", "sh": "bash", "shell": "bash"}
_PH = re.compile(r"\{\{(\w+)\}\}")


def _lang(l):
    l = (l or "python").strip().lower()
    return _ALIAS.get(l, l)


def cargar_caja(ruta=None):
    try:
        d = json.load(open(ruta or CAJA, encoding="utf-8"))
        return d if isinstance(d, list) else []
    except Exception:
        return []


def obtener(nombre, lenguaje="python", ruta=None):
    lg = _lang(lenguaje)
    for b in cargar_caja(ruta):
        if b.get("nombre") == nombre and b.get("lenguaje") == lg:
            return b
    return None


def _valor(v, tipo, lg):
    if isinstance(v, list):
        return armar(v, lg)
    if tipo == "texto":
        return repr(str(v)) if lg == "python" else shlex.quote(str(v))
    return str(v)


def generar(bloque, params=None, lenguaje=None):
    """Código del bloque (dict o nombre) con sus parámetros; faltantes -> 'defecto'."""
    if isinstance(bloque, str):
        b = obtener(bloque, lenguaje or "python")
        if not b:
            raise KeyError(f"no hay bloque {bloque!r} en {_lang(lenguaje)}: créalo y guárdalo con agregar()")
        bloque = b
    lg = bloque.get("lenguaje", "python"); defs = bloque.get("parametros", {}) or {}; params = params or {}
    out = []
    for linea in bloque["plantilla"].split("\n"):
        sangria = re.match(r"[ \t]*", linea).group(0)
        def rep(m):
            k = m.group(1); d = defs.get(k, {})
            if k in params: v = params[k]
            elif "defecto" in d: v = d["defecto"]
            else: raise KeyError(f"falta el parámetro {k!r} del bloque {bloque.get('nombre')}")
            return _valor(v, d.get("tipo", "codigo"), lg).replace("\n", "\n" + sangria)
        out.append(_PH.sub(rep, linea))
    return "\n".join(out)


def armar(plano, lenguaje="python"):
    """Plano (lista de {"bloque": nombre, params...}) -> código. Acepta también los 5 bloques de edición {"b": ...}."""
    lg = _lang(lenguaje); partes = []
    for p in plano:
        if not isinstance(p, dict):
            raise ValueError(f"cada pieza del plano es un dict, no {type(p).__name__}")
        if "b" in p and "bloque" not in p:
            partes.append(traducir([p])); continue
        if "bloque" not in p:
            raise ValueError("pieza sin clave 'bloque': " + json.dumps(p, ensure_ascii=False)[:80])
        if p["bloque"] == "a_mano":  # lo que ningún bloque cubre todavía
            partes.append(str(p.get("codigo", ""))); continue
        partes.append(generar(p["bloque"], {k: v for k, v in p.items() if k != "bloque"}, lg))
    return "\n".join(partes)


def correr(codigo, lenguaje="python", carpeta=None, timeout=10):
    """Corre código en una carpeta (temporal si no se da). Devuelve (rc, salida, error)."""
    lg = _lang(lenguaje); tmp = None
    if not carpeta:
        tmp = carpeta = tempfile.mkdtemp(prefix="bloq_")
    try:
        f = os.path.join(carpeta, "_bloque.py" if lg == "python" else "_bloque.sh")
        open(f, "w", encoding="utf-8").write(codigo + "\n")
        cmd = [sys.executable or "python3", f] if lg == "python" else ["bash", f]
        try:
            r = subprocess.run(cmd, cwd=carpeta, capture_output=True, text=True, timeout=timeout)
            return r.returncode, r.stdout, r.stderr
        except subprocess.TimeoutExpired:
            return 124, "", "timeout"
    finally:
        if tmp: shutil.rmtree(tmp, ignore_errors=True)


def codigo_prueba(bloque):
    pr = bloque.get("prueba") or {}; lg = bloque.get("lenguaje", "python")
    partes = [pr.get("antes", ""), generar(bloque, pr.get("params", {})), pr.get("despues", "")]
    return "\n".join(x for x in partes if x)


def probar(bloque):
    """(ok, detalle): genera el código de prueba, lo ejecuta y compara la salida con 'esperado'."""
    try:
        if "esperado" not in (bloque.get("prueba") or {}):
            return False, "el bloque no tiene prueba con 'esperado'"
        cod = codigo_prueba(bloque)
    except Exception as e:
        return False, f"no se pudo generar: {e}"
    rc, out, err = correr(cod, bloque.get("lenguaje", "python"))
    esp = str(bloque["prueba"]["esperado"]).strip()
    ok = rc == 0 and out.strip() == esp
    return ok, ("ok" if ok else f"rc={rc} salida={out.strip()[:200]!r} esperado={esp[:200]!r} error={err.strip()[-300:]!r}")


_CAMPOS = ("nombre", "lenguaje", "descripcion", "plantilla", "parametros", "prueba")


def validar(bloque):
    """'' si el bloque está bien formado; si no, el motivo."""
    if not isinstance(bloque, dict): return "el bloque debe ser un dict"
    falt = [k for k in _CAMPOS if k not in bloque]
    if falt: return "faltan campos: " + ", ".join(falt)
    if _lang(bloque["lenguaje"]) not in LENGUAJES: return "lenguaje no soportado: " + str(bloque["lenguaje"])
    if not re.fullmatch(r"[a-z0-9_]+", str(bloque["nombre"])): return "nombre: solo minúsculas, números y _"
    usados = set(_PH.findall(bloque["plantilla"]))
    sin = [k for k in usados if k not in (bloque["parametros"] or {})]
    if sin: return "parámetros sin describir: " + ", ".join(sin)
    if "esperado" not in (bloque["prueba"] or {}): return "la prueba necesita 'esperado'"
    return ""


def _norm(s): return re.sub(r"\s+", " ", s or "").strip()


def agregar(bloque, ruta=None):
    """Guarda el bloque en la caja SOLO si está bien formado, pasa su prueba y no está repetido.
    Devuelve (ok, motivo). Copia de seguridad diaria (.bak-AAAAMMDD) antes de escribir."""
    ruta = ruta or CAJA
    m = validar(bloque)
    if m: return False, m
    bloque = dict(bloque, lenguaje=_lang(bloque["lenguaje"]))
    caja = cargar_caja(ruta)
    for b in caja:
        if b.get("nombre") == bloque["nombre"] and b.get("lenguaje") == bloque["lenguaje"]:
            return (True, "ya estaba (igual)") if _norm(b.get("plantilla")) == _norm(bloque["plantilla"]) else (False, "repetido: ya hay un bloque con ese nombre")
        if b.get("lenguaje") == bloque["lenguaje"] and _norm(b.get("plantilla")) == _norm(bloque["plantilla"]):
            return False, "repetido: misma plantilla que " + b.get("nombre", "?")
    ok, det = probar(bloque)
    if not ok: return False, "no pasó su prueba: " + det
    bloque.setdefault("creado", time.strftime("%d/%m/%Y %H:%M"))
    if os.path.exists(ruta):
        bak = ruta + ".bak-" + time.strftime("%Y%m%d")
        if not os.path.exists(bak): shutil.copy2(ruta, bak)
    caja.append(bloque)
    tmp = ruta + ".tmp"
    json.dump(caja, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, ruta)
    return True, "guardado"


_GENERICAS = {"archivo", "texto", "datos", "si", "cada", "resultado", "valor"}


_SINONIMOS_BLOQUE = {
    "cuente": {"contar", "cuenta", "conteo", "count"},
    "cuenta": {"contar", "cuente", "conteo", "count"},
    "contar": {"cuente", "cuenta", "conteo", "count"},
    "conteo": {"contar", "cuente", "cuenta", "count"},
}

def _raiz(w):
    """Raíz simple ES/EN: cuente→cuent, contar→cont, counting→count (COMPOSER 27/11)."""
    w = (w or "").lower()
    if len(w) < 4:
        return w
    for suf in ("mente", "ciones", "cion", "ción", "ando", "iendo", "ados", "idas", "aste", "ieron",
                "amos", "emos", "imos", "ará", "erá", "irá", "ing", "tion", "sion", "ers", "ies",
                "es", "ed", "ly", "ar", "er", "ir", "as", "os", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[:-len(suf)]
            break
    # núcleo: quita vocal final (cuente→cuent) para acercar formas verbales
    while len(w) > 4 and w[-1] in "aeiouáéíóú":
        w = w[:-1]
    return w

def _palabras_coinciden(a, b):
    if a == b:
        return True
    ra, rb = _raiz(a), _raiz(b)
    if ra == rb:
        return True
    if len(ra) >= 4 and len(rb) >= 4 and (ra.startswith(rb) or rb.startswith(ra)):
        return True
    return False

def buscar(texto, lenguaje=None, n=3, ruta=None):
    """Bloques cuyo nombre/palabras/descripcion coinciden con el texto (mejores primero)."""
    pal = set(re.findall(r"[a-záéíóúñ0-9_]+", (texto or "").lower()))
    for w in list(pal):
        pal |= _SINONIMOS_BLOQUE.get(w, set())
    lg = _lang(lenguaje) if lenguaje else None; out = []
    for b in cargar_caja(ruta):
        if lg and b.get("lenguaje") != lg: continue
        kw = set(w.lower() for w in b.get("palabras", [])) | set(b.get("nombre", "").split("_"))
        # también descripción (palabras ≥4)
        for w in re.findall(r"[a-záéíóúñ0-9_]+", (b.get("descripcion") or "").lower()):
            if len(w) >= 4:
                kw.add(w)
        s = 0
        for w in pal:
            for k in kw:
                if _palabras_coinciden(w, k):
                    s += 1 if w in _GENERICAS or k in _GENERICAS else 2
                    break
        # 27/11 COMPOSER: una coincidencia de raíz no genérica basta (cuente↔contar)
        if s >= 2 or (s >= 1 and any(_palabras_coinciden(w, k) and w not in _GENERICAS and k not in _GENERICAS for w in pal for k in kw)):
            out.append((s, b))
    out.sort(key=lambda x: -x[0])
    return [b for _, b in out[:n]]


def para_tarea(tarea, lenguaje="python", limite=300):
    """Texto corto para el prompt: bloques útiles para la tarea, con su código de ejemplo. '' si nada sirve."""
    try:
        lg = _lang(lenguaje)
        if lg not in LENGUAJES: return ""
        lineas, b = [], 0
        for bl in buscar(tarea, lg, 3):
            try: ej = generar(bl).replace("\n", "\\n")
            except Exception: continue
            s = f"- {bl['nombre']}: {ej[:120]}"
            if b + len(s.encode()) + 1 > limite: break
            lineas.append(s); b += len(s.encode()) + 1
        return "\n".join(lineas)
    except Exception:
        return ""


def probar_todos(ruta=None, nombre=None):
    res = []
    for b in cargar_caja(ruta):
        if nombre and b.get("nombre") != nombre: continue
        ok, det = probar(b); res.append((b.get("lenguaje"), b.get("nombre"), ok, det))
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "--lista":
        print("edición (traducir): leer, buscar, reemplazar, insertar_despues, guardar")
        for b in cargar_caja(): print(f"{b['lenguaje']:6} {b['nombre']:22} {b.get('descripcion','')}")
    elif a[0] == "--probar":
        r = probar_todos(nombre=a[1] if len(a) > 1 else None)
        for lg, n, ok, det in r: print(("OK   " if ok else "FALLA"), lg, n, "" if ok else det)
        print(f"{sum(x[2] for x in r)}/{len(r)} bloques pasan"); sys.exit(0 if r and all(x[2] for x in r) else 1)
    elif a[0] == "--armar":
        print(armar(json.load(open(a[1], encoding="utf-8")), a[2] if len(a) > 2 else "python"))
    elif a[0] == "--buscar":
        for b in buscar(" ".join(a[1:])): print(b["lenguaje"], b["nombre"], "-", b.get("descripcion", ""))
    else:
        print(__doc__)
