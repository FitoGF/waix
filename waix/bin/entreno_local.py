try:
    import monologo as _MONO
except Exception:
    _MONO=None
#!/usr/bin/env python3
"""Sesión de entrenamiento 100% local: ejercicios verificables generados en el teléfono,
el modelo local escribe el código, se ejecuta en sandbox y se comprueba la salida real.
Lo aprobado (o corregido) va a dataset.jsonl en formato chat para un LoRA futuro."""
import os, re, json, time, random, subprocess
H = os.path.expanduser
import local_llm as L, juez
REP = H("~/.waix/entrenamiento"); DS = os.path.join(REP, "dataset.jsonl")
SYS = ("Eres Waix, un agente en Termux (Android). Responde SOLO con un bloque de código ```{lang} ... ``` "
       "que resuelva la tarea, imprimiendo exactamente la salida pedida. Antes del bloque escribe una sola línea corta "
       "que empiece con 'Pienso:' diciendo con tus palabras cómo lo resolverás; nada más fuera del bloque.")
PROHIB = re.compile(r"rm\s+-rf|\bkill|reboot|curl|wget|pip|pkg |apt|\.ssh|keys\.env|boveda|vault|termux-sms|am start|nc ", re.I)


def _yo(msg, tipo="piensa"):
    try:
        if _MONO: _MONO.decir(msg, tipo=tipo)
    except Exception:
        pass

def _marcar_ahora_ej(**kw):
    """Razonamiento vivo para Actividades → pantalla de Waix."""
    try:
        p = os.path.expanduser("~/.waix/ahora.json")
        cur = {}
        if os.path.exists(p):
            try:
                cur = json.load(open(p, encoding="utf-8")) or {}
            except Exception:
                cur = {}
        cur.update({k: v for k, v in kw.items() if v is not None})
        cur["t"] = time.time()
        cur["activo"] = True
        # 21/11 FitoGF: nunca heredar slug de un proyecto (setdefault dejaba practica_* + enunciado local)
        cur["slug"] = str(kw.get("slug") or "ejercicio_local")
        cur["origen"] = str(kw.get("origen") or "entrenamiento")
        open(p, "w", encoding="utf-8").write(json.dumps(cur, ensure_ascii=False))
    except Exception:
        pass


