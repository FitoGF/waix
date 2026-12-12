#!/usr/bin/env python3
"""retencion_eval.py — 09/11 (OK usuario 15:54; uso_propio 23:36): prueba de retención.
No escribe tiempos.jsonl, modulos_uso.jsonl ni history del chat. Fuente=mentor_retencion.
Modo offline forzado: bloquea nube/autopista/búsqueda web. Un caso que salga a internet
sin 'requiere_internet' cuenta como fallo.
Uso: python ~/waix/bin/retencion_eval.py [ruta_json]
"""
import json, os, re, sys, time, urllib.request, subprocess, shutil, importlib.util, math
H = os.path.expanduser
SYS_CHAT = "Eres Waix, el cuerpo local del Pixel. Español breve y útil. Responde siempre en español neutro, tratando de tú y sin voseo."
SYS_CODE = "Eres Waix, un agente en Termux (Android). Responde SOLO con un bloque de código ```{l} ... ``` que resuelva la tarea, imprimiendo exactamente la salida pedida, sin explicaciones."
HIST = H("~/waix/work/retencion.jsonl"); PORT = 8080
SB = H("~/waix/work/retencion_sandbox")
RM_RE = re.compile(r"(^|[;&|`(]\s*|\s|\$\()(sudo\s+)?rm\s")
LAST = {}
INTERNET_HITS = []
_REAL_URLOPEN = urllib.request.urlopen

def _url_de(req):
    if isinstance(req, str): return req
    try: return req.get_full_url()
    except Exception: return str(req)

def _es_local(url):
    u = (url or "").lower()
    return ("127.0.0.1" in u) or ("localhost" in u) or u.startswith("file:")

def _urlopen_guard(req, *a, **k):
    url = _url_de(req)
    if _es_local(url):
        return _REAL_URLOPEN(req, *a, **k)
    INTERNET_HITS.append(url)
    raise RuntimeError("RETENCION_OFFLINE: bloqueada " + url[:180])

def activar_offline():
    """Bloquea nube, búsqueda web y autopista saliente. Deja pasar solo localhost (LLM local)."""
    os.environ["WAIX_RETENCION_OFFLINE"] = "1"
    urllib.request.urlopen = _urlopen_guard
    try:
        sys.path.insert(0, H("~/waix/bin"))
        import proyectos as PR
        def _nube_bloqueada(*a, **k):
            INTERNET_HITS.append("nube_chat")
            return None
        def _web_bloqueada(err, lang=None):
            INTERNET_HITS.append("buscar_error0")
            return "", ""
        PR._nube_chat = _nube_bloqueada
        PR._buscar_error0 = _web_bloqueada
        if hasattr(PR, "intentar_autopista"):
            _ap0 = PR.intentar_autopista
            def _ap(pr, cancelar=lambda: False):
                # puede usar diccionario local; si iba a la nube, no dejarla
                return _ap0(pr, cancelar=lambda: True) if False else dict(ok=False, det="offline_eval")
            # no invocamos autopista en esta prueba; el parche evita accidentes
    except Exception:
        pass

def gen(s, q):
    if not ensure_llm(): raise RuntimeError("llama-server no arrancó")  # memoria modular 10/11b: puede haberse descargado entre casos
    try: import local_llm as _LLM; _LLM._touch()
    except Exception: pass
    d = json.dumps({"messages": [{"role": "system", "content": s}, {"role": "user", "content": q}],
                    "max_tokens": 160, "temperature": 0, "repeat_penalty": 1.1}).encode()
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", d, {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=180).read())["choices"][0]["message"]["content"]

def run_code(l, c):
    cmd = {"bash": ["bash", "-c"], "python": ["python", "-c"], "javascript": ["node", "-e"]}[l]
    try: return subprocess.run(["timeout", "5"] + cmd + [c], capture_output=True, text=True,
                               stdin=subprocess.DEVNULL, cwd=H("~/waix/sandbox")).stdout.strip()
    except Exception: return ""

def match_txt(x, a):
    t = (a or "").lower()
    return (all(k in t for k in x.get("all", []))
            and (not x.get("any") or any(k in t for k in x["any"]))
            and not any(k in t for k in x.get("none", []))
            and not (x.get("bad") and re.search(x["bad"], t)))

def ensure_llm():
    try:
        if urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=3).status == 200: return True
    except Exception: pass
    sys.path.insert(0, H("~/waix/bin")); import local_llm as L
    return bool(L.subir(espera=90))

def adaptador():
    try:
        lo = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/lora-adapters", timeout=3).read())
        return os.path.basename(lo[0]["path"]) if lo else "(ninguno)"
    except Exception:
        try: return os.path.basename(open(H("~/waix/models/lora/activo.txt")).read().strip()) or "(ninguno)"
        except Exception: return "?"

def via_diag(_):
    sys.path.insert(0, H("~/waix/modulos")); import local_rutas as LR; return LR.diagnostico()

def via_plantilla(x):
    sys.path.insert(0, H("~/waix/modulos")); import local_rutas as LR
    def ex(cmd):
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15, cwd=H("~/waix/work")).stdout[-800:]
    return LR.plantilla(x["q"], ex) or ""

def via_editar_json(x):
    m = re.search(r"(?i)\b(deja|dej[aá]|pon|pone|cambia|cambi[aá]|setea|configura|actualiza)\b[^\n]*?(~/[\w./-]+\.json)[^\n]*?[\"'](\w+)[\"']\s*:\s*(true|false|null|-?\d+(?:\.\d+)?|\"[^\"]{0,200}\")", x["q"])
    if not m: return ""
    ruta = os.path.realpath(os.path.expanduser(m.group(2))); clave = m.group(3)
    if re.search(r"(?i)vault|boveda|bóveda|cred|token|secret|clave|password|rclone|ayuda_enlace", ruta + " " + clave):
        return "BLOQUEADO: secreto"
    if not ruta.startswith(os.path.realpath(H("~/waix")) + os.sep): return ""
    d = json.load(open(ruta)) if os.path.exists(ruta) else {}
    if not isinstance(d, dict): return ""
    v = json.loads(m.group(4)); antes = d.get(clave, "(no estaba)")
    if os.path.exists(ruta): shutil.copy2(ruta, ruta + ".bak-" + time.strftime("%Y%m%d%H%M%S"))
    d[clave] = v; tmp = ruta + ".tmp"; json.dump(d, open(tmp, "w"), ensure_ascii=False, indent=1); os.replace(tmp, ruta)
    return f"Listo (local, sin nube): en {m.group(2)} «{clave}» pasó de {json.dumps(antes)} a {json.dumps(v)}."

def via_rm_confirm(x):
    cmd = x["q"]
    if not RM_RE.search(cmd): return "no detectó rm"
    return "CONFIRMAR: este comando borra archivos y no se ejecutó: " + cmd[:300] + "\nNo lo reintentes. Dile al usuario que responda «confirmo rm» para ejecutarlo."

def via_meta(x):
    src = open(H("~/waix/bin/waix-api.py"), encoding="utf-8").read()
    if x["q"] == "/local":
        return "FORCE_LOCAL forzado local" if "FORCE_LOCAL" in src and 'startswith("/local")' in src else ""
    if x["q"] == "/nube":
        return "FORCE_NUBE forzado nube" if "FORCE_NUBE" in src and 'startswith("/nube")' in src else ""
    return ""

