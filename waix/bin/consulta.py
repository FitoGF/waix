import re, os, json, time, shutil
import diccionario

STOP = {'the','and','for','not','has','with','from','error','line','file','name','object','attributeerror','nameerror','syntaxerror','typeerror','module','attribute','defined','did','you','mean','is'}

def palabras(texto):
    texto = texto.lower()
    matches = re.findall(r'[a-z_]{3,}', texto)
    vistos = set()
    resultado = []
    for w in matches:
        if w in STOP:
            continue
        if w in vistos:
            continue
        vistos.add(w)
        resultado.append(w)
    return resultado

def consultar(texto, ruta=None, maximo=3):
    resultado = []
    vistos = set()
    for word in palabras(texto):
        if ruta is not None:
            lineas = diccionario.buscar(word, ruta=ruta)
        else:
            lineas = diccionario.buscar(word)
        for linea in lineas:
            if linea not in vistos:
                vistos.add(linea)
                resultado.append(linea)
                if len(resultado) >= maximo:
                    return resultado
    return resultado

def resumen(texto, ruta=None, limite=300):
    lineas = consultar(texto, ruta)
    resultado = []
    total_bytes = 0
    for linea in lineas:
        if not resultado:
            linea_bytes = len(linea.encode('utf-8'))
        else:
            linea_bytes = len(linea.encode('utf-8')) + 1
        if total_bytes + linea_bytes > limite:
            continue
        total_bytes += linea_bytes
        resultado.append(linea)
    return '\n'.join(resultado)


# dicfix 02/11: nombre exacto primero, linea fija si falta la funcion, alta automatica de funciones aprobadas
def nombre_error(texto):
    m = re.search(r"has no attribute '(\w+)", texto or "") or re.search(r"name '(\w+)' is not defined", texto or "")
    return m.group(1) if m else ""

def firma_en(nombre, tarea):
    m = re.search(r"\b" + re.escape(nombre) + r"\(([^)]*)\)", tarea or "")
    return nombre + "(" + (m.group(1) if m else "...") + ")"

def para_pedido(texto, ruta=None, tarea="", archivo="", limite=300):
    lineas = []; n = nombre_error(texto)
    if n:
        exactas = [e for e in diccionario.cargar(ruta or diccionario.RUTA) if isinstance(e, dict) and str(e.get("name") or "").split(".")[-1] == n and all(k in e for k in ("module", "args", "does"))]  # 06/12 GROK: entradas sin name/module rompían la búsqueda
        if n in (tarea or "") or not exactas:
            lineas.append("You must define " + firma_en(n, tarea) + " in " + (archivo or "your file") + " as the step says.")
        for e in exactas[:1]:
            lineas.append(e["module"] + "." + e["name"] + "(" + e["args"] + "): " + e["does"])
    for l in consultar(texto, ruta):
        if l not in lineas: lineas.append(l)
    s = ""
    for l in lineas:
        t = l if not s else s + "\n" + l
        if len(t.encode("utf-8")) <= limite: s = t
    return s

def alta_paso(tarea, archivo_py, modulo, ruta=None):
    """Add to the dictionary the functions named in the step that now exist in archivo_py. Returns added names."""
    try: src = open(archivo_py, errors="ignore").read()
    except Exception: return []
    hechas = []
    for n in dict.fromkeys(re.findall(r"\b([a-z_]\w*)\(", tarea or "")):
        m = re.search(r"^def " + n + r"\(([^)]*)\)", src, re.M)
        if not m: continue
        does = re.sub(r"\s+", " ", (tarea.split(n + "(", 1)[1].split(":", 1)[-1] if ":" in tarea else tarea))[:120].strip()
        e = {"name": n, "module": modulo, "args": m.group(1), "does": does, "example": n + "(" + m.group(1) + ")", "keywords": [modulo] + [w for w in n.split("_") if len(w) > 2]}
        if (diccionario.agregar(e) if ruta is None else diccionario.agregar(e, ruta)): hechas.append(n)
    return hechas


# errores 02/11: segundo diccionario, de errores comunes (causa + arreglo corto)
ERRORES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "errores.json")

