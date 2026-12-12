#!/usr/bin/env python3
"""nutrir.py — 05/12 (GROK, OK FitoGF 11:25): con internet, Waix se nutre de las IAs gratis y guarda conocimiento para cuando no haya red.

Qué hace, en una ronda corta (pocos temas, ritmo bajo):
  1. Puertas: internet, batería > 30 % o cargando, modelo local no ocupado, ahorro de batería apagado, tope diario y pausas por 429/402.
  2. Elige pocos temas: preguntas que Waix no supo responder (historial), errores frecuentes con pocas entradas, y semillas de conocimiento
     general para los estantes con menos entradas. Nunca ejercicios ni datos personales.
  3. Pregunta a 2 modelos gratis DISTINTOS (con un texto de Wikipedia como apoyo, si hay) y un juez comprueba que coinciden.
  4. Solo si coinciden: entrada nueva (formato de la biblioteca: name/module/args/does/example/keywords/probado + fuente y fecha, sin duplicados)
     en bin/biblioteca_<estante>.json (o errores.json vía enrutador.aprender), reindexa y exporta el par pregunta/respuesta a los candidatos LoRA.
Uso:  python nutrir.py --si-toca | --ronda [--sin-puertas] | --estado | --prueba-offline "consulta"
Config editable: ~/.waix/nutrir.json (activo, tope_dia, intervalo_min, temas_por_ronda, bateria_min). Estado: ~/.waix/nutrir_estado.json. Log: ~/waix/work/nutrir.log.
Solo stdlib. No lee ni imprime claves (usa colmena.load_keys). Nunca borra nada: solo agrega, con copia .bak antes de tocar un archivo existente."""
import os, sys, re, json, time, shutil, socket, subprocess, urllib.request, urllib.parse, unicodedata, difflib, collections, fcntl

H = os.path.expanduser
sys.path.insert(0, H("~/waix/bin")); sys.path.insert(0, H("~/waix/modulos"))
BIN = H("~/waix/bin"); W = H("~/waix/work"); WAIX = H("~/.waix")
CFG = os.path.join(WAIX, "nutrir.json"); EST = os.path.join(WAIX, "nutrir_estado.json")
LOG = os.path.join(W, "nutrir.log"); LOCK = os.path.join(W, "nutrir.lock")
HIST = os.path.join(WAIX, "history.jsonl"); USO = os.path.join(WAIX, "modulos_uso.jsonl")
CATALOGO = H("~/waix/modulos/biblioteca.json")
BAKTAG = "bak-grok-nutrir1205"
DEF = {"activo": True, "tope_dia": 40, "intervalo_min": 90, "temas_por_ronda": 3, "bateria_min": 30,
       "max_palabras_entrada": 300, "dias_sin_repetir": 30}
ESTANTES = ("fisica", "quimica", "tecnologia", "matematica", "programacion", "cultura_general")

SEMILLAS = {
 "fisica": ["Leyes de Newton", "Conservación de la energía", "Diferencia entre calor y temperatura", "Ley de Ohm: voltaje, corriente y resistencia",
            "Cómo se propaga el sonido", "Presión atmosférica", "Reflexión y refracción de la luz", "Diferencia entre velocidad y aceleración"],
 "quimica": ["Tabla periódica: grupos y periodos", "Enlace iónico y enlace covalente", "Qué es el pH", "Estados de la materia y cambios de estado",
             "Reacciones de oxidación y reducción", "Qué es un mol"],
 "tecnologia": ["Qué es una dirección IP y el DNS", "Cómo funciona una batería de ion de litio y cómo cuidarla", "Diferencia entre RAM y almacenamiento",
                "Qué es el cifrado y HTTPS", "Qué es una API", "Cómo funciona el GPS", "Diferencia entre Wi-Fi y datos móviles", "Qué es la cuantización de un modelo de lenguaje"],
 "matematica": ["Cómo calcular porcentajes", "Teorema de Pitágoras", "Qué es una función lineal", "Probabilidad básica", "Media, mediana y moda", "Números primos", "Regla de tres"],
 "programacion": ["Qué es la recursión", "Complejidad algorítmica (notación O grande)", "Diferencia entre lista, tupla y diccionario en Python (concepto)",
                  "Qué es Git y para qué sirve un commit", "Qué es una expresión regular", "Ideas básicas de la programación orientada a objetos", "Qué es JSON y su sintaxis"],
 "cultura_general": ["Zonas horarias y UTC", "Cómo se forman el clima y las estaciones", "Qué es la inflación", "El método científico", "Planetas del sistema solar",
                     "El ciclo del agua", "La fotosíntesis", "Geografía básica de Sudamérica"],
}
# nunca: datos personales, claves, ejercicios/proyectos de Waix, medicina/dosis (los estantes de salud llevan aviso y los cura una persona)
PRIV_RX = re.compile(r"(?i)clave|contrase|password|token|\bapi\b|secret|vault|whatsapp|telegram|correo|e-?mail|@|\d{6,}|fito|FitoGF|plutvs|waix|pixel|tailscale|"
                     r"\bmi\b|\bmis\b|ejercicio|proyecto|archivo|\.py\b|\.sh\b|\.js\b|/data/|cuenta|tarjeta|banco|direcci[oó]n de mi|tel[eé]fono")