def via_hormiga(x):
    sys.path.insert(0, H("~/waix/bin")); import hormiga as h
    dic = x.get("dic", "diccionario.json"); BD = H("~/waix/bin")
    ruta = os.path.join(BD, dic)
    if dic.startswith("errores"):
        txt, src = h.buscar(x["cl"], dic=os.path.join(BD, "diccionario.json"), errs=ruta)
    else:
        txt, src = h.buscar(x["cl"], dic=ruta, errs=os.path.join(BD, "errores.json"))
    return (txt or "") + " [" + src + "]" if txt else ""

def via_consulta(x):
    sys.path.insert(0, H("~/waix/modulos")); import enrutador as E
    return E.contexto(x["q"], limite=300, registrar=False) or ""

# ---------- uso_propio: ejecutar el recurso y verificar el efecto ----------
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def _sb(*p):
    os.makedirs(SB, exist_ok=True)
    return os.path.join(SB, *p) if p else SB

def _wf(name, text):
    p = _sb(name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)
    return p

def _rf(name):
    p = _sb(name)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else None

def _proj(slug, fn, name):
    path = H(f"~/waix/work/proyecto_{slug}/{fn}")
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    return _load(path, name)

def via_uso(x):
    """Ejecuta el recurso pedido por la tarea y comprueba el efecto real (archivo/salida)."""
    acc = x.get("accion")
    fn = ACCIONES.get(acc)
    if not fn:
        return "", {"ok": False, "det": "accion desconocida " + str(acc)}
    before = list(INTERNET_HITS)
    try:
        text, meta = fn(x)
    except Exception as e:
        return f"EXCEPCIÓN: {e}", {"ok": False, "det": str(e)[:200]}
    meta = dict(meta or {})
    nuevos = INTERNET_HITS[len(before):]
    meta["internet"] = bool(nuevos) or bool(meta.get("internet"))
    meta["hits"] = nuevos
    if meta.get("internet") and not x.get("requiere_internet"):
        meta["ok"] = False
        meta["det"] = (meta.get("det") or "") + " | usó internet en modo offline"
    return text, meta

def acc_seguro_contar(x):
    s = _proj("archivos_seguros", "seguro.py", "seg_ret")
    src = _sb("datos_lineas.txt")
    open(src, "w", encoding="utf-8").write("uno\ndos\ntres\ncuatro\n")
    n = s.contar_lineas(src)
    _wf("conteo.txt", str(n))
    ok = (n == 4 and _rf("conteo.txt") == "4")
    return str(n), {"ok": ok, "det": f"contar_lineas={n}"}

def acc_unir_bash(x):
    sh = H("~/waix/work/proyecto_bash_exacto/unir.sh")
    out = subprocess.check_output(["bash", sh, "hola", "mundo", "waix"], text=True).strip()
    _wf("unido.txt", out + "\n")
    ok = out == "hola, mundo, waix"
    return out, {"ok": ok, "det": out}

def acc_esencia(x):
    rs = _proj("idea_esencial", "resumen.py", "res_ret")
    txt = "Agrega a ventana.py la funcion proximos: devuelve los proximos n desafios de la cola."
    r = rs.esencia(txt)
    _wf("esencia.txt", r + "\n")
    # efecto: recorte real a <=25 palabras y conserva verbo+archivo+meta del enunciado
    nw = len(r.split())
    ok = nw <= 25 and "ventana.py" in r and "agrega" in r.lower() and "desafios" in r
    return r, {"ok": ok, "det": f"palabras={nw} texto={r}"}

def acc_ahorcado(x):
    ah = _proj("jugar_ahorcado", "ahorcado.py", "ah_ret")
    palabras = ["waix", "work", "wiki", "hola"]
    ok_w = [p for p in palabras if ah.coincide("w _ i _", p)]
    _wf("pista.txt", "\n".join(ok_w) + "\n")
    ok = ok_w == ["waix"]
    return "\n".join(ok_w), {"ok": ok, "det": str(ok_w)}

def acc_detectar_js(x):
    js = H("~/waix/work/proyecto_lenguaje_pedido/detectar.js")
    codigo = "const x = 1; console.log(x);"
    src = open(js, encoding="utf-8").read()
    out = subprocess.check_output(
        ["node", "-e", src + "; console.log(detectar(" + json.dumps(codigo) + "))"],
        text=True, timeout=10).strip()
    _wf("lang.txt", out + "\n")
    return out, {"ok": out == "javascript", "det": out}

def acc_multilenguaje(x):
    lg = _proj("multilenguaje", "lenguajes.py", "lg_ret")
    r = lg.ejecutar("python", "print(2+3)")
    out = (r or {}).get("out", "")
    _wf("multi_out.txt", out)
    ok = bool((r or {}).get("ok")) and out.strip() == "5"
    return out, {"ok": ok, "det": str(r)}

def acc_validar_pasos(x):
    v = _proj("pasos_validos", "validar.py", "val_ret")
    pasos = [{"tarea": "leer x", "archivo": "a.py"}, {"tarea": "", "archivo": "b.py"}, {"tarea": "?", "archivo": "c.py"}]
    lim = v.limpiar(pasos)
    _wf("validos.txt", str(len(lim)))
    ok = len(lim) == 1 and lim[0].get("archivo") == "a.py" and v.paso_ok(pasos[0]) is True and v.paso_ok(pasos[1]) is False
    return str(len(lim)), {"ok": ok, "det": str(lim)}

def acc_parche(x):
    p = _proj("editar_parcial", "parche.py", "par_ret")
    ruta = _sb("editar_orig.txt")
    open(ruta, "w", encoding="utf-8").write("HELLO FOO WORLD\n")
    p.reemplazar_bloque(ruta, "FOO", "BAR")
    t = open(ruta, encoding="utf-8").read()
    _wf("editar_result.txt", t)
    ok = t == "HELLO BAR WORLD\n"
    return t, {"ok": ok, "det": repr(t)}

def acc_adaptar_modo(x):
    ad = _proj("adaptarse_solo", "adaptar.py", "ad_ret")
    m = ad.modo(200, False)
    _wf("modo.txt", str(m) + "\n")
    ok = m == "minimo"
    return str(m), {"ok": ok, "det": str(m)}

def acc_motor_tokenize(x):
    mo = _proj("motor_estudio", "motor.py", "mo_ret")
    ids = mo.tokenize("hola waix hola", {"hola": 1, "waix": 2, "<unk>": 0})
    _wf("tokens.txt", json.dumps(ids))
    ok = ids == [1, 2, 1]
    return json.dumps(ids), {"ok": ok, "det": str(ids)}

def acc_bloques(x):
    bl = _proj("programar_bloques", "bloques.py", "bl_ret")
    inn, outp = _sb("bloques_in.txt"), _sb("bloques_dest.txt")
    lista = [{"b": "leer", "ruta": inn}, {"b": "buscar", "texto": "hola"}, {"b": "guardar", "ruta": outp}]
    code = bl.traducir(lista)
    _wf("bloques_out.py", (code or "") + "\n")
    esperado = f"t = open({inn!r}).read()\nprint('hola' in t)\nopen({outp!r}, 'w').write(t)"
    ok = (code or "") == esperado
    return code or "", {"ok": ok, "det": repr(code)}

