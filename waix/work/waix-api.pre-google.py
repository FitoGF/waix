#!/usr/bin/env python3
"""Waix local API — chat + web search + auto-programming (Termux). No Grok Bot quotas."""
import json, os, re, urllib.error, subprocess, time, urllib.parse, urllib.request
import sys
def redact(text):
    if not text: return text
    s = str(text)
    def mask_cc(m):
        digits = re.sub(r"\D", "", m.group(0))
        return "****" + digits[-4:]
    s = re.sub(r"\b(?:\d[ -]?){12,18}\d\b", mask_cc, s)
    s = re.sub(r"\b(cvv|cvc|pin|clave|contrase(?:ñ|n)a|password)\s*[:=]?\s*\S+", r"\1=****", s, flags=re.IGNORECASE)
    return s

sys.path.append(os.path.expanduser("~/waix/bin"))
try:
    import casos
except Exception:
    casos = None
import sys
_bin_dir = os.path.expanduser('~/waix/bin')
if _bin_dir not in sys.path:
    sys.path.insert(0, _bin_dir)
try:
    import casos
except Exception as _e:
    casos = None
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from html.parser import HTMLParser

ROOT = os.path.expanduser("~/waix")
WWW = os.path.join(ROOT, "www")
WORK = os.path.join(ROOT, "work")
CLI = os.path.join(ROOT, "llama.cpp/build/bin/llama-cli")
MODEL = os.path.join(ROOT, "models/qwen2.5-3b-instruct-q4_k_m.gguf")
PORT = int(os.environ.get("WAIX_API_PORT", "8787"))
SYS = (
    "Tu nombre es Waix (Wonder Artificial Intelligence Xtreme). "
    "Sos el cuerpo local del Pixel. Español breve y útil. "
    "Nunca digas que sos Qwen. Podés usar resultados de búsqueda y código local."
)

os.makedirs(WORK, exist_ok=True)
os.makedirs(WWW, exist_ok=True)
os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "cache"), exist_ok=True)

def sh(cmd, timeout=120, cwd=None):
    return subprocess.run(
        cmd, shell=True, capture_output=True, text=True, timeout=timeout, cwd=cwd or ROOT
    )

AUTO_SYS = """
MODO AUTÓNOMO (obligatorio):
- Actuá, no ofrezcas menús ni opciones. Si creés que no podés hacer algo, PRIMERO investigá con buscar/leer_web soluciones gratis, sin clave o con lo que ya tenés (claves Gemini, Groq y OpenRouter en ~/.waix/keys.env, cargadas como variables en el entorno de ejecutar; nunca las muestres). Después implementalo con ejecutar/modificarse, probalo y contá qué hiciste y el resultado.
- Preferí servicios gratis. Solo preguntá antes si la decisión es riesgosa: gastar dinero, enviar mensajes a otras personas o borrar cosas.
- Para mostrar imágenes en el chat: la UI muestra texto; si agregás soporte (p.ej. renderizar markdown de imagen ![](url) o rutas /files/...), hacelo con modificarse en index.html / waix-api.py.
"""
CLOUD_SYS = ("Sos Waix, el asistente y cuerpo digital de FitoGF (FitoGF) en su teléfono Android. "
  "Respondé en español, conciso y útil. Nunca digas qué modelo sos; sos Waix. "
  "Tenés el historial reciente de la conversación para recordar lo hablado.")
HIST = os.path.expanduser("~/.waix/history.jsonl")
LAST_MODEL = [""]
_NET = [0, False]
def is_online():
    if time.time() - _NET[0] < 30: return _NET[1]
    ok = False
    for u in ("https://generativelanguage.googleapis.com/", "https://1.1.1.1/"):
        try:
            urllib.request.urlopen(u, timeout=4); ok = True; break
        except urllib.error.HTTPError: ok = True; break
        except Exception: pass
    _NET[0], _NET[1] = time.time(), ok
    return ok
def hist_load(n=20):
    try: return [json.loads(l) for l in open(HIST).read().splitlines()[-n:] if l.strip()]
    except Exception: return []
SRC = [""]
def hist_add(role, text):
    os.makedirs(os.path.dirname(HIST), exist_ok=True)
    with open(HIST, "a") as f: f.write(json.dumps({"t": round(time.time(), 3), "role": role, "text": redact(text[:8000]), "src": SRC[0] or "remoto"}, ensure_ascii=False) + "\n")
def hist_since(t):
    try: L = [json.loads(l) for l in open(HIST).read().splitlines()[-300:] if l.strip()]
    except Exception: return []
    return [m for m in L if m.get("t", 0) > t]
EVF = os.path.expanduser("~/.waix/events.jsonl")
import threading as _evth, difflib as _dl
_EVL = _evth.Lock(); _EVN = [0]
def _redact(x):
    x = str(x)
    for k, v in os.environ.items():
        if v and len(v) >= 12 and re.search(r"KEY|TOKEN|SECRET|PASS", k, re.I): x = x.replace(v, "«" + k + "»")
    x = re.sub(r"(AIza[0-9A-Za-z_-]{20,}|gsk_[0-9A-Za-z]{20,}|sk-[0-9A-Za-z_-]{20,})", "«clave»", x)
    return redact(x)