SALUD_RX = re.compile(r"(?i)dosis|medicament|diagn[oó]stic|enfermedad|s[ií]ntoma|tratamiento|receta|pastilla|c[aá]ncer|infecci[oó]n|dolor|embarazo")
SECRETO_RX = re.compile(r"AIza[0-9A-Za-z_\-]{20,}|gsk_\w{10,}|sk-[\w\-]{16,}|or-v1-\w+|tskey-\w+|Bearer\s+\w{12,}|[\w.+-]+@[\w-]+\.[\w.]+|\b\d{9,}\b")
FALLO_RX = re.compile(r"(?i)no s[eé]\b|no tengo (esa|ese|informaci|datos)|no puedo (responder|ayudar)|no encontr|no pude|l[ií]mite gratuito|sin respuesta|no conozco|no sabr[ií]a|no estoy seguro")
PREG_RX = re.compile(r"(?i)^\s*¿?\s*(qu[eé] (es|son|significa|diferencia|pasa|hace)|c[oó]mo (funciona|se (calcula|forma|hace|llama|dice)|calcular)|por qu[eé] (el|la|los|las|se)\b|"
                     r"cu[aá]l es (el|la|lo)|cu[aá]nto (mide|pesa|dura|es)|qui[eé]n (fue|inventó|descubri[oó])|cu[aá]ndo (se|fue|naci[oó])|expl[ií]ca(me)? (qu[eé]|c[oó]mo|por qu[eé]))")
SELF_RX = re.compile(r"(?i)\b(te|t[uú]|tu|tus|ti|usas|puedes|eres|est[aá]s|quieres|gustar[ií]a|vos|ahora|esto|eso|esta|este|aqu[ií]|all[ií]|ah[ií]|anterior|antes|otra vez|hiciste|dijiste)\b")

