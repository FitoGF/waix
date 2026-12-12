#!/usr/bin/env python3
"""Waix · colmena por chat web (09/12, OK FitoGF). Respaldo cuando fallan las APIs gratis.
Usa Chromium visible dentro de una pantalla virtual (Xvnc). Si aparece captcha o login,
abre esa pantalla en primer plano en el teléfono (noVNC en el navegador de Android) y espera.
Perfil persistente: ~/.waix/chat_web_perfil. Uso: colmena_web.py 'pregunta' [--json]"""
import json, os, re, subprocess, sys, time, signal
HOME = os.path.expanduser("~")
PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
PERFIL = f"{HOME}/.waix/chat_web_perfil"
NOVNC = f"{HOME}/waix/opt/noVNC"
WORK = f"{HOME}/waix/work"
DISP, VNCPORT, WSPORT = ":7", 5907, 6087
URL_CHAT = os.environ.get("WAIX_CHAT_URL", "https://duck.ai/")
VER_URL = f"http://127.0.0.1:{WSPORT}/vnc.html?autoconnect=1&resize=scale&reconnect=1"
ESPERA_HUMANO = int(os.environ.get("WAIX_CHAT_ESPERA", "600"))  # 09/12: 10 minutos
SYS = "Responde en español neutro, sin voseo, claro y conciso (máx. 150 palabras)."
CAPTCHA_RE = re.compile(r"captcha|verify you are (a )?human|verifica que eres|unusual traffic|are you a robot|"
                        r"challenge-platform|cf-turnstile|soy humano|anomal|bots use|complete the following challenge|"
                        r"select all squares|made by a human", re.I)
LOGIN_RE = re.compile(r"\b(sign in|log in|iniciar sesi[oó]n|inicia sesi[oó]n)\b", re.I)
sys.path.insert(0, f"{HOME}/waix/bin")

def log(*a): print("[chat_web]", *a, file=sys.stderr, flush=True)

def _alive(pid):
    try: os.kill(pid, 0); return True
    except Exception: return False

def _matar(p):
    if p and p.poll() is None:
        try: p.terminate(); p.wait(8)
        except Exception:
            try: p.kill()
            except Exception: pass

def parar_llm():
    """Apaga llama-server por PID exacto (como ram.sh liberar). Devuelve True si estaba encendido."""
    try:
        import local_llm as L
        pid = L._pid_llm()
    except Exception:
        pid = None
    if not pid: return False
    open(f"{WORK}/llm.paused", "w").close()
    os.kill(pid, signal.SIGTERM)
    for _ in range(40):
        time.sleep(0.25)
        if not _alive(pid): break
    else:
        try: os.kill(pid, signal.SIGKILL)
        except Exception: pass
    log("modelo local apagado, PID", pid)
    return True