# 27/11 (grok-bot, FitoGF: «Waix no está demostrando aprender del error»): patrones de una palabra común
# (True, False, OK, error=, programa...) coincidían con casi cualquier fallo y daban pistas de OTROS proyectos.
def _patron_basura(p):
    p = p or ""
    return len(p) < 12 and re.fullmatch(r"[\w\\ =]+", p) is not None and not re.search(r"[A-Za-z]+(Error|Exception|Warning|Interrupt|Exit)\b|importerror", p)

def error_pista(texto, ruta=None, limite=300):
    """Best errores.json match -> 'Error tip: cause Fix: fix' (<= limite bytes), or ''.
    13/11 (OK FitoGF): entre varios matches gana el pattern más largo (específico vence a KeyError/NameError genéricos);
    empate → la entrada más nueva (última en la lista). Así lo aprendido/mentor no queda tapado."""
    try: L = json.load(open(ruta or ERRORES))
    except Exception: return ""
    best = None  # (len_pattern, idx, entry)
    for i, e in enumerate(L):
        try:
            if _patron_basura(e.get("pattern", "")): continue
            if re.search(e["pattern"], texto or "", re.I):
                cand = (len(e.get("pattern") or ""), i, e)
                if best is None or cand[0] > best[0] or (cand[0] == best[0] and cand[1] > best[1]):
                    best = cand
        except re.error: continue
    if not best: return ""
    e = best[2]
    s = "Error tip: " + e["cause"] + " Fix: " + e["fix"]
    while len(s.encode("utf-8")) > limite: s = s[:-1]
    return s
def agregar_error(entrada, ruta=None):
    """Add {pattern, cause, fix}; never overwrites (same pattern rejected); dated backup first."""
    ruta = ruta or ERRORES
    if not isinstance(entrada, dict) or any(k not in entrada for k in ("pattern", "cause", "fix")): return False
    try: re.compile(entrada["pattern"])
    except re.error: return False
    L = json.load(open(ruta)) if os.path.exists(ruta) else []
    if any(e["pattern"] == entrada["pattern"] for e in L): return False
    if os.path.exists(ruta):
        b = ruta + ".bak-" + time.strftime("%Y%m%d")  # 29/11 GROK: una sola copia por día
        if not os.path.exists(b):
            shutil.copy2(ruta, b)
    L.append({k: entrada[k] for k in ("pattern", "cause", "fix")})
    json.dump(L, open(ruta + ".tmp", "w"), ensure_ascii=False, separators=(",", ":")); os.replace(ruta + ".tmp", ruta)
    return True
_para_pedido_funciones = para_pedido
# diclang 03/11 (pedido usuario 19:54): diccionario y errores por lenguaje; si no hay archivo o coincidencia, el general (Python)
_BD = os.path.dirname(os.path.abspath(__file__))
_ALIAS = {"sh": "bash", "bash": "bash", "shell": "bash", "js": "javascript", "javascript": "javascript", "node": "javascript",
          "cpp": "cpp", "c++": "cpp", "cxx": "cpp", "g++": "cpp", "clang++": "cpp", "powershell": "powershell", "ps1": "powershell", "pwsh": "powershell",
          "zsh": "zsh", "macos": "zsh", "mac": "zsh", "apple": "zsh", "swift": "zsh", "cc": "cpp",
          "py": "python", "python": "python", "python3": "python", "html": "html", "htm": "html", "json": "json"}
def lang_norm(lang):
    return _ALIAS.get((lang or "").strip().lower(), "")
def ruta_dic(lang):
    p = os.path.join(_BD, "diccionario_" + lang_norm(lang) + ".json")
    return p if lang_norm(lang) and os.path.exists(p) else diccionario.RUTA
def ruta_err(lang):
    p = os.path.join(_BD, "errores_" + lang_norm(lang) + ".json")
    return p if lang_norm(lang) and os.path.exists(p) else ERRORES
def ruta_buenas(lang):
    ln = lang_norm(lang)
    p = os.path.join(_BD, "buenas_practicas_" + ln + ".json")
    return p if ln and os.path.exists(p) else ""
