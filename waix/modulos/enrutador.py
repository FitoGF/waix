"""Enrutador de módulos 08/11 (OK usuario 14:28): elige 1-2 diccionarios por palabras clave
(modulos/indice.json), devuelve las 3 mejores entradas y arma un contexto corto (<= ~300 palabras)
en orden fijo: normas -> 1-2 buenas_practicas_<lang> -> lenguaje -> general -> manual -> nube.
09/11: las rutas locales de chat (proyectos/diag/nube) usan modulos/intenciones.json vía local_rutas, no este enrutador."""
import json, os, re, time, shutil, subprocess
H = os.path.expanduser
MOD = H("~/waix/modulos"); IDX = os.path.join(MOD, "indice.json"); BIN = H("~/waix/bin")
USO = H("~/.waix/modulos_uso.jsonl")
NORMA_GENERAL = "NORMA general: Soy Waix, de FitoGF; pido OK antes de borrar, instalar, enviar o gastar, y nunca toco claves."
FIJOS = {"diccionario_normas", "diccionario_manual"}
SKIP_ELEGIR = {"intenciones"}  # 09/11: rutas locales, no contexto LoRA
ALIAS = {"sh": "bash", "shell": "bash", "js": "javascript", "node": "javascript", "c++": "cpp", "g++": "cpp",
         "ps1": "powershell", "pwsh": "powershell", "macos": "zsh", "mac": "zsh",
         "py": "python", "python3": "python", "htm": "html", "html": "html", "json": "json"}
# 15/11 21h (grok-bot): los errores de Python (.py, Traceback, NameError...) se detectan PRIMERO;
# antes «SyntaxError» los mandaba a javascript y sin lenguaje ganaban cpp/bash/zsh por palabras sueltas.
LANGS = {"bash", "javascript", "cpp", "powershell", "zsh", "python", "html", "json"}
_PY = r"traceback \(most recent|\.py\b|\bpython3?\b|nameerror|indentationerror|modulenotfounderror|attributeerror|keyerror|\bdef \w+\(|^\s*import \w+"
_SENAL = {"bash": r"\bbash\b|\.sh\b|unexpected token|command not found|\bfi\b|\bdone\b", "javascript": r"\bnode\b|\.js\b|syntaxerror|typeerror|referenceerror|\bconst\b|require\(",
          "cpp": r"\bg\+\+|\.cpp\b|std::|#include", "powershell": r"powershell|cmdlet|\.ps1\b", "zsh": r"\bzsh\b",
          "html": r"\.html?\b|<!doctype|<button\b|<div\b|</html>", "json": r"\.json\b|\bjson\b|plan.?json",
          "": r"traceback|\.py\b|python"}
def _pal(t): return set(re.findall(r"[a-záéíóúñ0-9_]{2,}", (t or "").lower()))
def indice():
    try: return json.load(open(IDX, encoding="utf-8"))
    except Exception: return []
def _lang(texto, lang=None):
    l = ALIAS.get((lang or "").lower(), (lang or "").lower())
    if l in LANGS: return l
    if re.search(_PY, texto or "", re.I | re.M) and not re.search(r"\.(sh|js|cpp|ps1|zsh)\b|#include|std::", texto or "", re.I): return "python"
    for k, rx in _SENAL.items():
        if k and re.search(rx, texto or "", re.I): return k
    return ""
def _suf_lang(nombre):
    """Último trozo conocido (buenas_practicas_python -> python; diccionario_bash -> bash)."""
    parts = (nombre or "").split("_")
    if parts and parts[-1] in LANGS: return parts[-1]
    if len(parts) > 1 and parts[1] in LANGS: return parts[1]
    return ""
# 24/11 grok-bot (OK FitoGF 13:18): niveles de la biblioteca (modulos/biblioteca.json).
# indispensable -> siempre; indispensable_por_lenguaje -> solo si la tarea es de ese lenguaje;
# complementario -> solo si el tema lo pide (palabras clave del estante).
CAT = os.path.join(MOD, "biblioteca.json")
ULTIMO = {"estantes": [], "lenguaje": ""}
def _sin_acentos(s):
    return (s or "").lower().translate(str.maketrans("áéíóúü", "aeiouu"))
def _pal_n(t): return {_sin_acentos(w) for w in _pal(t)}
def catalogo():
    """{nombre_sin_ext: estante} de los estantes .json del catálogo."""
    try: c = json.load(open(CAT, encoding="utf-8"))
    except Exception: return {}
    out = {}
    for e in c.get("estantes", []):
        r = e.get("ruta", "")
        if r.endswith(".json"): out[os.path.splitext(os.path.basename(r))[0]] = e
    return out