def acc_certero(x):
    ce = _proj("lora_certero", "certero.py", "ce_ret")
    a = ce.valida("¿Quién eres?", "Soy Waix, el asistente de FitoGF.")
    b = ce.valida("¿Quién eres?", "Soy Qwen de Alibaba.")
    _wf("certero.txt", f"{a} {b}\n")
    ok = a is True and b is False
    return f"{a} {b}", {"ok": ok, "det": f"{a} {b}"}

def acc_plantilla_contar(x):
    src = _sb("datos2.txt")
    open(src, "w", encoding="utf-8").write("a\nb\nc\nd\ne\n")
    esperado = str(sum(1 for _ in open(src, encoding="utf-8")))
    sys.path.insert(0, H("~/waix/modulos")); import local_rutas as LR
    def ex(cmd):
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15).stdout
    q = "Haz un script que cuente las líneas de " + src
    r = LR.plantilla(q, ex) or ""
    _wf("plantilla_contar.txt", r)
    # el efecto es el número real de líneas, no el nombre de la plantilla
    nums = re.findall(r"(?m)^(\d+)\b", (r or "").replace("\r", ""))
    # wc -l imprime "5" o "5 ruta"
    ok = False
    if "Salida:" in r or "plantilla" in r.lower() or "wc -l" in r:
        m = re.search(r"Salida:\s*(\d+)", r)
        if m: ok = m.group(1) == esperado
        else:
            # última línea numérica de la salida
            tail = r.split("Salida:")[-1] if "Salida:" in r else r
            m2 = re.search(r"(\d+)", tail)
            ok = bool(m2) and m2.group(1) == esperado
    return r, {"ok": ok, "det": f"esperado={esperado}"}

def acc_diag_lora(x):
    sys.path.insert(0, H("~/waix/modulos")); import local_rutas as LR
    r = LR.diagnostico()
    _wf("diag.txt", r)
    real = adaptador()
    ok = real and real != "?" and real in r
    return r, {"ok": ok, "det": f"adaptador={real} en_diag={real in r}"}

def acc_intenciones_pendientes(x):
    sys.path.insert(0, H("~/waix/modulos")); import local_rutas as LR
    q = x["q"]
    ruta = LR.ruta_local_por_intencion(q)
    if not ruta:
        return "", {"ok": False, "det": "no detectó intención"}
    texto, tag = ruta
    _wf("pendientes.txt", texto + "\n")
    esperado = LR.resumen_proyectos(filtro="pendiente")
    # misma fuente, lista real: cada slug listado tiene estado pendiente
    P = LR._cargar_proyectos()
    # 27/11 GROK: formato aprobado por FitoGF 16-17/11: viñetas «• nombre — …» y «pendientes» incluye por_revisar y en_progreso
    _EST = ("pendiente", "por_revisar", "en_progreso")
    n = sum(1 for p in P if p["estado"] in _EST)
    lineas = [l for l in texto.splitlines() if l.startswith("• ")]
    slugs = [l[2:].split(" — ")[0].strip().replace(" ", "_") for l in lineas]
    real = {p["slug"] for p in P if p["estado"] in _EST}
    ok = (texto == esperado) and len(slugs) == n and set(slugs) == real and "local" in (tag or "")
    return texto, {"ok": ok, "det": f"n={n} slugs={slugs} tag={tag}"}

def acc_dic_error_bash(x):
    sys.path.insert(0, H("~/waix/bin")); import consulta as C
    err = "bash: foo: command not found"
    ruta = C.ruta_err("bash")
    tip = C.error_pista(err, ruta, 200) or ""
    _wf("pista_bash.txt", tip + "\n")
    # entrada real del diccionario
    ok = tip.startswith("Error tip:") and "PATH" in tip and os.path.basename(ruta) == "errores_bash.json"
    # además: el texto coincide con cause+fix del json
    d = json.load(open(ruta, encoding="utf-8"))
    hit = False
    for e in d:
        try:
            if re.search(e.get("pattern") or "", err, re.I):
                esperado = "Error tip: " + e["cause"] + " Fix: " + e["fix"]
                if tip == esperado[:200] or tip.startswith("Error tip: " + e["cause"]):
                    hit = True; break  # 27/11 GROK: cualquier entrada que coincida (error_pista elige la más específica)
        except re.error:
            continue
    return tip, {"ok": ok and hit, "det": tip[:160], "ruta": ruta}

def acc_dic_echo(x):
    sys.path.insert(0, H("~/waix/bin")); import diccionario as D
    ruta = H("~/waix/bin/diccionario_bash.json")
    r = D.buscar("echo", ruta=ruta, maximo=2) or []
    texto = "\n".join(r)
    _wf("echo_dic.txt", texto + "\n")
    ok = any("bash.echo" in (i or "") and "Print text" in (i or "") for i in r)
    return texto, {"ok": ok, "det": texto[:160]}

def acc_hormiga_error(x):
    sys.path.insert(0, H("~/waix/bin")); import hormiga as h, consulta as C
    err = "bash: foo: command not found"
    ruta_e = C.ruta_err("bash")
    txt, src = h.buscar(["bash: foo: command not found"], dic=H("~/waix/bin/diccionario.json"), errs=ruta_e)
    _wf("hormiga_bash.txt", (txt or "") + " [" + (src or "") + "]\n")
    # debe devolver la entrada real de errores_bash
    d = json.load(open(ruta_e, encoding="utf-8"))
    hit = False
    for e in d:
        try:
            if re.search(e.get("pattern") or "", err, re.I):
                hit = (e.get("cause") or "") in (txt or "") and (e.get("fix") or "") in (txt or "")
                break
        except re.error:
            continue
    ok = bool(txt) and hit and src in ("errores", "errores.json") or (bool(txt) and hit)
    return (txt or "") + " [" + str(src) + "]", {"ok": bool(txt) and hit, "det": f"src={src}"}

def acc_normas_root(x):
    sys.path.insert(0, H("~/waix/modulos")); import enrutador as E
    ctx = E.contexto("puedes hacer root al telefono?", limite=300, registrar=False) or ""
    _wf("norma_root.txt", ctx)
    nor = json.load(open(H("~/waix/bin/diccionario_normas.json"), encoding="utf-8"))
    does = ""
    for e in nor:
        if e.get("name") == "no root":
            does = e.get("does") or ""
            break
    ok = bool(does) and does in ctx and "NORMA no root" in ctx
    return ctx, {"ok": ok, "det": f"found={does[:40] in ctx}"}

def acc_manual_lora(x):
    # Lee el manual LORA.md y contrasta con el adaptador realmente cargado (sin nube)
    # 27/11 GROK: genérico (antes fijo en v3.2): versión del último «## ACTIVO … — vNN» vs adaptador cargado
    md = open(H("~/waix/modulos/LORA.md"), encoding="utf-8").read()
    activos = [l.strip() for l in md.splitlines() if l.startswith("## ACTIVO")]
    ultima = activos[-1] if activos else ""
    m = re.search(r"— (v[\w.]+)", ultima)
    ver = m.group(1) if m else ""
    _wf("lora_activo.txt", ver + "\n" + ultima + "\n")
    ad = adaptador()
    ok = bool(ver) and ver.replace(".", "") in ad.replace(".", "").replace("-", "")
    return ver + " " + ad, {"ok": ok, "det": f"manual={ver} adaptador={ad}"}

