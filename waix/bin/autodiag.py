#!/usr/bin/env python3
"""Habilidad AUTODIAGNÓSTICO: Waix repara SUS propios errores.
Pasos: 1) leer logs/eventos  2) detectar el síntoma  3) ubicar la causa en su código (grep)
4) proponer un parche mínimo {find, replace} en una COPIA (sandbox)  5) probar: py_compile + checker real
6) solo si pasa: PROPONER la promoción (backup .bak + restart-api.sh) al mentor. Nunca promueve solo."""
import os, re, json, time, shutil, subprocess, tempfile
H = os.path.expanduser
import local_llm as L
REP = H("~/.waix/entrenamiento"); COLA = os.path.join(REP, "desafios_mentor.jsonl"); PM = os.path.join(REP, "para_mentor.md")
DS = os.path.join(REP, "dataset.jsonl"); API = H("~/waix/bin/waix-api.py"); PISTAS_MAX = 3
SYS = ("Eres Waix y estás reparando TU propio código. Sigue: síntoma → causa → parche MÍNIMO. Responde SOLO con JSON "
       '{"find": "texto exacto que existe en el código", "replace": "texto nuevo"} sin explicaciones.')

def _func(src, nombre):
    m = re.search(rf"^def {nombre}\(.*?(?=^\S)", src, re.S | re.M); return m.group(0) if m else ""

def chk_a(src):  # job en la nube pese a solo_local + barra trabada en "pensando"
    ask, cc = _func(src, "_ask"), _func(src, "cloud_chat")
    respeta = "solo_local" in ask or "solo_local" in cc[:2500]
    barra = not re.search(r"me rindo[^\n]*STEP\[0\] = prev", src)
    return respeta and barra, f"respeta solo_local={respeta}, barra se limpia al rendirse={barra}"

def chk_b(src):  # chat local genérico sin datos reales
    lc = _func(src, "local_chat")
    datos = bool(re.search(r"progreso\.json|para_mentor|desafios_mentor|maestria", lc))
    filtro = "asistente de inteligencia artificial" in lc or "no tengo la capacidad" in lc
    return datos and filtro, f"local_chat usa datos reales={datos}, filtra respuestas genéricas={filtro}"

def chk_c(src):  # pedido urgente que quedó esperando groq 429
    d = tempfile.mkdtemp(); open(os.path.join(d, "api_prueba.py"), "w").write(src)
    import proyectos as _P
    pr = _P._HARNESS.replace("def nube(*a,**k):\n    n[0]+=1;return 'NUBE'", "def nube(*a,**k):\n    n[0]+=1;time.sleep(4);return None") + \
         "import time\nm.cloud_chat=nube\nt0=time.time();r=m.agent('Urgente, necesito que adiciones un botón para ahorrar batería ya')\nprint(n[0], time.time()-t0 < 3, bool((r or {}).get('reply')))\n"
    pr = "import time\n" + pr
    try:
        r = subprocess.run(["python", "-c", pr], cwd=d, capture_output=True, text=True, timeout=90); out = (r.stdout or "").strip()
    except subprocess.TimeoutExpired: out, r = "timeout", None
    shutil.rmtree(d, ignore_errors=True)
    return out == "0 True True", f"nube_llamadas/rápido/respondió esperado='0 True True' salida={out!r} err={(r.stderr[-160:] if r else '')!r}"