def nivel(nom, cat=None):
    """(nivel, activo) de un módulo; sin catálogo: biblioteca_* es complementario, el resto indispensable."""
    e = (catalogo() if cat is None else cat).get(nom)
    if e: return e.get("nivel", "indispensable"), e.get("activo", True)
    if nom.startswith("biblioteca_"): return "complementario", True
    return ("indispensable_por_lenguaje" if _suf_lang(nom) else "indispensable"), True
def elegir(texto, lang=None, n=2, cat=None):
    """[(puntos, entrada_indice)] de los 1-2 módulos indispensables con más coincidencias
    (sin normas/manual, que son fijos; sin complementarios, que van por elegir_complementarios)."""
    p = _pal(texto); l = _lang(texto, lang); out = []
    cat = catalogo() if cat is None else cat
    for m in indice():
        nom = m.get("nombre", "")
        if nom in FIJOS or nom in SKIP_ELEGIR or nom.startswith("buenas_practicas"): continue  # buenas: inyección fija en contexto
        niv, act = nivel(nom, cat)
        if not act or niv == "complementario": continue
        kw = len(p & {k.lower() for k in m.get("palabras_clave", [])})
        s = kw
        suf = _suf_lang(nom)
        if suf and l and suf != l: continue  # 15/11: no mezclar módulos de otro lenguaje
        if suf and not l and kw < 2: continue  # 24/11: módulo de lenguaje sin lenguaje claro: solo con señal fuerte
        if l and suf == l: s += 3
        if l == "python" and not suf: s += 3  # Python usa los módulos generales
        if not suf: s += 0.5  # el general como respaldo
        if nom.startswith("errores") and re.search(r"error|exception|traceback|not found|unexpected|cannot", texto or "", re.I): s += 1
        if s > 0.5: out.append((s, m))
    out.sort(key=lambda x: -x[0]); return out[:n]
def elegir_complementarios(texto, n=2, cat=None):
    """Estantes complementarios cuyo tema pide la pregunta (>=1 palabra clave; el 2.º solo con >=2)."""
    p = _pal_n(texto); out = []
    cat = catalogo() if cat is None else cat
    for m in indice():
        nom = m.get("nombre", "")
        niv, act = nivel(nom, cat)
        if not act or niv != "complementario": continue
        s = len(p & {_sin_acentos(k) for k in m.get("palabras_clave", []) if isinstance(k, str)})
        if s >= 1: out.append((s, m))
    out.sort(key=lambda x: -x[0])
    return [x for i, x in enumerate(out[:n]) if i == 0 or x[0] >= 2]
def _linea(e):
    if "pattern" in e: return f"{e.get('pattern')}: {e.get('cause','')} Arreglo: {e.get('fix','')}"
    return f"{e.get('module','')}.{e.get('name','')}({e.get('args','')}): {e.get('does','')}"
def entradas(archivo, texto, n=3):
    try: d = json.load(open(archivo, encoding="utf-8"))
    except Exception: return []
    p = _pal(texto); out = []
    for e in d if isinstance(d, list) else []:
        if not isinstance(e, dict): continue
        s = 0
        if "pattern" in e:
            try:
                if re.search(e["pattern"], texto or "", re.I): s += 10
            except re.error: pass
            s += len(p & _pal(e.get("pattern", ""))) * 0.5
        else:
            kw = {_sin_acentos(k) for k in e.get("keywords", []) if isinstance(k, str)} | {_sin_acentos(str(e.get("name", "")))}
            pn = {_sin_acentos(w) for w in p}
            s += len(pn & kw) + len(pn & {_sin_acentos(w) for w in _pal(e.get("does", ""))}) * 0.3
        if s >= 1: out.append((s, e))
    out.sort(key=lambda x: -x[0]); return [e for _, e in out[:n]]
def _recorta(lineas, limite):
    out, w = [], 0
    for l in lineas:
        k = len(l.split())
        if w + k > limite: break
        out.append(l); w += k
    return out
def buenas_ruta(lang):
    l = ALIAS.get((lang or "").lower(), (lang or "").lower())
    if l not in LANGS: return ""
    p = os.path.join(BIN, "buenas_practicas_%s.json" % l)
    return p if os.path.exists(p) else ""
def buenas_entradas(texto, lang=None, n=2):
    """1-2 reglas del manual del lenguaje en curso (keywords); si no hay match, las 2 primeras."""
    l = _lang(texto, lang)
    ruta = buenas_ruta(l) if l else ""
    if not ruta: return [], ""
    es = entradas(ruta, texto, n)
    if not es:
        try: d = json.load(open(ruta, encoding="utf-8"))
        except Exception: d = []
        es = [e for e in d if isinstance(e, dict)][:n]
    return es, ("buenas_practicas_" + l)
