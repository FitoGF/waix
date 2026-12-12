#!/usr/bin/env python3
"""Entrenamiento en reposo: si Waix está inactivo, sesión corta (2-3 ejercicios) con currículo progresivo,
ejercicios inéditos (sin repetir), juez y lecciones. Solo APIs gratis. Todo en sandbox."""
import os, sys, json, re, time, hashlib, random, urllib.request
H = os.path.expanduser; sys.path.insert(0, H("~/waix/bin"))
import juez, entrenar as E
try: import recorte as _RT  # cortes 10/11
except Exception: _RT = None
def _md(s, n=240): return _RT.medio(str(s), n) if _RT else str(s)[-n:]
REP = H("~/.waix/entrenamiento"); PROG = os.path.join(REP, "progreso.json"); MENTOR = os.path.join(REP, "para_mentor.md")
W = H("~/waix/work"); LOCK = os.path.join(W, "entreno.lock"); HIST = H("~/.waix/history.jsonl")
CFG = os.path.join(REP, "config.json")
try: os.sched_setaffinity(0, set(range(7)))  # 05/12 FitoGF: núcleo 7 solo para el flujo de la app
except Exception: pass
_DEF = {"idle_min": 5, "entre_sesiones_min": 0, "max_dia": 0, "ram_min_mb": 300, "bateria_min": 20, "espera_s": 5, "pausa_429_s": 3600, "solo_local": True}
try: _C = {**_DEF, **json.load(open(CFG, encoding="utf-8"))}
except Exception:
    _C = dict(_DEF); os.makedirs(REP, exist_ok=True); json.dump(_C, open(CFG, "w"), indent=1)
INACT_MIN, ENTRE_SES_MIN, MAX_DIA, RAM_MIN, BAT_MIN, ESPERA, PAUSA_429, SOLO_LOCAL = (_C[k] for k in _DEF)
TEMAS = {
 "bash": "scripting bash en el sandbox (variables, bucles, pipes, manejo de errores)",
 "python": "scripting python en el sandbox (archivos, json, funciones, excepciones)",
 "depuracion": "depurar un error REAL tomado de sus logs (~/waix/work/*.log, solo lectura) y reproducirlo/explicarlo en el sandbox",
 "codigo_propio": "leer su propio código en ~/waix/bin (solo lectura) y escribir en el sandbox una explicación y una mejora propuesta SIN aplicarla",
 "herramientas": "usar herramientas de verdad (ejecutar y mostrar salida real) en vez de narrar o prometer",
 "instrucciones": "leer ~/.waix/history.jsonl (solo lectura), elegir un pedido real del usuario y evaluar en el sandbox qué pidió y si se cumplió",
 "espanol": "redactar en español claro y corto (resúmenes de máx 3 líneas) guardados en el sandbox",
 "investigacion": "investigación web de un tema técnico NUEVO: buscar, resumir en 5 líneas con la URL de la fuente y guardar en el sandbox",
}
CURR = os.path.join(REP, "curriculo.md")
def curriculo():
    """Ítems 🟡/⬜ del currículo del mentor (no se edita). Devuelve {id: (estado, texto, seccion)}."""
    out = {}; sec = ""
    try: L = open(CURR, encoding="utf-8").read().splitlines()
    except Exception: return out
    for l in L:
        m = re.match(r"##\s*(\d+)\.\s*(.*)", l)
        if m: sec = m.group(1) + ". " + m.group(2); n = 0; continue
        m = re.match(r"-\s*(✅|🟡|⬜|⏸️)\s*(.+)", l.strip())
        if m and sec:
            n += 1
            if m.group(1) in ("🟡", "⬜"): out[f"c{sec.split('.')[0]}.{n}"] = (m.group(1), m.group(2).strip(), sec)
    return out
NIVELES = {1: "básico", 2: "intermedio", 3: "avanzado", 4: "experto", 5: "maestro"}

def now(): return time.time()
def cargar():
    try: p = json.load(open(PROG, encoding="utf-8"))
    except Exception: p = {}
    p.setdefault("activo", True); p.setdefault("temas", {}); p.setdefault("hechos", []); p.setdefault("sesiones", [])
    p.setdefault("pausa_hasta", 0); p.setdefault("temas_nuevos", [])
    for t in TEMAS: p["temas"].setdefault(t, {"nivel": 1, "ok": 0, "fail": 0, "racha": 0})
    p.setdefault("items", {})
    for k, (est, tx, sec) in curriculo().items():
        it = p["items"].setdefault(k, {"nivel": 1, "ok": 0, "fail": 0, "racha": 0})
        it.update(estado=est, texto=tx, seccion=sec)
    return p
def guardar(p):
    os.makedirs(REP, exist_ok=True); p["hechos"] = p["hechos"][-400:]; p["sesiones"] = p["sesiones"][-200:]
    tmp = PROG + ".tmp"; json.dump(p, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, PROG)
def nivel_global(p): return round(sum(v["nivel"] for v in p["temas"].values()) / len(p["temas"]), 2)
def flojos(p): return [t for t, v in sorted(p["temas"].items(), key=lambda x: (x[1]["ok"] - 2 * x[1]["fail"], x[1]["nivel"])) if v["fail"] > v["ok"] or v["racha"] < 0][:3]

def ultima_actividad_usuario():  # 05/12 GROK: también cuenta toques en la app (ui_activo.last)
    try: ui = float(open(H("~/waix/work/ui_activo.last")).read().strip() or 0)
    except Exception: ui = 0
    return max(ui, _ultima_actividad_chat())
def _ultima_actividad_chat():
    try:
        with open(HIST, "rb") as f:
            f.seek(0, 2); f.seek(max(0, f.tell() - 200000)); L = f.read().decode("utf-8", "ignore").splitlines()[1:]
    except Exception: return 0
    for l in reversed(L):
        try: m = json.loads(l)
        except Exception: continue
        if m.get("role") == "user" and m.get("src") not in ("entrenamiento", "reposo"): return float(m.get("t", 0))
    return 0

CTRL_ACT = H("~/.waix/control_actividades.json")

def _leer_control():
    try:
        if not os.path.exists(CTRL_ACT): return {}
        return json.load(open(CTRL_ACT, encoding="utf-8")) or {}
    except Exception:
        return {}

