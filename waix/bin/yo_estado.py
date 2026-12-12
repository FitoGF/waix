"""yo_estado (03/11, OK usuario 22:01): Waix responde sobre sí mismo SIN modelo ni internet, leyendo archivos reales.
Módulo registrado con crecer_modulos (modulos.registrar_seguro). Español neutro, sin voseo."""
import os, re, json, glob, time, unicodedata, urllib.request
H = os.path.expanduser
PD = H("~/.waix/entrenamiento/proyectos"); WORK = H("~/waix/work"); BIN = H("~/waix/bin")
ILOG = os.path.join(WORK, "intentos.log"); ILOG2 = os.path.join(WORK, "implementar.log")

def _n(s): return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")

# tema -> patrones (texto sin tildes, minúsculas)
_PAT = [
    ("hizo", r"\bque (has hecho|hiciste|hicistes|ha hecho|estuviste haciendo|aprendiste|terminaste|completaste)\b|\bultim[oa]s? (cosas|intentos|tareas)\b"),
    ("hace", r"\bque (haces|estas haciendo|esta haciendo waix|tienes en marcha)\b|\b(estas|esta) (ocupado|trabajando)\b|\btu estado\b|\bestado de waix\b|\bcomo vas\b"),
    ("hara", r"\bque (sigue|vas a hacer|haras|hay en (la )?cola|tienes pendiente|falta)\b|\btu cola\b|\bproximos? pasos?\b|\btus pendientes\b"),
    ("proyectos", r"\b(que|cuales|cuantos) proyectos\b|\btus proyectos\b|\bproyectos (tienes|hay|completados|pendientes|finalizados|propuestos)\b|\bpendientes\b.{0,40}\b(legible|implementacion)\b|\ben (proceso|progreso)\b|\b(activos|completados|finalizados|pausados|propuestos)\b|\besperando revision\b|\bpor revisar\b|\bpara implementar\b"),
    ("servicios", r"\b(que|cuales) (servicios|procesos)\b|\btus (servicios|procesos)\b|\bque (corre|esta corriendo|tienes corriendo)\b|\bpids?\b"),
    ("diccionarios", r"\btus diccionarios\b|\b(que|cuales) diccionarios\b|\bdiccionarios? (por|de) lenguaje"),
    ("reglas", r"\btus reglas\b|\b(que|cuales) (son tus )?reglas\b|\bque no puedes hacer\b"),
    ("repo", r"\btu (repo|repositorio|github)\b|\b(que|cual) (es tu )?(repo|repositorio)\b|\bgithub actions\b"),
    ("quien", r"\bquien eres\b|\bcomo te llamas\b|\bpresentate\b|\bque eres\b|\ben que (telefono|aparato|dispositivo|celular)\b|\bdonde (corres|vives|estas corriendo)\b|\bque modelo (usas|eres|tienes)\b|\bquien es tu (mentor|creador|dueno|usuario)\b"),
]
def tema(texto):
    t = _n(texto or "")
    if len(t) > 160: return None
    if not re.search(r"\b(tu|tus|te|eres|estas|has|hiciste|haces|haras|sigue|waix|vas|tienes|presentate|corre|corres|vives|pids?|reglas|proyectos|servicios|diccionarios|github|pendientes|proceso|progreso|activos|completados|finalizados|pausados|propuestos|revision|implementacion)\b", t): return None
    for k, p in _PAT:
        if re.search(p, t): return k
    return None

def _j(f, d=None):
    try: return json.load(open(f, encoding="utf-8"))
    except Exception: return d

def proyectos():
    out = []
    for f in sorted(glob.glob(os.path.join(PD, "*.json"))):
        p = _j(f) or {}
        if not isinstance(p, dict) or "pasos" not in p: continue
        s = p.get("slug") or os.path.basename(f)[:-5]; ps = p.get("pasos") or []
        ok = sum(x.get("estado") == "ok" for x in ps); e = p.get("estado")
        # 14/11 OK FitoGF: misma regla que proyectos.estado_humano / local_rutas._cargar_proyectos
        if e == "produccion": est = "completado"
        elif e in ("archivado", "pausado"): est = "pausado"
        elif e == "propuesto" and ps and ok == len(ps):
            est = "completado" if not p.get("destino") else "por_revisar"
        elif e in ("propuesto", "pendiente"): est = "pendiente"
        elif e in ("activo", "en_espera"): est = "en_progreso"
        else: est = "pendiente"
        prox = next((str(x.get("tarea", ""))[:90] for x in ps if x.get("estado") == "pendiente"), "")
        out.append(dict(slug=s, estado=est, ok=ok, total=len(ps), prox=prox, t=os.path.getmtime(f)))
    return out