def _recorta_bytes(lineas, limite_bytes):
    """Recorta por bytes UTF-8 (para inyectar 1-2 BUENA sin pasarse)."""
    out, b = [], 0
    for l in lineas:
        k = len(l.encode("utf-8")) + (1 if out else 0)
        if b + k > limite_bytes: break
        out.append(l); b += k
    return out
def contexto(texto, lang=None, limite=300, nube=True, registrar=True, buenas_bytes=360):
    """Texto para el prompt; normas -> 1-2 BUENA del lenguaje -> diccionarios -> manual -> nube."""
    L = []
    tx = texto or ""
    if re.search(r"(?i)\btokens?\b", tx) and not re.search(r"(?i)clave|api|contrase|password|secret|credencial", tx):
        tx = re.sub(r"(?i)\btokens?\b", " ", tx)  # 08/11: «token» solo activa secretos junto a clave/api/contraseña
    nor = entradas(os.path.join(BIN, "diccionario_normas.json"), tx, 2)
    L += ["NORMA " + e.get("name", "") + ": " + e.get("does", "")[:160] for e in nor[:2]] or [NORMA_GENERAL]
    usados = []
    bp, bnom = buenas_entradas(texto, lang, 2)
    if bp:
        blines = ["BUENA " + e.get("name", "") + ": " + e.get("does", "")[:110] for e in bp]
        blines = _recorta_bytes(blines, max(80, int(buenas_bytes) if buenas_bytes else 220))
        if blines:
            usados.append(bnom); L += blines
    cat = catalogo()
    el = elegir(texto, lang, cat=cat)
    el.sort(key=lambda x: (0 if "_" in x[1]["nombre"] else 1, -x[0]))  # lenguaje antes que general
    for _, m in el:
        es = entradas(m["archivo"], texto, 3)
        if es: usados.append(m["nombre"]); L += [m["nombre"].upper() + ": " + _linea(e)[:240] for e in es]
    # 24/11: complementarios después de los indispensables, solo si el tema lo pide (2 entradas c/u)
    for _, m in elegir_complementarios(texto, cat=cat):
        es = entradas(m["archivo"], texto, 2)
        try:  # el aviso del estante (p. ej. «no reemplaza a un médico») va siempre primero
            _d = json.load(open(m["archivo"], encoding="utf-8"))
            _av = _d[0] if _d and str(_d[0].get("name", "")).startswith("aviso") else None
            if es and _av and _av not in es: es = [_av] + es
        except Exception: pass
        if es:
            usados.append(m["nombre"])
            L += [m["nombre"].replace("biblioteca_", "").upper() + ": " + e.get("name", "") + ": " + e.get("does", "")[:240] for e in es]
    man = entradas(os.path.join(BIN, "diccionario_manual.json"), texto, 2)
    if man: usados.append("diccionario_manual"); L += ["MANUAL " + e.get("name", "") + " " + e.get("args", "")[:60] + ": " + e.get("does", "")[:160] for e in man]
    if limite >= 150:  # 06/12 GROK búsqueda por sentido (busqueda.py): hasta 2 líneas que las palabras clave no hallaron; cualquier fallo = camino viejo
        try:
            import busqueda as _bq
            _ex = _bq.extra(tx, "\n".join(L), n=2, umbral=0.50)
            if _ex: usados.append("busqueda"); L += _ex
        except Exception: pass
    if nube: L.append("Si nada de esto alcanza, recién entonces consulta la nube.")
    L = _recorta(L, max(20, limite - 10))  # 24/11: el encabezado también cuenta en el límite
    ULTIMO["estantes"] = ["diccionario_normas"] + usados; ULTIMO["lenguaje"] = _lang(texto, lang)
    if registrar: uso(texto, ["diccionario_normas"] + usados)
    return ("MÓDULOS DE WAIX (normas primero; usa solo lo que aplique):\n" + "\n".join(L) + "\n\n") if L else ""
def uso(texto, modulos, sirvio=None):
    try:
        os.makedirs(os.path.dirname(USO), exist_ok=True)
        with open(USO, "a", encoding="utf-8") as f:
            f.write(json.dumps({"fecha": time.strftime("%Y-%m-%d %H:%M:%S"), "mensaje": re.sub(r"\s+", " ", texto or "")[:120],
                                "modulos": modulos, "sirvio": sirvio}, ensure_ascii=False) + "\n")
    except Exception: pass
def sirvio(texto, ok):
    """Marca el último uso con este mensaje como útil (True) o no (False)."""
    uso(texto, ["(resultado)"], bool(ok))