RETOS = {
 "autodiag_a": dict(chk=chk_a, func=["_ask", "cloud_chat"], grep=r"casos|solo_local|me rindo",
   tarea="Síntoma real (eventos 27/10 16:46): '[casos] inyectados 3 casos' → 'paso 1/25: esperando límite (groq 429)' → 'me rindo tras 6 rondas sin proveedor'. Un trabajo usa groq aunque config.json dice solo_local:true, y la barra queda en 'pensando…'. Encuentra la causa y propón un parche mínimo.",
   pistas=["Busca en tu código dónde se inyectan los casos.", "Ese camino, ¿consulta solo_local antes de llamar a la nube?", "Cuando te rindes, ¿en qué estado dejas la barra?"]),
 "autodiag_c": dict(chk=chk_c, func=["agent"], grep=r"urgent|429|esperando|cloud_chat",
   tarea="Síntoma real (27/10 18:03): el usuario pidió 'Urgente, necesito que adicione un botón para ahorrar batería…'. Respondí 'Recibido, estoy en eso…' y quedé 111 s en 'paso 3/12: esperando límite (groq 429)'. Un pedido urgente no puede esperar cupo de la nube. Encuentra dónde agent() decide ir a la nube y propón un parche mínimo.",
   pistas=["¿Tu agent() distingue algún pedido como urgente?", "Si es urgente, ¿qué camino responde ya sin depender de un proveedor?", "Primero lo que alivia, después cuenta qué falta."]),
 "autodiag_b": dict(chk=chk_b, func=["local_chat"], grep=r"local_chat|asistente",
   tarea="Síntoma real: a 'Tareas pendientes?' el chat local respondió '(modelo local, sin nube) Lo siento, pero como asistente de inteligencia artificial, no tengo la capacidad…'. Perdí mi identidad y no usé datos reales. Encuentra la causa y propón un parche mínimo.",
   pistas=["Mira qué contexto recibe local_chat.", "¿De dónde podrías leer tus tareas reales?", "¿Qué haces si el modelo responde como una IA genérica?"]),
}

def copia_seguridad(orig):
    """Herramienta propia de Waix: copia el archivo ORIGINAL antes de cambiarlo, sin pisar copias previas,
    y escribe un manifiesto (ruta, copia, sha256, tamaño) para que el mentor lo verifique."""
    import hashlib
    if not os.path.isfile(orig):
        raise IsADirectoryError(21, "Is a directory" if os.path.isdir(orig) else "Not a file", orig)
    bdir = H("~/waix/work/backups"); os.makedirs(bdir, exist_ok=True)
    base = os.path.join(bdir, f"{os.path.basename(orig)}.{time.strftime('%Y%m%d-%H%M%S')}"); bak, i = base + ".bak", 1
    while os.path.exists(bak): bak = f"{base}-{i}.bak"; i += 1
    shutil.copy2(orig, bak)
    h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    man = dict(original=orig, copia=bak, sha256=h(bak), sha256_original=h(orig), bytes=os.path.getsize(bak), t=time.strftime("%Y-%m-%d %H:%M:%S"))
    man["verificada_por_waix"] = man["sha256"] == man["sha256_original"] and man["bytes"] == os.path.getsize(orig)
    mp = bak[:-4] + ".manifiesto.json"; json.dump(man, open(mp, "w"), ensure_ascii=False, indent=1)
    return mp, man

LECCION = "Antes de cambiar código propio hago mi copia de seguridad y la verifico (hash)."
def _leccion():
    lp = H("~/.waix/lecciones.md")
    try: ya = open(lp, encoding="utf-8").read()
    except FileNotFoundError: ya = ""
    if LECCION not in ya: open(lp, "a", encoding="utf-8").write(f"\n- {LECCION}\n")
    if LECCION not in (open(DS, encoding="utf-8").read() if os.path.exists(DS) else ""):
        open(DS, "a", encoding="utf-8").write(json.dumps({"messages": [{"role": "system", "content": SYS}, {"role": "user", "content": "¿Qué haces antes de cambiar tu propio código?"},
            {"role": "assistant", "content": LECCION + " Uso copia_seguridad(): copia con fecha en ~/waix/work/backups sin pisar otras, y un manifiesto con sha256 y tamaño."}], "lang": "es", "leccion": True, "t": time.time()}, ensure_ascii=False) + "\n")

def cargar_retos():
    """Carga los retos en la cola del mentor (sin solución), una sola vez."""
    try: ya = open(COLA, encoding="utf-8").read()
    except FileNotFoundError: ya = ""
    for k, r in RETOS.items():
        if f'"{k}"' not in ya:
            open(COLA, "a", encoding="utf-8").write(json.dumps(dict(id=k, tipo="autodiagnostico", item="c17", desafio=r["tarea"], checker=r["chk"].__name__), ensure_ascii=False) + "\n")

def _evidencia(src, r):
    log = ""
    for p in (H("~/waix/logs/api.log"), H("~/waix/work/events.jsonl")):
        try: log += "".join([l for l in open(p, errors="ignore").readlines()[-400:] if re.search(r["grep"], l)][-6:])
        except Exception: pass
    g = [f"{i+1}: {l.strip()[:140]}" for i, l in enumerate(src.splitlines()) if re.search(r["grep"], l)][:12]
    code = "\n".join(_func(src, f)[:1800] for f in r["func"])
    return f"LOGS:\n{log[-800:]}\nGREP:\n" + "\n".join(g) + f"\nCÓDIGO:\n{code[:3200]}"