def _bank():
    r = random.randint
    a, b, n = r(3, 40), r(2, 9), r(5, 30)
    pal = random.sample(["sol", "mar", "pixel", "waix", "rio", "luna", "nube", "tren", "casa", "gato"], 5)
    nums = [r(1, 99) for _ in range(6)]
    hw = []
    try:
        mx = int(open("/sys/devices/system/cpu/cpu7/cpufreq/cpuinfo_max_freq").read()) // 1000
        hw.append(("python", "Lee /sys/devices/system/cpu/cpu7/cpufreq/cpuinfo_max_freq (está en kHz) e imprime la frecuencia máxima del núcleo 7 en MHz como entero.", str(mx)))
        mt = int(re.search(r"MemTotal:\s+(\d+)", open("/proc/meminfo").read()).group(1)) // 1024
        hw.append(("python", "Lee /proc/meminfo e imprime MemTotal en MB (kB dividido 1024, entero).", str(mt)))
        hw.append(("bash", "Imprime cuántos núcleos de CPU tiene el teléfono contando las líneas 'processor' de /proc/cpuinfo.", str(open("/proc/cpuinfo").read().count("processor"))))
    except Exception: pass
    tz = r(300, 480) * 100
    hw += [("python", f"Una zona térmica de Linux reporta el valor {tz} (miligrados Celsius). Imprime la temperatura en °C con un decimal.", f"{tz/1000:.1f}"),
           ("python", f"Crea bat.json con {{\"percentage\": {a+50}, \"temperature\": {a/2+20}, \"plugged\": \"UNPLUGGED\"}} (salida de termux-battery-status), léelo con json e imprime 'riesgo' si temperature >= 40, si no 'ok'.", "riesgo" if a/2+20 >= 40 else "ok"),
           ("python", f"Con charge_counter={(a+20)*40000} µAh al {a+50}% de batería, estima la capacidad total en mAh (charge_counter/1000/(porcentaje/100)) e imprimila como entero redondeado.", str(round((a+20)*40000/1000/((a+50)/100))))]
    _ev = [random.choice(["ARRANQUE a", "FALLO b", "REINICIO a", "FALLO b", "OK c"]) for _ in range(r(8, 14))]
    hw += [("python", f"Crea log.txt con estas líneas (una por línea): {_ev!r}. Imprime las líneas SIN repetir, en el orden de su primera aparición, separadas por coma.", ",".join(dict.fromkeys(_ev))),
           ("python", f"Un log tiene los eventos {_ev!r}. Imprime cuántos eventos ÚNICOS (distintos) hay, como entero.", str(len(set(_ev))))]
    so = []
    try:
        import platform, stat as _st
        so.append(("bash", "Imprime la versión del kernel (uname -r).", os.uname().release))
        # 29/11 grok: /proc/uptime da Permission denied en Android (tarea imposible) -> /proc/meminfo
        so.append(("python", "Lee /proc/meminfo (línea MemTotal, en kB) y imprime 'ok' si el teléfono tiene más de 1000000 kB de memoria.", "ok"))
        pm = random.choice(["644", "755", "600", "700"])
        so.append(("bash", f"Crea el archivo p.txt, ponele permisos {pm} con chmod e imprime sus permisos octales con stat -c %a.", pm))
        so.append(("python", f"Convierte los permisos rwx '{ {'644':'rw-r--r--','755':'rwxr-xr-x','600':'rw-------','700':'rwx------'}[pm] }' a octal e imprime el número.", pm))
    except Exception: pass
    fac = [("python", f"Imprime el número {a}.", str(a)), ("bash", f"Imprime la palabra {pal[0]} con echo.", pal[0]),
           ("python", f"Imprime {a} + {b}.", str(a + b)), ("bash", f"Imprime el resultado de {a} + {b} con $(( )).", str(a + b))]
    ver = f"0.{b}.{n}"
    wos = [("python", f"Crea os-release con las líneas NAME=WaixOS y VERSION={ver}, léelo e imprime solo el valor de VERSION.", ver),
           ("python", f"Simula un supervisor: un servicio muere {b} veces y se reinicia cada vez. Imprime el total de arranques (el inicial más los reinicios).", str(b + 1)),
           ("python", f"Crea services.json con una lista de servicios {pal[:3]} y imprime sus nombres ordenados, separados por coma.", ",".join(sorted(pal[:3]))),
           ("bash", "Crea el archivo version.txt con 1.2.3 y imprime el número de versión mayor (antes del primer punto) con cut.", "1")]
    base = [
     ("python", f"Imprime la suma de los enteros del 1 al {n}.", str(sum(range(1, n + 1)))),
     ("bash", f"Imprime la suma de los enteros del 1 al {n} usando un bucle.", str(sum(range(1, n + 1)))),
     ("python", f"Imprime {a} multiplicado por {b}.", str(a * b)),
     ("python", f"Dada la lista {nums}, imprime el máximo.", str(max(nums))),
     ("python", f"Dada la lista {nums}, imprime los números pares separados por un espacio, en el mismo orden.", " ".join(str(x) for x in nums if x % 2 == 0)),
     ("python", f"Dada la lista de palabras {pal}, imprime la lista ordenada alfabéticamente, una por línea.", "\n".join(sorted(pal))),
     ("bash", f"Imprime las palabras {' '.join(pal)} en mayúsculas, separadas por un espacio.", " ".join(p.upper() for p in pal)),
     ("python", f"Imprime la palabra '{pal[0]}{pal[1]}' al revés.", (pal[0] + pal[1])[::-1]),
     ("python", f"Crea el archivo datos.json con {{\"n\": {n}}}, léelo y imprime el valor de n por 2.", str(n * 2)),
     ("bash", f"Crea el archivo f.txt con las líneas {', '.join(pal)} (una por línea) y imprime cuántas líneas tiene.", "5"),
     ("python", f"Imprime cuántas vocales tiene la frase '{' '.join(pal)}'.", str(sum(c in 'aeiou' for c in ' '.join(pal)))),
     ("python", f"Imprime el factorial de {b}.", str(__import__('math').factorial(b))),
     ("python", f"Imprime True si {a} es primo y False si no.", str(a > 1 and all(a % d for d in range(2, int(a ** .5) + 1)))),
     ("bash", f"Imprime el resto de dividir {a} entre {b}.", str(a % b)),
    ]
    G = [("17", wos), ("17", so), ("4", fac), ("16", hw), ("4", base)]
    return [(lang, t, e, area) for area, lst in G for (lang, t, e) in lst]

# ---------- variedad: historial, rotación, cola del mentor, variantes ----------
HIST = os.path.join(REP, "historial_ejercicios.jsonl"); COLA = os.path.join(REP, "desafios_mentor.jsonl")
CURR = os.path.join(REP, "curriculo.md")

def _clave(t):  # plantilla = tarea sin números ni listas concretas (ni sufijo de variante)
    for txt, _f in globals().get("_FMT", []): t = t.replace(txt, "")
    return re.sub(r"\[[^\]]*\]|\d+(\.\d+)?|'[^']*'", "#", t)[:160]

def _hist(n=400):
    """21/11: solo la cola (historial_ejercicios.jsonl crece a varios MB)."""
    h = []
    try:
        with open(HIST, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 800_000))
            raw = f.read().decode("utf-8", "ignore")
        lines = [l for l in raw.splitlines() if l.strip()]
        if lines:
            lines = lines[1:]  # posible línea cortada
        for l in lines[-n:]:
            try: h.append(json.loads(l))
            except Exception: pass
    except FileNotFoundError:
        pass
    except Exception:
        pass
    return h

def _pendiente_area():  # peso por área = ítems ⬜ (2) y 🟡 (1) del currículo
    w, area = {}, None
    try:
        for l in open(CURR, encoding="utf-8"):
            m = re.match(r"##\s*(\d+)\.", l)
            if m: area = m.group(1); continue
            if area and l.lstrip().startswith("- "):
                w[area] = w.get(area, 0) + (2 if "⬜" in l else 1 if "🟡" in l else 0)
    except Exception: pass
    return w