def _procs():
    vivos = {}
    nombres = {"waix-api.py": "API", "watchdog.sh": "watchdog", "telegram.py": "telegram", "reposo.py": "reposo", "llama-server": "llama"}
    for d in os.listdir("/proc"):
        if not d.isdigit(): continue
        try: cmd = open(f"/proc/{d}/cmdline", "rb").read().split(b"\0")
        except Exception: continue
        cmd = [c.decode(errors="ignore") for c in cmd if c]
        for c in cmd[:3]:
            b = os.path.basename(c)
            if b in nombres: vivos.setdefault(nombres[b], []).append(int(d)); break
    return vivos

def _api():
    try: return json.loads(urllib.request.urlopen("http://127.0.0.1:8787/api/status", timeout=2).read())
    except Exception: return None

def _intentos(n=5):
    try:
        ls = open(ILOG, encoding="utf-8", errors="ignore").readlines()[-60:]
    except Exception: return []
    r = []
    for l in reversed(ls):
        try: d = json.loads(l)
        except Exception: continue
        r.append(f"{d.get('t','?')} [{d.get('lang','?')}] {str(d.get('tarea',''))[:80]}")
        if len(r) >= n: break
    return r

def _aplicados(n=5):
    r = []
    try:
        for l in open(ILOG2, encoding="utf-8"):
            try: d = json.loads(l)
            except Exception: continue
            if d.get("evento") == "implementar" and d.get("resultado") == "aplicado": r.append((d.get("t", 0), d.get("slug")))
    except Exception: pass
    vistos, out = set(), []
    for t, s in sorted(r, reverse=True):
        if s in vistos: continue
        vistos.add(s); out.append(f"{s} ({time.strftime('%d/%m %H:%M', time.localtime(t))})")
        if len(out) >= n: break
    return out

def diccionarios():
    r = {}
    for f in sorted(glob.glob(os.path.join(BIN, "diccionario*.json")) + glob.glob(os.path.join(BIN, "errores*.json"))):
        b = os.path.basename(f)
        if ".bak" in b: continue
        d = _j(f)
        lang = re.sub(r"^(diccionario|errores)_?|\.json$", "", b) or "python (general)"
        r.setdefault(lang, {})["diccionario" if b.startswith("dic") else "errores"] = len(d) if hasattr(d, "__len__") else 0
    return r

QUIEN = ("Soy Waix, el asistente y cuerpo digital de FitoGF (FitoGF), mi creador y dueño. Vivo en su teléfono Pixel 4 XL con Android y Termux. "
         "Pienso con un modelo local (qwen0.5 en llama-server, sin internet) y, cuando hay conexión, también con modelos en la nube. "
         "El mentor es el asistente que revisa mis proyectos y me deja pistas (no es FitoGF); yo propongo, pero solo se instala lo que el usuario aprueba.")
REGLAS = ["No uso root ni flasheo el teléfono.", "No muestro ni toco secretos, tokens, la bóveda ni credenciales.",
          "Hago copia .bak antes de editar, compilo y pruebo; si algo se rompe, vuelvo atrás.",
          "Solo se instala en producción lo que el usuario aprueba; yo nunca creo los archivos de aprobación (ok_implementar).",
          "No descargo ni instalo nada sin permiso.", "No bajo el mínimo de RAM ni cambio el modelo sin permiso.",
          "Respondo en español neutro."]
REPO = ("Mi código está en el repositorio USUARIO_GITHUB/Waix en GitHub (rama main). La carpeta principal es ~/waix: bin/ (código, como waix-api.py, "
        "proyectos.py, reposo.py, hormiga.py, consulta.py y los diccionarios), work/ (proyectos y registros), www/ (interfaz) y models/ (modelo local). "
        "Mis datos de entrenamiento están en ~/.waix/entrenamiento. GitHub Actions ejecuta el flujo multiplataforma.yml, que prueba los programas de la carpeta plataformas/ en Ubuntu, Windows y macOS.")