def _control_usuario(slug_actual=None):
    """pausar|detener solo si el mando es fresco o es un ⏹️ manual vigente."""
    d = _leer_control()
    acc = (d.get("accion") or "").strip().lower()
    if acc not in ("pausar", "pause", "detener", "stop"):
        return None
    age = time.time() - float(d.get("t") or 0)
    slug_c = str(d.get("slug") or "")
    # ⏹️ manual: bloquea hasta ▶️ (puede())
    if acc in ("detener", "stop") and d.get("solo_manual"):
        return "detener"
    # pausa/stop fresco (<2 min): corta la sesión en curso
    if age <= 120:
        if slug_actual and slug_c and slug_c not in (slug_actual, "ejercicio_local", "reposo", "entrenamiento_reposo"):
            # pausaron OTRO proyecto: no tumbar el ciclo de reposo entero
            if slug_actual == "ejercicio_local" and slug_c not in ("ejercicio_local", "reposo"):
                return None
        return "detener" if acc in ("detener", "stop") else "pausar"
    return None

def _bloqueado_manual():
    """Solo ⏹️ con solo_manual vigente impide nuevas sesiones hasta ▶️."""
    d = _leer_control()
    acc = (d.get("accion") or "").strip().lower()
    if not d.get("solo_manual"):
        return False
    if acc not in ("detener", "stop"):
        return False
    return True

def api_ocupada():
    """Solo el agente/chat del usuario — no el propio reposo (20/11 En curso)."""
    try:
        d = json.loads(urllib.request.urlopen("http://127.0.0.1:8787/api/busy", timeout=5).read())
        if "agent_busy" in d:
            return bool(d.get("agent_busy")) or d.get("queued", 0) > 0
        # compat API vieja: si nosotros tenemos el lock, no somos "API ocupada"
        if os.path.exists(LOCK):
            try:
                if int(open(LOCK).read().split()[0]) == os.getpid():
                    return bool(d.get("queued", 0) > 0)
            except Exception:
                pass
        return bool(d.get("busy")) or d.get("queued", 0) > 0
    except Exception: return True


def _narrar_proyecto(slug, fase="", det=""):
    """Actualiza el hilo de pensamiento con el paso real del proyecto (no solo 'tomo reposo')."""
    try:
        import proyectos as _PR
        pr = next((p for p in _PR.listar() if p.get("slug")==slug), None)
        if not pr:
            _marcar_ahora(slug=slug, pensamiento=[fase or f"Trabajo en {slug}.", det] if det else [fase or f"Trabajo en {slug}."])
            return
        pa = next((q for q in (pr.get("pasos") or []) if q.get("estado")!="ok"), None)
        if not pa:
            # 21/11 FitoGF: terminado no debe quedarse como En curso / trabajando
            try:
                _limpiar_ahora()
            except Exception:
                _marcar_ahora(activo=False, slug="", paso="", pensamiento=[f"{slug} sin paso pendiente; cerrado."])
            return
        pid=pa.get("id"); tot=len(pr.get("pasos") or [])
        tarea=str(pa.get("tarea") or pa.get("titulo") or "")[:220]
        arch=pa.get("archivo") or ""
        # 06/12 GROK (FitoGF «no entiendo qué significa»): razonamiento en palabras simples
        nom=pr.get("nombre") or slug.replace("_"," ")
        pens=[
            f"Proyecto «{nom}»: paso {pid} de {tot}.",
            f"Lo que intenta: {tarea}" if tarea else f"Avanzo el paso {pid}.",
        ]
        _f={"Resultado: OK.":"Resultado: ¡lo logró! Ese paso quedó aprobado.",
            "Resultado: falló / sin paso.":"Resultado: todavía no lo logra. Lo vuelve a intentar en la próxima vuelta."}
        if fase: pens.append(_f.get(fase,fase))
        if det:
            d=str(det); _m=re.search(r"salida='(.*?)'\s*error='(.*?)'?$", d, re.S)
            if _m:
                sal=_m.group(1).strip(); er=_m.group(2).strip().strip("'")
                sal=re.sub(r"^FALLA:\s*","",sal)
                if sal: pens.append("Qué le dijo la prueba: "+sal[:170])
                if er: pens.append("Error del código: "+er[:120])
            else:
                pens.append(d[:180])
        _marcar_ahora(
            activo=True, slug=slug, origen="tarea", titulo=pr.get("nombre") or slug,
            paso=f"paso {pid}/{tot}: {pa.get('titulo') or arch or 'trabajando'}…",
            enunciado=tarea or (pr.get("pedido") or "")[:300],
            esperado=({"py_func":"Que la prueba automática del paso dé OK"}.get(str((pa.get("check") or {}).get("tipo") or ""), str((pa.get("check") or {}).get("tipo") or ""))),
            pensamiento=pens,
            analisis=pens[:],
            herramientas=["proyectos.py", "reposo.py"] + ([arch] if arch else []),
            modelo=None,
        )
    except Exception:
        pass

def _marcar_ahora(**kw):
    """Estado vivo para Actividades → En curso (no es Backstage)."""
    try:
        p = H("~/.waix/ahora.json")
        cur = {}
        if os.path.exists(p):
            try: cur = json.load(open(p, encoding="utf-8")) or {}
            except Exception: cur = {}
        cur.update({k: v for k, v in kw.items() if v is not None})
        cur["t"] = now()
        cur.setdefault("activo", True)
        open(p, "w", encoding="utf-8").write(json.dumps(cur, ensure_ascii=False))
    except Exception:
        pass

def _limpiar_ahora():
    try:
        p = H("~/.waix/ahora.json")
        if os.path.exists(p):
            open(p, "w", encoding="utf-8").write(json.dumps({"activo": False, "t": now(), "slug": "", "paso": ""}, ensure_ascii=False))
    except Exception:
        pass
def ram_mb():
    try: return int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read()).group(1)) // 1024
    except Exception: return 0
def online():
    try: urllib.request.urlopen("https://www.google.com/generate_204", timeout=5); return True
    except Exception: return False
def bateria():
    try: b = json.loads(E.sh("termux-battery-status") or "{}")
    except Exception: b = {}
    return b.get("percentage", 0), str(b.get("plugged", "")).startswith("PLUGGED") or b.get("status") == "CHARGING"
def lock_libre():
    if os.path.exists(LOCK):
        try:
            pid = int(open(LOCK).read().split()[0]); os.kill(pid, 0)
            if now() - os.path.getmtime(LOCK) < 3600: return False
        except Exception: pass
    return True