_FMT = [  # cambia formato de salida (verificable)
    (" Imprime el resultado entre corchetes, ej. [x].", lambda e: f"[{e}]" if "\n" not in e else None),
    (" Imprime el resultado precedido de 'R=' (sin espacios).", lambda e: f"R={e}" if "\n" not in e else None),
    (" Imprime el resultado en MAYÚSCULAS.", lambda e: e.upper() if e.upper() != e else None),
    (" Imprime el resultado dos veces en la misma línea, separado por un espacio.", lambda e: f"{e} {e}" if "\n" not in e else None),
]

def _variantes(bank):
    """Genera variantes nuevas: formato de salida distinto y composición de dos plantillas."""
    v = []
    for lang, t, e, area in random.sample(bank, min(6, len(bank))):
        txt, f = random.choice(_FMT); e2 = f(e)
        if e2: v.append((lang, t.rstrip() + txt, e2, area, "variante-formato"))
    py = [x for x in bank if x[0] == "python" and "\n" not in x[2] and "Crea" not in x[1]]
    for _ in range(3):
        if len(py) < 2: break
        (l1, t1, e1, a1), (l2, t2, e2, a2) = random.sample(py, 2)
        if _clave(t1) == _clave(t2): continue
        v.append(("python", f"Resuelve dos tareas en un mismo programa e imprime cada resultado en su propia línea, en orden. 1) {t1} 2) {t2}", f"{e1}\n{e2}", a1, "variante-compuesta"))
    return v

_SES_AREAS = {}
_SESION = set()  # claves usadas en esta sesión (proceso)
MAX_DIA, COOLDOWN, PISTAS_MAX = 6, 24 * 3600, 3
PM = os.path.join(REP, "para_mentor.md")

def _bloqueadas(h):
    """Claves en cooldown (3 fallos seguidos, 24 h) o con cupo diario agotado."""
    ahora = time.time(); dia, racha, ult = {}, {}, {}
    for x in h:
        k = x.get("clave"); t = x.get("t", 0)
        if ahora - t < 86400: dia[k] = dia.get(k, 0) + 1
        racha[k] = 0 if x.get("ok") else racha.get(k, 0) + 1; ult[k] = t
    # 3 fallos seguidos → pistas graduales (no cooldown); tras PISTAS_MAX pistas sin progreso → pausa 24h + mentor
    cool = {k for k, r in racha.items() if r >= 3 + PISTAS_MAX and ahora - ult[k] < COOLDOWN}
    global _RACHA; _RACHA = racha
    return cool | {k for k, n in dia.items() if n >= MAX_DIA}, cool

_RACHA = {}
_PLANT = [  # pistas por plantilla (palabra clave → pistas de menor a mayor claridad, nunca la solución)
    ("services.json", ["¿Tu programa crea el archivo antes de leerlo?", "Fíjate en el separador: ¿la coma lleva espacio o no?", "Revisa que ordenes los nombres antes de unirlos con el separador pedido."]),
    ("chmod", ["¿Qué imprime tu script realmente? Prueba cada comando por separado.", "stat necesita el nombre del archivo al final.", "Piensa en el orden: crear el archivo, cambiar permisos, y recién ahí consultar."]),
    ("os-release", ["¿Estás imprimiendo solo el valor, o algo más pegado?", "Mira qué queda a la derecha del '=' en la línea correcta.", "Separa la línea en dos partes por el '=' y quedate con una."]),
    ("version.txt", ["La salida debe ser solo el número, ¿sobra texto?", "¿Qué campo y qué delimitador le pasas a cut?", "cut necesita un delimitador y un número de campo."]),
    ("log", ["¿Estás conservando el orden original?", "Un set pierde el orden; ¿hay otra estructura que no?", "Recorre y agrega solo lo que no viste antes."]),
]
def _pista(tarea, nivel, out, esperado):
    """Pista sutil basada en la diferencia real con lo esperado + pistas de la plantilla (nivel 1..3)."""
    o, e = (out or "").strip(), esperado.strip()
    if not o: gen = "Tu programa no imprimió nada: ¿llega a ejecutarse el print/echo?"
    elif e in o and o != e: gen = "La respuesta correcta está dentro de tu salida, pero sobra algo alrededor."
    elif _norm(o).lower() == _norm(e).lower(): gen = "Casi: revisa mayúsculas y minúsculas."
    elif len(o.splitlines()) != len(e.splitlines()): gen = f"Se esperaban {len(e.splitlines())} línea(s) y tu salida tiene {len(o.splitlines())}."
    else: gen = "Compara carácter por carácter tu salida con lo pedido en la consigna: ¿formato, orden, separador?"
    esp = next((p for kw, p in _PLANT if kw in tarea), None)
    if nivel <= 1 or not esp: return gen
    return esp[min(nivel, len(esp)) - 1] + " " + (gen if nivel < 3 else "")

def _avisar_mentor(k, area):
    try:
        if f"24h" in open(PM, encoding="utf-8").read() and f"`{k}`" in open(PM, encoding="utf-8").read(): return
    except FileNotFoundError: pass
    open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Pausa 24h: falló con 3 fallos seguidos + 3 pistas sin progreso, área {area}: `{k}` — revisar juntos.\n")