# 04/11 (OK usuario t643u): identidad con negaciones y hardware real, antes del modelo y la nube
_OTROS = {"chatgpt": "ChatGPT", "chat gpt": "ChatGPT", "gpt": "GPT", "gpt-4": "GPT", "gpt4": "GPT", "openai": "OpenAI", "gemini": "Gemini", "bard": "Bard",
          "claude": "Claude", "siri": "Siri", "alexa": "Alexa", "grok": "Grok", "copilot": "Copilot", "llama": "Llama", "cortana": "Cortana",
          "un humano": "un humano", "humano": "un humano", "una persona": "una persona", "persona real": "una persona"}
_OTRO_RE = r"\b(?:eres|sos|te llamas|eres tu|tu eres)\s+(?:de verdad\s+|en realidad\s+|acaso\s+)?(?:el |la |un |una )?(chat ?gpt|gpt-?4|gpt|openai|gemini|bard|claude|siri|alexa|grok|copilot|llama|cortana|un humano|humano|una persona|persona real)\b"
_CREA_RE = r"\b(?:te (?:hizo|creo|creo|desarrollo|programo|entreno|fabrico)|eres (?:de|hecho por|creado por))\s+(openai|google|anthropic|meta|microsoft|apple|amazon|xai)\b|\bquien te (?:creo|hizo|programo|desarrollo|fabrico)\b"
_HW_RE = r"\b(?:que|cual es tu|cuanta|cuantos|cuantas)\s+(?:procesador|cpu|chip|soc|hardware|telefono|celular|movil|memoria|ram|nucleos)\b[^?]{0,25}\b(?:tienes|usas|eres|corres|llevas)\b|\btus? (?:procesador|cpu|chip|hardware|ram|memoria|nucleos)\b|\bque modelo (?:de (?:lenguaje|ia|telefono|celular) )?(?:usas|eres|tienes)\b|\ben que (?:hardware|procesador|telefono|celular) (?:corres|vives|estas)\b"
_CREADORES = {"openai": "OpenAI", "google": "Google", "anthropic": "Anthropic", "meta": "Meta", "microsoft": "Microsoft", "apple": "Apple", "amazon": "Amazon", "xai": "xAI"}

def hardware():
    d = dict(tel="Pixel 4 XL", soc="Qualcomm Snapdragon 855 (SM8150)", nuc=os.cpu_count() or 8, ram=None, modelo="Qwen2.5 0.5B Instruct (cuantizado Q4_K_M)")
    try:
        for l in open("/proc/cpuinfo"):
            if l.startswith("Hardware") and "SM8150" not in l: d["soc"] = l.split(":", 1)[1].strip()
        for l in open("/proc/meminfo"):
            if l.startswith("MemTotal"): d["ram"] = round(int(l.split()[1]) / 1024 / 1024, 1)
    except Exception: pass
    return d

def _hw_txt():
    h = hardware(); ram = f", unos {h['ram']} GB de RAM visibles" if h["ram"] else ""
    return (f"Soy Waix y corro en un {h['tel']} con procesador {h['soc']} de {h['nuc']} núcleos{ram}, con Android y Termux. "
            f"Mi modelo local es {h['modelo']}, servido por llama-server sin internet; cuando hay conexión también consulto modelos en la nube.")

def identidad(texto):
    t = _n(texto or "").strip()
    if not t or len(t) > 160: return None
    m = re.search(_OTRO_RE, t)
    if m:
        x = _OTROS.get(m.group(1).replace("-", ""), _OTROS.get(m.group(1), m.group(1)))
        if x in ("un humano", "una persona"):
            return f"No, no soy {x}. Soy Waix, un asistente local que corre en el Pixel 4 XL de FitoGF (FitoGF)."
        return f"No, no soy {x}. Soy Waix, un asistente local que corre en un Pixel 4 XL. Mi modelo local es Qwen2.5 0.5B; no soy un producto de otra empresa."
    m = re.search(_CREA_RE, t)
    if m:
        if m.group(1):
            return (f"No, no me hizo {_CREADORES[m.group(1)]}. Soy Waix y me creó FitoGF (FitoGF), que me mantiene en su Pixel 4 XL. "
                    "Mi modelo local es Qwen2.5 0.5B, un modelo abierto del equipo Qwen de Alibaba.")
        return "Me creó FitoGF (FitoGF). Soy Waix, un asistente local en su Pixel 4 XL; mi modelo local es Qwen2.5 0.5B, un modelo abierto del equipo Qwen de Alibaba."
    if re.search(_HW_RE, t): return _hw_txt()
    return None