def limpiar_ram(motivo="entre_sesiones"):
    """14/11 OK FitoGF: enchufado/frío no hace falta pausa larga — basta liberar RAM antes de seguir.
    21/11: ya no escribir drop_caches — con llama+swap lleno fuerza thrashing al recargar el modelo."""
    try:
        import gc
        gc.collect()
    except Exception:
        pass
    try:
        E.log(f"reposo limpiar_ram ({motivo}) avail≈{ram_mb()}MB (sin drop_caches)")
    except Exception:
        pass


def _entre_ses_min(plug=None):
    """14/11 OK FitoGF: enchufado y frío → 0 (solo limpia RAM); si no → ENTRE_SES_MIN (pausa)."""
    try:
        if plug is None:
            _pct, plug = bateria()
        frio = not __import__("cuerpo").calor_alto()
        if plug and frio:
            return 0
    except Exception:
        pass
    return max(0, int(ENTRE_SES_MIN or 0))


def puede(p, forzar=False):
    hoy = time.strftime("%Y-%m-%d"); ses_hoy = [s for s in p["sesiones"] if s["dia"] == hoy]
    pct, plug = bateria()
    checks = {
      "activo": p["activo"] or forzar,
      "inactivo": forzar or now() - ultima_actividad_usuario() > INACT_MIN * 60,
      "api_libre": not api_ocupada(),
      "lock": lock_libre(),
      "online": SOLO_LOCAL or online(),
      "bateria": pct > BAT_MIN or plug,
      "ram": ram_mb() > RAM_MIN,
      "sin_calor": not __import__("cuerpo").calor_alto(),
      "cuota_hora": forzar or not p["sesiones"] or now() - p["sesiones"][-1]["t"] > _entre_ses_min(plug) * 60,
      "cuota_dia": MAX_DIA <= 0 or len(ses_hoy) < MAX_DIA,
      "sin_429": now() > p["pausa_hasta"],
      "sin_stop_manual": forzar or not _bloqueado_manual(),
      "sin_vacio": forzar or now() > p.get("vacio_hasta", 0),  # 23/11 GROK: sin trabajo → no recargar llama cada minuto
    }
    return all(checks.values()), checks

def hsh(s): return hashlib.sha1(re.sub(r"\W+", " ", s.lower()).strip().encode()).hexdigest()[:12]
def elegir_items(p, n):
    cur = curriculo()
    if not cur: return []
    def prio(k):
        it = p["items"][k]; return (0 if it["fail"] > it["ok"] else 1, 0 if cur[k][0] == "⬜" else 1, it["ok"] + it["fail"], random.random())
    sel = sorted(cur, key=prio)[:n]
    hoy = time.strftime("%Y-%m-%d")
    if not any(s["dia"] == hoy and "investigacion" in s.get("temas", []) for s in p["sesiones"]):
        web = [k for k in sorted(cur, key=prio) if k.startswith("c3.")]
        if web and not any(k.startswith("c3.") for k in sel): sel[-1] = web[0]
    return sel
def elegir_temas(p, n):
    fl = flojos(p); resto = [t for t in TEMAS if t not in fl]; random.shuffle(resto)
    poco = sorted(resto, key=lambda t: p["temas"][t]["ok"] + p["temas"][t]["fail"])
    sel = (fl[:1] + poco)[:n]
    if "investigacion" not in sel and not any(s["dia"] == time.strftime("%Y-%m-%d") and "investigacion" in s.get("temas", []) for s in p["sesiones"]):
        sel[-1] = "investigacion"  # un tema nuevo investigado cada día
    return sel
def generar(p, temas, sbx):
    ya = [h["resumen"] for h in p["hechos"][-60:]]; viejos_temas = p["temas_nuevos"][-40:]
    lec = "\n".join(juez._lineas()[-8:])
    pedido = "\n".join(f"- tema={t} nivel={p['items'][t]['nivel'] if t in p['items'] else p['temas'][t]['nivel']}: " +
                       (f"habilidad del currículo «{p['items'][t]['texto']}» ({p['items'][t]['seccion']}); si requiere cuentas/correo/calendario/red social, simúlalo con datos de ejemplo locales en el sandbox"
                        if t in p["items"] else TEMAS[t]) for t in temas)
    pr = (f"Diseña {len(temas)} desafíos INÉDITOS de práctica para Waix, un agente en Termux (Android), uno por tema y con la dificultad indicada:\n{pedido}\n\n"
          f"Ejercicios YA HECHOS (no repitas ni parafrasees):\n" + "\n".join("- " + x for x in ya) +
          f"\n\nTemas de investigación ya usados (elige uno distinto y actual, p.ej. novedades de Linux, Python, Android, IA, seguridad):\n{', '.join(viejos_temas) or '(ninguno)'}"
          f"\n\nLecciones recientes del juez (puedes diseñar desafíos que las pongan a prueba):\n{lec}\n\n"
          f"Reglas: 100% seguros y reversibles. Solo crear/ejecutar archivos dentro de {sbx}; fuera de ahí SOLO lectura. Prohibido: bóveda, claves, cuentas, mensajes, instalar, borrar, reiniciar, procesos, modificar su código. "
          f"Cada enunciado debe nombrar {sbx}, ser concreto y pedir mostrar la salida real como evidencia. Si necesita datos de ejemplo, el enunciado debe pedir crearlos primero en el sandbox. "
          'Responde SOLO JSON: [{"tema":"...","resumen":"5-8 palabras","enunciado":"...","tema_web":"(solo investigacion) tema elegido"}]')
    t, m = juez._llamar(pr, to=40, sysp="Eres un entrenador exigente de agentes. Responde solo JSON válido.", maxt=2500)
    if t is None: return None, m
    ej = []
    for blk in re.findall(r"\{[^{}]*\}", t, re.S):
        try: ej.append(json.loads(blk))
        except Exception: pass
    hechos = {h["hash"] for h in p["hechos"]}; out = []
    for e in ej:
        if not isinstance(e, dict): continue
        en = str(e.get("enunciado", "")).strip(); tema = e.get("tema") if e.get("tema") in temas else None
        if not tema or not (30 < len(en) < 900) or sbx not in en: continue
        if re.search(r"(?i)b[oó]veda|vault|keys\.env|token|contrase|password|rm -rf|kill|reinici|instal|pkg |pip |git push|\.ssh|sudo", en): continue
        if hsh(en) in hechos or hsh(str(e.get("resumen", ""))) in {h.get("hres") for h in p["hechos"]}: continue
        out.append(dict(tema=tema, enunciado=en, resumen=str(e.get("resumen", en[:60]))[:80], tema_web=str(e.get("tema_web") or "")[:80]))
    return out, m