# 03/11 (OK usuario 15:22): rotación determinista de lenguaje bash → python → javascript (si node existe)
import shutil as _sh
ROT = os.path.expanduser("~/waix/work/lang_rot.txt")
_JSPROHIB = re.compile(r"child_process|require\(\s*['\"](https?|net|dgram|cluster|worker_threads)['\"]|process\.kill|\bfetch\(", re.I)
def _langs(): return ["bash", "python"] + (["javascript"] if _sh.which("node") else [])
def _rot_siguiente():
    ls = _langs()
    try: u = open(ROT).read().strip()
    except Exception: u = ""
    return ls[(ls.index(u) + 1) % len(ls)] if u in ls else ls[0]
def _rot_guardar(lang):
    try: open(ROT, "w").write(lang)
    except Exception: pass
def _js_ok(t, e):  # tareas de python reutilizables en JS: salida simple, sin sintaxis propia de python
    return not re.search(r"python|def |import|lista|tupla|diccionario|dict|módulo|f\.txt|archivo", t, re.I) and not re.search(r"[\[\]{}()]|True|False|None", e)

def elegir():
    r = _elegir0(); _rot_guardar(r[0]); return r

def _elegir0():
    """Cola del mentor primero; luego rotación sin repetir combinaciones, priorizando
    plantillas falladas y áreas ⬜/🟡 del currículo; variantes nuevas generadas al vuelo."""
    h = _hist(); usadas = {x.get("tarea") for x in h}
    fallos, usos = {}, {}
    for x in h:
        k = x.get("clave"); usos[k] = usos.get(k, 0) + 1
        if not x.get("ok"): fallos[k] = fallos.get(k, 0) + 1
        else: fallos[k] = max(0, fallos.get(k, 0) - 1)
    try:
        for l in open(COLA, encoding="utf-8"):
            try: d = json.loads(l)
            except Exception: continue
            if d.get("tarea") and d.get("esperado") is not None and d["tarea"] not in usadas and d.get("lang") in ("python", "bash"):
                a = re.match(r"c(\d+)", str(d.get("item", "")))
                return d["lang"], d["tarea"], str(d["esperado"]), dict(origen="mentor", item=d.get("item"), area=a.group(1) if a else "?")
    except FileNotFoundError: pass
    bloq, cool = _bloqueadas(h)
    for k in cool:
        a = next((x.get("area") for x in reversed(h) if x.get("clave") == k), "?"); _avisar_mentor(k, a)
    ult_area = h[-1].get("area") if h else None
    w = _pendiente_area(); cand = []
    for _ in range(4): cand += [x + ("plantilla",) for x in _bank()]
    cand += _variantes(_bank())
    obj = _rot_siguiente()
    if obj == "javascript": cand = [("javascript", t, e, a, o) for (l, t, e, a, o) in cand if l == "python" and _js_ok(t, e)]
    else: cand = [c for c in cand if c[0] == obj] or cand
    vistos = set(); mejor = None
    for lang, t, e, area, org in cand:
        if t in usadas or t in vistos: continue
        vistos.add(t); k = _clave(t)
        if k in bloq or k in _SESION: continue
        sc = (-3 if area == ult_area else 0) - 2 * _SES_AREAS.get(area, 0) + 1.0 * min(fallos.get(k, 0), 2) + 0.2 * min(w.get(area, 0), 10) - 1.5 * usos.get(k, 0) + (0.3 if org.startswith("variante") else 0) + random.random()
        if mejor is None or sc > mejor[0]: mejor = (sc, lang, t, e, dict(origen=org, area=area))
    if mejor is None:  # todo usado: forzar variante compuesta nueva
        vs = [v for v in _variantes(_bank()) if v[0] == obj] or _variantes(_bank())
        lang, t, e, area, org = vs[-1]; _SESION.add(_clave(t)); return lang, t, e, dict(origen=org, area=area)
    _SESION.add(_clave(mejor[2])); _SES_AREAS[mejor[4]["area"]] = _SES_AREAS.get(mejor[4]["area"], 0) + 1
    return mejor[1], mejor[2], mejor[3], mejor[4]

def _registrar(lang, tarea, meta, ok):
    open(HIST, "a", encoding="utf-8").write(json.dumps(dict(t=time.time(), lang=lang, tarea=tarea, clave=_clave(tarea), ok=ok, **meta), ensure_ascii=False) + "\n")

_PARECE = re.compile(r"(^|\n)\s*(def |import |from \w+ import|print\(|for |while |if |echo |printf |[A-Za-z_]\w*\s*=|[a-z_]+\(|\$\(|#!)")
def _codigo(t, lang):
    """03/11: tolera espacios/tabs/\\r tras el lenguaje, cierre faltante y fence en una línea;
    sin fence usa toda la respuesta solo si parece código; si no, devuelve "" (sin bloque)."""
    t = (t or "").replace("\r\n", "\n")
    m = re.search(r"```[ \t]*[A-Za-z0-9_+-]*[ \t]*\n(.*?)(?:```|$)", t, re.S)
    if m and m.group(1).strip(): return m.group(1).strip()
    m = re.search(r"```[ \t]*(?:python3?|py|bash|sh)?[ \t]+([^\n`]+?)```|```([^\n`]+?)```", t)
    if m and (m.group(1) or m.group(2) or "").strip(): return (m.group(1) or m.group(2)).strip()
    if "```" not in t and _PARECE.search(t): return t.strip()
    return ""

