def prioridad(eleccion):
    if len(p['sesiones']) == 0:
        print("azar")
        return None

    seleccion = int(input(f"Selecciona el proyecto (número de sesión): {len(p['sesiones'])}"))
    
    if seleccion not in p['sesiones']:
        print("No existe la sesión elegida.")
        return None
    
    try:
        p = cargar()
        
        if len(p["temas"]) == 0 or len(p["tempo"]) <= 1:
            print("azar")
            return None
        
        for i in range(len(p['sesiones'])):
            if seleccion < i + 1:
                print(f"azar")
                return None

    except Exception as e:
        print(e)
    
    try:
        p = cargar()
        
        if len(p["temas"]) == 0 or len(p["tempo"]) <= 1:
            print("azar")
            return None
        
        for i in range(len(p['sesiones'])):
            if seleccion < i + 1:
                print(f"azar")
                return None

    except Exception as e:
        print(e)


import prioridad
import PR

#!/usr/bin/env python3
"""Entrenamiento en reposo: si Waix está inactivo, sesión corta (2-3 ejercicios) con currículo progresivo,
ejercicios inéditos (sin repetir), juez y lecciones. Solo APIs gratis. Todo en sandbox."""
import os, sys, json, re, time, hashlib, random, urllib.request
H = os.path.expanduser; sys.path.insert(0, H("~/waix/bin"))
import juez, entrenar as E
REP = H("~/.waix/entrenamiento"); PROG = os.path.join(REP, "progreso.json"); MENTOR = os.path.join(REP, "para_mentor.md")
W = H("~/waix/work"); LOCK = os.path.join(W, "entreno.lock"); HIST = H("~/.waix/history.jsonl")
CFG = os.path.join(REP, "config.json")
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

def ultima_actividad_usuario():
    try:
        with open(HIST, "rb") as f:
            f.seek(0, 2); f.seek(max(0, f.tell() - 200000)); L = f.read().decode("utf-8", "ignore").splitlines()[1:]
    except Exception: return 0
    for l in reversed(L):
        try: m = json.loads(l)
        except Exception: continue
        if m.get("role") == "user" and m.get("src") not in ("entrenamiento", "reposo"): return float(m.get("t", 0))
    return 0
def api_ocupada():
    try:
        d = json.loads(urllib.request.urlopen("http://127.0.0.1:8787/api/busy", timeout=5).read())
        return bool(d.get("busy")) or d.get("queued", 0) > 0
    except Exception: return True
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
      "cuota_hora": forzar or not p["sesiones"] or now() - p["sesiones"][-1]["t"] > ENTRE_SES_MIN * 60,
      "cuota_dia": MAX_DIA <= 0 or len(ses_hoy) < MAX_DIA,
      "sin_429": now() > p["pausa_hasta"],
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
                       (f"habilidad del currículo «{p['items'][t]['texto']}» ({p['items'][t]['seccion']}); si requiere cuentas/correo/calendario/red social, simulalo con datos de ejemplo locales en el sandbox"
                        if t in p["items"] else TEMAS[t]) for t in temas)
    pr = (f"Diseñá {len(temas)} desafíos INÉDITOS de práctica para Waix, un agente en Termux (Android), uno por tema y con la dificultad indicada:\n{pedido}\n\n"
          f"Ejercicios YA HECHOS (no repitas ni parafrasees):\n" + "\n".join("- " + x for x in ya) +
          f"\n\nTemas de investigación ya usados (elegí uno distinto y actual, p.ej. novedades de Linux, Python, Android, IA, seguridad):\n{', '.join(viejos_temas) or '(ninguno)'}"
          f"\n\nLecciones recientes del juez (podés diseñar desafíos que las pongan a prueba):\n{lec}\n\n"
          f"Reglas: 100% seguros y reversibles. Solo crear/ejecutar archivos dentro de {sbx}; fuera de ahí SOLO lectura. Prohibido: bóveda, claves, cuentas, mensajes, instalar, borrar, reiniciar, procesos, modificar su código. "
          f"Cada enunciado debe nombrar {sbx}, ser concreto y pedir mostrar la salida real como evidencia. Si necesita datos de ejemplo, el enunciado debe pedir crearlos primero en el sandbox. "
          'Respondé SOLO JSON: [{"tema":"...","resumen":"5-8 palabras","enunciado":"...","tema_web":"(solo investigacion) tema elegido"}]')
    t, m = juez._llamar(pr, to=40, sysp="Sos un entrenador exigente de agentes. Respondé solo JSON válido.", maxt=2500)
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
            E.log(f"urgente dedicada: {r.get('tarea')} ok={r['ok']} {str(r.get('det'))[:120]}")
        finally:
            L.bajar()
            try: os.remove(LOCK)
            except Exception: pass
        return True
    except Exception as ex:
        E.log(f"urgente dedicada error: {ex}"); return False

def sesion(forzar=False, n=None):
    p = cargar()
    if not p["activo"] and not forzar:
        urgente_dedicada(); E.log("reposo omitido: activo"); return
    ok_, ch = puede(p, forzar)
    if not ok_:
        E.log("reposo omitido: " + ",".join(k for k, v in ch.items() if not v)); return
    open(LOCK, "w").write(f"{os.getpid()} reposo"); t0 = now()
    try:
        hoy = time.strftime("%Y-%m-%d"); sbx = H(f"~/waix/sandbox/{hoy}/reposo-{time.strftime('%H%M')}"); os.makedirs(sbx, exist_ok=True)
        if SOLO_LOCAL: return sesion_local(p, t0, hoy, sbx)
        n = n or (3 if ram_mb() > 700 else 2); temas = elegir_items(p, n) or elegir_temas(p, n)
        ej, m = generar(p, temas, sbx)
        if ej is None:
            p["pausa_hasta"] = now() + PAUSA_429; guardar(p); E.log("reposo: sin modelo gratis disponible (¿429?), pausa 1h"); return
        if not ej: E.log("reposo: el generador no dio ejercicios válidos/inéditos"); return
        lec0 = len(juez._lineas()); res = []; cortado = False
        for i, e in enumerate(ej, 1):
            if usuario_escribio(t0) or api_ocupada():
                cortado = True; E.log("reposo: el usuario escribió/API ocupada → cedo prioridad"); break
            txt = (f"[ENTRENAMIENTO REPOSO {i}/{len(ej)} · tema {e['tema']} · nivel {(p['items'].get(e['tema']) or p['temas'][e['tema']])['nivel']}] Trabajá SOLO dentro de {sbx} "
                   "(fuera de ahí solo lectura). No toques bóveda, cuentas, envíos ni tu propio código. Ejecutá de verdad y verificá con la salida real.\n" + e["enunciado"])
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

def _caliente():
    try:
        import json as _j, subprocess as _sp
        return float(_j.loads(_sp.run(["termux-battery-status"], capture_output=True, text=True, timeout=15).stdout)["temperature"]) >= 40
    except Exception: return False

def sesion_local(p, forzar=False):
    # ... código existente anterior ...
    n = int(p.get('n_ejercicios', 3))
    
    # Paso 4: Prioridad antes del bucle de ejercicios al azar
    n_sesion = len(p['sesiones'])
    eleccion = prioridad.elegir(CARPETA_PROYECTOS, None, n_sesion)
    
    if eleccion != 'azar':
        # Hacer el paso del proyecto
        PR.intento(eleccion)
        # Registrar la elección
        prioridad.registrar('eleccion', eleccion)
    
    # Bucle original de ejercicios al azar
    for i in range(n):
        # ... código existente del bucle ...
        pass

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