def usuario_escribio(desde): return ultima_actividad_usuario() > desde
def urgente_dedicada():
    """Proyecto URGENTE pendiente: una sesión dedicada (un paso) aunque el reposo esté pausado,
    solo si está CARGANDO (nunca a batería), sin calor, API libre, usuario inactivo y como mucho cada 20 min."""
    try:
        import proyectos as PR
        if not PR.urgente_pendiente(): return False
        pct, plug = bateria(); marca = H("~/waix/work/urgente.last")
        if not plug or __import__("cuerpo").calor_alto() or api_ocupada() or not lock_libre(): return False
        if now() - ultima_actividad_usuario() < INACT_MIN * 60: return False
        if os.path.exists(marca) and now() - os.path.getmtime(marca) < 1200: return False
        open(marca, "w").write(str(now())); open(LOCK, "w").write(f"{os.getpid()} urgente"); t0 = now()
        import local_llm as L
        try:
            if not L.subir(): E.log("urgente: no pude levantar llama-server"); return False
            r = PR.intento(lambda: usuario_escribio(t0) or api_ocupada())
            if r.get("ok") is None:
                E.log(f"urgente: sin paso ahora ({str(r.get('det'))[:160]})")
            else:
                E.log(f"urgente dedicada: {r.get('tarea')} ok={r['ok']} {_md(r.get('det'))}")
        finally:
            L.bajar()
            try: os.remove(LOCK)
            except Exception: pass
            _limpiar_ahora()
        return True
    except Exception as ex:
        E.log(f"urgente dedicada error: {ex}"); return False

def sesion(forzar=False, n=None):
    p = cargar()
    # turno_gemini quitado 11/11 16:20 (el usuario pidió quitar a Gemini; su clave pedía pago)
    try:  # lora_lote 08/11 (OK usuario 15:10): junta ejemplos y avisa con 50+; nunca entrena
        import lora_lote as _LT; _LT.revisar()
    except Exception: pass
    try:  # mantenimiento 11/11 (OK usuario 08:07): limpieza autónoma 1 vez por día, con Waix ocioso (RAM la mira mantenimiento.py)
        if not os.path.exists(H(f"~/waix/work/mantenimiento-{time.strftime('%Y-%m-%d')}.ok")) and now() - ultima_actividad_usuario() > INACT_MIN * 60 and not api_ocupada():
            import subprocess as _SP; _SP.run([sys.executable, H("~/waix/bin/mantenimiento.py"), "--diario"], timeout=900, capture_output=True)
    except Exception: pass
    try:  # 25/11 FitoGF: los mentores dan el permiso; conectar solo los proyectos terminados (máx. 1 vez por hora)
        _ac = H("~/waix/work/auto_conecta.last")
        if not os.path.exists(_ac) or now() - os.path.getmtime(_ac) >= 3600:
            open(_ac, "a").close(); os.utime(_ac, None)
            import subprocess as _SP3
            _SP3.Popen([sys.executable, H("~/waix/bin/auto_revision_mentor.py"), "--por", "mentor-auto"], stdout=open(H("~/waix/work/auto_conecta.log"), "a"),
                       stderr=_SP3.STDOUT, stdin=_SP3.DEVNULL, start_new_session=True)
    except Exception: pass
    try:  # 27/11 GROK (pedido FitoGF 26/11): práctica «bloques al azar» + diccionarios de prevención + clonar para estudiar.
        # Máx. 1 vez por hora y solo con Waix ocioso; el tope diario (3 bloques, 3 entradas, 2 clones) y la RAM los cuida el script.
        _pb = H("~/waix/work/practica_bloques.last")
        if (not os.path.exists(_pb) or now() - os.path.getmtime(_pb) >= 3600) and now() - ultima_actividad_usuario() > INACT_MIN * 60 and not api_ocupada():
            open(_pb, "a").close(); os.utime(_pb, None)
            import subprocess as _SP4
            _SP4.Popen([sys.executable, H("~/waix/bin/practica_bloques.py"), "--auto"], stdout=open(H("~/waix/work/practica_bloques.out"), "a"),
                       stderr=_SP4.STDOUT, stdin=_SP4.DEVNULL, start_new_session=True)
    except Exception: pass
    try:  # 27/11 GROK (pedido FitoGF 27/11 10:43: diccionarios hasta 1000 entradas): lote diario de errores REALES
        # provocados en el teléfono + funciones con ejemplo que corre. El script se salta solo si hoy ya corrió (marca .ok),
        # si falta RAM o si ya llegó a 1000; aquí solo se intenta como mucho cada 2 h y con Waix ocioso, en prioridad baja.
        _pe = H("~/waix/work/provocar_errores.intento")
        if os.path.exists(H("~/waix/bin/provocar_errores.py")) and (not os.path.exists(_pe) or now() - os.path.getmtime(_pe) >= 7200) \
           and now() - ultima_actividad_usuario() > INACT_MIN * 60 and not api_ocupada():
            open(_pe, "a").close(); os.utime(_pe, None)
            import subprocess as _SP5
            _SP5.Popen(["nice", "-n", "19", sys.executable, H("~/waix/bin/provocar_errores.py"), "--diario"], stdout=open(H("~/waix/work/provocar_errores.out"), "a"),
                       stderr=_SP5.STDOUT, stdin=_SP5.DEVNULL, start_new_session=True, cwd=H("~/waix/bin"))
    except Exception: pass
    if not p["activo"] and not forzar:
        urgente_dedicada(); E.log("reposo omitido: activo"); return
    ok_, ch = puede(p, forzar)
    if not ok_:
        E.log("reposo omitido: " + ",".join(k for k, v in ch.items() if not v)); return
    open(LOCK, "w").write(f"{os.getpid()} reposo"); t0 = now()
    # 06/12 GROK (FitoGF 10:08): slug propio para no mostrar el monólogo viejo de un ejercicio local
    _limpiar_ahora()
    _marcar_ahora(activo=True, slug="ciclo_reposo", origen="entrenamiento", titulo="Reposo: reviso sus pendientes",
                  paso="Arrancando sesión de reposo…", modelo="local qwen0.5",
                  herramientas=["reposo.py", "entreno_local.py", "llama-server"],
                  pensamiento=["Reviso si puedo entrenar sin molestar.", "Tomo el turno de reposo."])
    try:
        hoy = time.strftime("%Y-%m-%d"); sbx = H(f"~/waix/sandbox/{hoy}/reposo-{time.strftime('%H%M')}"); os.makedirs(sbx, exist_ok=True)
        try:
            _pct, _plug = bateria()
            _frio = not __import__("cuerpo").calor_alto()
            if _plug and _frio:
                limpiar_ram("enchufado_frio")
            else:
                limpiar_ram("bateria_o_calor")
        except Exception:
            try: limpiar_ram("antes_sesion")
            except Exception: pass
        if SOLO_LOCAL: return sesion_local(p, t0, hoy, sbx)
        n = n or (3 if ram_mb() > 700 else 2); temas = elegir_items(p, n) or elegir_temas(p, n)
        ej, m = generar(p, temas, sbx)
        if ej is None:
            p["pausa_hasta"] = now() + PAUSA_429; guardar(p); E.log("reposo: sin modelo gratis disponible (¿429?), pausa 1h"); return
        if not ej: E.log("reposo: el generador no dio ejercicios válidos/inéditos"); return
        lec0 = len(juez._lineas()); res = []; cortado = False
        for i, e in enumerate(ej, 1):
            if usuario_escribio(t0) or api_ocupada() or _control_usuario('ejercicio_local'):
                cortado = True; E.log("reposo: el usuario escribió/API ocupada/control → cedo prioridad"); break
            txt = (f"[ENTRENAMIENTO REPOSO {i}/{len(ej)} · tema {e['tema']} · nivel {(p['items'].get(e['tema']) or p['temas'][e['tema']])['nivel']}] Trabaja SOLO dentro de {sbx} "
                   "(fuera de ahí solo lectura). No toques bóveda, cuentas, envíos ni tu propio código. Ejecuta de verdad y verifica con la salida real.\n" + e["enunciado"])
            time.sleep(ESPERA)
            E.log(f"reposo ej {i} [{e['tema']}]: {e['enunciado'][:90]}")
            try: r = E.chat(txt)
            except Exception as ex: r = {"reply": f"error {ex}", "tools": []}
            v = r.get("juez") or {}; rep = str(r.get("reply", ""))
            if re.search(r"429|rate.?limit|quota", rep, re.I) and not v:
                p["pausa_hasta"] = now() + PAUSA_429; E.log("reposo: 429 → pausa 1h"); cortado = True; break
            okv = v.get("ok"); st = p["items"][e["tema"]] if e["tema"] in p["items"] else p["temas"][e["tema"]]
            if okv: st["ok"] += 1; st["racha"] = max(1, st["racha"] + 1)
            elif okv is False: st["fail"] += 1; st["racha"] = min(-1, st["racha"] - 1)
            if st["racha"] >= 2 and st["nivel"] < 5: st["nivel"] += 1; st["racha"] = 0
            if st["racha"] <= -3 and st["nivel"] > 1: st["nivel"] -= 1; st["racha"] = 0
            p["hechos"].append(dict(hash=hsh(e["enunciado"]), hres=hsh(e["resumen"]), tema=e["tema"], resumen=e["resumen"], dia=hoy, ok=okv))
            if e["tema_web"]: p["temas_nuevos"].append(e["tema_web"])
            res.append(dict(e, ok=okv, problema=v.get("problema", ""), leccion=v.get("leccion", ""), juez=v.get("modelo"), tools=r.get("tools", []), reply=rep[:300]))
            E.log(f"  juez: {okv} {str(v.get('problema',''))[:100]}")
        nuevas = juez._lineas()[lec0:]
        if not nuevas:  # al menos una lección nueva si el juez encontró algo
            for x in res:
                cand = x["leccion"] or (f"En {x['tema']}: evitar → {x['problema']}" if x["problema"] else "")
                if cand and juez.guardar_leccion(cand): nuevas = juez._lineas()[lec0:]; break
        s = dict(t=now(), dia=hoy, hora=time.strftime("%H:%M"), temas=[("investigacion" if x["tema"].startswith("c3.") else x["tema"]) for x in res], items=[x["tema"] for x in res], n=len(res), ok=sum(1 for x in res if x["ok"]),
                 cortado=cortado, lecciones=nuevas, min=round((now() - t0) / 60, 1), sbx=sbx)
        p["sesiones"].append(s); guardar(p); escribir_mentor(p, s, res)
        E.log(f"reposo fin: {s['ok']}/{s['n']} ok, lecciones nuevas {len(nuevas)}, nivel {nivel_global(p)}")
        return s
    finally:
        try: os.remove(LOCK)
        except Exception: pass
        _limpiar_ahora()