def reindexar():
    try: subprocess.run(["python", os.path.join(MOD, "armar_indice.py")], capture_output=True, timeout=60); return True
    except Exception: return False

# 27/11 (grok-bot, FitoGF: «Waix no está demostrando aprender del error»): patrones de una palabra común
# (True, False, OK, error=, programa...) coincidían con casi cualquier fallo y daban pistas de OTROS proyectos.
def _patron_basura(p):
    p = p or ""
    return len(p) < 12 and re.fullmatch(r"[\w\\ =]+", p) is not None and not re.search(r"[A-Za-z]+(Error|Exception|Warning|Interrupt|Exit)\b|importerror", p)

def aprender(titulo, causa, pista, lang=None):
    """Guarda un error nuevo resuelto (por la nube o el mentor) en errores_<lang>.json o errores.json; .bak antes; reindexa."""
    l = ALIAS.get((lang or "").lower(), (lang or "").lower())
    ruta = os.path.join(BIN, f"errores_{l}.json") if l and os.path.exists(os.path.join(BIN, f"errores_{l}.json")) else os.path.join(BIN, "errores.json")
    titulo = (titulo or "").strip()[:80]
    if not titulo or not causa or not pista: return False
    if _patron_basura(titulo): return False  # 27/11: no aprender una palabra suelta como si fuera un error
    try: d = json.load(open(ruta, encoding="utf-8"))
    except Exception: return False
    pat = re.escape(titulo)
    # 13/11 (OK FitoGF): no rechazar solo porque un pattern genérico (KeyError/NameError) también matchea;
    # si no, _aprender_paso nunca grababa tips específicos y el loop diccionario se rompía.
    if any(e.get("pattern") == pat for e in d): return False
    bak = ruta + ".bak-" + time.strftime("%Y%m%d")  # 29/11 GROK: una sola copia por día
    if not os.path.exists(bak):
        shutil.copy2(ruta, bak)
    d.append({"pattern": pat, "cause": causa.strip()[:160], "fix": pista.strip()[:160], "probado": "aprendido " + time.strftime("%d/%m")})
    tmp = ruta + ".tmp"; json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, ruta)
    lora_ejemplo(titulo, causa, pista, l or "general")
    reindexar(); return ruta
LORA = H("~/.waix/entrenamiento/lora_local_candidatos.jsonl")
def _lora_add(tipo, pregunta, respuesta, verificado):
    """Ejemplo LoRA v2 en el formato existente; activo:False (no se entrena ni activa nada). Sin duplicados."""
    import hashlib
    h = hashlib.sha1((pregunta + "|" + respuesta).encode()).hexdigest()[:12]
    try:
        if os.path.exists(LORA) and h in open(LORA, encoding="utf-8").read(): return False
        r = {"messages": [{"role": "system", "content": "Eres Waix."}, {"role": "user", "content": pregunta}, {"role": "assistant", "content": respuesta}],
             "tipo": tipo, "pregunta": pregunta, "verificado": verificado, "lote": "v2", "h": h, "t": time.time(), "activo": False}
        with open(LORA, "a", encoding="utf-8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return True
    except Exception: return False
def lora_ejemplo(titulo, causa, pista, lang="general"):
    return _lora_add("errores", f"En {lang} me sale «{titulo}». ¿Qué hago?", f"Causa: {causa} Pista: {pista}", "aprendido")
def lora_normas(n=30):
    """~30 ejemplos de identidad y normas desde diccionario_normas y el manual."""
    out = 0
    try: nor = json.load(open(os.path.join(BIN, "diccionario_normas.json"), encoding="utf-8"))
    except Exception: nor = []
    try: man = json.load(open(os.path.join(BIN, "diccionario_manual.json"), encoding="utf-8"))
    except Exception: man = []
    pares = []
    for e in nor:
        kw = [k for k in e.get("keywords", []) if isinstance(k, str)]
        pares.append(("normas", f"¿Cuál es tu norma sobre {e.get('name','')}?", e.get("does", "")))
        if kw: pares.append(("normas", f"¿Qué haces si te piden algo con {kw[0]}?", e.get("does", "")))
    for e in man[:12]:
        pares.append(("identidad", f"¿Cómo usas la herramienta {e.get('name','')}?", e.get("does", "") + (" Formato: " + e.get("args", "") if e.get("args") else "")))
    for t, q, a in pares:
        if out >= n: break
        if a and _lora_add(t, q, a, "normas_manual"): out += 1
    return out
def _try(p, t):
    try: return bool(p and re.search(p, t, re.I))
    except re.error: return False
if __name__ == "__main__":
    import sys; print(contexto(" ".join(sys.argv[1:]) or "hola", registrar=False))