# 03/11 (OK usuario 15:59): en ejercicios javascript, código Python = fallo LangMismatch (no se ejecuta)
_PYEN_JS = re.compile(r"(^|\n)\s*(import\s+\w+\s*$|from\s+\w+\s+import\b|def\s+\w+\s*\(.*\)\s*:|print\([^\n;]*\)\s*$|elif\b|if\s+__name__)|\b(True|False|None)\b(?![^\n]*;)", re.M)
def _lang_mismatch(code, lang):
    return lang == "javascript" and bool(_PYEN_JS.search(code or ""))

def _ejecutar(code, lang, sbx):
    if PROHIB.search(code): return None, "código rechazado por seguridad"
    if lang == "javascript" and _JSPROHIB.search(code): return None, "código rechazado por seguridad"
    f = os.path.join(sbx, {"python": "sol.py", "javascript": "sol.js"}.get(lang, "sol.sh")); open(f, "w").write(code)
    try:
        r = subprocess.run([{"python": "python", "javascript": "node"}.get(lang, "bash"), f], cwd=sbx, capture_output=True, text=True, timeout=20)
        globals()["_ULT_RC"] = r.returncode
        return r.stdout.strip(), r.stderr.strip()[-400:]
    except subprocess.TimeoutExpired: globals()["_ULT_RC"] = "timeout"; return None, "timeout 20s"

ILOG = os.path.expanduser("~/waix/work/intentos.log"); ILOG_MAX = 512 * 1024
def _ilog(lang, tarea, n, reply, d, ex=""):
    """03/11 (OK usuario): registro por intento (500 B por campo), rota a .1 al pasar 512 KB."""
    try:
        if os.path.exists(ILOG) and os.path.getsize(ILOG) > ILOG_MAX: os.replace(ILOG, ILOG + ".1")
        c = lambda x: str(x or "")[:500]
        open(ILOG, "a", encoding="utf-8").write(json.dumps(dict(t=time.strftime("%d/%m %H:%M:%S"), lang=lang, tarea=c(tarea)[:150], n=n, reply=c(reply), code=c(d.get("code")),
            out=c(d.get("out")), err=c(d.get("err")), rc=globals().get("_ULT_RC"), ok=d.get("ok"), s=d.get("s"), ex=c(ex)), ensure_ascii=False) + "\n")
    except Exception: pass

_ADAPT = os.path.expanduser("~/waix/work/adaptarse_solo/adaptar.py")
def _plan_adapt(fallos=0):
    """03/11 (OK usuario 12:17): adaptar.plan según RAM/red; solo decide el tamaño del prompt y si convendría nube."""
    try:
        import importlib.util as _iu
        sp = _iu.spec_from_file_location("adaptar", _ADAPT); A = _iu.module_from_spec(sp); sp.loader.exec_module(A)
        ram = A.mem_mb(open("/proc/meminfo").read()); return A.plan(ram, A.hay_red(timeout=1), fallos)
    except Exception as ex: return {"modo": "normal", "ctx": 2048, "ayuda": False, "error": str(ex)[:80]}

def _tok(msgs): return sum(len(m.get("content") or "") for m in msgs) // 3 + 8 * len(msgs)

def _recortar(msgs, maxt, ctx, nfs):
    """Quita pares de ejemplos (índices 1..nfs) y luego acorta el system hasta entrar en ctx-maxt-64."""
    lim = ctx - maxt - 64; m = [dict(x) for x in msgs]
    while _tok(m) > lim and nfs >= 2: del m[1:3]; nfs -= 2
    if _tok(m) > lim and m and m[0]["role"] == "system":
        sobra = (_tok(m) - lim) * 3; m[0]["content"] = m[0]["content"][:max(400, len(m[0]["content"]) - sobra)]
    return m, nfs

def _chat(msgs, maxt, nfs, ctx, lang):
    """Recorta al contexto real; si llama-server da HTTP 400, reintenta 1 vez sin ejemplos ni lecciones."""
    m, n = _recortar(msgs, maxt, ctx, nfs)
    try: return L.chat(m, maxt=maxt)
    except Exception as ex:
        if "400" not in str(ex): raise
        _ilog(lang, "(reintento sin ejemplos/lecciones tras 400)", 0, "", dict(err=str(ex)[:200], s=0), f"tok~{_tok(m)} ctx={ctx}")
        m2 = [{"role": "system", "content": SYS.format(lang=lang)}] + m[1 + n:]
        return L.chat(_recortar(m2, maxt, ctx, 0)[0], maxt=maxt)

def _norm(x):  # tolera espacios tras comas y espacios finales por línea
    return "\n".join(re.sub(r"\s*,\s*", ",", l).strip() for l in x.strip().splitlines())