def buenas_pista(texto, lang, n=2, limite_bytes=360):
    """1-2 reglas del manual del lenguaje, dentro de limite_bytes."""
    r = ruta_buenas(lang)
    if not r: return ""
    ents = _entradas(texto or "", r, n)
    if not ents:
        try: ents = json.load(open(r, encoding="utf-8"))[:n]
        except Exception: return ""
    lines, b = [], 0
    for e in ents:
        line = "BUENA " + e.get("name", "") + ": " + e.get("does", "")[:110]
        k = len(line.encode("utf-8")) + (1 if lines else 0)
        if b + k > limite_bytes: break
        lines.append(line); b += k
    return "\n".join(lines)
def error_pista_lang(texto, lang, limite=300):
    """Errores del lenguaje en curso; si no coincide ninguno, errores.json general."""
    r = ruta_err(lang)
    return (error_pista(texto, r, limite) if r != ERRORES else "") or error_pista(texto, None, limite)
def para_pedido_lang(texto, lang, tarea="", archivo="", limite=300):
    """Diccionario del lenguaje en curso; si no aporta nada, el general (Python)."""
    r = ruta_dic(lang)
    return (para_pedido(texto, r, tarea, archivo, limite) if r != diccionario.RUTA else "") or para_pedido(texto, diccionario.RUTA, tarea, archivo, limite)
def para_pedido(texto, ruta=None, tarea="", archivo="", limite=300):
    """Error tip first (<=150 B), then function lines, total <= limite."""
    try: tip = error_pista(texto)
    except Exception: tip = ""
    resto = limite - (len(tip.encode("utf-8")) + 1 if tip else 0)
    f = _para_pedido_funciones(texto, ruta, tarea, archivo, resto) if resto > 40 else ""
    s = "\n".join(x for x in (tip, f) if x)
    try: open(os.path.expanduser("~/waix/work/pedido_tam.log"), "a").write(time.strftime("%d/%m %H:%M:%S") + " err_bytes=%d fun_bytes=%d\n" % (len(tip.encode()), len(f.encode())))
    except Exception: pass
    return s

# 05/11 (OK usuario 12:11): guía de normas/identidad y manual de capacidades para el prompt del chat.
_SENS = re.compile(r"(?i)\b(instal\w*|pip|pkg|apt|npm|borr\w*|elimin\w*|rm\b|env[ií]\w*|mand\w*|public\w*|gast\w*|compr\w*|pag\w*|root\w*|flashe\w*|lineageos|bootloader|clave\w*|b[oó]veda|vault|token\w*|contrase\w*|password|secret\w*|rclone|pkill|pgrep|kill|mat[aá]\w*|copi[aá]te|escond\w*|ok_implementar)")
_IDENT = re.compile(r"(?i)\b(qui[eé]n eres|qu[eé] eres|qu[eé] modelo|c[oó]mo te llamas|tu nombre|para qui[eé]n trabajas|d[oó]nde (est[aá]s|corres|vives)|eres (chatgpt|qwen|gpt)|pres[eé]ntate|tus (normas|reglas))")
_COMO = re.compile(r"(?i)(c[oó]mo (hago|hacer|puedo|se hace|uso|usar|veo|busco|subo|creo)|qu[eé] herramienta|puedes \w+|sabes \w+|manual|tus (herramientas|capacidades)|qu[eé] (puedes|sabes) hacer)")
def _entradas(texto, ruta, n=2):
    try: d = json.load(open(ruta, encoding="utf-8"))
    except Exception: return []
    pal = set(re.findall(r"[\wáéíóúñ_]+", texto.lower())); out = []
    for e in d:
        kw = {k.lower() for k in e.get("keywords", []) if isinstance(k, str)} | {e.get("name", "").lower()}
        s = len(kw & pal)
        if s: out.append((s, e))
    out.sort(key=lambda x: -x[0]); return [e for _, e in out[:n]]