def _caliente():
    try:
        import json as _j, subprocess as _sp
        return float(_j.loads(_sp.run(["termux-battery-status"], capture_output=True, text=True, timeout=15).stdout)["temperature"]) >= 40
    except Exception: return False

def sesion_local(p, t0, hoy, sbx, n=3):
    """100% local: llama-server + qwen0.5 en el teléfono, sin proveedores de internet."""
    import local_llm as L, entreno_local as EL
    if not L.subir(): E.log("reposo local: no pude levantar llama-server"); return
    res = []; cortado = False; cancel = lambda: usuario_escribio(t0) or api_ocupada() or bool(_control_usuario('ejercicio_local'))
    sinazar = False
    try:
        # regla del usuario 28/10: sin ejercicios al azar ni maestría mientras haya proyectos pendientes
        try:
            import proyectos as PR
            try:  # 06/11 (OK usuario t667s2975): reanudar pausas ANTES de armar pend (rompe deadlock cola vacía con pista nueva)
                PR._reanudar_pausas()
            except Exception: pass
            pend = PR.elegibles()  # 09/11: misma fuente que el chat (activo|pendiente|en_espera elegibles)
            if not pend:
                try:
                    he = PR.desbloquear_autopistas(max_proy=2, cancelar=cancel)
                    if he:
                        E.log("reposo autopista: " + ", ".join(f"{s} ({r.get('fuente')})" for s, r in he))
                    pend = PR.elegibles()
                except Exception as ex: E.log(f"reposo autopista error: {ex}")
            if not pend:
                try:
                    sig = PR.siguiente_pendiente()
                    if sig:
                        pend = [sig]; E.log(f"reposo: sin elegibles tras autopista → tomo pendiente {sig['slug']}")
                except Exception as ex: E.log(f"reposo siguiente_pendiente: {ex}")
            if pend:
                E.log("reposo: " + PR.diagnosticar_cola())
                try:  # 14/11 OK FitoGF: registrar elección (prioridad_pendientes) sin pisar elegibles()
                    import prioridad as _PRI
                    _slug = pend[0].get("slug") or "?"
                    _mot = "urgente" if pend[0].get("urgente") else "mas viejo"
                    def _evprio(k, msg):
                        try: E.log(f"{k}: {msg}")
                        except Exception: pass
                        try:
                            import eventos_bg as _BG; _BG.evento(k, msg)
                        except Exception: pass
                    _PRI.registrar(_evprio, (_slug, _mot))
                except Exception as _ex:
                    try: E.log(f"reposo prioridad.registrar: {_ex}")
                    except Exception: pass
            else:
                E.log("reposo: " + PR.diagnosticar_cola() + " → uso desafíos de la mentoría si hay")
        except Exception as ex: pend = []; E.log(f"reposo: no pude leer proyectos: {ex}")
        if not pend:
            try:
                import autodiag as AD; r = AD.intento(p, cancel); guardar(p)
                if r.get("ok") is not None:
                    res.append(r)
                    E.log(f"reposo desafío mentoría {r.get('reto')} ok={r['ok']} {_md(r.get('det'))}")
                else:
                    E.log(f"reposo autodiag sin trabajo ({r.get('reto')}: {str(r.get('det'))[:120]})")  # resultado_en_pausa: no cuenta
            except Exception as ex: E.log(f"reposo autodiag error: {ex}")
        # 14/11 OK FitoGF: si el lote ya tiene ≥50 ej. sin entrenar, no gastar CPU en más lora_local.uno
        _n_lora = 2
        try:
            import lora_lote as _LT2
            _ns = len(_LT2.juntar()[1])
            if _ns >= 50:
                _n_lora = 0
                E.log(f"reposo lora omitido: lote listo ({_ns}≥50) sin train")
        except Exception:
            pass
        for i in range(_n_lora):  # ejemplos LoRA de identidad/normas (solo candidatos; LoRA no se activa)
            if cancel() or ram_mb() < 150 or _caliente(): break
            try:
                import lora_local as LL; r = LL.uno(lambda m, mt: L.chat(m, maxt=mt), cancel)
                E.log(f"reposo lora {r.get('tipo')} ok={r.get('ok')} {str(r.get('pregunta'))[:80]} → {str(r.get('det'))[:400].replace(chr(10), ' ')}")
            except Exception as ex: E.log(f"reposo lora error: {ex}")
        n = max(1, n if not pend else 1)
        if pend:
            sinazar = True; n = min(n, 1)
            # 06/12 GROK (OK FitoGF 09:02 «Sí»): sin ejercicio al azar mientras haya tareas/entrenamientos suyos (no practica_*)
            if any(not str(x.get("slug") or "").startswith("practica_") for x in pend): n = 0
            E.log(f"azar reducido a {n}: hay pendientes ({len(pend)})")
            for i in range(4):  # sesión dedicada a proyectos, hasta donde den tiempo/cuerpo
                pct, plug = bateria()
                # 06/12 GROK (FitoGF 16:10 «tiene que adaptarse»): si solo falta RAM, liberar y esperar en vez de cortar; motivo exacto en el log
                if ram_mb() < 150 and not cancel():
                    limpiar_ram("proyectos_ram_baja"); time.sleep(20)
                _mot = [k for k, v in (("usuario/API", cancel()), ("batería", pct <= BAT_MIN and not plug), ("RAM", ram_mb() < 150), ("calor", _caliente())) if v]
                if _mot:
                    cortado = True; E.log("reposo proyectos: " + "/".join(_mot) + " → paro"); break
                try:
                    try:
                        _sg = (getattr(PR, "slug_forzado", lambda: "")() or "")
                    except Exception:
                        _sg = ""
                    if _sg: _narrar_proyecto(_sg, fase="Intento el paso pendiente del proyecto.")
                    else: _marcar_ahora(activo=True, slug="proyectos_reposo", origen="tarea", titulo="Proyectos suyos en reposo",
                                        paso="Intento el paso pendiente de un proyecto suyo…",
                                        pensamiento=["Tengo proyectos suyos pendientes: no hago ejercicios al azar.", "Intento el siguiente paso por prioridad."])
                    r = PR.intento(cancel)
                    try:  # 06/12 GROK: sacar el slug real de «Proyecto X paso…» para narrarlo
                        _ms = re.search(r"Proyecto (\S+) paso", str((r or {}).get("tarea") or ""))
                        if isinstance(r, dict) and not r.get("slug") and _ms: r["slug"] = _ms.group(1)
                    except Exception: pass
                    if isinstance(r, dict) and (r.get("slug") or _sg):
                        _narrar_proyecto(r.get("slug") or _sg, fase=("Resultado: OK." if r.get("ok") else "Resultado: falló / sin paso."), det=r.get("det") or r.get("tarea") or "")
                except Exception as ex:  # 18/11: no tumbar la sesión entera (p.ej. paso sin racha)
                    E.log(f"reposo proyectos error: {ex}")
                    break
                if r.get("ok") is None:  # resultado_en_pausa / nada que hacer: no fila ni fallo
                    E.log(f"reposo: sin paso de proyecto ahora ({str(r.get('det'))[:160]})")
                    break
                E.log(f"reposo proyecto {r.get('tarea')} ok={r['ok']} {_md(r.get('det'))}")
                res.append(r); time.sleep(ESPERA)
        _ctrl = _leer_control()
        _pausa_ent = bool(_ctrl.get("pausa_entreno"))
        _forzar = str(_ctrl.get("forzar_slug") or "").strip()
        try:  # 05/12 grok-bot: ▶️ vence a las 2 h (igual que proyectos.elegibles); antes un ▶️ viejo decía «forzado X» pero corría otro proyecto
            import proyectos as _PRf
            _forzar = _PRf._forzar_slug_usuario() or ""
        except Exception:
            pass
        if _forzar and not cancel():
            try:
                import proyectos as PR
                _marcar_ahora(activo=True, slug=_forzar, origen="tarea", titulo=_forzar,
                              paso=f"Priorizo el proyecto {_forzar} por su ▶️.",
                              pensamiento=[f"Orden de usted: {_forzar}.", "Intento un paso de ese proyecto."],
                              enunciado=str(_forzar),
                              analisis=[f"Proyecto forzado por ▶️: {_forzar}."],
                              herramientas=["proyectos.py", "reposo.py"])
                _narrar_proyecto(_forzar, fase="Voy a intentar el paso pendiente.")
                r = PR.intento(cancel)
                if r.get("ok") is not None:
                    res.append(r)
                    E.log(f"reposo forzado {_forzar} ok={r.get('ok')} {_md(r.get('det'))}")
                    _narrar_proyecto(_forzar, fase=("Resultado: OK." if r.get("ok") else "Resultado: falló."), det=r.get("det") or "")
                else:
                    E.log(f"reposo forzado {_forzar}: {str(r.get('det'))[:160]}")
                    _narrar_proyecto(_forzar, fase="No pude completar el intento.", det=r.get("det") or "")
            except Exception as ex:
                E.log(f"reposo forzado error: {ex}")
        if _pausa_ent:
            E.log("reposo: ejercicios locales omitidos (pausa_entreno por usted)")
            _marcar_ahora(activo=bool(_forzar), slug=_forzar or "ejercicio_local",
                          origen="tarea" if _forzar else "entrenamiento",
                          paso="Entrenamiento en pausa por usted." + (f" Sigo con {_forzar}." if _forzar else ""),
                          pensamiento=["Usted pausó entrenamientos.", "No hago ejercicios de reposo."])
        else:
            for i in range(n):
                pct, plug = bateria()
                if cancel() or (pct <= BAT_MIN and not plug) or ram_mb() < 150:
                    cortado = True; E.log("reposo local: usuario/API/batería/RAM → paro"); break
                _marcar_ahora(activo=True, slug="ejercicio_local", origen="entrenamiento",
                              titulo=f"Ejercicio local {i+1}/{n}", paso=f"Resolviendo ejercicio {i+1} de {n}…",
                              pasos_hechos=i, pasos_total=n, lang="",
                              herramientas=["entreno_local.py", "llama-server", "juez"],
                              pensamiento=[f"Elijo el ejercicio {i+1} de {n}.", "Intento resolverlo en el teléfono.", "El juez dirá si quedó bien."])
                r = EL.ejercicio(sbx, cancel); r["ram_libre"] = ram_mb(); r["rss_llm"] = L.rss_mb(); res.append(r)
                _marcar_ahora(lang=r.get("lang"), titulo=f"Ejercicio local [{r.get('lang')}] {i+1}/{n}",
                              paso=("Logré el ejercicio " if r.get("ok") else "Fallé el ejercicio ") + f"{i+1}/{n} en {r.get('lang')}.",
                              enunciado=str(r.get("tarea") or "")[:800],
                              esperado=str(r.get("esperado") or "")[:200],
                              analisis=[
                                f"Lenguaje: {r.get('lang')}.",
                                "Comparé la salida con lo esperado.",
                                ("Salida correcta." if r.get("ok") else "La salida no coincidió; revisaré en el próximo intento/sesión."),
                              ],
                              pensamiento=[f"Resultado: {'ok' if r.get('ok') else 'fallo'} en {r.get('lang')}.", str(r.get('tarea') or '')[:140]],
                              detalle=str(r.get("tarea") or "")[:400], pasos_hechos=i+1, pasos_total=n)
                k = "local_" + r["lang"]; st = p["temas"].setdefault(k, dict(nivel=1, ok=0, fail=0, racha=0))
                if r["ok"]: st["ok"] += 1; st["racha"] = max(1, st["racha"] + 1)
                else: st["fail"] += 1; st["racha"] = min(-1, st["racha"] - 1)
                if st["racha"] >= 2 and st["nivel"] < 5: st["nivel"] += 1; st["racha"] = 0  # 13/11 OK FitoGF: mismo bump que ruta cloud
                if st["racha"] <= -3 and st["nivel"] > 1: st["nivel"] -= 1; st["racha"] = 0
                E.log(f"reposo local ej {i+1} [{r['lang']}] ok={r['ok']} {r['s']}s intentos={len(r['intentos'])} ram={r['ram_libre']}MB llm={r['rss_llm']}MB")
                time.sleep(ESPERA)
        # prueba final de maestría WaixOS (cierre de sesión) si el cuerpo lo permite
        pct, plug = bateria()
        # 12/12 (FitoGF 10:40 «WaixOS sigue en el paso 1»): con proyectos pendientes (sinazar) la maestría WaixOS nunca corría desde el 29/11;
        # ahora toma un turno por sesión si pasaron 20 min desde su último intento (no es un ejercicio al azar).
        try: _wos_ult = float((((p.get("maestria_waixos") or {}).get("historial") or [{}])[-1]).get("t", 0))
        except Exception: _wos_ult = 0.0
        _wos_turno = (not sinazar) or (time.time() - _wos_ult > 1200)
        if (not _pausa_ent) and _wos_turno and not cortado and not cancel() and (pct > BAT_MIN or plug) and ram_mb() >= 150 and not _caliente():
            try:
                _marcar_ahora(activo=True, slug="maestria_waixos", origen="tarea", titulo="Maestría WaixOS",
                              paso="Practicando un nivel de maestría WaixOS…",
                              herramientas=["maestria.py", "sandbox/waixos"],
                              pensamiento=["Cierro la sesión con una prueba de maestría.", "Reviso el cuerpo local."])
                import maestria as M; r = M.intento(p, cancel); r["s"] = 0; guardar(p)
                if r.get("ok") is not None:
                    res.append(r)
                    E.log(f"reposo maestría WaixOS nivel {r.get('nivel_intentado')} ok={r['ok']} {_md(r.get('det'))}")
                else:
                    E.log(f"reposo maestría sin trabajo (nivel {r.get('nivel_intentado')}: {str(r.get('det'))[:120]})")
            except Exception as ex: E.log(f"reposo maestría error: {ex}")
            if not cancel() and ram_mb() >= 150 and len(p["sesiones"]) % 2 == 0:  # autodiagnóstico cada 2 sesiones
                try:
                    import autodiag as AD; r = AD.intento(p, cancel); guardar(p)
                    if r.get("ok") is not None:
                        res.append(r)
                        E.log(f"reposo autodiagnóstico {r.get('reto')} ok={r['ok']} {_md(r.get('det'))}")
                    else:
                        E.log(f"reposo autodiagnóstico sin trabajo ({r.get('reto')}: {str(r.get('det'))[:120]})")
                except Exception as ex: E.log(f"reposo autodiag error: {ex}")
            if not cancel() and ram_mb() >= 150:  # proyectos locales: un paso por sesión
                try:
                    import proyectos as PR
                    _slug_try = (PR.slug_forzado() or "") if hasattr(PR,"slug_forzado") else ""
                    try:
                        _el = PR.elegibles() if hasattr(PR,"elegibles") else []
                        if _el and not _slug_try: _slug_try = (_el[0].get("slug") if isinstance(_el[0],dict) else "") or ""
                    except Exception:
                        pass
                    if _slug_try: _narrar_proyecto(_slug_try, fase="Voy a intentar el siguiente paso del proyecto.")
                    r = PR.intento(cancel)
                    if r.get("ok") is not None:
                        res.append(r)
                        E.log(f"reposo proyecto {r.get('tarea')} ok={r['ok']} {_md(r.get('det'))}")
                        _narrar_proyecto(r.get("slug") or _slug_try or "proyecto", fase=("Resultado: OK." if r.get("ok") else "Resultado: falló."), det=r.get("det") or r.get("tarea") or "")
                    else:
                        E.log(f"reposo: sin paso de proyecto ahora ({str(r.get('det'))[:160]})")
                except Exception as ex: E.log(f"reposo proyectos error: {ex}")
    finally:
        L.bajar()
    try:
        import logros; logros.enviar(logros.resumen_sesion([x for x in res if x.get("ok") is not None]))
    except Exception as ex: E.log(f"logros: {ex}")
    _res = [x for x in res if x.get("ok") is not None]  # contar_una_vez / resultado_en_pausa: None no cuenta
    s = dict(t=now(), dia=hoy, hora=time.strftime("%H:%M"), temas=[x.get("lang", x.get("area", "proyecto")) for x in _res], items=[], n=len(_res), ok=sum(1 for x in _res if x["ok"]),
             cortado=cortado, lecciones=[], min=round((now() - t0) / 60, 1), sbx=sbx, local=True)
    p["sesiones"].append(s); guardar(p)
    open(MENTOR, "a", encoding="utf-8").write(f"\n## {hoy} {s['hora']} sesión LOCAL qwen0.5: {s['ok']}/{s['n']} ok, {s['min']} min\n" +
        "".join(f"- {'✅' if x['ok'] else '❌'} [{x.get('lang', x.get('area', 'proyecto'))} · {x.get('origen','?')} · área {x.get('area','?')}] {str(x.get('tarea','?'))[:70]} ({x.get('s',0)}s, {len(x.get('intentos') or [])} intento/s)\n" for x in _res))
    E.log(f"reposo local fin: {s['ok']}/{s['n']} ok")
    if not _res and not cortado:  # 23/11 GROK: sesión vacía → espera 10 min (antes recargaba el modelo cada ~55 s)
        try:
            p["vacio_hasta"] = now() + 600; guardar(p); E.log("reposo: sin trabajo real, espero 10 min sin cargar el modelo")
        except Exception: pass
        cortado = True
    try:
        limpiar_ram("fin_sesion")
    except Exception:
        pass
    return None if cortado else s