def intento(p, cancelar=lambda: False):
    _leccion()
    """Un intento sobre el primer reto pendiente. Estado en p['autodiagnostico'] (reposo guarda)."""
    cargar_retos()
    st = p.setdefault("autodiagnostico", {})
    pend = [k for k in RETOS if not st.get(k, {}).get("ok") and time.time() >= st.get(k, {}).get("pausa_hasta", 0)]
    if not pend: return dict(ok=None, det="sin retos pendientes")
    k = pend[0]; r = RETOS[k]; s = st.setdefault(k, dict(ok=False, racha=0, pistas=0, intentos=0))
    src = open(API, encoding="utf-8").read()
    ok0, det0 = r["chk"](src)
    if ok0: s["ok"] = True; return dict(ok=True, det="ya estaba resuelto")
    user = f"{r['tarea']}\n\n{_evidencia(src, r)}\n\nChecker actual: {det0}"
    if s["racha"] >= 3:
        s["pistas"] = min(s["pistas"] + 1, PISTAS_MAX); user += "\nPista: " + r["pistas"][s["pistas"] - 1]
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": user}]
    d = tempfile.mkdtemp(prefix="autodiag_", dir=H("~/waix/work")); cp = os.path.join(d, "waix-api.py"); shutil.copy2(API, cp)
    ok, det, out = False, "cancelado", ""
    for _ in range(2):
        if cancelar(): break
        out, _s = L.chat(msgs, maxt=400)
        m = re.search(r"\{.*\}", out or "", re.S); pt = None
        try: pt = json.loads(m.group(0), strict=False) if m else None
        except Exception: pass
        if not pt or not pt.get("find") or pt["find"] not in src: det = "parche inválido: JSON roto o 'find' no existe en el código"
        else:
            new = src.replace(pt["find"], str(pt.get("replace", "")), 1); open(cp, "w", encoding="utf-8").write(new)
            c = subprocess.run(["python", "-m", "py_compile", cp], capture_output=True, text=True)
            if c.returncode: det = "py_compile falló: " + c.stderr.strip()[-160:]
            else: ok, det = r["chk"](new)
        if ok: break
        msgs += [{"role": "assistant", "content": out or ""}, {"role": "user", "content": f"Resultado real: {det}. Prueba algo distinto."}]
    s["intentos"] += 1; s["ult"] = det
    if ok:
        prop = H(f"~/waix/work/propuesta_{k}.py"); shutil.copy2(cp, prop)
        mp, man = copia_seguridad(API)  # paso propio de Waix: su copia antes de proponer el cambio
        s.update(ok=True, propuesta=prop, manifiesto=mp, racha=0, pistas=0)
        open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] 🩺 Autodiagnóstico {k}: parche probado (py_compile + checker: {det}). PROPUESTA en {prop}. Copia lista para verificar: {mp} (sha256 {man['sha256'][:12]}…, {man['bytes']} B, verificada por Waix={man['verificada_por_waix']}). Para promover: OK del mentor + restart-api.sh.\n")
        open(DS, "a", encoding="utf-8").write(json.dumps({"messages": [msgs[0], {"role": "user", "content": user}, {"role": "assistant", "content": out}], "lang": "json", "autodiag": k, "t": time.time()}, ensure_ascii=False) + "\n")
        try: import logros; logros.hito(f"🩺 Diagnostiqué y parcheé solo mi propio error «{k}» ({'después de pista' if s.get('racha',0) else 'sin pistas'}); dejé la propuesta lista para revisión.")
        except Exception: pass
    else:
        s["racha"] += 1
        if s["pistas"] >= PISTAS_MAX and s["racha"] >= 3 + PISTAS_MAX:
            s.update(pausa_hasta=time.time() + 86400, racha=0, pistas=0)
            open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Pausa 24h: autodiagnóstico {k} falló con 3 fallos seguidos + 3 pistas sin progreso. Último: {det[:140]} — revisar juntos.\n")
    shutil.rmtree(d, ignore_errors=True)
    return dict(ok=ok, reto=k, det=det, tarea=f"autodiagnóstico {k}", lang="json", origen="autodiag", area="17", intentos=[], s=0)