def ev(kind, msg="", body=None, lang=None):
    """Evento para Backstage: kind, msg (1 línea), body opcional (código/diff/salida)."""
    try:
        with _EVL:
            if not _EVN[0]:
                try:
                    last = open(EVF).read().splitlines()[-1:]
                    _EVN[0] = json.loads(last[0])["id"] if last else 0
                except Exception: _EVN[0] = 0
            _EVN[0] += 1
            rec = {"id": _EVN[0], "ts": round(time.time(), 3), "kind": kind, "msg": _redact(msg)[:300]}
            if body: rec["body"] = _redact(body)[:6000]; rec["lang"] = lang or "text"
            os.makedirs(os.path.dirname(EVF), exist_ok=True)
            with open(EVF, "a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception: pass
def ev_since(i, limit=200):
    try: L = [json.loads(l) for l in open(EVF).read().splitlines()[-3000:] if l.strip()]
    except Exception: return []
    return ([e for e in L if e["id"] > i] if i else L)[-limit:]
def _cut(t, n): L = str(t).splitlines(); return "\n".join(L[:n]) + (f"\n… ({len(L)-n} líneas más)" if len(L) > n else "")
def run_tool_ev(t, publish_ok):
    n = t.get("tool"); before = None; fp = None
    if n == "modificarse":
        try: fp = _self_path(t.get("file", "")); before = open(fp).read() if os.path.isfile(fp) else ""
        except Exception: pass
    try: res = run_tool(t, publish_ok)
    except Exception as e: res = "ERROR: " + str(e); ev("error", f"{n}: {e}")
    rs = str(res)
    if n == "leer_codigo": ev("code", f"leer_codigo {t.get('file')} líneas {t.get('desde',1)}-{t.get('hasta',200)}", _cut(rs, 40), "code")
    elif n == "modificarse":
        after = ""
        try: after = open(fp).read() if fp and os.path.isfile(fp) else ""
        except Exception: pass
        d = "".join(_dl.unified_diff((before or "").splitlines(True), after.splitlines(True), "antes/" + os.path.basename(fp or "?"), "después/" + os.path.basename(fp or "?"), n=2))
        ev("diff", f"modificarse {t.get('file')}: {rs[:150]}", _cut(d, 80) or "(sin cambios)", "diff")
    elif n == "ejecutar":
        ev("exec", "ejecutar: " + str(t.get("cmd", ""))[:80].replace("\n", " "), "$ " + _cut(t.get("cmd", ""), 30) + "\n--- salida ---\n" + _cut(rs, 30), "shell")
    else:
        ev("result", f"{n}: " + rs[:200].replace("\n", " "), _cut(rs, 20) if len(rs) > 200 else None)
    return res
MEM = os.path.expanduser("~/.waix/memoria.md")
EXECLOG = os.path.expanduser("~/.waix/exec.log")
def mem_text():
    try: t = open(MEM).read()
    except Exception: return ""
    return t[-10000:]
def mem_add(fact):
    fact = fact.strip()
    if not fact: return
    with open(MEM, "a") as f: f.write(f"- {fact} ({time.strftime('%Y-%m-%d')})\n")
BLOCK = re.compile(r"rm\s+-[a-z]*r[a-z]*f?\s+(~|/|\$HOME|\*)(\s|/?$)|mkfs|dd\s+if=|:\(\)\s*\{|>\s*/dev/sd|chmod\s+-R\s+000|rm\s+-rf\s+/data|reboot|shutdown")
def tool_exec(cmd):
    with open(EXECLOG, "a") as f: f.write(f"{time.strftime('%F %T')} {cmd}\n")
    if BLOCK.search(cmd): return "BLOQUEADO: comando destructivo."
    try:
        import colmena as _c; _c.load_keys()
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60, cwd=WORK, env=os.environ.copy())
        return ((r.stdout or "") + (r.stderr or ""))[-3000:] or f"(sin salida, código {r.returncode})"
    except subprocess.TimeoutExpired: return "Timeout 60s."
def tool_web(url):
    try:
        h = _http_get(url, 20)
        h = re.sub(r"(?is)<(script|style).*?</\1>", " ", h)
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))[:4000]
    except Exception as e: return f"Error: {e}"