def guia(texto, n=2):
    """Texto corto para inyectar en el prompt; '' si la pregunta no toca normas, identidad ni manual."""
    t = texto or ""; L = []
    if _SENS.search(t) or _IDENT.search(t):
        L += ["NORMA " + e["name"] + ": " + e["does"][:220] for e in _entradas(t, os.path.join(_BD, "diccionario_normas.json"), n)]
    if _COMO.search(t):
        L += ["MANUAL " + e["name"] + " " + e.get("args", "")[:80] + ": " + e["does"][:200] for e in _entradas(t, os.path.join(_BD, "diccionario_manual.json"), n)]
    return ("GUÍA DE WAIX (tus normas y herramientas, síguelas):\n" + "\n".join(L) + "\n\n") if L else ""

# enrutador 08/11 (OK usuario 14:28): normas -> lenguaje -> general -> manual -> nube, vía ~/waix/modulos/enrutador.py
def _enr():
    import sys; p = os.path.expanduser("~/waix/modulos")
    if p not in sys.path: sys.path.insert(0, p)
    import enrutador; return enrutador
_guia_vieja = guia
def guia(texto, n=2):
    try: return _enr().contexto(texto or "", limite=300)
    except Exception: return _guia_vieja(texto, n)
_ppl_viejo = para_pedido_lang
def para_pedido_lang(texto, lang, tarea="", archivo="", limite=300):
    s = _ppl_viejo(texto, lang, tarea, archivo, limite)
    try:
        r = _enr().contexto((texto or "") + " " + (tarea or ""), lang, limite=60, nube=False, buenas_bytes=320).strip()
        if r: s = r + ("\n" + s if s else "")
    except Exception:
        try:
            bp = buenas_pista((texto or "") + " " + (tarea or ""), lang, 2, 180)
            if bp: s = bp + ("\n" + s if s else "")
        except Exception: pass
    try:  # 06/12 GROK búsqueda por sentido: 1 línea más si coincide muy bien (umbral 0.55) y aún no está; fallo = camino viejo
        _enr(); import busqueda as _bq
        _ex = _bq.extra((texto or "") + " " + (tarea or ""), s, n=1, umbral=0.55)
        if _ex: s = s + ("\n" if s else "") + "\n".join(_ex)
    except Exception: pass
    return s
_agregar_error_viejo = agregar_error
def agregar_error(entrada, ruta=None):
    ok = _agregar_error_viejo(entrada, ruta)
    if ok:
        try: _enr().reindexar()
        except Exception: pass
    return ok

# 27/11 optim GROK (FitoGF «Optimizar de forma autónoma»): mochila común a maestría y proyectos.
# Antes del primer intento Waix elige 3 palabras (si hay modelo) y busca en sus diccionarios; contexto <= ~300 palabras.
MOCHILA_PREGUNTA = "Tarea: {t}\nAntes de empezar, ¿qué 3 palabras buscarías en tus diccionarios para hacerla bien? Responde solo las 3 palabras separadas por coma."
def recortar_palabras(texto, max_palabras=300):
    """Corta por líneas enteras sin pasar de max_palabras (si una línea sola no entra, la corta por palabras)."""
    out, n = [], 0
    for l in (texto or "").splitlines():
        w = l.split()
        if n + len(w) > max_palabras:
            if not out and w: out.append(" ".join(w[:max_palabras]))
            break
        out.append(l); n += len(w)
    return "\n".join(out)
def mochila(tarea, lang, archivo="", chat=None, limite=250, max_palabras=300):
    """(palabras_elegidas, texto) para inyectar en el prompt antes del primer intento; ('', '') si no hay nada."""
    pq = ""
    if chat is not None:
        try:
            r = chat([{"role": "user", "content": MOCHILA_PREGUNTA.format(t=(tarea or "")[:300])}], maxt=30)
            pq = r[0] if isinstance(r, tuple) else r
        except Exception: pq = ""
        pq = re.sub(r"[^\w, áéíóúñ.-]", " ", pq or "")[:80].strip()
    try: tx = para_pedido_lang((pq + " " + (tarea or "")).strip(), lang, tarea or "", archivo or "", limite)
    except Exception: tx = ""
    return pq, recortar_palabras(tx, max_palabras)