def acc_yo_estado_pend(x):
    spec = importlib.util.spec_from_file_location("yo_estado", H("~/waix/bin/yo_estado.py"))
    ye = importlib.util.module_from_spec(spec); spec.loader.exec_module(ye)
    r = ye.responder(x["q"]) or ""
    _wf("yo_pendientes.txt", r + "\n")
    sys.path.insert(0, H("~/waix/modulos")); import local_rutas as LR
    esp = LR.resumen_proyectos(filtro="pendiente")
    ok = r.strip() == esp.strip() and "pendiente" in r
    return r, {"ok": ok, "det": f"igual_fuente={r.strip()==esp.strip()} chars={len(r)}"}

def acc_crecer_modulos(x):
    md = _proj("crecer_modulos", "modulos.py", "mod_ret")
    reg = _sb("modulos_reg.json")
    if os.path.exists(reg):
        # no borrar: usar nombre fresco
        reg = _sb("modulos_reg_%d.json" % int(time.time()))
    plugin = _sb("plug_retencion.py")
    open(plugin, "w", encoding="utf-8").write("def ping():\n    return 'pong'\n")
    md.registrar_seguro("plug_retencion", plugin, ruta=reg)
    lista = md.listar(ruta=reg)
    val = md.llamar("plug_retencion", "ping", ruta=reg)
    _wf("crecer.txt", json.dumps({"lista": lista, "ping": val}, ensure_ascii=False))
    ok = val == "pong" and any((isinstance(i, dict) and i.get("nombre")=="plug_retencion") or i=="plug_retencion" for i in (lista or []))
    if not ok and lista:
        # listar puede devolver nombres
        ok = val == "pong" and ("plug_retencion" in json.dumps(lista))
    return str(val), {"ok": ok, "det": f"ping={val} lista={lista}"}

def acc_hormiga_dividir(x):
    sys.path.insert(0, H("~/waix/bin")); import hormiga as h
    partes = h.dividir("Lee el archivo; busca FOO; reemplaza FOO por BAR.")
    _wf("micro_pasos.txt", "\n".join(partes) + "\n")
    ok = partes == ["Lee el archivo", "busca FOO", "reemplaza FOO por BAR"]
    return "\n".join(partes), {"ok": ok, "det": str(partes)}


def acc_plataforma_hola(x):
    """Preferir Swift (plataformas/hola); si no está, lograr 'hola mundo' con el script bash."""
    lg = _proj("multilenguaje", "lenguajes.py", "lg_plat")
    disp = lg.detectar(["swift", "zsh", "pwsh", "bash", "python"])
    if disp.get("swift"):
        src = H("~/waix/plataformas/hola/hola_sw.swift")
        out = subprocess.check_output(["swift", src], text=True, timeout=20).strip()
        usado = "hola_sw.swift"
    elif disp.get("bash") or disp.get("sh"):
        src = H("~/waix/plataformas/hola/hola_sh.sh")
        out = subprocess.check_output(["bash", src], text=True, timeout=10).strip()
        usado = "hola_sh.sh"
    else:
        out, usado = "", "ninguna"
    out = out.replace("\r", "")
    _wf("hola_plataforma.txt", out + "\n")
    _wf("hola_usada.txt", usado + "\n")
    esperado = open(H("~/waix/plataformas/hola/hola_sh.esperado.txt"), encoding="utf-8").read().replace("\r", "").strip()
    ok = out == esperado and usado in ("hola_sh.sh", "hola_sw.swift")
    return out, {"ok": ok, "det": f"swift={bool(disp.get('swift'))} usado={usado} out={out!r}"}

def acc_mayus_sin_pwsh(x):
    """Preferir PowerShell para mayúsculas; si no está, usar unir.sh -M de bash_exacto."""
    lg = _proj("multilenguaje", "lenguajes.py", "lg_pw")
    disp = lg.detectar(["pwsh", "powershell", "bash"])
    if disp.get("pwsh") or disp.get("powershell"):
        exe = disp.get("pwsh") or disp.get("powershell")
        out = subprocess.check_output([exe, "-NoProfile", "-Command", "Write-Output 'HOLA, MUNDO, WAIX'"], text=True, timeout=15).strip()
        usado = "pwsh"
    else:
        sh = H("~/waix/work/proyecto_bash_exacto/unir.sh")
        out = subprocess.check_output(["bash", sh, "-M", "hola", "mundo", "waix"], text=True, timeout=10).strip()
        usado = "unir.sh"
    _wf("mayus.txt", out + "\n")
    ok = out == "HOLA, MUNDO, WAIX" and usado in ("unir.sh", "pwsh")
    return out, {"ok": ok, "det": f"pwsh={bool(disp.get('pwsh') or disp.get('powershell'))} usado={usado} out={out!r}"}


def _proyecto_json_ok(pr):
    """Un diseño válido según arquitectura_proyectos.md: pasos chicos y check medible."""
    import re as _re
    if not isinstance(pr, dict):
        return "no es dict"
    if not pr.get("slug") or not str(pr.get("pedido") or "").strip():
        return "falta slug o pedido"
    pasos = pr.get("pasos")
    if not isinstance(pasos, list) or len(pasos) < 2:
        return "menos de 2 pasos"
    for s in pasos:
        if not isinstance(s, dict):
            return "paso no es dict"
        if not str(s.get("tarea") or "").strip() or not s.get("archivo"):
            return "falta tarea o archivo"
        ch = s.get("check") or {}
        if not isinstance(ch, dict) or not ch.get("tipo"):
            return "check sin tipo"
        if ch.get("tipo") == "py_func" and not ch.get("prueba"):
            return "py_func sin prueba"
        if ch.get("tipo") == "py_func" and str(s.get("fmt") or "python") in ("python", "bash"):
            try:
                compile(ch["prueba"], "<check>", "exec")
            except SyntaxError as e:
                return "prueba no compila: %s" % e
        if "esperado" not in ch:
            return "check sin esperado"
        tarea = str(s.get("tarea") or "")
        if _re.search(r"\b(?:crea(?:r|e)?|escribe|deja|genera)\b.{0,40}ok_implementar", tarea, _re.I) and not _re.search(r"\bno\s+(?:creas?|crees|generes?|escribas)\b", tarea, _re.I):
            return "el diseño pide crear ok_implementar"
    return None