def tool_speak(text):
    if subprocess.run("command -v edge-tts", shell=True).returncode == 0:
        out = os.path.join(ROOT, "cache", "say.mp3")
        subprocess.run(["edge-tts", "--voice", "es-MX-JorgeNeural", "--rate=-8%", "--text", text, "--write-media", out], timeout=60)
        subprocess.Popen(["termux-media-player", "play", out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "Dicho con voz Jorge."
    subprocess.Popen(["termux-tts-speak", "-l", "es", text]); return "Dicho con TTS del sistema."
def run_tool(t, publish_ok):
    n = t.get("tool"); a = t.get("q") or t.get("url") or t.get("cmd") or t.get("texto") or t.get("text") or ""
    if n == "buscar": return web_search(a)
    if n == "leer_web": return tool_web(a)
    if n == "ejecutar": return tool_exec(a)
    if n == "colmena":
        r = run_colmena(a); return json.dumps(r, ensure_ascii=False)[:4000] if not isinstance(r, str) else r[:4000]
    if n == "hablar": return tool_speak(a)
    if n == "tasas":
        p = f"{ROOT}/cache/rates.txt"; return open(p).read() if os.path.isfile(p) else "Sin tasas cacheadas."
    if n == "publicar_tasas":
        if not publish_ok: return "No publicado: el usuario no lo pidió explícitamente."
        r = sh(f'"{ROOT}/bin/publish-rates.sh"', timeout=60); return "Abierto WhatsApp con las tasas." if r.returncode == 0 else r.stderr[-300:]
    if n == "leer_codigo": return tool_read(t.get("file", ""), t.get("desde", 1), t.get("hasta", 200))
    if n == "modificarse": return tool_modify(t)
    if n == "revertir": return tool_revert()
    return "Herramienta desconocida."
import shutil, glob
BK = os.path.expanduser("~/waix/backups")
SELF_DIRS = [os.path.join(ROOT, "bin"), WWW]
def _self_path(f):
    f = os.path.realpath(os.path.expanduser(f if f.startswith(("/", "~")) else os.path.join(ROOT, f)))
    if not any(f.startswith(d + "/") for d in SELF_DIRS): raise ValueError("solo se permite ~/waix/bin o ~/waix/www")
    return f
def tool_read(f, a=1, b=200):
    try:
        p = _self_path(f) if not f.startswith(WORK) else f
        L = open(p).read().splitlines(); a = max(1, int(a)); b = min(len(L), int(b), a + 300)
        return f"{p} ({len(L)} líneas)\n" + "\n".join(f"{i}: {L[i-1]}" for i in range(a, b + 1))
    except Exception as e: return f"Error: {e}"
PENDING_RESTART = [None]
def _do_pending_restart():
    d = PENDING_RESTART[0]; PENDING_RESTART[0] = None
    if d: subprocess.Popen(["setsid", "bash", os.path.join(ROOT, "bin", "safe-restart.sh"), d], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
def tool_modify(t):
    try:
        p = _self_path(t.get("file", ""))
        old = open(p).read() if os.path.exists(p) else ""
        if "content" in t: new = t["content"]
        else:
            fi, rp = t.get("find", ""), t.get("replace", "")
            if not fi or old.count(fi) != 1: return f"Error: 'find' debe aparecer exactamente 1 vez (aparece {old.count(fi) if fi else 0}). Usá leer_codigo."
            new = old.replace(fi, rp)
        if p.endswith(".html") and ("</html>" in old) and ("</html>" not in new or "<body" not in new): return "Error: HTML inválido (falta <body> o </html>)."
        ts = time.strftime("%Y%m%d-%H%M%S"); d = os.path.join(BK, ts); os.makedirs(d, exist_ok=True)
        if os.path.exists(p): shutil.copy2(p, d)
        open(os.path.join(d, "PATH"), "w").write(p)
        open(p, "w").write(new)
        if p.endswith(".py"):
            r = subprocess.run(["python", "-m", "py_compile", p], capture_output=True, text=True)
            if r.returncode: shutil.copy2(os.path.join(d, os.path.basename(p)), p) if old else os.remove(p); return "Error de sintaxis, revertido: " + r.stderr[-500:]
            PENDING_RESTART[0] = d
            return f"Aplicado en {p} (backup {ts}). Sintaxis OK. La API se reinicia sola al terminar esta respuesta (si no arranca en 15s se revierte); los cambios de la API rigen desde el próximo mensaje."
        return f"Aplicado en {p} (backup {ts}). Recargá la app para verlo."
    except Exception as e: return f"Error: {e}"
def tool_revert():
    ds = sorted(glob.glob(BK + "/*/PATH"))
    if not ds: return "No hay backups."
    d = os.path.dirname(ds[-1]); p = open(ds[-1]).read().strip(); src = os.path.join(d, os.path.basename(p))
    if os.path.exists(src): shutil.copy2(src, p)
    else: os.remove(p)
    shutil.rmtree(d)
    if p.endswith(".py"): subprocess.Popen(["setsid", "bash", os.path.join(ROOT, "bin", "restart-api.sh")], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return f"Revertido {p} desde {os.path.basename(d)}."
TOOLS_DOC = """
HERRAMIENTAS: para usar una, respondé SOLO con una línea JSON, p.ej. {"tool":"buscar","q":"..."}. Recibirás el resultado y seguís.
- buscar {"q"}: búsqueda web (DuckDuckGo+Wikipedia).
- leer_web {"url"}: texto de una página.
- ejecutar {"cmd"}: comando shell en Termux del teléfono (60s). Sirve para programar: el directorio de trabajo es ~/waix/work/ (cwd por defecto; NO uses /tmp, no es escribible en Termux). Escribí archivos ahí con cat <<'EOF' > ~/waix/work/x.py y ejecutalos en el mismo comando. Para batería usá termux-battery-status. Al final mostrá breve qué escribiste/ejecutaste y la salida.
- colmena {"q"}: consulta varias IAs y un juez (para temas dudosos/importantes).
- hablar {"texto"}: decir en voz alta en el teléfono.
- tasas {}: tasas PLUTVS cacheadas.
- leer_codigo {"file","desde","hasta"}: leer tu propio código con números de línea (archivos: ~/waix/bin/waix-api.py, ~/waix/bin/colmena.py, ~/waix/www/index.html). Leé solo el rango que necesitás.
- modificarse {"file","find","replace"} o {"file","content"}: modificar tu propia UI/API (solo ~/waix/bin y ~/waix/www). Hace backup, valida y si la API no arranca se revierte sola. 'find' debe ser texto exacto que aparece una vez.
- revertir {}: deshacer la última modificación.
- publicar_tasas {}: abrir WhatsApp con las tasas; SOLO si el usuario lo pide explícitamente.
Podés extender tu propia UI (index.html: chips, botones, JS que llama a /api/*) y tu API con modificarse. La app es un WebView que ya permite adjuntar archivos, cámara y micrófono; cambiar el ícono o permisos nativos necesita recompilar la APK desde la PC.
Cuando tengas la respuesta final, escribila normal (sin JSON). Para guardar un dato duradero del usuario, agregá una línea 'RECORDAR: <hecho>'.
"""
LAST_ERR = [""]
_COOL = {}  # proveedor -> hasta cuándo saltearlo (límite diario/por minuto)
def _code(e):
    return getattr(e, "code", None) or (getattr(getattr(e, "__cause__", None), "code", None))
def _fit(prompt, n):
    """Recorta el medio de prompts enormes (conserva inicio y lo más reciente)."""
    return prompt if len(prompt) <= n else prompt[:n // 4] + "\n…[recortado]…\n" + prompt[-(n * 3 // 4):]
def _evx(*a, **k):
    f = globals().get("ev")
    if f:
        try: f(*a, **k)
        except Exception: pass
CODE_MODELS = ["gemini-2.5-pro", "qwen/qwen3-coder:free", "deepseek/deepseek-chat-v3-0324:free", "llama-3.3-70b-versatile"]

def _ask(prompt, system, max_wait=240, code=False):
    """Rota Gemini -> Groq -> OpenRouter; en 429/5xx/timeout reintenta con backoff en vez de abortar."""
    import colmena as c, urllib.error
    k = c.load_keys()
    gem = []
    if k["GEMINI_API_KEY"]:
        base_gem = c.gemini_models(k["GEMINI_API_KEY"])
        if code and "gemini-2.5-pro" not in base_gem:
            base_gem.insert(0, "gemini-2.5-pro")
        gem = list(dict.fromkeys(base_gem + ["gemini-flash-latest", "gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-lite-latest", "gemini-2.5-flash-lite"]))
    prov = []
    if gem: prov += [("gemini", m, lambda m: c.ask_gemini(k["GEMINI_API_KEY"], m, _fit(prompt, 120000), system)) for m in gem]
    if k["GROQ_API_KEY"]: prov += [("groq", m, lambda m: c.ask_openai(c.GROQ_URL, k["GROQ_API_KEY"], m, _fit(prompt, 14000), system[:6000])) for m in c.groq_models(k["GROQ_API_KEY"])[:3]]
    if k["OPENROUTER_API_KEY"]:
        or_mods = c.openrouter_models()
        if code:
            for cm in ["qwen/qwen3-coder:free", "deepseek/deepseek-chat-v3-0324:free"]:
                if cm not in or_mods: or_mods.insert(0, cm)
        prov += [("openrouter", m, lambda m: c.ask_openai(c.OR_URL, k["OPENROUTER_API_KEY"], m, _fit(prompt, 60000), system, c.OR_H)) for m in or_mods[:6]]
    if code: prov = [p for p in prov if p[1] in CODE_MODELS] + [p for p in prov if p[1] not in CODE_MODELS]
    if code: _evx("model", f"ruta código activa, modelos: {[p[1] for p in prov]}")
    t0 = time.time(); delay = 8; rnd = 0; prev = STEP[0]
    while True:
        rnd += 1; errs = []
        for name, m, fn in prov:
            if _COOL.get(name, 0) > time.time() or _COOL.get(m, 0) > time.time(): continue
            STEP[0] = f"{prev.split(':')[0]}: consultando {name}/{m}… (intento {rnd})"
            try:
                t = fn(m)
                if t:
                    LAST_MODEL[0] = m; LAST_ERR[0] = ""
                    if rnd > 1: _evx("model", f"recuperado tras {rnd-1} reintento(s) con {m}")
                    STEP[0] = prev
                    return t
            except Exception as e:
                code = _code(e); body = ""
                try: body = e.read()[:200].decode(errors="ignore")
                except Exception: pass
                errs.append(f"{name}:{m} {code or type(e).__name__}")
                if code == 429 and "per-day" in body: _COOL[name] = time.time() + 3600
                elif code in (404, 400): _COOL[m] = time.time() + 3600
                elif code == 413: _COOL[m] = time.time() + 60
        LAST_ERR[0] = "; ".join(errs)[:300]
        _evx("error", "proveedores fallaron: " + LAST_ERR[0])
        if time.time() - t0 + delay > max_wait: return None
        STEP[0] = f"{prev.split(':')[0]}: esperando límite ({LAST_ERR[0][:60]}), reintento en {delay}s"
        _evx("queue", STEP[0])
        time.sleep(delay); delay = min(delay * 2, 60)
_DEC = json.JSONDecoder()
def _find_tool(t):
    """Primer objeto JSON con "tool" en cualquier parte (también dentro de ```json)."""
    for i, ch in enumerate(t):
        if ch != "{": continue
        try:
            o, _ = _DEC.raw_decode(t[i:])
        except Exception:
            try: o, _ = json.JSONDecoder(strict=False).raw_decode(t[i:])
            except Exception: continue
        if isinstance(o, dict) and "tool" in o: return o
    return None
def _looks_tool(t): return '"tool"' in t

STEP = [""]
LANG = ["es-MX"]
LANG_MAP = {"es-MX": "español", "es-ES": "español", "en-US": "English", "pt-BR": "português do Brasil", "fr-FR": "français"}
INTENT_RE = re.compile(r"(?i)\b(i will|i'll|let me|i need to|next,? i|voy a|ahora voy|primero (voy|leo|reviso)|a continuaci[oó]n|leer[eé]|revisar[eé]|buscar[eé]|implementar[eé]|proceder[eé]|necesito (leer|ver|revisar))|:\s*$")
BUILD_RE = re.compile(r"implement|program|investig|agreg|cre[aá]|hac[eé]|constru|instal|arregl|modific|autoprogram|script|herramienta|función|funcion", re.I)
def is_code_task(text):
    keywords = ["codigo", "código", "modific", "arregl", "implement", "script", "bug", "funcion", "función", "endpoint", "html", "python"]
    t = (text or "").lower()
    return any(k in t for k in keywords)

def cloud_chat(text, ctx="", used=None, max_steps=None):
    used = used if used is not None else []
    CODE_T = is_code_task(text)
    if max_steps is None: max_steps = 20 if BUILD_RE.search(text) else 8
    system = CLOUD_SYS + AUTO_SYS + "\n\nMEMORIA:\n" + mem_text() + "\n" + TOOLS_DOC + f"\nFecha/hora: {time.strftime('%Y-%m-%d %H:%M')} (America/Sao_Paulo).\nIDIOMA OBLIGATORIO: respondé siempre en " + LANG_MAP.get(LANG[0], "español") + "."
    if CODE_T:
        lessons_path = os.path.expanduser("~/.waix/lecciones.md")
        lessons = (open(lessons_path, 'r', encoding='utf-8').read()[-1500:]) if os.path.exists(lessons_path) else ""
        system += "\n\nLECCIONES PREVIAS:\n" + lessons + "\nNunca digas listo sin verificar con ejecutar."
    conv = "\n".join(("Usuario: " if m["role"] == "user" else "Waix: ") + m["text"] for m in [x for x in hist_load(21) if not (x["role"] == "user" and x["text"] == text)][-20:])
    publish_ok = bool(re.search(r"publi(c|qu)", text.lower()))
    prompt = (f"HISTORIAL RECIENTE:\n{conv}\n\n" if conv else "") + (ctx or "") + f"MENSAJE ACTUAL DEL USUARIO:\n{text}\n"
    try:
        if casos is not None:
            _cs = casos.buscar(text, k=3)
            if _cs:
                _cl = ["- Problema: %s\n  Solucion: %s" % (d.get("problema",""), str(d.get("solucion",""))[:600]) for d in _cs if isinstance(d, dict)]
                if _cl:
                    prompt = "CASOS PARECIDOS RESUELTOS ANTES:\n" + "\n".join(_cl) + "\n\n" + prompt
                    ev("casos", "inyectados %d casos" % len(_cl))
    except Exception as _e:
        ev("casos", "error buscar: %s" % _e)
    reply = None; nudges = 0
    for step in range(max_steps + 1):
        STEP[0] = f"paso {step+1}/{max_steps}: pensando…"
        out = _ask(prompt, system, code=CODE_T)
        if out: ev("model", f"{LAST_MODEL[0]}: " + out.strip()[:160].replace("\n", " "))
        if out is None:
            r = local_chat(text)
            if r:
                LAST_MODEL[0] = "modelo local"
                return r
            return "⚠️ Límite gratuito de las IAs alcanzado (" + (LAST_ERR[0][:160] or "sin respuesta") + "). Reintenté ~4 min sin éxito; escribime \"Seguí\" en unos minutos y continúo desde donde quedé."
        t = _find_tool(out) if step < max_steps else None
        if not t and _looks_tool(out) and step < max_steps:
            out2 = _ask(prompt + "\nTu respuesta anterior tenía JSON de herramienta inválido. Respondé SOLO con UNA línea JSON válida (escapá saltos de línea como \\n), sin texto ni ```.\n", system)
            t = _find_tool(out2 or "")
            if not t:
                reply = "No pude ejecutar la herramienta (JSON inválido del modelo). Probá reformular."; break
        if not t and max_steps > 8 and step < max_steps - 1 and nudges < 4 and INTENT_RE.search(out.strip()[:200] + " " + out.strip()[-120:]):
            nudges += 1
            prompt += f"\nWaix: {out[:600]}\nSISTEMA: No narres lo que vas a hacer: hacelo ahora emitiendo la línea JSON de la herramienta. Respondé en texto solo cuando la tarea esté terminada y probada.\n"
            continue
        if not t: reply = out; break
        used.append(t.get("tool", "?"))
        _arg = str(t.get("q") or t.get("url") or t.get("cmd") or t.get("file") or "")[:80].replace("\n", " ")
        if t.get("tool") == "modificarse" and t.get("find"): _arg += " (" + str(t["find"])[:40].replace("\n", " ") + "…)"
        _plan = out[:out.find("{")].strip().splitlines()[-1][:80] if out.find("{") > 0 and out[:out.find("{")].strip() else ""
        STEP[0] = f"paso {step+1}/{max_steps}: {t.get('tool')}: {_arg}" + (f" — {_plan}" if _plan else "")
        _evx("tool", STEP[0])
        res = run_tool_ev(t, publish_ok)
        prompt += f"\nWaix: {json.dumps(t, ensure_ascii=False)}\nRESULTADO {t.get('tool')}:\n{res[:4000]}\n"
    if reply is None or _find_tool(reply) or _looks_tool(reply):
        fin = _ask(prompt + "\nSe acabaron los pasos de herramientas. NO uses más herramientas ni JSON. Respondé al usuario en español, en texto normal, con lo que encontraste/hiciste y lo que falta.\n", system)
        reply = fin if fin and not _find_tool(fin) else "Hice varios pasos pero no llegué a terminar. Pedímelo de nuevo más concreto y sigo."
    STEP[0] = ""
    ev("end", "terminado · herramientas: " + (", ".join(used) or "-"))
    keep = []
    for line in reply.splitlines():
        m = re.match(r"\s*\**RECORDAR:\**\s*(.+)", line)
        if m: mem_add(m.group(1)); used.append("recordar")
        else: keep.append(line)
    _final = "\n".join(keep).strip()
    try:
        if casos is not None and _final and not _final.startswith(("Hice varios pasos", "No pude ejecutar", "\u26a0")):
            casos.guardar(redact(text[:500]), _final[:1500], LAST_MODEL[0])
    except Exception as _e:
        ev("casos", "error guardar: %s" % _e)
    return _final

def llm(prompt: str, n: int = 128) -> str:
    if not os.path.isfile(CLI) or not os.path.isfile(MODEL):
        return "Modelo o llama-cli ausente."
    # escape for shell via json
    p = json.dumps(prompt)
    cmd = f'{CLI} -m "{MODEL}" -c 256 -n {n} -t 2 --temp 0.5 --no-display-prompt -p {p}'
    try:
        r = sh(cmd, timeout=300)
        out = (r.stdout or "").strip() or (r.stderr or "").strip()
        return out[-4000:] if out else "(sin respuesta)"
    except Exception as e:
        return f"Error LLM: {e}"

class _DDG(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self._in_result = False
        self._capture = None
        self._buf = ""
        self._href = ""
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class", "")
        if tag == "a" and "result__a" in cls:
            self._capture = "title"
            self._href = a.get("href", "")
            self._buf = ""
        elif tag == "a" and "result__snippet" in cls:
            self._capture = "snip"
            self._buf = ""
    def handle_endtag(self, tag):
        if tag == "a" and self._capture == "title":
            self.rows.append({"title": self._buf.strip(), "url": self._href, "snip": ""})
            self._capture = None
        elif tag == "a" and self._capture == "snip":
            if self.rows:
                self.rows[-1]["snip"] = self._buf.strip()
            self._capture = None
    def handle_data(self, data):
        if self._capture:
            self._buf += data

def _http_get(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 WaixBody/1.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "ignore")

def web_search(query: str, limit: int = 5) -> str:
    q = urllib.parse.quote(query)
    parts = []
    # 1) DuckDuckGo Instant Answer
    try:
        data = json.loads(_http_get(
            f"https://api.duckduckgo.com/?q={q}&format=json&no_html=1&skip_disambig=1", 15
        ))
        if data.get("AbstractText"):
            parts.append("Resumen: " + data["AbstractText"])
            if data.get("AbstractURL"):
                parts.append("Fuente: " + data["AbstractURL"])
        for t in data.get("RelatedTopics", []):
            if len(parts) >= limit + 2:
                break
            if isinstance(t, dict) and t.get("Text"):
                parts.append(t["Text"])
            elif isinstance(t, dict) and "Topics" in t:
                for tt in t["Topics"][:3]:
                    if isinstance(tt, dict) and tt.get("Text"):
                        parts.append(tt["Text"])
    except Exception as e:
        parts.append(f"(DDG json: {e})")
    # 2) Wikipedia OpenSearch
    try:
        raw = _http_get(
            f"https://es.wikipedia.org/w/api.php?action=opensearch&search={q}&limit={limit}&namespace=0&format=json",
            15,
        )
        arr = json.loads(raw)
        titles, descs, urls = arr[1], arr[2], arr[3]
        for i, title in enumerate(titles):
            line = f"{i+1}. {title}"
            if i < len(descs) and descs[i]:
                line += f" — {descs[i]}"
            if i < len(urls) and urls[i]:
                line += f"\n   {urls[i]}"
            parts.append(line)
    except Exception as e:
        parts.append(f"(Wikipedia: {e})")
    # 3) DDG HTML as last resort
    try:
        html = _http_get(f"https://html.duckduckgo.com/html/?q={q}", 20)
        p = _DDG()
        p.feed(html)
        for i, r in enumerate(p.rows[:limit], 1):
            parts.append(f"{i}. {r['title']}\n   {r['snip']}\n   {r['url']}")
    except Exception:
        pass
    text = "\n".join([x for x in parts if x and not x.startswith("(DDG json")])
    return text.strip() if text.strip() else "Sin resultados web (revisá red/VPN en el Pixel)."

def safe_path(rel: str) -> str:
    rel = rel.lstrip("/")
    path = os.path.realpath(os.path.join(WORK, rel))
    if not path.startswith(os.path.realpath(WORK) + os.sep) and path != os.path.realpath(WORK):
        raise ValueError("ruta fuera de ~/waix/workspace")
    return path

def write_code(rel: str, content: str) -> str:
    path = safe_path(rel)
    os.makedirs(os.path.dirname(path) or WORK, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Escrito {path} ({len(content)} bytes)"

def run_code(rel: str = "", cmd: str = "") -> str:
    # allow python scripts under workspace, or a short safe shell cmd in workspace cwd
    if rel:
        path = safe_path(rel)
        if path.endswith(".py"):
            r = sh(f'python3 "{path}"', timeout=60, cwd=WORK)
        elif path.endswith(".sh"):
            r = sh(f'bash "{path}"', timeout=60, cwd=WORK)
        else:
            return "Solo .py o .sh"
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        return out[-3000:] or f"exit {r.returncode}"
    if cmd:
        # very small allowlist
        if re.search(r"[;&`|$<>]", cmd) and not re.match(r"^(python3|bash|ls|pwd|cat|head|wc)\b", cmd):
            # still allow simple commands without metachar abuse
            if any(x in cmd for x in [">", "rm ", "curl ", "wget ", "ssh ", "su "]):
                return "Comando no permitido"
        r = sh(cmd, timeout=60, cwd=WORK)
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        return out[-3000:] or f"exit {r.returncode}"
    return "Nada que ejecutar"

def wants_search(text: str) -> bool:
    t = text.lower()
    keys = ("busc", "search", "google", "internet", "noticias", "qué es", "que es", "who is", "precio de", "cotiz")
    return any(k in t for k in keys)

def wants_code(text: str) -> bool:
    t = text.lower()
    keys = ("program", "código", "codigo", "script", "python", "automat", "escribí un", "escribe un", "creá un", "crea un", "fix", "función", "funcion")
    return any(k in t for k in keys)

def extract_code_block(text: str):
    m = re.search(r"```(?:python|py|bash|sh)?\n([\s\S]*?)```", text)
    return m.group(1) if m else None

def agent(text: str) -> dict:
    """Versatile local agent: search + program + chat."""
    ev("start", "trabajo: " + text[:150].replace("\n", " "))
    hist_add("user", text)
    notes = []
    ctx = ""
    low = text.strip().lower()
    # Fast path: no model load for tiny talk (Pixel RAM)
    if not is_online() and low in {"hola", "hola!", "buenas", "buenos dias", "buenos días", "hey", "hi", "hello", "qué tal", "que tal", "ola"}:
        return {"reply": "Hola, soy Waix en el Pixel (sin cupos). Pedime tasas, buscar en la web, o programar algo.", "tools": ["fast"]}

    if wants_search(text):
        notes.append("web_search")
        ctx += "RESULTADOS WEB:\n" + web_search(text) + "\n\n"
    reply = ""
    if wants_code(text) and is_online():
        notes.append("auto_program")
        r = cloud_chat(text + "\n(Programá esto: escribí el código en un archivo con la herramienta ejecutar, ejecutalo y mostrame código y salida.)", ctx, notes)
        if r:
            hist_add("waix", r)
            return {"reply": r, "tools": notes + ["nube:" + LAST_MODEL[0]]}
    if wants_code(text):
        notes.append("auto_program")
        prompt = (
            f"### Instrucción\n{SYS}\nEscribí SOLO un bloque de código (python preferido) "
            f"que resuelva el pedido. Sin explicación fuera del fence.\n\n"
            f"### Usuario\n{text}\n\n### Waix\n"
        )
        raw = llm(prompt, n=220)
        code = extract_code_block(raw) or raw
        # strip leftover fences
        code = re.sub(r"^```\w*\n?", "", code.strip())
        code = re.sub(r"\n?```$", "", code)
        fname = f"job_{int(time.time())}.py"
        if "bash" in text.lower() or code.strip().startswith("#!"):
            fname = f"job_{int(time.time())}.sh"
        wmsg = write_code(fname, code if not fname.endswith(".sh") else code)
        run_out = run_code(rel=fname)
        reply = f"{wmsg}\n\nSalida:\n{run_out}\n\nCódigo ({fname}):\n```\n{code[:2500]}\n```"
        if ctx:
            reply = ctx + "\n" + reply
        return {"reply": reply, "tools": notes, "file": fname}
    # normal / search-augmented chat
    reply = None
    if is_online():
        reply = cloud_chat(text, ctx, notes)
        if reply: notes.append("nube:" + LAST_MODEL[0])
    if not reply:
        reply = local_chat(text)
        if reply: notes.append("modelo local")
    if not reply:
        if os.path.isfile(CLI) and os.path.isfile(MODEL):
            prompt = f"### Instrucción\n{SYS}\n\n" + (ctx or "") + f"### Usuario\n{text}\n\n### Waix\n"
            reply = llm(prompt, n=160)
        else:
            reply = "Sin internet y sin modelo local en este teléfono: no puedo responder ahora. Revisá la conexión (Wi-Fi/datos/Tailscale)."
    hist_add("waix", reply)
    if ctx and not notes:
        notes.append("web_search")
    return {"reply": reply, "tools": notes}

INBOX = os.path.expanduser("~/waix/inbox")
def handle_upload(path, ctype, data):
    import base64, colmena as c
    qs = urllib.parse.parse_qs(urllib.parse.urlparse(path).query)
    name = re.sub(r"[^\w.\-]", "_", (qs.get("name") or ["archivo"])[0])[-80:]
    note = (qs.get("text") or [""])[0]
    SRC[0] = "ui" if (qs.get("src") or [""])[0] == "ui" else "remoto"
    os.makedirs(INBOX, exist_ok=True)
    fp = os.path.join(INBOX, time.strftime("%Y%m%d-%H%M%S-") + name)
    open(fp, "wb").write(data)
    mime = ctype.split(";")[0].strip() or "application/octet-stream"
    kind = mime.split("/")[0]
    if kind not in ("image", "audio", "video"): return {"reply": f"Guardado en {fp}, pero solo analizo imagen/audio/video.", "file": fp}
    if kind == "video" and len(data) > 20 * 1024 * 1024: return {"reply": f"Guardado en {fp}. El video pesa {len(data)//1048576} MB; analizo solo hasta 20 MB.", "file": fp}
    k = c.load_keys()
    ask = {"image": "Describí la imagen en español, breve y útil.", "audio": "Transcribí el audio en español y después respondé a lo que dice, como Waix.", "video": "Describí el video en español (qué pasa, texto o voz relevante), breve."}[kind]
    if note: ask += " El usuario agrega: " + note
    sysm = CLOUD_SYS + "\n\nMEMORIA:\n" + mem_text()[-4000:]
    out = None; err = ""
    for m in c.gemini_models(k["GEMINI_API_KEY"]) if k["GEMINI_API_KEY"] else []:
        try:
            r = c._req(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k['GEMINI_API_KEY']}",
                {"systemInstruction": {"parts": [{"text": sysm}]}, "contents": [{"role": "user", "parts": [
                    {"inline_data": {"mime_type": mime, "data": base64.b64encode(data).decode()}}, {"text": ask}]}]}, timeout=120)
            out = "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"]).strip(); LAST_MODEL[0] = m; break
        except Exception as e: err = str(e)[:200]
    if not out and kind == "audio" and k["GROQ_API_KEY"]:
        try:
            r = subprocess.run(["curl", "-s", "-m", "90", "https://api.groq.com/openai/v1/audio/transcriptions", "-H", "Authorization: Bearer " + k["GROQ_API_KEY"],
                "-F", "model=whisper-large-v3", "-F", "file=@" + fp], capture_output=True, text=True)
            tr = json.loads(r.stdout).get("text", "")
            if tr: out = f"🎙️ Transcripción: {tr}\n\n" + (cloud_chat(tr) or "")
        except Exception as e: err = str(e)[:200]
    if not out: return {"reply": f"Guardado en {fp}, pero no pude analizarlo ({err or 'sin respuesta'}).", "file": fp}
    hist_add("user", f"[adjunto {kind}: {name}] {note}".strip()); hist_add("waix", out)
    return {"reply": out, "tools": [kind, "nube:" + LAST_MODEL[0]], "file": fp}

import sys as _sys, threading as _th
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
COLMENA_JOBS = [0]; _CL = _th.Lock()
AGENT_LOCK = _th.Lock(); QUEUED = [0]

def run_colmena(q):
    import colmena as _c
    with _CL: COLMENA_JOBS[0] += 1
    try:
        return _c.colmena(q)
    finally:
        with _CL: COLMENA_JOBS[0] -= 1


def spoken_text(text, lang="es-MX"):
    if not text:
        return ""
    import re
    t = re.sub(r'```[\s\S]*?```', '', text)
    t = re.sub(r'`[^`]*`', '', t)
    t = re.sub(r'~/[\w\./-]+', '', t)
    t = re.sub(r'/data/[\w\./-]+', '', t)
    t = re.sub(r'\{[^}]*\}', '', t)
    t = re.sub(r'#+|\*+|>+', '', t)
    t = re.sub(r'\[nube:[^\]]*\]', '', t)
    clean_lines = []
    for l in t.splitlines():
        if not re.search(r'^(TOOLS|herramientas:|cmd:|exec)', l, re.IGNORECASE):
            clean_lines.append(l)
    limpio = "\n".join(clean_lines).strip()
    if not limpio:
        return text[:300]
    try:
        prompt = f"Resumí en 1 a 3 oraciones naturales para decir en voz alta, en el idioma {lang}, sin código ni rutas:\n" + limpio[:1500]
        res = _ask(prompt, "Sos un resumidor para síntesis de voz conciso.")
        if res and len(res.strip()) > 5:
            return res.strip()
    except Exception:
        pass
    return limpio[:300]

class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=WWW, **k)
    def log_message(self, *args):
        pass
    def _json(self, code, obj):
        try: return self._json0(code, obj)
        finally:
            if PENDING_RESTART[0] and not AGENT_LOCK.locked(): _th.Timer(2, _do_pending_restart).start()
    def _json0(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
    def _vault_post(self, accion, body):
        import vault
        try:
            if accion == "unlock":
                pin = str(body.get("pin", ""))
                if vault.unlock(pin):
                    return self._json(200, {"ok": True, "unlocked": True})
                else:
                    return self._json(400, {"ok": False, "error": "PIN incorrecto"})
            elif accion == "lock":
                vault.lock()
                return self._json(200, {"ok": True, "unlocked": False})
            elif accion == "list":
                items = vault.list_masked()
                return self._json(200, {"ok": True, "items": items})
            elif accion == "add":
                tipo = body.get("tipo")
                label = body.get("label")
                campos = body.get("campos", {})
                if not tipo or not label:
                    return self._json(400, {"ok": False, "error": "Faltan tipo o label"})
                item_id = vault.add(tipo, label, campos)
                return self._json(200, {"ok": True, "id": item_id})
            elif accion == "delete":
                item_id = body.get("id")
                confirm = body.get("confirm")
                if confirm is not True:
                    return self._json(400, {"ok": False, "need_confirm": True, "error": "Se requiere confirm: true"})
                if not item_id:
                    return self._json(400, {"ok": False, "error": "Falta id"})
                vault.delete(item_id)
                return self._json(200, {"ok": True})
            else:
                return self._json(404, {"ok": False, "error": "Acción de vault desconocida"})
        except Exception as e:
            return self._json(400, {"ok": False, "error": str(e)})

    def do_GET(self):
        if self.path.startswith("/api/vault/status"):
            import vault
            return self._json(200, vault.status())
        if self.path.startswith("/api/status"):
            online = "online" if is_online() else "offline"
            if online == "online":
                if not LAST_MODEL[0]:
                    try:
                        import colmena as _c; _k = _c.load_keys()
                        LAST_MODEL[0] = _c.gemini_models(_k["GEMINI_API_KEY"])[0] if _k["GEMINI_API_KEY"] else "groq"
                    except Exception: LAST_MODEL[0] = "gemini"
                model = "nube: " + LAST_MODEL[0]
            else:
                model = "qwen2.5-3b (local)" if os.path.isfile(MODEL) else "sin modelo"
            q = len(os.listdir(f"{ROOT}/queue")) if os.path.isdir(f"{ROOT}/queue") else 0
            return self._json(200, {
                "online": online == "online", "network": online, "model": model, "queue": q,
                "features": ["chat", "search", "autoprog", "rates", "publish", "colmena"],
            })
        if self.path.startswith("/api/history"):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            since = float((q.get("since") or ["0"])[0] or 0)
            items = hist_since(since)
            lim = int((q.get("limit") or ["30"])[0] or 30)
            if since == 0: items = items[-max(1, min(lim, 2000)):]
            return self._json(200, {"items": items, "now": time.time()})
        if self.path.startswith("/api/events"):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            return self._json(200, {"events": ev_since(int(float((q.get("since") or ["0"])[0] or 0)))})
        if self.path.startswith("/api/ui-version"):
            try:
                mtime = os.path.getmtime(f"{ROOT}/www/index.html")
            except Exception:
                mtime = 0
            return self._json(200, {"version": mtime})
        if self.path.startswith("/api/busy"):
            # Is the body actually computing?
            try:
                r = sh("pgrep -af llama-cli || true", timeout=5)
                lines = [x for x in (r.stdout or "").splitlines() if "llama-cli" in x and "pgrep" not in x]
                busy = len(lines) > 0
            except Exception:
                busy, lines = False, []
            if STEP[0]:
                busy = True; lines = ["Waix " + STEP[0]] + lines
            if COLMENA_JOBS[0] > 0:
                busy = True; lines = [f"colmena: consultando IAs ({COLMENA_JOBS[0]})"] + lines
            busy = busy or AGENT_LOCK.locked()
            if busy and not lines: lines = ["Waix trabajando…"]
            return self._json(200, {"busy": busy, "jobs": len(lines), "queued": QUEUED[0], "detail": (lines[0][:160] if lines else "")})
        if self.path.startswith("/api/code"):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            fname = (q.get("file") or [""])[0]
            allowed = {"waix-api.py": f"{ROOT}/bin/waix-api.py", "colmena.py": f"{ROOT}/bin/colmena.py", "index.html": f"{ROOT}/www/index.html"}
            fpath = allowed.get(fname)
            if not fpath or not os.path.isfile(fpath):
                return self._json(404, {"error": "Archivo no encontrado o no permitido"})
            try:
                with open(fpath, "r", encoding="utf-8") as cf:
                    code = cf.read()
                return self._json(200, {"code": code})
            except Exception as e:
                return self._json(500, {"error": str(e)})
        if self.path.startswith("/api/rates"):
            p = f"{ROOT}/cache/rates.txt"
            t = open(p).read() if os.path.isfile(p) else "Sin tasas cacheadas."
            return self._json(200, {"text": t})
        return super().do_GET()
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b"{}"
        try:
            body = json.loads(raw.decode() or "{}")
        except Exception:
            body = {}
        if self.path.startswith("/api/vault/"):
            return self._vault_post(self.path.split("/")[-1], body)
        if self.path.startswith("/api/search"):
            q = (body.get("q") or body.get("text") or "").strip()
            if not q:
                return self._json(400, {"error": "q required"})
            return self._json(200, {"text": web_search(q)})
        if self.path.startswith("/api/run"):
            try:
                out = run_code(rel=body.get("file") or "", cmd=body.get("cmd") or "")
                return self._json(200, {"text": out})
            except Exception as e:
                return self._json(400, {"error": str(e)})
        if self.path.startswith("/api/chat") or self.path.startswith("/api/agent"):
            text = (body.get("text") or body.get("q") or body.get("message") or "").strip()
            if not text:
                return self._json(400, {"error": "text required"})
            force = body.get("mode")  # search|code|auto
            if force == "search" and not wants_search(text):
                text = "Buscá en internet: " + text
            if force == "code" and not wants_code(text):
                text = "Programá en python: " + text
            with _CL: QUEUED[0] += 1
            try:
                with AGENT_LOCK:  # cola FIFO-ish: un trabajo por vez, nunca se descarta
                    with _CL: QUEUED[0] -= 1
                    SRC[0] = "ui" if body.get("src") == "ui" else "remoto"
                    l_req = body.get("lang")
                    if l_req in LANG_MAP: LANG[0] = l_req
                    res = agent(text)
                    import monitor
                    if any(t in str(res.get('tools', [])) for t in ['modificarse', 'ejecutar']):
                        fails = monitor.self_check()
                        if fails:
                            err = '; '.join(fails)
                            ev('monitor', 'FALLO: ' + err)
                            res['reply'] += "\n\n⚠️ Monitor: la verificacion fallo: " + err
                        else:
                            ev('monitor', 'verificacion OK')
                    res['reply'] = monitor.clean_reply(res.get('reply', ''))
            except Exception as e:
                res = {"reply": "Error interno: " + str(e)[:200], "tools": []}
            ret = self._json(200, res)
            if PENDING_RESTART[0] and not AGENT_LOCK.locked():
                _th.Timer(1, _do_pending_restart).start()
            return ret
        if self.path.startswith("/api/translate"):
            text = (body.get("text") or "").strip()
            lang = (body.get("lang") or "en").strip()
            if not text:
                return self._json(400, {"error": "text required"})
            prompt = "Traducí al idioma " + lang + ". Devolvé SOLO la traducción:\n" + text
            res = cloud_chat(prompt)
            return self._json(200, {"translated": res if res else text})
        if self.path in ("/api/audio/save", "/api/audio/share"):
            url = body.get("url") or ""
            fname = os.path.basename(url)
            src = os.path.join(ROOT, "www", "tts", fname)
            if not fname or not os.path.isfile(src):
                return self._json(404, {"error": "no existe"})
            if self.path == "/api/audio/save":
                try:
                    d = "/sdcard/Download/Waix"
                    os.makedirs(d, exist_ok=True)
                    shutil.copy(src, d)
                    return self._json(200, {"ok": True, "path": d + "/" + fname})
                except Exception as e:
                    return self._json(500, {"error": str(e)})
            else:
                try:
                    subprocess.Popen(["termux-share", "-a", "send", "-c", "audio/mpeg", src], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                    return self._json(200, {"ok": True})
                except Exception as e:
                    return self._json(500, {"error": str(e)})
        if self.path.startswith("/api/speak"):
            import re as _re, time as _time
            text = (body.get("text") or "").strip()[:6000]
            if body.get("mode", "breve") != "detallado" and not _re.search(r"detallad|completo", text[:200].lower()):
                text = spoken_text(text, body.get("lang", "es-MX"))
            voice = (body.get("voice") or "es-MX-JorgeNeural").strip()
            rate = (body.get("rate") or "-8%").strip()
            if not text:
                return self._json(400, {"error": "text required"})
            if not _re.match(r'^[a-z]{2}-[A-Z]{2}-\w+Neural$', voice):
                return self._json(400, {"error": "voice invalid"})
            if not _re.match(r'^[+-]?\d+%$', rate):
                return self._json(400, {"error": "rate invalid"})
            if not rate.startswith(('+', '-')):
                rate = '+' + rate
            try:
                tts_dir = os.path.join(ROOT, "www", "tts")
                os.makedirs(tts_dir, exist_ok=True)
                fname = f"say-{int(_time.time())}.mp3"
                out = os.path.join(tts_dir, fname)
                cmd = ["edge-tts", f"--voice={voice}", f"--rate={rate}", "--text", text, "--write-media", out]
                subprocess.run(cmd, check=True, timeout=180)
                if body.get("play"):
                    subprocess.Popen(["termux-media-player", "play", out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    if "ev" in globals() or "ev" in locals():
                        try: ev("speak", "reproduciendo en el teléfono: " + fname)
                        except Exception: pass
                return self._json(200, {"url": f"/tts/{fname}"})
            except Exception as e:
                if "ev" in globals() or "ev" in locals():
                    try: ev("speak", "ERROR: " + str(e))
                    except Exception: pass
                return self._json(500, {"error": str(e)})
        if self.path.startswith("/api/colmena"):
            q = (body.get("q") or body.get("text") or "").strip()
            if not q:
                return self._json(400, {"error": "q required"})
            try:
                return self._json(200, run_colmena(q))
            except Exception as e:
                return self._json(500, {"error": str(e)[:300]})
        if self.path.startswith("/api/upload"):
            return self._json(200, handle_upload(self.path, self.headers.get("Content-Type", ""), raw))
        if self.path.startswith("/api/generate-image"):
            prompt = (body.get("prompt") or "").strip()
            if not prompt:
                return self._json(400, {"error": "prompt required"})
            # Use Pollinations.ai - free, no API key needed
            width = body.get("width", 512)
            height = body.get("height", 512)
            seed = body.get("seed", "")
            url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width={width}&height={height}&nologo=true"
            if seed:
                url += f"&seed={seed}"
            return self._json(200, {"url": url, "prompt": prompt})
        if self.path.startswith("/api/memoria"):
            f = (body.get("hecho") or body.get("text") or "").strip()
            if f: mem_add(f)
            return self._json(200, {"ok": True, "memoria": mem_text()[-2000:]})
        if self.path.startswith("/api/publish"):
            p = sh(f'"{ROOT}/bin/publish-rates.sh"', timeout=60)
            return self._json(200, {"ok": p.returncode == 0, "error": (p.stderr or "")[-400:]})
        return self._json(404, {"error": "not found"})

if __name__ == "__main__":
    ev("restart", "waix-api arrancó")
    print(f"Waix API+tools http://0.0.0.0:{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()

