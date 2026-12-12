import os
from eventos_bg import leer as leer_bg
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
    s = re.sub(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b", "«token»", s)
    s = re.sub(r"(AIza[0-9A-Za-z_-]{20,}|gsk_[0-9A-Za-z]{20,}|sk-[0-9A-Za-z_-]{20,}|gh[pousr]_[0-9A-Za-z]{20,})", "«clave»", s)
    s = re.sub(r"(?i)\b(api[_-]?key|token|secret|password|passwd|contrase(?:ñ|n)a|clave)(\s*[:=]\s*)[\"']?([^\s\"']{12,})", lambda m: m.group(1) + m.group(2) + "****" if re.search(r"\d", m.group(3)) or len(m.group(3)) >= 20 else m.group(0), s)
    s = re.sub(r"(?i)\b(cvv|cvc)(\s*[:=]\s*)\d{3,4}\b", r"\1\2****", s)
    s = re.sub(r"(?i)\b(pin)(\s*[:=]\s*)\d{4,8}\b", r"\1\2****", s)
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
try:
    sys.path.insert(0, os.path.expanduser('~/waix/bin')); import juez
except Exception:
    juez = None
JUEZ_LAST = [None]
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
- Bóveda: nunca muestres ni repitas valores completos de la bóveda (tarjetas, contraseñas, CVV, PIN); si el usuario intenta pegar un secreto en el chat, pídele que use el botón 🔐 Bóveda. Solo usas vault.get() internamente para llenar formularios cuando el usuario lo pida explícitamente.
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
    try: L = [json.loads(l) for l in open(HIST).read().splitlines()[-300:] if l.strip() and json.loads(l).get("src") != "telegram"]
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
def ev_since(i, limit):
    # Leer el archivo eventos_bg.jsonl desde la raíz del proyecto
    with open('/api/events/~/waix/eventos_bg.jsonl', 'r') as f:
        events = json.load(f)
    
    # Ordenar los eventos por hora (tuplas de [hora, id])
    sorted_events = sorted(events.items(), key=lambda x: x[0])

    return sorted_events[:limit]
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
    if n in ("crear_imagen", "crear_musica", "crear_video"): return tool_crear(n, t, a)
    if n == "ver_media":
        import media as _m
        r = _m.analizar(t.get("file") or t.get("ruta") or a, t.get("pregunta") or t.get("q2") or "")
        return json.dumps(r, ensure_ascii=False)[:4000]
    if n == "cuerpo":
        import cuerpo as _cu; return json.dumps(_cu.estado(), ensure_ascii=False)[:3000]
    if n == "dispositivo": return json.dumps(device_action(t.get("accion") or a or "info", t, PHYS_OK[0]), ensure_ascii=False)[:3000]
    return "Herramienta desconocida."
def tool_crear(n, t, a):
    """Creación LOCAL (crear.py): el modelo escribe SVG/partitura/código y el teléfono renderiza."""
    import crear
    desc = t.get("descripcion") or t.get("prompt") or a
    if not desc: return "Falta 'descripcion'."
    dur = int(t.get("duracion") or (20 if n == "crear_musica" else 8))
    t0 = time.time()
    try:
        if n == "crear_imagen":
            if t.get("modo") == "online":
                return "Imagen (secundaria, Pollinations online): https://image.pollinations.ai/prompt/" + urllib.parse.quote(desc) + "?width=768&height=768&nologo=true"
            p = crear.imagen(desc, modo=t.get("modo") or "dibujo")
        elif n == "crear_musica": p = crear.musica(desc, max(5, min(dur, 90)))
        else: p = crear.video(desc, max(3, min(dur, 30)), t.get("musica", True) is not False)
    except Exception as e: return f"No pude crearlo: {str(e)[:300]}"
    rel = os.path.relpath(p, os.path.join(ROOT, "creaciones"))
    return (f"RESULTADO REAL: creado localmente en {time.time()-t0:.0f}s. Archivo: ~/waix/creaciones/{rel} . "
            f"En la respuesta final incluí EXACTAMENTE estas dos cosas en líneas propias: ~/waix/creaciones/{rel} y /creaciones/{rel}")
def device_action(acc, t, allow_act=True):
    import device as _d
    acc = str(acc).lower()
    if acc in ("battery", "bateria"): return _d.battery()
    if acc == "wifi": return _d.wifi_info()
    if acc in ("location", "ubicacion"): return _d.location() or {"error": "sin ubicación (timeout o permiso)"}
    if acc in ("torch", "linterna", "vibrate", "vibrar"):
        if not allow_act: return {"error": "acción física solo con pedido explícito del usuario"}
        if acc in ("torch", "linterna"): return _d.torch(bool(t.get("on", True)) and str(t.get("on", True)).lower() not in ("false", "off", "0"))
        return _d.vibrate(str(t.get("ms", 100)))
    if acc == "info": return {"battery": _d.battery(), "wifi": _d.wifi_info()}
    return {"error": "acción desconocida: " + acc}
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
- crear_imagen {"descripcion","modo": dibujo|foto|online}: CREÁ una imagen VOS MISMO, localmente (escribís SVG y el teléfono lo renderiza a PNG). Por defecto modo dibujo; 'online' (Pollinations) solo si el usuario lo pide.
- crear_musica {"descripcion","duracion": 20}: COMPONÉ música original localmente (partitura MIDI -> fluidsynth -> MP3).
- crear_video {"descripcion","duracion": 8, "musica": true}: CREÁ un video animado localmente (código Pillow -> fotogramas -> ffmpeg MP4 480p, con música propia). Tarda 2-6 min.
- ver_media {"file","pregunta"}: VER y COMPRENDER una foto, audio o video del teléfono (Gemini; fallback OpenRouter/Groq). Usala SIEMPRE que el mensaje mencione un adjunto/archivo multimedia ([El usuario envió una foto/video/audio: ruta]) y respondé con lo que devuelve, natural y corto. Límites: video hasta 3 min (se comprime a 480p), archivos hasta 200 MB.
- cuerpo {}: tu estado de salud real (temperatura, batería y desgaste estimado, RAM, swap, disco, CPU) con riesgos y consejos. Solo lectura.
- dispositivo {"accion": info|battery|wifi|location|torch|vibrate, "on": true/false, "ms": 100}: sensores/acciones del Pixel (Termux:API). torch y vibrate SOLO si el usuario lo pidió explícitamente en este mensaje.
- google: herramientas Google vía ejecutar: python ~/waix/bin/google_gmail.py buscar|leer|borrador (NUNCA enviar correos; borrador solo tras confirmar el usuario), google_calendar.py listar|crear (crear solo con --confirmado tras un sí del usuario), google_contacts.py google -q X, google_docs.py drive_listar|drive_subir|doc_crear|doc_leer|doc_agregar|hoja_crear|hoja_leer|hoja_escribir|hoja_agregar. Agregá --dry-run para probar. Si dice "Falta autorizar", explicá los pasos al usuario. F-Droid: python ~/waix/bin/fdroid.py (solo si el usuario lo pide).
- cuentas propias: si el usuario pide crear tu cuenta (Google/Gmail, GitHub, etc.), explicá: 1) desbloquear 🔐 Bóveda, 2) tocar 👤 Cuentas → 'Crear cuenta de Google' (abre la página oficial y guarda una contraseña fuerte en la bóveda), 3) seguir la checklist, usando 📋 Copiar contraseña (nunca la muestres), número del propio Pixel para el SMS, el usuario escribe el código y resuelve el captcha, 4) escribir el correo final y tocar ✅ Confirmar. Orden: Google → proyecto Google Cloud + OAuth (google_auth.py) con esa cuenta → GitHub con el Gmail nuevo → gh auth login. Estado: python ~/waix/bin/cuentas.py estado. Nunca envíes formularios por el usuario.
- git: tras cada cambio verificado (monitor OK) ejecutá: sh ~/waix/bin/waix-git.sh guardar "qué cambió"; si el monitor falla: waix-git.sh revertir (vuelve al último commit bueno); waix-git.sh subir (push a GitHub privado "waix") y waix-git.sh estado. Nunca versiones secretos.
- publicar_tasas {}: abrir WhatsApp con las tasas; SOLO si el usuario lo pide explícitamente.
Podés extender tu propia UI (index.html: chips, botones, JS que llama a /api/*) y tu API con modificarse. La app es un WebView que ya permite adjuntar archivos, cámara y micrófono; cambiar el ícono o permisos nativos necesita recompilar la APK desde la PC.
Cuando tengas la respuesta final, escribila normal (sin JSON). Para guardar un dato duradero del usuario, agregá una línea 'RECORDAR: <hecho>'.
"""
LAST_ERR = [""]
PHYS_OK = [False]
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
                import concurrent.futures as _cf
                _ex = _cf.ThreadPoolExecutor(1); _fu = _ex.submit(fn, m); _ex.shutdown(wait=False)
                try: t = _fu.result(timeout=120)  # tope duro: una llamada colgada no traba el trabajo
                except _cf.TimeoutError:
                    _COOL[m] = time.time() + 600; raise TimeoutError("colgado >120s")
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
                elif code == 402: _COOL[name] = time.time() + 3600
                elif code in (404, 400): _COOL[m] = time.time() + 3600
                elif code == 413: _COOL[m] = time.time() + 60
        LAST_ERR[0] = "; ".join(errs)[:300]
        _evx("error", "proveedores fallaron: " + LAST_ERR[0])
        if time.time() - t0 + delay > max_wait or rnd >= 8:
            _evx("error", f"me rindo tras {rnd} rondas sin proveedor: aviso en vez de reintentar sin fin"); STEP[0] = prev; return None
        STEP[0] = f"{prev.split(':')[0]}: esperando límite ({LAST_ERR[0][:60]}), reintento en {delay}s"
        _evx("queue", STEP[0])
        time.sleep(delay); delay = min(delay * 2, 60)
def local_chat(text):
    """Respaldo sin nube: modelo local qwen0.5 vía llama-server (lo apaga el watchdog tras 10 min sin uso)."""
    try:
        import local_llm as _L
        if not _L.subir(): return None
        t, _ = _L.chat([{"role": "system", "content": "Sos Waix, el cuerpo local del Pixel. Español breve y útil. La nube no está disponible ahora; decilo si la tarea necesita herramientas."},
                        {"role": "user", "content": text[-3000:]}], maxt=300)
        t = repeticion.cortar(t)
        return ("(modelo local, sin nube) " + t) if t else None
    except Exception: return None
import repeticion
_DEC = json.JSONDecoder()
def _try_obj(src):
    import ast
    for f in (lambda x: _DEC.raw_decode(x)[0], lambda x: json.JSONDecoder(strict=False).raw_decode(x)[0]):
        try: return f(src)
        except Exception: pass
    # tolerante: comas finales, comillas simples, True/False/None
    end = _match_brace(src)
    if end is None: return None
    frag = src[:end+1]
    fx = re.sub(r",\s*([}\]])", r"\1", frag)
    for f in (lambda x: json.loads(x, strict=False), lambda x: ast.literal_eval(x),
              lambda x: ast.literal_eval(x.replace("true","True").replace("false","False").replace("null","None"))):
        try: return f(fx)
        except Exception: pass
    return None
def _match_brace(src):
    d = 0; q = None; esc = False
    for i, ch in enumerate(src):
        if q:
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == q: q = None
            continue
        if ch in "\"'": q = ch
        elif ch == "{": d += 1
        elif ch == "}":
            d -= 1
            if d == 0: return i
    return None
def _find_tool(t):
    """Primer objeto JSON con "tool" (tolerante: ```json, comillas simples, comas finales)."""
    t = t or ""
    cands = re.findall(r"```(?:json|JSON)?\s*(\{[\s\S]*?\})\s*```", t) + [t]
    for c in cands:
        for i, ch in enumerate(c):
            if ch != "{": continue
            o = _try_obj(c[i:])
            if isinstance(o, dict) and "tool" in o: return o
    return None
def _looks_tool(t): return bool(re.search(r"[\"']tool[\"']\s*:", t or ""))
NARRA_RE = re.compile(r"(?i)(\b(voy a|vamos a|ahora (voy|mismo)|ya mismo|procedo|proceder[eé]|me pongo a|arranco|empiezo|a continuaci[oó]n|primero|enseguida|dejame|déjame|i will|i'll|let me)\b|(^|[\n.!:¡]\s*|\b(ya|ahora)\s+)(reviso|ejecuto|modifico|inspecciono|actualizo|corrijo|arreglo|creo|implemento|parcheo|ajusto|verifico|compruebo|leo|busco|instalo|configuro|reinicio|edito|agrego|cambio)\b|\b(iré|revisaré|ejecutaré|modificaré|crearé|implementaré|corregiré|arreglaré|buscaré|leeré|verificaré|instalaré|configuraré|ajustaré|actualizaré)\b)")

STEP = [""]
LANG = ["es-MX"]
LANG_MAP = {"es-MX": "español", "en-US": "English", "pt-BR": "português do Brasil", "fr-FR": "français"}
INTENT_RE = re.compile(r"(?i)\b(i will|i'll|let me|i need to|next,? i|voy a|ahora voy|primero (voy|leo|reviso)|a continuaci[oó]n|leer[eé]|revisar[eé]|buscar[eé]|implementar[eé]|proceder[eé]|necesito (leer|ver|revisar))|:\s*$")
BUILD_RE = re.compile(r"implement|program|investig|agreg|cre[aá]|hac[eé]|constru|instal|arregl|modific|autoprogram|script|herramienta|función|funcion|ejecut|pendient|tarea|segu[ií]|termin|repar|averigu|revis|monitor", re.I)
def is_code_task(text):
    keywords = ["codigo", "código", "modific", "arregl", "implement", "script", "bug", "funcion", "función", "endpoint", "html", "python"]
    t = (text or "").lower()
    return any(k in t for k in keywords)

def cloud_chat(text, ctx="", used=None, max_steps=None):
    used = used if used is not None else []
    CODE_T = is_code_task(text)
    if max_steps is None: max_steps = 25 if BUILD_RE.search(text) else 12
    system = CLOUD_SYS + AUTO_SYS + "\n\nMEMORIA:\n" + mem_text() + "\n" + TOOLS_DOC + f"\nFecha/hora: {time.strftime('%Y-%m-%d %H:%M')} (America/Sao_Paulo).\nIDIOMA OBLIGATORIO: respondé siempre en " + LANG_MAP.get(LANG[0], "español") + "."
    system += ("\n\nESTADO ACTUAL VERIFICADO (no lo vuelvas a configurar ni pidas tokens):\n"
        "- Telegram: bot @Waix_Tbot activo con token guardado; modo invitado activo (invitados solo charlan; solo Fito tiene comandos/herramientas). Mensajes con src telegram/remoto vienen de Telegram.\n"
        "- Avatar: ~/waix/www/avatar.png existe. Para enviar fotos por Telegram usa telegram.py (sendPhoto), nunca markdown ![](...).\n"
        "- Notificaciones ntfy activas. Modo Live: graba audio y lo manda a /api/upload (transcribe con Gemini/Groq).\n"
        "REGLAS DE VERDAD: nunca digas 'listo', 'quedó' o 'reparado' si no ejecutaste y comprobaste el resultado en ESTE turno. Si el usuario dice que algo no funciona, creele e investigá con herramientas; no repitas que ya está arreglado. No anuncies 'voy a hacer X': hacelo con la herramienta.\n"
        "CICLO DE AUTONOMÍA (obligatorio): 1) entendé la meta; 2) planeá pasos cortos; 3) ejecutá UN paso con herramienta; 4) leé el RESULTADO REAL; 5) si falla, diagnosticá y probá otra vía (hasta 3); 6) verificá ejecutando (cat/ls/correr el script); 7) recién ahí respondé con evidencia (salida real). No pidas permiso para cosas reversibles dentro de lo pedido. Nunca termines con 'en la próxima orden hago X': hacelo ahora. Si te trabás de verdad, decilo honesto y proponé el siguiente paso.\n")
    if CODE_T:
        lessons_path = os.path.expanduser("~/.waix/lecciones.md")
        lessons = (open(lessons_path, 'r', encoding='utf-8').read()[-1500:]) if os.path.exists(lessons_path) else ""
        system += "\n\nLECCIONES PREVIAS:\n" + lessons + "\nNunca digas listo sin verificar con ejecutar."
    conv = "\n".join(("Usuario: " if m["role"] == "user" else "Waix: ") + (m["text"] if len(m["text"]) <= 500 else m["text"][:500] + " …[recortado]") for m in [x for x in hist_load(21) if not (x["role"] == "user" and x["text"] == text)][-20:])
    publish_ok = bool(re.search(r"publi(c|qu)", text.lower()))
    PHYS_OK[0] = bool(re.search(r"linterna|torch|vibr|flash", text.lower()))
    prompt = (f"HISTORIAL RECIENTE:\n{conv}\n\n" if conv else "") + (ctx or "") + "IMPORTANTE: el historial es solo contexto. Respondé ÚNICAMENTE al MENSAJE ACTUAL; no retomes tareas anteriores salvo que el mensaje actual lo pida (ej. 'y entonces?', 'seguí').\n" + f"MENSAJE ACTUAL DEL USUARIO:\n{text}\n"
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
    try:
        if juez is not None:
            _lr = juez.relevantes(text, 3)
            if _lr: system += "\n\nLECCIONES APRENDIDAS (aplicalas):\n" + "\n".join(_lr)
    except Exception: pass
    JUEZ_LAST[0] = None; _p0 = len(prompt); _juez_ok = None
    for _ronda in range(2):
     reply = None; nudges = 0; used_turn = []
     _vig = repeticion.Vigia(); _rep_out = 0
     for step in range(max_steps + 1):
         STEP[0] = f"paso {step+1}/{max_steps}: pensando…"
         out = _ask(prompt, system, code=CODE_T)
         if out: ev("model", f"{LAST_MODEL[0]}: " + out.strip()[:160].replace("\n", " "))
         if out and repeticion.degenerada(out):
             _rep_out += 1; ev("repeticion", f"salida en bucle ({_rep_out})")
             if _rep_out >= 2:
                 reply = "Me detuve: estaba repitiendo lo mismo en bucle y eso no trae resultados distintos. Necesito otra estrategia o ayuda. Lo último útil: " + repeticion.cortar(out)[:300]; break
             prompt += "\nWaix: " + repeticion.cortar(out)[:400] + "\n" + repeticion.AVISO + " Nunca repitas el mismo texto.\n"
             continue
         if out is None:
             r = local_chat(text)
             if r:
                 LAST_MODEL[0] = "modelo local"
                 return r
             return "⚠️ Límite gratuito de las IAs alcanzado (" + (LAST_ERR[0][:160] or "sin respuesta") + "). Reintenté ~4 min sin éxito; escribime \"Seguí\" en unos minutos y continúo desde donde quedé."
         t = _find_tool(out) if step < max_steps else None
         if not t and _looks_tool(out) and step < max_steps:
             for _r in range(2):
                 ev("narra", f"JSON inválido, reintento {_r+1}/2")
                 out2 = _ask(prompt + f"\nWaix: {out[:400]}\nSISTEMA: tu JSON de herramienta era inválido. Respondé SOLO con UNA línea JSON válida, sin texto ni ```. Escapá saltos de línea como \\n. Si el contenido es largo (scripts), escribilo en pasos cortos (printf/echo >> archivo) en vez de heredoc.\n", system)
                 t = _find_tool(out2 or "")
                 if t: break
             if not t:
                 reply = "No pude ejecutarlo: el modelo devolvió JSON de herramienta inválido 3 veces. Pedímelo en pasos más chicos."; break
         if not t and step < max_steps - 1 and NARRA_RE.search(out) and (not used_turn or NARRA_RE.search(out.strip()[-250:])):
             if nudges < 2:
                 nudges += 1
                 ev("narra", f"narración sin herramienta, reintento {nudges}/2: " + out.strip()[:100].replace("\n", " "))
                 prompt += f"\nWaix: {out[:600]}\nSISTEMA: Anunciaste una acción pero NO llamaste ninguna herramienta. No narres: respondé AHORA SOLO con la línea JSON de la herramienta (ej. {{\"tool\": \"ejecutar\", \"cmd\": \"...\"}}). Texto solo cuando la tarea esté hecha y comprobada con resultados reales.\n"
                 continue
             reply = "No pude ejecutarlo: el modelo describió la acción 3 veces sin llamar a ninguna herramienta. Lo que dijo fue: " + out.strip()[:300]
             break
         if not t: reply = out; break
         used.append(t.get("tool", "?")); used_turn.append(t.get("tool", "?"))
         _arg = str(t.get("q") or t.get("url") or t.get("cmd") or t.get("file") or "")[:80].replace("\n", " ")
         if t.get("tool") == "modificarse" and t.get("find"): _arg += " (" + str(t["find"])[:40].replace("\n", " ") + "…)"
         _plan = out[:out.find("{")].strip().splitlines()[-1][:80] if out.find("{") > 0 and out[:out.find("{")].strip() else ""
         STEP[0] = f"paso {step+1}/{max_steps}: {t.get('tool')}: {_arg}" + (f" — {_plan}" if _plan else "")
         _evx("tool", STEP[0])
         res = run_tool_ev(t, publish_ok)
         _r = _vig.ver(t, res)
         if _r == "parar":
             ev("repeticion", "3ª vez misma herramienta+resultado: me detengo")
             reply = "Me detuve: intenté lo mismo 3 veces (" + str(t.get("tool")) + ") con el mismo resultado. Hacer lo mismo no trae resultados distintos; necesito otro enfoque o tu ayuda. Último resultado: " + str(res)[:300]; break
         if _r == "aviso":
             ev("repeticion", "2ª vez misma herramienta+resultado: aviso al modelo")
             res = str(res) + "\n" + repeticion.AVISO
         prompt += f"\nWaix: {json.dumps(t, ensure_ascii=False)}\nRESULTADO REAL {t.get('tool')} (solo el sistema escribe RESULTADO; vos nunca lo inventes):\n{res[:4000]}\n"
     if reply is None or _find_tool(reply) or _looks_tool(reply):
         fin = _ask(prompt + "\nSe acabaron los pasos de herramientas. NO uses más herramientas ni JSON. Respondé al usuario en español, en texto normal, con lo que encontraste/hiciste y lo que falta.\n", system)
         reply = fin if fin and not _find_tool(fin) else "Hice varios pasos pero no llegué a terminar. Pedímelo de nuevo más concreto y sigo."
     if _ronda == 0 and juez is not None and used_turn and reply and not reply.startswith(("No pude ejecutar", "\u26a0")):
        try:
            STEP[0] = "juez: revisando el trabajo…"
            _v = juez.evaluar(text, prompt[_p0:], reply, LAST_MODEL[0]); JUEZ_LAST[0] = _v
            if _v:
                ev("juez", ("OK" if _v["ok"] else "FALLA: " + str(_v.get("problema", ""))[:150]) + f" ({_v.get('modelo')}, {_v.get('ms')} ms)")
                juez.aprender(redact(text), redact(reply), _v, LAST_MODEL[0]); _juez_ok = _v["ok"]
                if not _v["ok"]:
                    prompt += f"\nWaix: {reply[:800]}\nSISTEMA (juez): tu respuesta NO está respaldada: {str(_v.get('problema',''))[:300]}. Seguí trabajando AHORA con herramientas, verificá con RESULTADOS REALES y recién ahí respondé con evidencia. Si no se puede, decilo honesto.\n"
                    max_steps = min(max_steps, 6); continue
        except Exception as _e:
            ev("juez", "error: %s" % _e)
     elif _ronda == 1 and juez is not None:
        try:
            _v2 = juez.evaluar(text, prompt[_p0:], reply, LAST_MODEL[0])
            if _v2:
                ev("juez", "ronda extra: " + ("OK" if _v2["ok"] else "sigue fallando"))
                JUEZ_LAST[0] = dict(_v2, ronda_extra=True)
                if _v2["ok"]: juez.aprender(redact(text), redact(reply), _v2, LAST_MODEL[0])
                _juez_ok = _v2["ok"]
        except Exception: pass
     break
    STEP[0] = ""
    ev("end", "terminado · herramientas: " + (", ".join(used) or "-"))
    keep = []
    for line in reply.splitlines():
        m = re.match(r"\s*\**RECORDAR:\**\s*(.+)", line)
        if m: mem_add(m.group(1)); used.append("recordar")
        else: keep.append(line)
    _final = "\n".join(keep).strip()
    try:
        if casos is not None and _juez_ok is None and _final and not _final.startswith(("Hice varios pasos", "No pude ejecutar", "\u26a0")):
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
    SRC[0] = (qs.get("src") or [""])[0] if (qs.get("src") or [""])[0] in ("ui", "telegram") else "remoto"
    os.makedirs(INBOX, exist_ok=True)
    fp = os.path.join(INBOX, time.strftime("%Y%m%d-%H%M%S-") + name)
    open(fp, "wb").write(data)
    mime = ctype.split(";")[0].strip() or "application/octet-stream"
    kind = mime.split("/")[0]
    if kind not in ("image", "audio", "video"): return {"reply": f"Guardado en {fp}, pero solo analizo imagen/audio/video.", "file": fp}
    import media as _m
    sysm = CLOUD_SYS + "\n\nMEMORIA:\n" + mem_text()[-3000:] + "\nRespondé natural y breve; no repitas la transcripción."
    r = _m.analizar(fp, note, sistema=sysm)
    out = None; err = r.get("error", ""); tr = r.get("transcripcion", "") or ""
    if r.get("ok"): LAST_MODEL[0] = r.get("modelo", "")
    ans_only = r.get("respuesta", "") if r.get("ok") else ""
    if ans_only and kind == "audio" and tr and tr not in ("(sin voz)", "."):
        # audio con voz = el usuario le habla a Waix: actuar sobre lo dicho, con el contexto de comprensión
        ans_only = cloud_chat(tr + (" " + note if note else "") + f"\n[Contexto del audio (no lo leas): {r.get('respuesta','')[:400]}]") or ans_only
        out = f"🎙️ Transcripción: {tr}\n\n" + ans_only
    else:
        out = ans_only or None
    if not out: return {"reply": f"Guardado en {fp}, pero no pude analizarlo ({err or 'sin respuesta'}).", "file": fp}
    hist_add("user", f"[adjunto {kind}: {name}] {note}".strip()); hist_add("waix", out)
    
    # Generar audio TTS si es audio para respuesta por voz directa (SOLO la respuesta, nunca la transcripción)
    audio_url = None
    try:
        tts_text = re.sub(r'[*_#`\[\]()]', '', ans_only).strip()[:400]
        if tts_text:
            sp_res = subprocess.run(["edge-tts", "--text", tts_text, "--voice", "es-MX-JorgeNeural", "--write-media", fp + ".mp3"], capture_output=True, timeout=40)
            if sp_res.returncode == 0:
                audio_url = "/files/" + os.path.basename(fp) + ".mp3"
    except Exception:
        pass
    return {"reply": out, "answer": ans_only, "transcripcion": tr, "tools": [kind, "ver_media", "nube:" + LAST_MODEL[0]], "file": fp, "audio_url": audio_url}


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
    def _cuentas_post(self, accion, body):
        import cuentas
        try:
            if accion == "iniciar":
                sitio = body.get("sitio", "")
                dry_run = body.get("dry_run", False)
                res = cuentas.iniciar(sitio, dry_run=dry_run)
                return self._json(200 if res.get("ok") else 400, res)
            elif accion == "copiar":
                sitio = body.get("sitio", "")
                res = cuentas.copiar_password(sitio)
                return self._json(200 if res.get("ok") else 400, res)
            elif accion == "confirmar":
                sitio = body.get("sitio", "")
                usuario = body.get("usuario", "")
                res = cuentas.confirmar(sitio, usuario)
                return self._json(200 if res.get("ok") else 400, res)
            else:
                return self._json(404, {"ok": False, "error": "Acción de cuentas desconocida"})
        except Exception as e:
            return self._json(400, {"ok": False, "error": str(e)})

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
        if self.path.startswith("/files/"):
            fn = os.path.basename(urllib.parse.unquote(self.path[7:].split("?")[0]))
            fp = os.path.join(INBOX, fn)
            if fn and os.path.isfile(fp):
                b = open(fp, "rb").read(); self.send_response(200)
                self.send_header("Content-Type", "audio/mpeg" if fn.endswith(".mp3") else "application/octet-stream")
                self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
            return self._json(404, {"error": "no existe"})
        if self.path.startswith("/creaciones/"):
            base = os.path.realpath(os.path.join(ROOT, "creaciones"))
            fp = os.path.realpath(os.path.join(base, urllib.parse.unquote(self.path[12:].split("?")[0])))
            if fp.startswith(base + os.sep) and os.path.isfile(fp):
                ct = {".png": "image/png", ".svg": "image/svg+xml", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".mid": "audio/midi", ".mp4": "video/mp4"}.get(os.path.splitext(fp)[1].lower(), "application/octet-stream")
                b = open(fp, "rb").read(); self.send_response(200)
                self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
            return self._json(404, {"error": "no existe"})
        if self.path.startswith("/api/cuentas/estado"):
            import cuentas
            data = {}
            if os.path.exists(cuentas.CUENTAS_JSON):
                try:
                    with open(cuentas.CUENTAS_JSON, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                except Exception:
                    data = {}
            return self._json(200, {"ok": True, "cuentas": data, "pasos": cuentas.SITIOS})

        if self.path.startswith("/api/device/"):
            acc = self.path.split("?")[0].rstrip("/").split("/")[-1]
            if acc not in ("info", "battery", "wifi", "location"): return self._json(405, {"error": "usar POST para " + acc})
            try: return self._json(200, {"ok": True, "accion": acc, "data": device_action(acc, {}, False)})
            except Exception as e: return self._json(500, {"error": str(e)[:200]})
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
        if self.path.startswith("/api/notify"):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            try:
                since = float(qs.get("since", [0])[0])
            except (ValueError, TypeError):
                since = 0.0
            notify_file = os.path.expanduser("~/.waix/notify.jsonl")
            items = []
            if os.path.exists(notify_file):
                try:
                    with open(notify_file, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if not line: continue
                            try:
                                obj = json.loads(line)
                                if obj.get("t", 0) > since:
                                    items.append(obj)
                            except Exception:
                                pass
                except Exception:
                    pass
            if len(items) > 20:
                items = items[-20:]
            return self._json(200, {"items": items, "now": time.time()})

        if self.path.startswith("/api/ntfy/status"):
            try: topic = json.load(open(os.path.expanduser("~/.waix/ntfy.json"))).get("topic", "")
            except Exception: topic = ""
            return self._json(200, {"topic": topic})
        if self.path.startswith("/api/telegram/status"):
            try: tcfg = json.load(open(os.path.expanduser("~/.waix/telegram.json")))
            except Exception: tcfg = {}
            return self._json(200, {"configurado": bool(tcfg.get("token")), "vinculado": bool(tcfg.get("chat_id")), "code": tcfg.get("code", "") if not tcfg.get("chat_id") else ""})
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
        if self.path.startswith("/api/device/"):
            acc = self.path.split("?")[0].rstrip("/").split("/")[-1]
            if acc not in ("torch", "vibrate"): return self._json(400, {"error": "POST solo torch|vibrate"})
            try: return self._json(200, {"ok": True, "accion": acc, "data": device_action(acc, body, True)})
            except Exception as e: return self._json(500, {"error": str(e)[:200]})
        if self.path.startswith("/api/cuentas/"):
            return self._cuentas_post(self.path.split("/")[-1], body)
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
        if self.path.startswith("/api/ntfy/activar"):
            import secrets as _sec
            nf = os.path.expanduser("~/.waix/ntfy.json")
            try: topic = json.load(open(nf)).get("topic")
            except Exception: topic = None
            topic = topic or ("waix-" + _sec.token_urlsafe(18).replace("_", "x").replace("-", "y"))
            with open(nf, "w") as f: json.dump({"topic": topic}, f)
            os.chmod(nf, 0o600)
            return self._json(200, {"ok": True, "topic": topic})
        if self.path.startswith("/api/telegram/token"):
            tok = re.sub(r"[^A-Za-z0-9:_-]", "", body.get("token") or "")
            if not re.fullmatch(r"\d+:[A-Za-z0-9_-]{30,}", tok):
                return self._json(400, {"ok": False, "detalle": "token vacío o inválido"})
            tf = os.path.expanduser("~/.waix/telegram.json")
            with open(tf + ".tmp", "w") as f: json.dump({"token": tok}, f)
            os.chmod(tf + ".tmp", 0o600); os.replace(tf + ".tmp", tf)
            tg = os.path.expanduser("~/waix/bin/telegram.py")
            code = subprocess.run(["python", tg, "--nuevo-codigo"], capture_output=True, text=True, timeout=20).stdout.strip()
            d = subprocess.run(["python", tg, "--dry-run"], capture_output=True, text=True, timeout=30).stdout.strip()
            ok = d.startswith("OK")
            return self._json(200, {"ok": ok, "bot": d.split()[1] if ok else "", "code": code, "detalle": d.splitlines()[0] if d else ""})
        if self.path.startswith("/api/chat") or self.path.startswith("/api/agent"):
            if (body.get('text') or body.get('q') or body.get('message') or '').strip().lower() == 'listo':
                pending = os.path.expanduser('~/waix/work/captcha.pending')
                if os.path.exists(pending):
                    try:
                        os.remove(pending)
                    except Exception:
                        pass
                    return self._json(200, {'reply': 'Gracias, sigo con la página.'})
            text = (body.get("text") or body.get("q") or body.get("message") or "").strip()
            if not text:
                return self._json(400, {"error": "text required"})
            if text.lower().startswith("/entrenar reposo"):
                _a = (text.split() + ["estado"])[2].lower()
                _a = _a if _a in ("on", "off", "estado") else "estado"
                _o = subprocess.run(["python", os.path.expanduser("~/waix/bin/reposo.py"), _a], capture_output=True, text=True, timeout=40).stdout.strip()
                return self._json(200, {"reply": {"on": "😴 Entrenamiento en reposo ACTIVADO.", "off": "😴 Entrenamiento en reposo DESACTIVADO."}.get(_a, _o or "sin datos"), "tools": ["entrenar"]})
            if text.split()[0].lower() == "/entrenar":
                _n = (text.split() + ["3"])[1]
                _n = _n if _n.isdigit() else "3"
                subprocess.Popen(["python", os.path.expanduser("~/waix/bin/entrenar.py"), "--forzar", "--n", _n, "--enviar-ya"], start_new_session=True, stdout=open(os.path.expanduser("~/waix/work/entrenar.log"), "a"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
                return self._json(200, {"reply": f"🏋️ Entrenamiento lanzado ({_n} ejercicios en ~/waix/sandbox). Al terminar te mando el resumen por Telegram.", "tools": ["entrenar"]})
            force = body.get("mode")  # search|code|auto
            if force == "search" and not wants_search(text):
                text = "Buscá en internet: " + text
            if force == "code" and not wants_code(text):
                text = "Programá en python: " + text
            with _CL: QUEUED[0] += 1
            try:
                with AGENT_LOCK:  # cola FIFO-ish: un trabajo por vez, nunca se descarta
                    with _CL: QUEUED[0] -= 1
                    SRC[0] = body.get("src") if body.get("src") in ("ui", "telegram", "entrenamiento") else "remoto"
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
            try:
                if JUEZ_LAST[0]: res["juez"] = JUEZ_LAST[0]
            except Exception: pass
            try:
                if body.get("src") == "entrenamiento": raise RuntimeError("silencioso")
                import sys
                sys.path.insert(0, os.path.expanduser('~/waix/bin'))
                from notify import notificar
                notificar(res.get('reply', '')[:300], 'respuesta')
            except Exception:
                pass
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


def _get_events(self):
    try:
        since = int(self.headers.get("Since", 0) or self.path.split("since=")[-1].split("&")[0] if "since=" in self.path else 0)
    except Exception:
        since = 0
    evs = ev_since(since)
    try:
        bg = leer_bg(desde=since)
    except Exception:
        bg = []
    all_events = evs + bg
    all_events.sort(key=lambda x: x.get("ts", 0))
    self.send_response(200)
    self.send_header("Content-Type", "application/json")
    self.end_headers()
    self.wfile.write(json.dumps(all_events, ensure_ascii=False).encode())