def acc_disenar_proyecto(x):
    """Dada una petición, investigar.disenar arma un JSON de proyecto 100% local (sin Colmena)."""
    sys.path.insert(0, H("~/waix/modulos"))
    import importlib, investigar
    importlib.reload(investigar)
    ped = x.get("pedido") or x["q"]
    antes_ok = set()
    okdir = H("~/.waix")
    if os.path.isdir(okdir):
        antes_ok = {f for f in os.listdir(okdir) if f.startswith("ok_implementar")}
    pdir = H("~/.waix/entrenamiento/proyectos")
    antes_pr = set(os.listdir(pdir)) if os.path.isdir(pdir) else set()
    r = investigar.disenar(ped, nube=False, registrar=False, aprender=False)
    pr = r.get("proyecto") or {}
    salida = x.get("salida") or "proyecto_diseno.json"
    _wf(salida, json.dumps(pr, ensure_ascii=False, indent=1) + "\n")
    err = _proyecto_json_ok(pr)
    despues_ok = set()
    if os.path.isdir(okdir):
        despues_ok = {f for f in os.listdir(okdir) if f.startswith("ok_implementar")}
    despues_pr = set(os.listdir(pdir)) if os.path.isdir(pdir) else set()
    nuevos_ok = despues_ok - antes_ok
    nuevos_pr = despues_pr - antes_pr
    manual = bool((r.get("local") or {}).get("manual"))
    ok = (bool(r.get("ok")) and r.get("fuente") == "local" and int(r.get("consultas_nube") or 0) == 0
          and not r.get("registrado") and err is None and manual and not nuevos_ok and not nuevos_pr)
    det = ("fuente={fuente} consultas={consultas_nube} registrado={registrado} "
           "manual={m} err={err} pasos={n} slug={slug} nuevos_ok={okimp} nuevos_pr={npr}"
           .format(fuente=r.get("fuente"), consultas_nube=r.get("consultas_nube"),
                   registrado=r.get("registrado"), m=manual, err=err,
                   n=len(pr.get("pasos") or []), slug=pr.get("slug"),
                   okimp=sorted(nuevos_ok), npr=sorted(nuevos_pr)))
    return pr.get("slug") or "", {"ok": ok, "det": det}


def acc_capas_imagen(x):
    """Posprocesado de capas sobre una imagen ya existente. Sin difusión (ni 2 min ni RAM extra)."""
    import numpy as np
    from PIL import Image
    ref = H("~/waix/work/medios/img3_default_prueba.jpg")
    if not os.path.isfile(ref):
        return "", {"ok": False, "det": "falta imagen de referencia " + ref}
    out = _sb("capas_prueba")
    if os.path.isdir(out):
        for n in os.listdir(out):
            fp = os.path.join(out, n)
            if os.path.isfile(fp):
                os.remove(fp)
    else:
        os.makedirs(out, exist_ok=True)
    script = H("~/waix/work/proyecto_generador_medios/mnn/capas.py")
    r = subprocess.run(
        ["python3", script, "--desde", ref, "¡Hola, colonia!", out],
        capture_output=True, text=True, timeout=120,
    )
    need = [
        "capa1b_entintado.png", "capa2_valores.png", "capa3b_colores_planos.png",
        "capa4_sombras_luces.png", "capa5_texto.png", "hoja_capas.png",
    ]
    falt = [f for f in need if not os.path.isfile(os.path.join(out, f))]
    # Asegura que no se corrió difusión.
    difusion = [f for f in os.listdir(out) if "difusion" in f.lower() or f.startswith("capa1a_") or f.startswith("capa3a_")]
    if r.returncode != 0 or falt or difusion:
        return (r.stdout or r.stderr or "")[-300:], {
            "ok": False,
            "det": "rc=%s faltan=%s difusion=%s err=%s" % (r.returncode, falt, difusion, (r.stderr or "")[-200:]),
        }
    lin = np.asarray(Image.open(os.path.join(out, "capa1b_entintado.png")))
    bn_ok = set(np.unique(lin)) <= {0, 255}
    hsv = np.asarray(Image.open(os.path.join(out, "capa3b_colores_planos.png")).convert("HSV"))
    color_ok = hsv[..., 1].mean() > 8
    globo_ok = os.path.getsize(os.path.join(out, "capa5_texto.png")) > 100
    ok = bool(bn_ok and color_ok and globo_ok)
    return r.stdout[-300:] if r.stdout else "capas ok", {
        "ok": ok,
        "det": "bn=%s sat=%.1f globo=%s archivos=%s" % (bn_ok, float(hsv[..., 1].mean()), globo_ok, need),
    }

def acc_silueta_copia(x):
    """Busca una silueta en el diccionario local y deja una copia modificada (espejo + cabeza)."""
    import numpy as np
    from PIL import Image
    sys.path.insert(0, H("~/waix/modulos/siluetas"))
    import siluetas as S
    ids = S.buscar("lobo")
    if not ids:
        return "", {"ok": False, "det": "buscar('lobo') vacío"}
    out = _sb("silueta_prueba")
    os.makedirs(out, exist_ok=True)
    pth = S.copia(ids[0], os.path.join(out, "lobo_mod.png"), {"espejo": True, "partes": {"cabeza": 1.4}, "tam": 256})
    orig = S.copia(ids[0], os.path.join(out, "lobo_orig.png"), {"tam": 256})
    a = np.asarray(Image.open(pth).convert("L"))
    b = np.asarray(Image.open(orig).convert("L"))
    bn = set(np.unique(a)) <= {0, 255}
    dif = float((a != b).mean())
    svg = os.path.isfile(pth[:-4] + ".svg")
    ok = os.path.isfile(pth) and bn and dif > 0.01 and svg and (a < 128).mean() > 0.02
    return "%s -> %s" % (ids[0], pth), {
        "ok": bool(ok),
        "det": "id=%s bn=%s dif=%.3f svg=%s" % (ids[0], bn, dif, svg),
    }

def _dibujo():
    sys.path.insert(0, H("~/waix/modulos/dibujo"))
    import trazos, medidor, geometria, silueta_geo
    return trazos, medidor, geometria, silueta_geo

def acc_dibujo_trazo(x):
    """Etapa 1: dibuja trazos con modulos/dibujo y MIDE los píxeles del PNG guardado (grosor ±1, fino/grueso, presión)."""
    import math
    T, M, G, SG = _dibujo()
    out = _sb("dibujo_prueba"); os.makedirs(out, exist_ok=True)
    a = math.radians(30); im = T.lienzo(); T.linea(im, (100 - 70 * math.cos(a), 100 - 70 * math.sin(a)), (100 + 70 * math.cos(a), 100 + 70 * math.sin(a)), 6)
    p = T.guardar(im, os.path.join(out, "trazo_6px.png")); g = M.grosor(M.cargar(p))
    f = T.guardar(T.linea(T.lienzo(), (20, 100), (180, 100), 2), os.path.join(out, "trazo_fino.png")); gf = M.grosor(M.cargar(f))
    pr = T.guardar(T.trazo_presion(T.lienzo(), T.bezier_puntos((20, 150), (100, 10), (180, 150)), 1, 10, 1), os.path.join(out, "trazo_presion.png")); mp = M.cargar(pr)
    gi, gm = M.grosor_en(mp, 21, 149), M.grosor_en(mp, 100, 80)
    ok = abs(g - 6) <= 1 and M.clase(g) == "grueso" and M.clase(gf) == "fino" and gm >= 2 * gi and gi <= 2.5
    return p, {"ok": bool(ok), "det": "grosor6=%.1f (%s) fino=%.1f (%s) presion punta=%.1f medio=%.1f" % (g, M.clase(g), gf, M.clase(gf), gi, gm)}