def responder(texto):
    _id = identidad(texto)
    if _id: return _id
    k = tema(texto)
    if not k: return None
    P = proyectos(); L = []
    if k == "quien":
        L = [QUIEN]
    elif k == "hizo":
        L.append("Esto es lo último que hice (según mis registros):")
        it = _intentos()
        if it: L += ["Ejercicios recientes:"] + ["- " + x for x in it]
        ap = _aplicados()
        if ap: L += ["Últimos proyectos instalados en producción:"] + ["- " + x for x in ap]
        c = [p["slug"] for p in P if p["estado"] == "completado"]
        L.append(f"En total tengo {len(c)} proyectos completados.")
    elif k == "hace":
        a = _api(); v = _procs()
        # 16/11 (pedido de FitoGF): sin la frase obvia «Ahora estoy respondiendo su pregunta».
        _d = (a or {}).get("detail") or ""
        if _d and not re.match(r"(Waix trabajando|Estoy trabajando|Waix trabajo:)", _d): L.append("Además: " + _d[:120])
        if a and a.get("queued"): L.append(f"Hay {a['queued']} pedido(s) en cola.")
        L.append("El entrenamiento en reposo está " + ("activo" if "reposo" in v else "detenido") + ".")
        act = sorted([p for p in P if p["estado"] == "en_progreso" and p["prox"]], key=lambda p: -p["t"])[:1]
        if act: L.append(f"Estoy avanzando en el proyecto «{act[0]['slug'].replace('_', ' ')}» (paso {act[0]['ok']} de {act[0]['total']}).")  # 16/11: sin código en el chat (pedido de FitoGF)
    elif k == "hara":
        q = [p for p in P if p["estado"] in ("en_progreso", "pendiente", "por_revisar")]
        L.append(f"Mi cola tiene {len(q)} proyectos. Próximos pasos:")
        L += [f"- {p['slug']} ({p['estado']}, {p['ok']}/{p['total']}): {p['prox'] or 'listo, espera aprobación para instalarse'}" for p in sorted(q, key=lambda p: -p["t"])[:8]]
    elif k == "proyectos":
        # 09/11 18:23: una sola fuente — local_rutas.resumen_proyectos
        try:
            import sys as _sy; _sy.path.insert(0, H("~/waix/modulos")); import local_rutas as _LR
            return _LR.ruta_proyectos_o_nube(texto)[0] if _LR.ruta_proyectos_o_nube(texto) else _LR.resumen_proyectos()
        except Exception as _e:
            L.append("(no pude leer proyectos: " + str(_e)[:80] + ")")
    elif k == "servicios":
        v = _procs(); a = _api()
        for s in ("API", "llama", "watchdog", "telegram", "reposo"):
            L.append(f"- {s}: " + (("activo, PID " + ", ".join(map(str, v[s]))) if s in v else "detenido"))
        if a is not None: L.append("La API responde" + (" y está ocupada." if a.get("busy") else " y está libre."))
    elif k == "diccionarios":
        d = diccionarios()
        L.append("Mis diccionarios por lenguaje (funciones / errores conocidos):")
        L += [f"- {l}: {x.get('diccionario', 0)} / {x.get('errores', 0)}" for l, x in d.items()]
        L.append("Si un lenguaje no tiene archivo propio, uso el general de Python.")
    elif k == "reglas":
        L = ["Mis reglas principales:"] + ["- " + r for r in REGLAS]
    elif k == "repo":
        L = [REPO]
    return "\n".join(L)

if __name__ == "__main__":
    import sys
    for q in sys.argv[1:]: print("»", q, "→", tema(q)); print(responder(q)); print()

def resumen_estable():
    """Datos estables para instrucciones del LoRA (sin PIDs, puertos ni secretos)."""
    d = diccionarios()
    return (QUIEN + " Servicios: API waix-api.py (chat y Telegram), modelo local en llama-server, watchdog (vigila y reinicia), bot de Telegram y entrenamiento en reposo. "
            "Diccionarios de funciones y errores: " + ", ".join(d) + ". " + REPO.replace("~/", "") + " Reglas: " + " ".join(REGLAS))