def _fewshot(lang, k=2):
    ej = []
    try:
        for l in open(DS, encoding="utf-8").read().splitlines()[-80:]:
            d = json.loads(l)
            if d.get("lang") != lang: continue
            _u = d["messages"][1]["content"]
            # fewshotfix 17/11 21h (grok-bot): no usar de ejemplo variantes de formato ni compuestas (enseñaban a copiar
            # «echo "PALABRAS PALABRAS"» y repetir palabras en otras tareas: A/B bash 0/4 con ellas, 3/4 sin ellas)
            if any(t.strip() in _u for t, _ in _FMT) or "dos tareas" in _u: continue
            _a = re.sub(r"^```\w*\n|\n?```\s*$", "", d["messages"][2]["content"].strip()).strip()
            if "\n" not in _a and re.fullmatch(r"""(echo|printf|print\(|console\.log\()\s*["'][^"'$`|]* [^"'$`|]*["']\)?;?""", _a): continue  # respuesta escrita a mano, sin calcular
            ej.append(d["messages"][1:3])
    except Exception: pass
    if lang == "bash" and len(ej) < k:  # 17/11 21:29 OK FitoGF: ejemplos fijos buenos de bash (tr, wc, printf) cuando faltan
        ej = [p for p in _BASH_FIJOS if p not in ej][:k - len(ej)] + ej
    return [m for par in ej[-k:] for m in par]

_BASH_FIJOS = json.loads('[[{"role": "user", "content": "Tarea (bash): Imprime las palabras uva pera kiwi en mayúsculas, separadas por un espacio."}, {"role": "assistant", "content": "```bash\\necho \\"uva pera kiwi\\" | tr \'[:lower:]\' \'[:upper:]\'\\n```"}], [{"role": "user", "content": "Tarea (bash): Crea el archivo n.txt con las líneas rojo, verde y azul, y muestra cuántas líneas tiene."}, {"role": "assistant", "content": "```bash\\nprintf \'rojo\\\\nverde\\\\nazul\\\\n\' > n.txt\\nwc -l < n.txt\\n```"}], [{"role": "user", "content": "Tarea (bash): Imprime los números del 1 al 3, cada uno en su línea, con el formato «n=1»."}, {"role": "assistant", "content": "```bash\\nfor i in 1 2 3; do printf \'n=%s\\\\n\' \\"$i\\"; done\\n```"}]]')

def _pista_errores(err, lang=None):  # diclang 03/11: errores del lenguaje en curso, luego el general
    """Pista desde errores.json / diccionario (consulta.py) para el error real."""
    if not (err or "").strip(): return ""
    try:  # pensar_hormiga 03/11: primero mi consulta tipo hormiga con rastro
        import proyectos as _PRH
        _ht, _hf = _PRH._hormiga(err, lang)
        if _ht: globals()["_HUSO"] = True; return f"Own lookup ({_hf}): {_ht}"
    except Exception: pass
    try:
        import consulta as C
        p = C.error_pista_lang(err, lang)
        if not p:
            try: p = C.resumen(err, limite=200)
            except Exception: p = ""
        return p or ""
    except Exception: return ""

def _aprender_error(err, code):
    """Registra en errores.json un error nuevo que luego se resolvió (agregar_error nunca sobreescribe)."""
    try:
        import consulta as C, re as _re
        if not err.strip() or C.error_pista(err): return False
        n = C.nombre_error(err) or err.strip().splitlines()[-1][:60]
        if not n: return False
        return C.agregar_error(dict(pattern=_re.escape(n.strip()), cause=err.strip().splitlines()[-1][:120],
                                    fix="Se resolvió cambiando el código; ejemplo que funcionó: " + code.strip()[:120]))
    except Exception: return False

def _fusionar(prev, code, lang, sbx):
    """Si el reintento trae solo def(s) de Python que ya existían, las reemplaza en el código previo con parche.reemplazar_bloque."""
    if lang != "python" or not prev.strip(): return code
    try:
        import ast, parche
        nv = ast.parse(code); vj = ast.parse(prev)
        defs = [n for n in nv.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        if not defs or len(defs) != len(nv.body): return code
        viejos = {n.name: ast.get_source_segment(prev, n) for n in vj.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        if any(d.name not in viejos for d in defs): return code
        f = os.path.join(sbx, "_fusion.py"); open(f, "w").write(prev)
        for d in defs:
            if not parche.reemplazar_bloque(f, viejos[d.name], ast.get_source_segment(code, d)): return code
        return open(f).read()
    except Exception: return code

# reglatarea 17/11 21h (grok-bot; todo desactivado: no ganó el A/B — bash 2 de 4 peor, python igual; queda listo para probar otras reglas): regla corta del diccionario según la forma de la tarea (errores repetidos del día)
_REGLAS_TAREA = [  # (lang o None, patrón en la tarea, nombre de la entrada, archivo de diccionario)
    # ("python", r"dos tareas", "dos_tareas_un_programa", "diccionario.json"),
    # ("bash", r"una por l[ií]nea.*cu[aá]ntas l[ií]neas", "archivo_lineas_contar", "diccionario_bash.json"),
    # ("bash", r"may[uú]sculas", "palabras_mayusculas", "diccionario_bash.json"),
]
def _regla_tarea(tarea, lang, limite=560):
    out = []
    for lg, pat, nombre, arch in _REGLAS_TAREA:
        if lg and lg != lang: continue
        if not re.search(pat, tarea or "", re.I | re.S): continue
        try:
            for e in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), arch), encoding="utf-8")):
                if e.get("name") == nombre:
                    out.append(e["does"] + " Ejemplo: " + e.get("example", "")); break
        except Exception: pass
    t = " ".join(out)
    return t[:limite]