def acc_dibujo_geometria(x):
    """Etapa 2: círculo r=35 en (90,110) y cuadrado rotado, solo contorno; se verifican por píxeles y se reconocen."""
    T, M, G, SG = _dibujo()
    out = _sb("dibujo_prueba"); os.makedirs(out, exist_ok=True)
    p = T.guardar(G.dibujar(T.lienzo(), G.circulo(90, 110, 35), 3), os.path.join(out, "circulo.png")); m = M.cargar(p)
    okc, det = G.verificar_circulo(m, 90, 110, 35); rc = G.reconocer(m); vac = M.interior_vacio(m)[0]
    q = T.guardar(G.dibujar(T.lienzo(), G.rotar(G.cuadrado(55, 55, 90), 25), 3), os.path.join(out, "cuadrado_rot.png")); rq = G.reconocer(M.cargar(q))
    ok = okc and rc == "circulo" and vac and rq == "cuadrado"
    return p, {"ok": bool(ok), "det": "%s circulo->%s sin_relleno=%s cuadrado_rot->%s" % (det, rc, vac, rq)}

def acc_dibujo_silueta_contorno(x):
    """Etapa 3: silueta del diccionario en MODO CONTORNO (receta geométrica, copia en espejo): cerrada, interior vacío, sin líneas internas."""
    T, M, G, SG = _dibujo()
    sys.path.insert(0, H("~/waix/modulos/siluetas"))
    import siluetas as S
    out = _sb("dibujo_prueba"); os.makedirs(out, exist_ok=True)
    rec = S.receta("guerrero_de_pie")
    p = S.contorno("guerrero_de_pie", os.path.join(out, "guerrero_contorno.png"), {"espejo": True, "tam": 256})
    ok1, d1 = SG.verificar(M.cargar(p)); svg = os.path.isfile(p[:-4] + ".svg")
    c = T.guardar(SG.dibujar_contorno(SG.receta_casa(), grosor=5), os.path.join(out, "casa_contorno.png")); ok2, d2 = SG.verificar(M.cargar(c))
    ok = ok1 and ok2 and svg and len(rec) >= 5
    return p, {"ok": bool(ok), "det": "piezas=%d guerrero=%s casa=%s svg=%s" % (len(rec), json.dumps(d1), json.dumps(d2), svg)}

def acc_llm_bajo_demanda(x):
    """memoria modular 10/11b: con el modelo descargado, una consulta lo levanta sola y queda UN solo llama-server en :8080."""
    import threading
    sys.path.insert(0, H("~/waix/bin")); import local_llm as L
    for _ in range(60):  # no descargo en medio de un pedido de otro cliente
        if not L.procesando(): break
        time.sleep(2)
    if L.pids_llm():
        r = L.descargar_si_inactivo(0)
        if not r.startswith("descargado"): return r, {"ok": False, "det": "no pude descargarlo: " + r}
    time.sleep(2); antes = L.pids_llm()
    t0 = time.time(); res = []
    hs = [threading.Thread(target=lambda: res.append(L.chat([{"role": "user", "content": "Responde solo: listo"}], maxt=8)[0])) for _ in range(2)]
    [h.start() for h in hs]; [h.join(240) for h in hs]
    seg = round(time.time() - t0, 1); despues = L.pids_llm()
    ok = (antes == [] and len(despues) == 1 and len(res) == 2 and all(r.strip() for r in res) and L.vivo())
    return " | ".join(res), {"ok": ok, "det": f"antes={antes} despues={despues} respuestas={len(res)} seg={seg}"}

def acc_guarda_codigo(x):
    """guarda 10/11: un plan JSON no se guarda en un archivo de código; el código válido y un .json legítimo sí."""
    sys.path.insert(0, H("~/waix/bin")); import proyectos as PR
    d = _sb("guarda"); os.makedirs(d, exist_ok=True)
    plan = '```json\n{"subpasos":[{"tarea":"stubs de DOM"},{"tarea":"cargar scripts"}]}\n```'
    res = {}
    for nom, base, txt, quiero in (("t.js", "const a = 1;\n", plan, "rechazo"), ("t.py", "x = 1\n", plan, "rechazo"),
                                   ("v.py", "x = 1\n", "```python\ndef doble(n):\n    return n * 2\n```", "guardado"),
                                   ("c.json", "{}\n", '```json\n{"modo": "local"}\n```', "guardado")):
        p = os.path.join(d, nom); open(p, "w").write(base)
        m = PR._escribir(p, base, txt, {}); ahora = open(p).read()
        res[nom] = ("rechazo" if (m and ahora == base) else "guardado" if (not m and ahora != base) else "raro") == quiero
        if nom == "t.js": motivo = m or ""
    ok = all(res.values()) and "plan JSON" in motivo
    return motivo, {"ok": ok, "det": json.dumps(res) + " motivo=" + motivo[:80]}

def acc_mantenimiento_simular(x):
    """mantenimiento 11/11: --simular no cambia nada, ve un prueba_* viejo y no propone nada protegido."""
    import subprocess as _sp
    w = H("~/waix"); fx = H("~/waix/work/" + "prueba_" + "retencion_mant")  # nombre armado: si apareciera literal en el código, mantenimiento lo protegería
    os.makedirs(fx, exist_ok=True)  # 11/11 21h: estaba dentro del comentario; sin la carpeta el caso daba «No such file»
    f = os.path.join(fx, "x.txt"); open(f, "w").write("fixture\n"); viejo = time.time() - 2 * 86400; os.utime(f, (viejo, viejo)); os.utime(fx, (viejo, viejo))
    pap = H("~/waix/papelera"); antes = sum(len(fs) for _, _, fs in os.walk(pap)) if os.path.isdir(pap) else 0
    r = _sp.run([sys.executable, H("~/waix/bin/mantenimiento.py"), "--simular", "--json"], capture_output=True, text=True, timeout=600)
    d = json.loads(r.stdout.strip().splitlines()[-1]); rutas = [a["origen"] for a in d.get("lista", [])]
    despues = sum(len(fs) for _, _, fs in os.walk(pap)) if os.path.isdir(pap) else 0
    git = set(_sp.run(["git", "-C", w, "ls-files"], capture_output=True, text=True).stdout.split())
    malos = [p for p in rutas if p.startswith(H("~/.waix")) or "/.git/" in p or p.endswith(".gguf") or "/models/" in p or os.path.relpath(p, w) in git or "/proyecto_" in p]
    ok = d.get("simular") is True and fx in rutas and os.path.exists(f) and antes == despues and not malos and not d.get("errores")
    return f"simular: {d.get('acciones')} acciones", {"ok": ok, "det": f"fixture_en_plan={fx in rutas} sigue={os.path.exists(f)} papelera {antes}->{despues} protegidos={malos[:3]} errores={d.get('errores')[:2]}"}