def log(*a):
    try:
        os.makedirs(W, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f: f.write(time.strftime("[%F %T] ") + " ".join(str(x) for x in a) + "\n")
    except Exception: pass
    print(*a, flush=True)

def jload(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
def jsave(p, o):
    t = p + ".tmp"; json.dump(o, open(t, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(t, p)

def cfg():
    c = dict(DEF); c.update(jload(CFG, {}))
    if not os.path.isfile(CFG):
        try: jsave(CFG, DEF)
        except Exception: pass
    return c
def estado():
    e = jload(EST, {}); hoy = time.strftime("%Y-%m-%d")
    if e.get("dia") != hoy: e["dia"] = hoy; e["llamadas"] = 0; e["guardadas_hoy"] = 0
    e.setdefault("pausa", {}); e.setdefault("hechos", {}); e.setdefault("ultima_ronda", 0); e.setdefault("guardadas_total", 0)
    return e
def guardar_estado(e): jsave(EST, e)

def norm(t):
    t = "".join(c for c in unicodedata.normalize("NFD", (t or "").lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9ñ ]+", " ", t)).strip()
def slug(t): return re.sub(r"\s+", "_", norm(t))[:60]
def palabras(t): return len((t or "").split())
def recorta_pal(t, n):
    w = (t or "").split()
    return " ".join(w[:n]) + (" …" if len(w) > n else "")
def recorta_car(t, n):
    t = (t or "").strip()
    if len(t) <= n: return t
    c = t[:n - 1]; i = c.rfind(" ")
    return (c[:i] if i > n * 0.6 else c).rstrip(" ,;:") + "…"

# ---------------- puertas ----------------
def internet():
    try: socket.create_connection(("1.1.1.1", 443), 5).close(); return True
    except Exception:
        try: socket.create_connection(("8.8.8.8", 53), 5).close(); return True
        except Exception: return False
def bateria():
    try:
        b = json.loads(subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=15).stdout or "{}")
        return int(b.get("percentage", -1)), (str(b.get("plugged", "")).startswith("PLUGGED") or b.get("status") == "CHARGING")
    except Exception: return -1, False
def modelo_ocupado():
    try:
        j = json.loads(urllib.request.urlopen("http://127.0.0.1:8787/api/busy", timeout=4).read().decode())
        if j.get("agent_busy"): return "chat de Waix en uso"  # el entrenamiento en reposo no bloquea: el nutridor usa nube y CPU mínima
    except Exception: pass
    try:
        j = json.loads(urllib.request.urlopen("http://127.0.0.1:8080/slots", timeout=3).read().decode())
        if any(s.get("is_processing") for s in j): return "modelo local procesando"
    except Exception: pass
    return ""
def ahorro_encendido():
    try: return re.search(r'"on"\s*:\s*true', open(H("~/.waix/ahorro.json")).read()) is not None
    except Exception: return False
def puertas(c, e, intervalo=True, todas=True):
    """Devuelve '' si toca, o el motivo por el que no. todas=False salta internet/batería/ocupado (solo pruebas manuales)."""
    if not c.get("activo", True): return "desactivado (nutrir.json)"
    if os.path.exists(H("~/waix/work/nutrir.off")): return "apagado (nutrir.off)"
    if e["llamadas"] >= c["tope_dia"]: return f"tope diario ({e['llamadas']}/{c['tope_dia']})"
    if intervalo and time.time() - e.get("ultima_ronda", 0) < c["intervalo_min"] * 60: return "aún no pasa el intervalo"
    if not todas: return ""
    if ahorro_encendido(): return "ahorro de batería encendido"
    if not internet(): return "sin internet"
    pct, carg = bateria()
    if pct < 0: return "batería desconocida"
    if pct <= c["bateria_min"] and not carg: return f"batería {pct}% sin cargar"
    oc = modelo_ocupado()
    if oc: return oc
    return ""

# ---------------- proveedores ----------------
class Pausa(Exception): pass
def claves(): return C.load_keys()
def pool(e):
    """Candidatos (proveedor, modelo) vivos hoy, en orden de preferencia. Gemini/OpenRouter solo si no están en pausa."""
    k = claves(); now = time.time(); out = []
    def libre(p): return e["pausa"].get(p, 0) < now
    if k.get("GROQ_API_KEY") and libre("Groq"):
        try:
            ids = [m["id"] for m in C._req("https://api.groq.com/openai/v1/models", headers={"Authorization": "Bearer " + k["GROQ_API_KEY"]}, timeout=15)["data"]]
        except Exception: ids = []
        ok = [m for m in ids if not any(x in m.lower() for x in ("whisper", "tts", "orpheus", "guard", "safeguard", "embed", "allam", "prompt"))]
        ok.sort(key=lambda m: (0 if "qwen" in m else 1 if "120b" in m else 2))
        out += [("Groq", m) for m in ok[:3]]
    if k.get("GEMINI_API_KEY") and libre("Gemini") and C.cool_ok("Gemini"):
        try: out.append(("Gemini", C.gemini_models(k["GEMINI_API_KEY"])[0]))
        except Exception: pass
    if k.get("OPENROUTER_API_KEY") and libre("OpenRouter"):
        ids = ["nvidia/nemotron-3.5-lightning:free", "nvidia/nemotron-3.5-super-vl:free"]
        try: ids += [m for m in C.openrouter_models()[:3] if m not in ids]
        except Exception: pass
        out += [("OpenRouter", m) for m in ids[:3]]
    return out
def distintos(cands, n=3):
    """Hasta n candidatos con modelos distintos, alternando proveedor si se puede (qué IAs distintas coinciden)."""
    prov = collections.OrderedDict()
    for p, m in cands: prov.setdefault(p, []).append(m)
    out = []
    while len(out) < n and any(prov.values()):
        for p in list(prov):
            if prov[p] and len(out) < n: out.append((p, prov[p].pop(0)))
    return out
def llamar(e, c, cand, prompt, system, max_tokens=1500):
    prov, mod = cand; k = claves()
    if e["llamadas"] >= c["tope_dia"]: raise Pausa("tope diario")
    e["llamadas"] += 1; guardar_estado(e)
    try:
        if prov == "Groq": t = C.ask_openai(C.GROQ_URL, k["GROQ_API_KEY"], mod, prompt, system, max_tokens=max_tokens)
        elif prov == "Gemini": t = C.ask_gemini(k["GEMINI_API_KEY"], mod, prompt, system)
        else: t = C.ask_openai(C.OR_URL, k["OPENROUTER_API_KEY"], mod, prompt, system, extra=C.OR_H, max_tokens=max_tokens)
    except Exception as ex:
        cod = getattr(ex, "code", 0); cuerpo = ""
        try: cuerpo = ex.read()[:300].decode("utf-8", "ignore")
        except Exception: pass
        if cod in (402, 429):
            largo = cod == 402 or re.search(r"(?i)per-day|per day|daily|quota|depleted|credits", cuerpo)
            e["pausa"][prov] = time.time() + (6 * 3600 if largo else 3600); guardar_estado(e)
            log(f"pausa {prov} {'6 h' if largo else '1 h'} por HTTP {cod}")
            raise Pausa(f"{prov} {cod}")
        raise RuntimeError(f"{prov}:{mod}: {type(ex).__name__} {str(ex)[:80]}")
    t = re.sub(r"(?is)<think>.*?</think>", "", t or "").strip()
    if not t: raise RuntimeError(f"{prov}:{mod}: vacío")
    return t
def json_de(t):
    t = re.sub(r"(?s)^```(?:json)?|```$", "", (t or "").strip(), flags=re.M).strip()
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j <= i: return None
    try: d = json.loads(t[i:j + 1]); return d if isinstance(d, dict) else None
    except Exception: return None

# ---------------- apoyo web (Wikipedia, gratis y sin clave) ----------------
def wikipedia(q):
    try:
        u = ("https://es.wikipedia.org/w/api.php?action=query&generator=search&gsrlimit=1&prop=extracts&exintro=1&explaintext=1&exchars=1200&format=json&gsrsearch="
             + urllib.parse.quote(q[:120]))
        r = urllib.request.Request(u, headers={"User-Agent": "waix-nutrir/1 (asistente local)"})
        d = json.loads(urllib.request.urlopen(r, timeout=12).read().decode())
        pg = list((d.get("query", {}).get("pages") or {}).values())
        if not pg or not pg[0].get("extract"): return None
        return pg[0]["extract"].strip(), pg[0].get("title", ""), pg[0].get("pageid")
    except Exception: return None

# ---------------- temas ----------------
def ya_hecho(e, c, tema):
    f = e["hechos"].get(slug(tema))
    return bool(f and time.time() - f < c["dias_sin_repetir"] * 86400)
def temas_preguntas(e, c, n):
    out = []
    try: filas = [json.loads(l) for l in open(HIST, encoding="utf-8")][-4000:]
    except Exception: return out
    for a, b in zip(filas, filas[1:]):
        if a.get("role") != "user" or b.get("role") != "waix": continue
        if a.get("src") in ("entrenamiento", "mentor", "autodiag"): continue
        q = (a.get("text") or "").strip()
        if not (15 <= len(q) <= 140) or palabras(q) < 4 or not PREG_RX.search(q) or SELF_RX.search(q) or PRIV_RX.search(q) or SALUD_RX.search(q) or q.startswith("["): continue
        if not FALLO_RX.search(b.get("text") or ""): continue
        if ya_hecho(e, c, q) or q in out: continue
        out.append(q)
    return out[-n:]
def temas_errores(e, c, n):
    cuenta = collections.Counter()
    try:
        for l in list(open(USO, encoding="utf-8"))[-3000:]:
            for m in re.findall(r"\b([A-Z][A-Za-z]+(?:Error|Exception))\b", l): cuenta[m] += 1
    except Exception: return []
    pats = " ".join(str(x.get("pattern", "")).lower() for x in jload(os.path.join(BIN, "errores.json"), []) if isinstance(x, dict))
    out = []
    for cls, k in cuenta.most_common(12):
        if k < 2 or pats.count(cls.lower()) >= 2 or ya_hecho(e, c, "error " + cls): continue
        out.append("error " + cls)
        if len(out) >= n: break
    return out
def temas_ayuda(e, c, n):
    """12/12 GROK: errores reales de los pedidos de ayuda (2 días) que aún no tienen entrada propia en errores.json."""
    out = []
    try:  # las entradas de rondas previas se guardan con 'x' literal: volverlas generales para que coincidan con nombres reales
        _p = os.path.join(BIN, "errores.json"); _L = jload(_p, []); _c = 0
        for _x in _L:
            if isinstance(_x, dict) and "'x'" in str(_x.get("pattern", "")):
                _x["pattern"] = str(_x["pattern"]).replace("\\ 'x'", "\\ '[^']*'").replace("'x'", "'[^']*'"); _c += 1
        if _c: jsave(_p, _L)
    except Exception: pass
    try: filas = [json.loads(l) for l in open(os.path.expanduser("~/.waix/entrenamiento/pide_mentor.jsonl"), encoding="utf-8") if l.strip()][-200:]
    except Exception: return out
    pats = " ".join(str(x.get("pattern", "")).lower() for x in jload(os.path.join(BIN, "errores.json"), []) if isinstance(x, dict))
    lim = time.time() - 2 * 86400
    for d in reversed(filas):
        if d.get("de") != "waix" or float(d.get("ts") or 0) < lim: continue
        m = re.match(r"\s*([A-Z][A-Za-z]+(?:Error|Exception)): (.{8,110})", str(d.get("error") or ""))
        if not m: continue
        gen = re.sub(r"'[^']*'", "'x'", m.group(2)).strip()
        t = "error python " + m.group(1) + ": " + gen
        if ya_hecho(e, c, t) or t in out or m.group(2).lower()[:40] in pats or gen.lower()[:40] in pats: continue
        out.append(t)
        if len(out) >= n: break
    return out
def conteo_estante(est):
    return len(jload(os.path.join(BIN, f"biblioteca_{est}.json"), []))
def temas_semillas(e, c, n):
    out = []
    for est in sorted(ESTANTES, key=conteo_estante):
        for t in SEMILLAS[est]:
            if not ya_hecho(e, c, t) and not ya_existe(est, t):
                out.append((est, t)); break
        if len(out) >= n: break
    return out
def elegir_temas(e, c):
    n = c["temas_por_ronda"]; res = []
    for q in temas_preguntas(e, c, 1): res.append(("pregunta", None, q))
    for t in temas_errores(e, c, 1): res.append(("error", "python", t))
    for t in temas_ayuda(e, c, 2): res.append(("error", "python", t))
    for est, t in temas_semillas(e, c, n): res.append(("semilla", est, t))
    return res[:n]

# ---------------- duplicados y guardado ----------------
def ya_existe(est, titulo, kw=()):
    d = jload(os.path.join(BIN, f"biblioteca_{est}.json"), [])
    nt = norm(titulo); ks = {norm(k) for k in kw if k}
    for x in d:
        if not isinstance(x, dict): continue
        if difflib.SequenceMatcher(None, nt, norm(x.get("name", ""))).ratio() >= 0.82: return True
        xs = {norm(k) for k in x.get("keywords", []) if isinstance(k, str)}
        if ks and xs and len(ks & xs) / max(1, min(len(ks), len(xs))) >= 0.7: return True
    return False
def bak_inicial(ruta):
    """.bak-grok-nutrir1205 una vez; después una copia por día (como el resto de Waix)."""
    if not os.path.exists(ruta): return
    for suf in (BAKTAG, "bak-nutrir-" + time.strftime("%Y%m%d")):
        b = ruta + "." + suf
        if not os.path.exists(b): shutil.copy2(ruta, b)
def registrar_catalogo(est, n):
    cat = jload(CATALOGO, None)
    if not isinstance(cat, dict): return
    ruta = f"bin/biblioteca_{est}.json"; es = cat.setdefault("estantes", [])
    for x in es:
        if x.get("ruta") == ruta:
            if x.get("entradas") != n: bak_inicial(CATALOGO); x["entradas"] = n; jsave(CATALOGO, cat)
            return
    bak_inicial(CATALOGO)
    es.append({"ruta": ruta, "tipo": "tema", "tema": est.replace("_", " ") + " (nutrido con IAs gratis)", "nivel": "complementario", "activo": True, "entradas": n})
    jsave(CATALOGO, cat)
def reindexar():
    try: subprocess.run(["python", H("~/waix/modulos/armar_indice.py")], capture_output=True, timeout=90)
    except Exception as ex: log("reindexar falló", ex)
def guardar_entrada(est, ent):
    ruta = os.path.join(BIN, f"biblioteca_{est}.json")
    d = jload(ruta, []) if os.path.exists(ruta) else []
    bak_inicial(ruta)
    d.append(ent); jsave(ruta, d)
    registrar_catalogo(est, len(d)); reindexar()

# ---------------- una consulta con consenso ----------------
SYS = ("Eres un enciclopedista riguroso. Español neutro, sin voseo. Solo hechos verificados y estables; si no estás seguro, pon \"seguro\": false. "
       "Devuelve SOLO un objeto JSON, sin texto antes ni después. Nunca incluyas claves, datos personales ni soluciones de ejercicios.")
def prompt_tema(tema, modo, est, wiki):
    ref = (f"\nTexto de referencia (Wikipedia, úsalo solo si es relevante): {wiki[0][:900]}\n" if wiki else "")
    if modo == "error":
        return (f"Tema: {tema}. Explica el error en general (sin código de ejercicios).{ref}\nJSON: {{\"titulo\": \"nombre exacto del error\", \"causa\": \"causa más común, máx 25 palabras\", "
                f"\"pista\": \"cómo evitarlo o arreglarlo, máx 25 palabras\", \"seguro\": true}}")
    return (f"Tema o pregunta: {tema}{ref}\nJSON: {{\"titulo\": \"nombre corto, máx 6 palabras\", \"resumen\": \"respuesta autocontenida, máx 40 palabras\", "
            f"\"detalle\": \"explicación ampliada, máx 180 palabras\", \"ejemplo\": \"una línea con un ejemplo o número útil, o vacío\", "
            f"\"palabras_clave\": [\"5 a 8 palabras en minúsculas que alguien usaría para preguntarlo\"], \"estante\": \"uno de: {', '.join(ESTANTES)}\", \"seguro\": true}}")
def texto_juez(d, modo):
    return (f"causa: {d.get('causa')} | pista: {d.get('pista')}" if modo == "error" else f"resumen: {d.get('resumen')} | detalle: {d.get('detalle')} | ejemplo: {d.get('ejemplo')}")
def valido(d, modo):
    if not d or d.get("seguro") is False: return False
    txt = json.dumps(d, ensure_ascii=False)
    if SECRETO_RX.search(txt) or re.search(r"(?i)\bNO SE\b|no tengo informaci", txt): return False
    if modo == "error": return bool(d.get("titulo") and d.get("causa") and d.get("pista"))
    kw = [k for k in d.get("palabras_clave", []) if isinstance(k, str) and k.strip()]
    return bool(d.get("titulo") and d.get("resumen") and d.get("detalle") and len(kw) >= 3 and palabras(d["resumen"]) <= 80)

def consultar(e, c, tema, modo, est):
    """Devuelve (entrada_dict, info) o (None, motivo)."""
    wiki = wikipedia(tema) if modo != "error" else wikipedia(tema.replace("error ", "") + " (programación)")
    cands = distintos(pool(e), 6)
    if len(cands) < 2: return None, "menos de 2 modelos disponibles hoy"
    pr = prompt_tema(tema, modo, est, wiki); resp = []; intentos = 0
    for cand in cands:
        if len(resp) >= 2 or intentos >= 5: break
        if e["pausa"].get(cand[0], 0) > time.time(): continue
        if resp and cand == resp[0][0]: continue
        intentos += 1
        try:
            d = json_de(llamar(e, c, cand, pr, SYS))
            if valido(d, modo): resp.append((cand, d))
            else: log("respuesta no válida de", cand[0] + ":" + cand[1])
        except Pausa: continue
        except RuntimeError as ex: log("fallo", ex)
    if len(resp) < 2: return None, "no hubo 2 respuestas válidas"
    (ca, da), (cb, db) = resp
    juez = next((x for x in cands if x not in (ca, cb) and e["pausa"].get(x[0], 0) <= time.time()), cb)
    pj = (f"Tema: {tema}\nRespuesta A: {texto_juez(da, modo)}\nRespuesta B: {texto_juez(db, modo)}\n"
          "Marca coinciden=true si NO se contradicen en ningún hecho esencial (definición, números, fechas, causas). Que una respuesta tenga más detalle, "
          "otra redacción u otro ejemplo correcto sigue siendo coincidir. Marca false solo si hay un dato contradictorio o un error claro, "
          "o si el ejemplo de la mejor respuesta está mal calculado. En \"mejor\" elige la más clara y exacta. "
          "Devuelve SOLO JSON: {\"coinciden\": true|false, \"mejor\": \"A\"|\"B\", \"motivo\": \"una frase\"}")
    try: j = json_de(llamar(e, c, juez, pj, "Eres un juez imparcial y riguroso. Español neutro. Solo JSON."))
    except Pausa: return None, "pausa durante el juez"
    except RuntimeError as ex: return None, f"juez falló: {ex}"
    if not j or j.get("coinciden") is not True: return None, "sin consenso: " + str((j or {}).get("motivo", ""))[:100]
    d = da if str(j.get("mejor", "A")).upper() != "B" else db
    modelos = f"{ca[0]}:{ca[1]} + {cb[0]}:{cb[1]} (juez {juez[0]}:{juez[1]})"
    fuente = ("es.wikipedia.org: " + str(wiki[1]) + f" (https://es.wikipedia.org/?curid={wiki[2]}); " if wiki else "") + "consenso de " + modelos
    d["_est"] = est or str(d.get("estante", "")).strip().lower()
    return d, {"fuente": fuente, "modelos": modelos, "wiki": bool(wiki)}

STOP = set("de la el los las un una unos unas y o u en que para con por del al se es son como cual cuales sobre entre mas más su sus lo le les ante bajo desde hasta hacia sin segun según tras muy este esta esto estos estas".split())
def kw_simples(nombre, kws, tope=14):
    """El enrutador compara palabras sueltas: parte las frases en palabras (nombre primero), sin conectores, sin duplicados."""
    out = []
    for fr in [nombre] + list(kws):
        for w in re.findall(r"[a-záéíóúñü0-9]{3,}", str(fr).lower()):
            if w not in STOP and w not in out: out.append(w)
    return out[:tope]

def construir(d, tema, modo, info):
    hoy = time.strftime("%Y-%m-%d"); ddmm = time.strftime("%d/%m")
    if modo == "error": return None
    kw = kw_simples(d["titulo"], [k for k in d.get("palabras_clave", []) if isinstance(k, str)])
    ent = {"name": recorta_car(str(d["titulo"]).strip(), 60), "module": d["_est"], "args": recorta_car(tema, 60),
           "does": recorta_car(str(d["resumen"]).strip(), 237), "example": recorta_car(str(d.get("ejemplo") or ""), 200),
           "keywords": kw, "probado": f"nutrido {ddmm} por consenso de dos IAs gratis", "fuente": info["fuente"], "fecha": hoy, "origen": "nutrir"}
    maxp = 300 - palabras(ent["does"])
    ent["detalle"] = recorta_pal(str(d.get("detalle") or ""), max(0, maxp))
    return ent

def aprender_par(pregunta, respuesta):
    try:
        import enrutador as E
        return E._lora_add("nutrido", pregunta, respuesta, "consenso_dos_ias")
    except Exception as ex:
        log("no pude exportar el par", ex); return False

def ronda(forzar=False, sin_puertas=False):
    """forzar = salta el intervalo; sin_puertas = además salta internet/batería/ocupado (solo pruebas)."""
    c = cfg(); e = estado()
    f = open(LOCK, "a+")
    try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print("otra ronda en marcha"); return 0
    motivo = puertas(c, e, intervalo=not (forzar or sin_puertas), todas=not sin_puertas)
    if motivo: print("no toca:", motivo); return 0
    e["ultima_ronda"] = time.time(); guardar_estado(e)
    log("ronda: inicio, llamadas hoy", e["llamadas"], "/", c["tope_dia"])
    guardadas = 0
    for modo, est, tema in elegir_temas(e, c):
        if e["llamadas"] + 3 > c["tope_dia"]: log("quedan pocas llamadas, paro"); break
        try:
            d, info = consultar(e, c, tema, "error" if modo == "error" else "tema", est)
        except Exception as ex:
            log("error en tema", tema, type(ex).__name__, str(ex)[:100]); continue
        if d or not re.match(r"menos de 2|no hubo 2|pausa", str(info)):
            e["hechos"][slug(tema)] = time.time(); guardar_estado(e)  # no repetir un tema ya intentado (salvo fallas transitorias)
        if not d: log("no guardado:", tema, "->", info); continue
        try:
            if modo == "error":
                import enrutador as E
                lang = est or "python"
                ruta = os.path.join(BIN, "errores.json"); bak_inicial(ruta)
                pat = str(d["titulo"]).strip()
                ok = E.aprender(pat, str(d["causa"]), str(d["pista"]), lang)
                if ok: log("guardado error:", pat); guardadas += 1
                else: log("duplicado o rechazado:", pat)
                continue
            dest = d["_est"] if d["_est"] in ESTANTES else "cultura_general"
            d["_est"] = dest
            ent = construir(d, tema, "tema", info)
            if ya_existe(dest, ent["name"], ent["keywords"]): log("duplicado, no guardo:", ent["name"]); continue
            guardar_entrada(dest, ent); guardadas += 1
            aprender_par(tema if modo == "pregunta" else f"Explica brevemente: {tema}", ent["does"])
            log(f"guardado en biblioteca_{dest}: {ent['name']} | {ent['does'][:90]}")
        except Exception as ex:
            log("fallo al guardar", tema, type(ex).__name__, str(ex)[:120])
    e = estado(); e["guardadas_hoy"] = e.get("guardadas_hoy", 0) + guardadas; e["guardadas_total"] = e.get("guardadas_total", 0) + guardadas; guardar_estado(e)
    log(f"ronda: fin, guardadas {guardadas}, llamadas hoy {e['llamadas']}/{c['tope_dia']}")
    return guardadas


def reparar():
    """Reescribe las palabras clave (frases -> palabras sueltas) de las entradas ya nutridas, con copia .bak antes."""
    n = 0
    for est in ESTANTES:
        ruta = os.path.join(BIN, f"biblioteca_{est}.json")
        if not os.path.exists(ruta): continue
        d = jload(ruta, []); cambio = False
        for x in d:
            if isinstance(x, dict) and x.get("origen") == "nutrir":
                nk = kw_simples(x.get("name", ""), [k for k in x.get("keywords", []) if isinstance(k, str)])
                if nk != x.get("keywords"): x["keywords"] = nk; cambio = True; n += 1
        if cambio: bak_inicial(ruta); jsave(ruta, d)
    if n: reindexar()
    print("entradas reparadas:", n)

def prueba_offline(consulta):
    """Busca con el enrutador local sin tocar la red (bloquea sockets)."""
    def _no(*a, **k): raise OSError("sin red (prueba offline)")
    socket.socket.connect = _no; socket.create_connection = _no
    import enrutador as E
    print(E.contexto(consulta, registrar=False, nube=False))

if __name__ == "__main__":
    import colmena as C
    a = sys.argv[1:]
    if "--estado" in a:
        e = estado(); c = cfg(); print(json.dumps({"config": c, "estado": {k: v for k, v in e.items() if k != "hechos"}, "temas_hechos": len(e["hechos"])}, ensure_ascii=False, indent=1))
    elif "--prueba-offline" in a: prueba_offline(" ".join(a[a.index("--prueba-offline") + 1:]))
    elif "--reparar" in a: reparar()
    elif "--si-toca" in a: ronda()
    elif "--ronda" in a: ronda(forzar=True, sin_puertas="--sin-puertas" in a)
    else: print(__doc__)