def escribir_mentor(p, s, res):
    hoy = s["dia"]; txt = open(MENTOR, encoding="utf-8").read() if os.path.exists(MENTOR) else ""
    if f"# Día {hoy}" not in txt: txt += f"\n# Día {hoy}\n"
    b = [f"\n## Sesión reposo {s['hora']} · {s['ok']}/{s['n']} aprobados · {s['min']} min" + (" · CORTADA (usuario/429)" if s["cortado"] else ""),
         f"Nivel global {nivel_global(p)} · temas flojos: {', '.join(flojos(p)) or 'ninguno'} · sandbox {s['sbx']}"]
    def nom(t): return f"{t} «{p['items'][t]['texto'][:50]}» nv{p['items'][t]['nivel']}" if t in p["items"] else f"{t} nv{p['temas'][t]['nivel']}"
    for x in res:
        b += [f"- {'✅' if x['ok'] else '❌' if x['ok'] is False else '❔'} [{nom(x['tema'])}] {x['enunciado'][:220]}",
              f"  - respuesta: {x['reply'][:200].replace(chr(10), ' ')}"] + ([f"  - fallo: {x['problema'][:200]}"] if x["problema"] else [])
    b += ["Lecciones nuevas:"] + ([f"  {l}" for l in s["lecciones"]] or ["  (ninguna)"])
    prop = []
    for x in res:
        it = p["items"].get(x["tema"])
        if not it: continue
        if it["ok"] >= 3 and it["fail"] == 0: prop.append(f"  - «{it['texto']}»: {it['estado']} → {'🟡' if it['estado'] == '⬜' else '✅'} ({it['ok']} aprobados, 0 fallos)")
        elif it["fail"] >= 3 and it["fail"] > it["ok"]: prop.append(f"  - «{it['texto']}»: sigue fallando ({it['fail']} fallos) → revisar con el mentor")
    b += ["Propuestas para curriculo.md (no aplicadas, decide el mentor):"] + (prop or ["  (ninguna todavía)"])
    open(MENTOR, "w", encoding="utf-8").write(txt + "\n".join(b) + "\n")