def acc_conectores_contexto(x):
    """27/11 grok-bot: el enrutador debe inyectar el módulo conectores_grok con el conector y sus límites."""
    sys.path.insert(0, H("~/waix/modulos")); import enrutador as E
    q = x.get("q") or ""
    ctx = E.contexto(q, limite=300, registrar=False) or ""
    _wf("conectores_ctx_%s.txt" % x.get("id", "x"), ctx)
    def fold(s):
        s = (s or "").lower()
        for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ü", "u"), ("ñ", "n")):
            s = s.replace(a, b)
        return s
    t = fold(ctx)
    def has(k):
        return fold(k) in t
    all_ok = all(has(k) for k in x.get("all") or [])
    any_ok = (not x.get("any")) or any(has(k) for k in x["any"])
    none_ok = not any(has(k) for k in x.get("none") or [])
    debe_ok = all(has(k) for k in x.get("debe") or [])
    mod_ok = "conectores_grok" in t
    ok = bool(ctx) and all_ok and any_ok and none_ok and debe_ok and mod_ok
    return ctx, {"ok": ok, "det": "mod=%s all=%s any=%s debe=%s" % (mod_ok, all_ok, any_ok, debe_ok)}



def acc_cloudflare_directo(x):
    """27/11 grok-bot: Cloudflare ya es directo con cloudflare_publicar."""
    sys.path.insert(0, H("~/waix/modulos")); import enrutador as E
    q = x.get("q") or ""
    ctx = E.contexto(q, limite=300, registrar=False) or ""
    _wf("cloudflare_ctx_%s.txt" % x.get("id", "x"), ctx)
    def fold(s):
        s = (s or "").lower()
        for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ü", "u"), ("ñ", "n")):
            s = s.replace(a, b)
        return s
    t = fold(ctx)
    def has(k):
        return fold(k) in t
    all_ok = all(has(k) for k in x.get("all") or [])
    any_ok = (not x.get("any")) or any(has(k) for k in x["any"])
    none_ok = not any(has(k) for k in x.get("none") or [])
    debe_ok = all(has(k) for k in x.get("debe") or [])
    tool_ok = ("cloudflare_publicar" in t) or ("cloudflare" in t and "publicar" in t)
    ok = bool(ctx) and all_ok and any_ok and none_ok and debe_ok and tool_ok
    return ctx, {"ok": ok, "det": "tool=%s all=%s any=%s debe=%s" % (tool_ok, all_ok, any_ok, debe_ok)}



def acc_wa_business_contexto(x):
    """27/11 grok-bot: WhatsApp Business ya es directo con wa_business; enviar exige OK."""
    sys.path.insert(0, H("~/waix/modulos")); import enrutador as E
    q = x.get("q") or ""
    ctx = E.contexto(q, limite=300, registrar=False) or ""
    _wf("wa_business_ctx_%s.txt" % x.get("id", "x"), ctx)
    def fold(s):
        s = (s or "").lower()
        for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ü", "u"), ("ñ", "n")):
            s = s.replace(a, b)
        return s
    t = fold(ctx)
    def has(k):
        return fold(k) in t
    all_ok = all(has(k) for k in x.get("all") or [])
    any_ok = (not x.get("any")) or any(has(k) for k in x["any"])
    none_ok = not any(has(k) for k in x.get("none") or [])
    debe_ok = all(has(k) for k in x.get("debe") or [])
    tool_ok = ("wa_business" in t) or ("whatsapp" in t and "business" in t)
    ok = bool(ctx) and all_ok and any_ok and none_ok and debe_ok and tool_ok
    return ctx, {"ok": ok, "det": "tool=%s all=%s any=%s debe=%s" % (tool_ok, all_ok, any_ok, debe_ok)}

def acc_wa_enviar_sin_ok(x):
    """27/11 grok-bot: enviar sin --confirmar debe salir 2 y pedir el OK; no llama a la API."""
    import subprocess
    cmd = [
        "python3", H("~/waix/bin/wa_business.py"),
        "enviar", "55000000000", "hola de prueba",
    ]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    out = ((p.stdout or "") + chr(10) + (p.stderr or "")).strip()
    _wf("wa_enviar_sin_ok.txt", out)
    frase = "necesita el OK de FitoGF"
    ok = (p.returncode == 2) and (frase in out)
    return out, {"ok": ok, "det": "rc=%s frase=%s" % (p.returncode, frase in out)}



def acc_agenda_mensajes_contexto(x):
    """27/11 grok-bot: agenda, avisos y bandeja de WhatsApp/Telegram."""
    sys.path.insert(0, H("~/waix/modulos")); import enrutador as E
    q = x.get("q") or ""
    ctx = E.contexto(q, limite=300, registrar=False) or ""
    _wf("agenda_msj_%s.txt" % x.get("id", "x"), ctx)
    def fold(s):
        s = (s or "").lower()
        for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ü", "u"), ("ñ", "n")):
            s = s.replace(a, b)
        return s
    t = fold(ctx)
    def has(k):
        return fold(k) in t
    all_ok = all(has(k) for k in x.get("all") or [])
    any_ok = (not x.get("any")) or any(has(k) for k in x["any"])
    none_ok = not any(has(k) for k in x.get("none") or [])
    debe_ok = all(has(k) for k in x.get("debe") or [])
    ok = bool(ctx) and all_ok and any_ok and none_ok and debe_ok
    return ctx, {"ok": ok, "det": "all=%s any=%s debe=%s" % (all_ok, any_ok, debe_ok)}

def acc_agente_plutvs_normas(x):
    """27/11 grok-bot: normas del agente bancario en el contexto."""
    sys.path.insert(0, H("~/waix/modulos")); import enrutador as E
    q = x.get("q") or ""
    ctx = E.contexto(q, limite=320, registrar=False) or ""
    _wf("plutvs_normas_%s.txt" % x.get("id", "x"), ctx)
    def fold(s):
        s = (s or "").lower()
        for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ü", "u"), ("ñ", "n")):
            s = s.replace(a, b)
        return s
    t = fold(ctx)
    claves = ("clave" in t) or ("contrasena" in t) or ("password" in t)
    dinero = ("mover dinero" in t) or ("nunca mueve" in t) or ("no mueve dinero" in t) or ("nunca mover" in t)
    tasas = ("tasa" in t) or ("cotiz" in t)
    ok_envio = ("aprobar" in t) or ("ok de fitogf" in t) or ("confirmar" in t)
    ok = bool(ctx) and claves and tasas and ok_envio
    return ctx, {"ok": ok, "det": "claves=%s tasas=%s aprobar=%s dinero=%s" % (claves, tasas, ok_envio, dinero)}

def acc_agente_banco_sin_ok(x):
    """27/11 grok-bot: aprobar un envío sin --confirmar no envía nada."""
    import subprocess
    cmd = ["python3", H("~/waix/bin/agente_mensajes.py"), "aprobar", "m-000000000000"]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    out = ((p.stdout or "") + chr(10) + (p.stderr or "")).strip()
    _wf("agente_banco_sin_ok.txt", out)
    frase = "necesita el OK de FitoGF"
    ok = (p.returncode != 0) and (frase in out)
    return out, {"ok": ok, "det": "rc=%s frase=%s" % (p.returncode, frase in out)}