def ejercicio(sbx, cancelar=lambda: False):
    lang, tarea, esperado, meta = elegir()
    lec = "\n".join(juez.relevantes(tarea, 3) or [])
    sysp = SYS.format(lang=lang) + (f"\nLecciones:\n{lec}" if lec else "")
    _rt = _regla_tarea(tarea, lang)
    if _rt: sysp += "\nRegla para esta tarea (diccionario): " + _rt; meta = dict(meta, regla_tarea=True)
    try:  # bloques primero 27/11 GROK (pedido FitoGF 26/11): primero piezas probadas de la caja; a mano solo lo que falte
        import bloques as _BQ; _bq = _BQ.para_tarea(tarea, lang, 250)
        if _bq: sysp += "\nBloques primero (piezas probadas de tu caja; úsalas y escribe a mano solo lo que falte):\n" + _bq; meta = dict(meta, bloques=True)
    except Exception: pass
    if lang == "javascript": sysp += "\nIMPORTANTE: responde SOLO JavaScript (Node.js) dentro de ```js ... ```; usa console.log, let/const y ';'. Nada de Python (ni def, import, print)."
    msgs = [{"role": "system", "content": sysp}] + _fewshot(lang) + [{"role": "user", "content": f"Tarea ({lang}): {tarea}"}]
    _mods = []
    try:
        _md = os.path.expanduser("~/waix/modulos")
        if os.path.isdir(_md):
            _mods = [n for n in sorted(os.listdir(_md)) if not n.startswith(".") and ".bak" not in n and n != "__pycache__" and not n.endswith(".md")][:8]
    except Exception:
        pass
    _dics = [f"diccionario/{lang}", "juez.relevantes", "lecciones"]
    if _rt:
        _dics.insert(0, "regla_tarea del diccionario")
    _analisis = [
        f"Lenguaje elegido: {lang}.",
        "Leo el enunciado y busco lecciones parecidas.",
        ("Aplico regla del diccionario para esta tarea." if _rt else "Sin regla específica; me apoyo en few-shot y el juez."),
        f"Meta: imprimir exactamente lo esperado ({str(esperado)[:80]}).",
    ]
    _yo(f"Ejercicio local [{lang}]: generaré código, lo correré en sandbox y compararé la salida con lo esperado.", "situacion")
    _yo(f"Enunciado: {str(tarea)[:800]}", "enunciado")
    _yo(f"Lo que espero imprimir: {str(esperado)[:200]}", "meta")
    _yo(f"Paso 1: consulto juez/diccionario/lecciones para {lang} (reglas y ejemplos cercanos).", "analisis")
    if _rt:
        _yo("Paso 2: hay regla en el diccionario; la inyecto en el prompt del modelo.", "herramienta")
    else:
        _yo("Paso 2: sin regla exacta; uso few-shot + llama local para proponer el código.", "herramienta")
    _yo("Paso 3: pido código al modelo local (llama) → extraigo bloque → sandbox → juez.", "plan")
    _marcar_ahora_ej(
        titulo=f"Ejercicio local [{lang}]",
        lang=lang,
        enunciado=str(tarea)[:800],
        esperado=str(esperado)[:200],
        paso=f"Analizo el ejercicio en {lang}…",
        analisis=_analisis,
        pensamiento=_analisis[:],
        herramientas=["entreno_local.py", "llama-server", "juez", f"sandbox:{os.path.basename(str(sbx))}"],
        diccionarios=_dics,
        modulos=_mods[:8],
        lecciones=(lec[:400] if lec else ""),
        detalle=str(tarea)[:500],
    )
    t0 = time.time(); intentos = []
    _nfs = len(msgs) - 2; _pl = _plan_adapt(_RACHA.get(_clave(tarea), 0))
    _ctx = min(L.ctx_real(), int(_pl.get("ctx") or 2048)); meta = dict(meta, adaptar=_pl.get("modo"), ctx=_ctx, nube_sugerida=bool(_pl.get("ayuda")))
    nivel = max(0, _RACHA.get(_clave(tarea), 0) - 2)  # 3+ fallos seguidos → pistas
    if nivel: meta = dict(meta, pista=min(nivel, PISTAS_MAX))
    for intento in range(2 + (min(nivel, PISTAS_MAX) if nivel else 0)):
        if cancelar(): break
        try: txt, s = _chat(msgs, 350, _nfs, _ctx, lang)
        except Exception as ex: intentos.append(dict(code="", out="", err=f"modelo local cayó: {ex}"[:200], ok=False, s=0)); _ilog(lang, tarea, len(intentos), "", intentos[-1], repr(ex)); break
        code = _codigo(txt, lang)
        _yo("Respuesta del modelo recibida: intento extraer el bloque de código ejecutable.", "analisis")
        _mio = re.search(r"Pienso:\s*([^\n\u0060]{8,220})", txt or "", re.I)  # 24/11 FitoGF: razonamiento escrito por Waix
        if _mio: _yo("Pienso: " + _mio.group(1).strip(), "piensa")
        if code:
            _yo(f"Código extraído ({len(code)} chars). Ejecuto en sandbox y comparo stdout con lo esperado.", "accion")
        else:
            _yo("Fallo: la respuesta no trajo bloque de código ejecutable; reintento con instrucción más estricta.", "fallo")
        _marcar_ahora_ej(
            paso=f"Intento {intento+1}: escribo y pruebo código en {lang}…",
            pensamiento=[
                f"Enunciado: {str(tarea)[:800]}",
                f"Intento {intento+1}: genero código {lang}.",
                "El juez comparará la salida con lo esperado.",
            ],
        )
        if not code.strip():  # 03/11: sin bloque de código → no se ejecuta ni cuenta como repetición
            intentos.append(dict(code="", out="", err="sin bloque de código", ok=False, s=s)); globals()["_ULT_RC"] = None; _ilog(lang, tarea, len(intentos), txt, intentos[-1])
            msgs += [{"role": "assistant", "content": txt},
                     {"role": "user", "content": f"Tu respuesta no tiene código ejecutable. Responde SOLO con un bloque ```{lang} ... ``` que contenga el programa que imprime el resultado; no escribas el resultado directamente."}]
            continue
        if intentos and intentos[-1]["code"]: code = _fusionar(intentos[-1]["code"], code, lang, sbx)
        if intentos and intentos[-1]["code"] and code.strip() == intentos[-1]["code"].strip():
            intentos.append(dict(code=code, out="", err="repitió exactamente el mismo código que ya falló", ok=False, s=s)); globals()["_ULT_RC"] = None; _ilog(lang, tarea, len(intentos), txt, intentos[-1])
            juez.guardar_leccion("Hacer lo mismo no trae resultados distintos: si un código falló, cambia algo antes de reintentar; nunca repitas el mismo intento.")
            break
        if _lang_mismatch(code, lang):
            out, err = None, "LangMismatch: se pidió JavaScript y el código es Python"
        else: out, err = _ejecutar(code, lang, sbx)
        ok = out is not None and _norm(out) == _norm(esperado)
        _yo(f"Prueba en sandbox: ok={ok}. salida={str(out)[:240]!r}. error={str(err)[:180]!r}", "resultado")
        if ok:
            _yo("Check OK: stdout == esperado. Marco el ejercicio como acierto y cierro.", "exito")
        else:
            _yo("Check falló: stdout≠esperado (o error de ejecución). Clasifico el error y preparo otro intento o pista.", "fallo")
        intentos.append(dict(code=code, out=(out or "")[:200], err=err[:200], ok=ok, s=s)); _ilog(lang, tarea, len(intentos), txt, intentos[-1])
        if ok:
            if len(intentos) > 1 and intentos[-2]["err"]: _aprender_error(intentos[-2]["err"], code)
            break
        fb = f"Salida real: {(out or '')[:200]!r}. Error: {err[:200]!r}."
        if nivel:  # pista sutil y gradual, sin mostrar la salida esperada
            fb += " Pista: " + _pista(tarea, min(nivel + intento, PISTAS_MAX), out, esperado)
        else: fb += f" Se esperaba exactamente: {esperado!r}."
        _herr = err
        if not (err or "").strip() and out is not None:
            try:
                import proyectos as _PRH; _herr = _PRH._sintetico(out, esperado)
            except Exception: pass
        _pe = _pista_errores(_herr, lang)
        if _pe: fb += " " + _pe; meta = dict(meta, consulta=True)
        if lang == "python": fb += " Si el fallo está en una sola función, puedes responder SOLO esa función corregida."
        msgs += [{"role": "assistant", "content": txt},
                 {"role": "user", "content": fb + " Corrige el código: cambia algo, no repitas el mismo intento (hacer lo mismo no trae resultados distintos)."}]
    ok = bool(intentos and intentos[-1]["ok"])
    if ok:  # dataset: solo la versión aprobada (o corregida)
        rec = {"messages": [{"role": "system", "content": SYS.format(lang=lang)}, {"role": "user", "content": f"Tarea ({lang}): {tarea}"},
                            {"role": "assistant", "content": f"```{lang}\n{intentos[-1]['code']}\n```"}],
               "lang": lang, "corregido": len(intentos) > 1, "t": time.time()}
        open(DS, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
        if meta.get("pista"):
            try: import logros; logros.hito("💡 Resolví un ejercicio que me venía costando, gracias a una pista.")
            except Exception: pass
    elif intentos:
        juez.guardar_leccion(f"En {lang}: imprimir SOLO la salida pedida, exacta, sin texto extra; probar el código antes de responder.")
    try:
        import proyectos as _PRH; _PRH._hlog("local", globals().get("_HUSO", False), ok, f"{lang} intentos={len(intentos)}")
    except Exception: pass
    globals()["_HUSO"] = False
    _registrar(lang, tarea, meta, ok)
    return dict(meta, lang=lang, tarea=tarea, esperado=esperado, ok=ok, intentos=intentos, s=round(time.time() - t0, 1))