def subir_llm():
    try: os.remove(f"{WORK}/llm.paused")
    except Exception: pass
    subprocess.run(["taskset", "-c", "0-6", "python", f"{HOME}/waix/bin/local_llm.py", "--subir"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=240)
    log("modelo local encendido de nuevo")

def iniciar_pantalla():
    """Xvnc :7 con -BlacklistThreshold 1000. Si ya está encendido (p. ej. botón «Pantalla»),
    lo reutiliza y devuelve None para no apagarlo al terminar. (09/12)"""
    import pantalla_control as PC
    ya = PC.vivo(VNCPORT)
    if ya or PC.usuario_encendida():
        return None if PC.asegurar_xvnc() else None
    for f in (f"/tmp/.X7-lock", f"{PREFIX}/tmp/.X7-lock"):
        if os.path.exists(f):
            try:
                pid = int(open(f).read().strip())
                if not _alive(pid): os.remove(f)
            except Exception: pass
    p = subprocess.Popen(["taskset", "-c", "0-6", "Xvnc", DISP, "-geometry", "720x1280", "-depth", "24",
                          "-SecurityTypes", "None", "-localhost", "-rfbport", str(VNCPORT), "-AlwaysShared",
                          "-BlacklistThreshold", "1000"],
                         stdout=subprocess.DEVNULL, stderr=open(f"{WORK}/chat_web_xvnc.log", "w"))
    time.sleep(2)
    return p

def iniciar_driver():
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    os.makedirs(PERFIL, exist_ok=True)
    o = Options()
    o.binary_location = f"{PREFIX}/bin/chromium-browser"
    for a in ("--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", f"--user-data-dir={PERFIL}",
              "--window-size=720,1280", "--window-position=0,0", "--no-first-run", "--lang=es-ES",
              "--disable-blink-features=AutomationControlled", "--disable-extensions",
              "--single-process", "--js-flags=--max-old-space-size=256"):
        o.add_argument(a)
    o.add_experimental_option("excludeSwitches", ["enable-automation"])
    o.add_experimental_option("useAutomationExtension", False)
    os.environ["DISPLAY"] = DISP
    d = webdriver.Chrome(service=Service(f"{PREFIX}/bin/chromedriver"), options=o)
    d.set_page_load_timeout(90)
    return d

def _texto(d):
    try: return d.execute_script("return document.body ? document.body.innerText : ''") or ""
    except Exception: return ""

def _caja(d):
    from selenium.webdriver.common.by import By
    for sel in ("textarea", "div[contenteditable='true']"):
        for e in d.find_elements(By.CSS_SELECTOR, sel):
            try:
                if e.is_displayed() and e.is_enabled(): return e
            except Exception: pass
    return None

def bloqueo(d):
    """'captcha', 'login' o None."""
    try:
        src = d.page_source[:400000]
        frames = " ".join((f.get_attribute("src") or "") for f in d.find_elements("css selector", "iframe"))
    except Exception:
        return None
    if CAPTCHA_RE.search(frames) or CAPTCHA_RE.search(d.title or "") or re.search(r"hcaptcha|recaptcha|turnstile", frames, re.I):
        return "captcha"
    txt = _texto(d)
    if CAPTCHA_RE.search(txt[-3000:]) or CAPTCHA_RE.search(txt[:3000]): return "captcha"
    if _reto_visible(d): return "captcha"
    if _caja(d) is None and LOGIN_RE.search(txt[:3000]): return "login"
    return None

def _reto_visible(d):
    """11/12: el reto puede estar en un iframe o diálogo; mira iframes visibles y diálogos visibles."""
    try:
        return bool(d.execute_script("""
          const re = /bots use|select all squares|made by a human|captcha|challenge|verify you are|hcaptcha|recaptcha|turnstile/i;
          const vis = e => { const r = e.getBoundingClientRect(); const st = getComputedStyle(e);
                             return r.width > 40 && r.height > 40 && st.visibility !== 'hidden' && st.display !== 'none'; };
          for (const f of document.querySelectorAll('iframe')) {
            if (!vis(f)) continue;
            const s = (f.src || '') + ' ' + (f.title || '') + ' ' + (f.name || '');
            if (re.test(s)) return true;
            try { if (f.contentDocument && re.test(f.contentDocument.body ? f.contentDocument.body.innerText : '')) return true; } catch (e) {}
          }
          for (const g of document.querySelectorAll('[role=dialog], dialog[open], [aria-modal=true]')) {
            if (vis(g) && re.test(g.innerText || '')) return true;
          }
          return false;"""))
    except Exception:
        return False

def _respuesta_lista(d):
    """True si ya hay una respuesta del chat posterior a la pregunta (no solo 'Generating response')."""
    try:
        t = _texto(d)
        return ("Duck.ai said" in t) and ("Generating response" not in t) and not CAPTCHA_RE.search(t)
    except Exception:
        return False

ESTADO = f"{WORK}/chat_web_estado.json"

def _puerto_abierto(puerto):
    import socket
    try:
        c = socket.create_connection(("127.0.0.1", puerto), 1.5); c.close(); return True
    except Exception: return False

def asegurar_puerta():
    """La puerta fija (pantalla_web.py) en 127.0.0.1:6087: se arranca si no está y se deja corriendo."""
    if _puerto_abierto(WSPORT): return True
    subprocess.Popen(["taskset", "-c", "0-6", "python", f"{HOME}/waix/bin/pantalla_web.py"],
                     stdout=open(f"{WORK}/pantalla_web.log", "a"), stderr=subprocess.STDOUT,
                     stdin=subprocess.DEVNULL, start_new_session=True)
    for _ in range(20):
        time.sleep(0.5)
        if _puerto_abierto(WSPORT): return True
    return False

def _estado(activo, resuelto=False, vence=None, tipo=""):
    try:
        json.dump({"activo": activo, "resuelto": resuelto, "vence": vence or 0, "tipo": tipo,
                   "ts": int(time.time())}, open(ESTADO, "w"))
    except Exception: pass

def pedir_ayuda(d, tipo):
    """Muestra la pantalla del Chromium en primer plano y espera a FitoGF (máx. ESPERA_HUMANO s)."""
    try:
        d.save_screenshot(f"{WORK}/chat_web_bloqueo.png")
        open(f"{WORK}/chat_web_bloqueo.txt", "w").write(f"{tipo}\n{d.current_url}\n{d.title}\n" + _texto(d)[:4000])
    except Exception: pass
    puerta = asegurar_puerta()
    _estado(True, vence=time.time() + ESPERA_HUMANO, tipo=tipo)   # la página queda activa ANTES del aviso
    time.sleep(1)
    msg = ("🧩 Waix necesita que resuelva un captcha" if tipo == "captcha"
           else "🔑 Waix necesita que inicie sesión una vez en el chat") + f". Tiene {ESPERA_HUMANO // 60} minutos. Toque para abrir la pantalla."
    try:
        from notify import notificar
        notificar(msg, "ayuda", VER_URL)
    except Exception as e: log("aviso falló:", e)
    try:
        subprocess.run(["termux-open-url", VER_URL], timeout=15)
    except Exception as e: log("no se pudo abrir en primer plano:", e)
    try:
        json.dump({"url": VER_URL, "tipo": tipo, "ts": int(time.time()), "puerta": puerta}, open(f"{WORK}/chat_web.pending", "w"))
    except Exception: pass
    log(f"esperando a FitoGF ({tipo}) en {VER_URL} (puerta {'ok' if puerta else 'NO responde'})")
    ok = False; t0 = time.time(); seguidos = 0
    while time.time() - t0 < ESPERA_HUMANO:
        time.sleep(5)
        # 11/12: antes bastaba «sin bloqueo y hay caja de texto», pero la caja «Reply...» sigue visible
        # detrás del reto → falso «resuelto». Ahora exige además que haya respuesta y 2 lecturas seguidas.
        if bloqueo(d) is None and _caja(d) is not None and (tipo != "captcha" or _respuesta_lista(d)):
            seguidos += 1
            if seguidos >= 2: ok = True; break
        else:
            seguidos = 0
    _estado(False, resuelto=ok, tipo=tipo)   # la puerta sigue viva: muestra «Ya no hace falta»
    try: os.remove(f"{WORK}/chat_web.pending")
    except Exception: pass
    log("resuelto" if ok else "tiempo agotado")
    return ok

def aceptar_bienvenida(d):
    """duck.ai muestra pantallas de bienvenida/términos: pulsa los botones obvios."""
    pat = re.compile(r"^(get started|empezar|comenzar|agree and continue|i agree|accept|aceptar|acepto|continue|continuar|next|siguiente|got it|entendido|ok)$", re.I)
    alguno = False
    for _ in range(4):
        hit = False
        for b in d.find_elements("css selector", "button, [role=button]"):
            try:
                t = (b.text or "").strip()
                if t and pat.match(t) and b.is_displayed():
                    b.click(); hit = alguno = True; time.sleep(1.5); break
            except Exception: pass
        if not hit: break
    return alguno

def enviar(d, q):
    from selenium.webdriver.common.keys import Keys
    caja = _caja(d)
    if caja is None: return False
    caja.click()
    lineas = q.split("\n")
    for i, l in enumerate(lineas):
        caja.send_keys(l)
        if i < len(lineas) - 1: caja.send_keys(Keys.SHIFT, Keys.ENTER)
    time.sleep(0.5); caja.send_keys(Keys.ENTER)
    return True

def preguntar(d, q, espera_max=150):
    from selenium.webdriver.common.keys import Keys
    d.get(URL_CHAT); time.sleep(6)
    aceptar_bienvenida(d)
    b = bloqueo(d)
    if b and not pedir_ayuda(d, b): raise RuntimeError(f"{b} sin resolver")
    aceptar_bienvenida(d)
    caja = _caja(d)
    if caja is None:
        b = bloqueo(d) or "captcha"
        if not pedir_ayuda(d, b): raise RuntimeError("no aparece la caja de texto")
        caja = _caja(d)
    antes = _texto(d)
    enviar(d, q)
    t0 = time.time(); ult = ""; estable = 0
    while time.time() - t0 < espera_max:
        time.sleep(2)
        b = bloqueo(d)
        if b == "captcha":
            if not pedir_ayuda(d, b): raise RuntimeError("captcha sin resolver")
        if aceptar_bienvenida(d):  # aviso de términos que aparece al enviar la 1.ª vez
            time.sleep(2)
            if q.split("\n")[0][:40] not in _texto(d):
                antes = _texto(d); enviar(d, q)
            ult = ""; estable = 0; continue
        txt = _texto(d)
        if "clicking 'Continue'" in txt:
            ult = txt; estable = 0; continue
        if txt != antes and txt == ult and len(txt) > len(antes) + 20:
            estable += 1
            if estable >= 3: break
        else:
            estable = 0
        ult = txt
    return extraer(antes, ult, q)

def extraer(antes, despues, q):
    k = despues.rfind(q.split("\n")[0][:60])
    r = despues[k + len(q.split("\n")[0][:60]):] if k >= 0 else despues[len(antes):]
    if k >= 0 and len(q.split("\n")) > 1:
        k2 = r.find(q.split("\n")[-1][-40:])
        if k2 >= 0: r = r[k2 + len(q.split("\n")[-1][-40:]):]
    # 11/12: quedarse solo con lo que dijo Duck.ai en su última respuesta
    if "Duck.ai said" in r:
        r = r.rsplit("Duck.ai said", 1)[1]
    m = re.search(r"(?im)^\s*(2nd Opinion|Jump to latest response|All chats are private|Delete chat|Reply\.\.\.)\s*$", r)
    if m: r = r[:m.start()]
    basura = re.compile(r"^(2nd opinion|jump to latest response|all chats are private.*|delete chat|ctrl \+ .*|"
                        r"reply\.\.\.|you said|duck\.ai said|generating response|new|privacy protected.*|"
                        r"copy|copiar|regenerate|regenerar|share|compartir|new chat|nuevo chat|"
                        r"gpt-.*|claude.*|llama.*|mistral.*|o\d.*mini|send|enviar|ask privately|"
                        r"duck\.ai.*|\d+ ?/ ?\d+|stop|detener|ai can make mistakes.*|la ia puede cometer.*)$", re.I)
    out = [l for l in (x.strip() for x in r.split("\n")) if l and not basura.match(l)]
    return "\n".join(out).strip()

def consultar(q, sistema=SYS):
    """API para colmena.py. Devuelve dict(ok, text, ms)."""
    t = time.time(); llm = False; xv = d = None
    prompt = f"{sistema}\n\n{q}" if sistema else q
    try:
        llm = parar_llm()
        try:
            import pantalla_control as PC
            PC.asegurar_puerta()   # la puerta 6087 siempre antes de cualquier aviso
        except Exception as e: log("puerta:", e)
        xv = iniciar_pantalla()
        d = iniciar_driver()
        txt = preguntar(d, prompt)
        ok = bool(txt) and not CAPTCHA_RE.search(txt) and "Generating response" not in txt
    except Exception as e:
        txt, ok = f"(error: {str(e)[:200]})", False
    finally:
        if d:
            try: d.quit()
            except Exception: pass
        try:
            import pantalla_control as PC
            if xv is not None and not PC.usuario_encendida(): _matar(xv)
        except Exception:
            _matar(xv)
        if llm: subir_llm()
    return {"ia": "ChatWeb", "model": URL_CHAT, "text": txt or "(vacío)", "ok": ok, "ms": int((time.time() - t) * 1000)}

if __name__ == "__main__":
    a = sys.argv[1:]; js = "--json" in a; a = [x for x in a if x != "--json"]
    q = " ".join(a).strip() or sys.stdin.read().strip()
    if not q: sys.exit("uso: colmena_web.py 'pregunta' [--json]")
    r = consultar(q)
    try:
        with open(f"{WORK}/chat_web_ultima.json", "w", encoding="utf-8") as f: json.dump(r, f, ensure_ascii=False)
    except Exception: pass
    print(json.dumps(r, ensure_ascii=False, indent=1) if js else r["text"])
    sys.exit(0 if r["ok"] else 1)