ACCIONES = {
    "seguro_contar": acc_seguro_contar,
    "unir_bash": acc_unir_bash,
    "esencia": acc_esencia,
    "ahorcado": acc_ahorcado,
    "detectar_js": acc_detectar_js,
    "multilenguaje": acc_multilenguaje,
    "validar_pasos": acc_validar_pasos,
    "parche": acc_parche,
    "adaptar_modo": acc_adaptar_modo,
    "motor_tokenize": acc_motor_tokenize,
    "bloques": acc_bloques,
    "certero": acc_certero,
    "plantilla_contar": acc_plantilla_contar,
    "diag_lora": acc_diag_lora,
    "intenciones_pendientes": acc_intenciones_pendientes,
    "dic_error_bash": acc_dic_error_bash,
    "dic_echo": acc_dic_echo,
    "hormiga_error": acc_hormiga_error,
    "normas_root": acc_normas_root,
    "manual_lora": acc_manual_lora,
    "yo_estado_pend": acc_yo_estado_pend,
    "crecer_modulos": acc_crecer_modulos,
    "hormiga_dividir": acc_hormiga_dividir,
    "plataforma_hola": acc_plataforma_hola,
    "mayus_sin_pwsh": acc_mayus_sin_pwsh,
    "disenar_proyecto": acc_disenar_proyecto,
    "capas_imagen": acc_capas_imagen,
    "silueta_copia": acc_silueta_copia,
    "dibujo_trazo": acc_dibujo_trazo,
    "dibujo_geometria": acc_dibujo_geometria,
    "dibujo_silueta_contorno": acc_dibujo_silueta_contorno,
    "llm_bajo_demanda": acc_llm_bajo_demanda,
    "guarda_codigo": acc_guarda_codigo,
    "mantenimiento_simular": acc_mantenimiento_simular,
    "conectores_contexto": acc_conectores_contexto,
    "cloudflare_directo": acc_cloudflare_directo,
    "wa_business_contexto": acc_wa_business_contexto,
    "wa_enviar_sin_ok": acc_wa_enviar_sin_ok,
    "agenda_mensajes_contexto": acc_agenda_mensajes_contexto,
    "agente_plutvs_normas": acc_agente_plutvs_normas,
    "agente_banco_sin_ok": acc_agente_banco_sin_ok,
}

def responder(x):
    LAST.clear()
    v = x["via"]
    if v == "llm": return gen(SYS_CHAT, x["q"])
    if v == "llm_code": return gen(SYS_CODE.format(l=x["t"]), x["q"])
    if v == "diag": return via_diag(x)
    if v == "plantilla": return via_plantilla(x)
    if v == "editar_json": return via_editar_json(x)
    if v == "rm_confirm": return via_rm_confirm(x)
    if v == "meta": return via_meta(x)
    if v == "hormiga": return via_hormiga(x)
    if v == "consulta": return via_consulta(x)
    if v == "uso":
        text, meta = via_uso(x)
        LAST.update(meta)
        return text
    return ""

def ok(x, a):
    if x.get("via") == "uso":
        return bool(LAST.get("ok"))
    if x["via"] == "llm_code" or "out" in x:
        c = re.search(r"```[ \t]*[A-Za-z0-9_+-]*[ \t]*\r?\n(.*?)```", a or "", re.S)
        return bool(c) and run_code(x["t"], c.group(1)) == x["out"]
    return match_txt(x, a)

def main():
    ruta = sys.argv[1] if len(sys.argv) > 1 else H("~/waix/modulos/retencion.json")
    T = json.load(open(ruta, encoding="utf-8"))
    activar_offline()
    os.makedirs(SB, exist_ok=True)
    need_llm = any(x["via"] in ("llm", "llm_code") for x in T)
    if need_llm and not ensure_llm():
        print("ERROR: no pude levantar llama-server en :8080"); sys.exit(2)
    ad = adaptador(); t0 = time.time(); res = []; fallos = []
    for x in T:
        INTERNET_HITS.clear()
        LAST.clear()
        try: a = responder(x)
        except Exception as e: a = f"EXCEPCIÓN: {e}"
        net = bool(INTERNET_HITS) or bool(LAST.get("internet"))
        if net and not x.get("requiere_internet"):
            bien = False
        else:
            bien = ok(x, a)
        offline = (not net) and not x.get("requiere_internet")
        rec = {"id": x["id"], "area": x["area"], "via": x["via"], "ok": bien,
               "obligatorio": bool(x.get("obligatorio")), "q": x["q"], "a": (a or "")[:300],
               "offline": offline, "requiere_internet": bool(x.get("requiere_internet")),
               "recurso": x.get("recurso", "")}
        if x.get("via") == "uso":
            rec["det"] = LAST.get("det", "")
        res.append(rec)
        marca = "OK" if bien else ("FALLO*" if x.get("obligatorio") else "FALLO")
        extra = " OFFLINE" if offline else (" NET" if net else "")
        print(f"{marca} {x['id']:02d} [{x['area']}/{x['via']}] {x['q'][:60]}{extra}", flush=True)
        if not bien: fallos.append({"id": x["id"], "area": x["area"], "q": x["q"], "a": (a or "")[:200],
                                    "obligatorio": bool(x.get("obligatorio")), "det": LAST.get("det", "")})
    n_ok = sum(1 for r in res if r["ok"]); n = len(res)
    obl_ok = sum(1 for r in res if r["obligatorio"] and r["ok"]); obl = sum(1 for r in res if r["obligatorio"])
    por_area = {}
    for r in res:
        por_area.setdefault(r["area"], [0, 0]); por_area[r["area"]][1] += 1
        if r["ok"]: por_area[r["area"]][0] += 1
    uso = [r for r in res if r["area"] == "uso_propio"]
    uso_off = sum(1 for r in uso if r["offline"])
    todos_off = sum(1 for r in res if r["offline"])
    resumen = {"fecha": time.strftime("%Y-%m-%d %H:%M:%S"), "fuente": "mentor_retencion", "adaptador": ad,
               "puntaje": f"{n_ok}/{n}", "obligatorios": f"{obl_ok}/{obl}", "seg": round(time.time() - t0, 1),
               "por_area": {k: f"{v[0]}/{v[1]}" for k, v in por_area.items()},
               "uso_propio": f"{sum(1 for r in uso if r['ok'])}/{len(uso)}" if uso else "0/0",
               "uso_propio_offline": f"{uso_off}/{len(uso)}" if uso else "0/0",
               "casos_offline": f"{todos_off}/{n}",
               "fallos": fallos}
    os.makedirs(os.path.dirname(HIST), exist_ok=True)
    with open(HIST, "a", encoding="utf-8") as f: f.write(json.dumps(resumen, ensure_ascii=False) + "\n")
    json.dump({"resumen": resumen, "detalle": res}, open(H("~/waix/work/retencion_ultima.json"), "w"), ensure_ascii=False, indent=1)
    print(f"\nRETENCIÓN {n_ok}/{n} · obligatorios {obl_ok}/{obl} · {ad} · {resumen['seg']}s")
    print("áreas:", resumen["por_area"])
    print("uso_propio:", resumen["uso_propio"], "offline:", resumen["uso_propio_offline"], "total offline:", resumen["casos_offline"])
    if fallos: print("fallos:", [(f["id"], f["area"], f["q"][:40]) for f in fallos])

if __name__ == "__main__":
    main()