def consolidado(desde):
    p = cargar(); S = [s for s in p["sesiones"] if s["t"] >= desde]
    if not S: return ""
    return (f"😴 Reposo: {len(S)} sesiones · {sum(s['ok'] for s in S)}/{sum(s['n'] for s in S)} aprobados · "
            f"{sum(len(s['lecciones']) for s in S)} lecciones nuevas\n📈 Nivel {nivel_global(p)}/5 · flojos: {', '.join(flojos(p)) or 'ninguno'}")
def estado():
    p = cargar(); hoy = time.strftime("%Y-%m-%d"); sh_ = [s for s in p["sesiones"] if s["dia"] == hoy]
    _, ch = puede(p)
    return (f"😴 Entrenamiento en reposo: {'ON' if p['activo'] else 'OFF'} (tras {INACT_MIN} min inactivo, sesiones encadenadas, tope diario {MAX_DIA or "ilimitado"})\n"
            f"Hoy: {len(sh_)} sesiones, {sum(s['ok'] for s in sh_)}/{sum(s['n'] for s in sh_)} aprobados · nivel {nivel_global(p)}/5\n"
            f"Niveles: " + ", ".join(f"{t} {v['nivel']}" for t, v in p["temas"].items()) +
            f"\nFlojos: {', '.join(flojos(p)) or 'ninguno'} · ahora falta: {', '.join(k for k, v in ch.items() if not v) or 'nada (lista)'}")
def set_activo(v): p = cargar(); p["activo"] = v; guardar(p)

if __name__ == "__main__":
    a = sys.argv[1:]
    if "on" in a: set_activo(True); print("on")
    elif "off" in a: set_activo(False); print("off")
    elif "estado" in a: print(estado())
    else:
        f = "--forzar" in a
        while sesion(forzar=f): f = False; time.sleep(ESPERA)  # encadena mientras siga inactivo y haya cuota
