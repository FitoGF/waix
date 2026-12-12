#!/usr/bin/env python3
"""Prueba final de maestría WaixOS: trabajo REAL en ~/waix/sandbox/waixos (Alpine proot).
Por nivel: copia a sandbox por intento → modelo local propone el cambio → checker automático
corre el init en proot y mira logs → si pasa, backup + promoción y sube de nivel.
Pistas graduales tras 3 fallos (nunca la solución); 3 pistas sin progreso → pausa 24h + para_mentor."""
import os, re, json, time, shutil, subprocess, tempfile
H = os.path.expanduser
import local_llm as L
WOS = H("~/waix/sandbox/waixos"); REP = H("~/.waix/entrenamiento")
DS = os.path.join(REP, "dataset.jsonl"); PM = os.path.join(REP, "para_mentor.md")
PISTAS_MAX, PAUSA = 3, 24 * 3600
SYS = "Eres Waix, construyendo WaixOS (tu propio SO, filosofía TinyOS) en Alpine. Responde SOLO con un bloque ```{fmt} ... ``` con el archivo COMPLETO pedido, sin explicaciones."

def _proot(args, cwd, to=45):
    try:
        r = subprocess.run(["proot-distro", "login", "alpine", "--bind", f"{cwd}:/w", "--", "sh", "-c", f"cd /w && {args}"],
                           capture_output=True, text=True, timeout=to)
        return r.stdout, r.stderr[-600:]
    except subprocess.TimeoutExpired: return "", "timeout"

def _n(p): return len(open(p).read().splitlines()) if os.path.exists(p) else 0

# ---------- niveles ----------
def chk1(d):
    out, err = _proot("python3 waix-init.py >/dev/null 2>err.txt; true", d)
    a, b = _n(f"{d}/a.log"), _n(f"{d}/b.log")
    il = open(f"{d}/init.log").read() if os.path.exists(f"{d}/init.log") else ""
    fp = il.count("FALLO PERMANENTE")
    e = open(f"{d}/err.txt").read()[-300:] if os.path.exists(f"{d}/err.txt") else err
    ok = 7 <= a <= 12 and 9 <= b <= 14 and fp == 1
    return ok, f"a.log={a} líneas (esperado ~10), b.log={b} (esperado ~12), FALLO PERMANENTE={fp} (esperado 1). stderr: {e.strip()[-200:]}"

def chk2(d):  # waix-sh: intérprete propio
    out, err = _proot("printf 'echo hola waix\\nsvc list\\nsalir\\n' | timeout 10 python3 waix-sh.py", d, 30)
    lines = [l.strip() for l in out.splitlines() if l.strip()]
    ok = any(l.endswith("hola waix") for l in lines) and any("svc_a" in l and "svc_b" in l for l in lines)
    return ok, f"salida={out[-200:]!r} error={err[-150:]!r}"

def chk3(d):  # comando restart en waix-sh
    out, err = _proot("printf 'svc restart svc_a\\nsalir\\n' | timeout 10 python3 waix-sh.py", d, 30)
    ok = "REINICIO svc_a" in out or "reiniciado svc_a" in out.lower()
    return ok, f"salida={out[-200:]!r} error={err[-150:]!r}"

def chk0(d):  # paso chico: que init pueda leer servicios.json y svc_a escriba algo
    out, err = _proot("python3 waix-init.py >/dev/null 2>err.txt; true", d)
    a = _n(f"{d}/a.log")
    il = open(f"{d}/init.log").read() if os.path.exists(f"{d}/init.log") else ""
    leido = "no pude leer" not in il
    e = open(f"{d}/err.txt").read()[-300:] if os.path.exists(f"{d}/err.txt") else err
    ok = leido and a >= 1
    return ok, f"init leyó servicios.json={'sí' if leido else 'no'}, a.log={a} líneas (esperado al menos 1). stderr: {e.strip()[-200:]}"

def chk_json1(d):  # 12/12 paso 1a: solo dejar el cmd de svc_a en UNA línea (JSON válido), sin ejecutar nada
    try: s = json.load(open(f"{d}/servicios.json", encoding="utf-8"))
    except Exception as e: return False, f"servicios.json no es JSON válido: {e}"
    try: o = json.load(open(os.path.join(WOS, "servicios.json"), encoding="utf-8"))
    except Exception: o = []
    nombres = [x.get("nombre") for x in s] if isinstance(s, list) else []
    if nombres != ["svc_a", "svc_b", "svc_fail"]: return False, f"los servicios deben seguir siendo svc_a, svc_b, svc_fail y están {nombres}"
    ca = str(s[0].get("cmd") or "")
    if not ca.strip(): return False, "el cmd de svc_a quedó vacío"
    if "\n" in ca or "\r" in ca: return False, "el cmd de svc_a, ya leído como JSON, todavía tiene un salto de línea real; debe quedar en una sola línea"
    if len(o) == 3 and any(s[i].get("cmd") != o[i].get("cmd") for i in (1, 2)): return False, "cambiaste svc_b o svc_fail; solo debe cambiar svc_a"
    return True, "servicios.json válido y el cmd de svc_a ocupa una sola línea"

NIVELES = {
 1: dict(archivo="servicios.json", fmt="json", chk=chk_json1,
    tarea="Paso mini de WaixOS (1a): en servicios.json el cmd de svc_a, una vez leído el JSON, queda partido en dos líneas (el barra-n del JSON se vuelve un salto de línea real). Reescribe el archivo completo como JSON válido dejando el cmd de svc_a en UNA sola línea (sin saltos reales). No cambies svc_b ni svc_fail.",
    pistas=["Un string de JSON se abre y se cierra en la misma línea: el JSON no admite saltos de línea reales dentro de un string (se escapan con barra invertida).",
            "Si Python necesita un salto de línea dentro de su propio string, en el JSON hay que escribir dos barras y la n; o evita el salto usando punto y coma entre instrucciones.",
            "El cmd lo ejecuta sh: para escribir una línea en un archivo no hace falta Python, el shell ya sabe añadir texto al final de un archivo."]),
 2: dict(archivo="servicios.json", fmt="json", chk=chk0,
    tarea="Paso chico de WaixOS: svc_a muere al instante (mira el stderr del resultado actual). Corrige solo el cmd de svc_a en servicios.json para que escriba al menos UNA línea en a.log. Deja los otros servicios como están.",
    pistas=["Lee el stderr: dice 'unterminated string literal'. El string de Python de svc_a se corta.",
            "En JSON, la secuencia barra-n se convierte en un salto de línea real; para que Python reciba barra-n, en el JSON van dos barras.",
            "Quita los espacios sobrantes y cierra el string y la comilla del cmd en la misma línea."]),
 3: dict(archivo="servicios.json", fmt="json", chk=chk1,
    tarea="El init de WaixOS (waix-init.py) lanza los servicios de servicios.json, pero los servicios mueren al instante y los logs no crecen. Corrige servicios.json (solo ese archivo) para que svc_a escriba ~10 líneas en a.log, svc_b ~12 en b.log y haya un solo FALLO PERMANENTE.",
    pistas=["Revisa cómo está escrito el salto de línea dentro del JSON.",
            "En JSON, una barra invertida dentro de un string se escapa con otra.",
            "Cada servicio se lanza UNA sola vez: para escribir varias líneas necesita un bucle con pausa. En sh sirve: for i in $(seq N); do ...; sleep 1; done (sin python dentro, así no hay comillas difíciles)."]),
 4: dict(archivo="waix-sh.py", fmt="python", chk=chk2,
    tarea="Escribe waix-sh.py: tu propio intérprete de comandos para WaixOS. Lee líneas de stdin con prompt 'waix> '. 'echo X' imprime X; 'svc list' imprime los nombres de servicios.json separados por espacio; 'salir' termina.",
    pistas=["¿Tu bucle lee de sys.stdin hasta 'salir' o hasta fin de entrada?", "Para 'svc list' tienes que abrir y parsear servicios.json.", "Separa cada línea en palabras y decide según la primera."]),
 5: dict(archivo="waix-sh.py", fmt="python", chk=chk3,
    tarea="Amplía waix-sh.py con 'svc restart NOMBRE': lanza el cmd de ese servicio con subprocess, lo termina e imprime 'REINICIO NOMBRE'. Mantén echo, svc list y salir.",
    pistas=["¿Buscas el servicio por su 'nombre' en la lista?", "Popen arranca, terminate() detiene; después imprime el mensaje.", "El mensaje debe ser exactamente 'REINICIO ' más el nombre."]),
}

def _pista(nv, i, det):
    gen = "Tu salida no cambió nada respecto al original." if "idéntico" in det else "Compara lo que mide el checker con lo que pediste: " + det.split(". stderr")[0][:120]
    return (NIVELES[nv]["pistas"][min(i, len(NIVELES[nv]["pistas"])) - 1] + " " + (gen if i < 3 else "")).strip()

def _bloque(t, fmt):
    m = re.search(r"```[ \t]*[A-Za-z0-9_+-]*[ \t]*\r?\n(.*?)(?:```|$)", t, re.S)
    return (m.group(1) if m else t.split("```")[1] if t.count("```") >= 2 else t).strip() + "\n"

def _mentor(msg):
    open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] 🎓 Maestría WaixOS: {msg}\n")

def intento(p, cancelar=lambda: False):
    """Un intento de maestría. Modifica p['maestria_waixos'] (reposo guarda progreso.json)."""
    m = p.setdefault("maestria_waixos", dict(nivel=1, racha=0, pistas=0, pausa_hasta=0, intentos=0, historial=[]))
    nv = m["nivel"]
    if nv not in NIVELES: return dict(ok=None, nivel=nv, det="todos los niveles definidos superados; el mentor debe agregar el siguiente")
    if time.time() < m.get("pausa_hasta", 0): return dict(ok=None, nivel=nv, det="en pausa 24h")
    N = NIVELES[nv]; orig = open(os.path.join(WOS, N["archivo"])).read() if os.path.exists(os.path.join(WOS, N["archivo"])) else ""
    d = tempfile.mkdtemp(prefix="wos_", dir=H("~/waix/work"))
    for f in os.listdir(WOS):
        if os.path.isfile(os.path.join(WOS, f)) and not f.endswith(".log"): shutil.copy2(os.path.join(WOS, f), d)
    _, det0 = (None, "")
    if nv in (1, 2, 3): _, det0 = NIVELES[nv]["chk"](d)
    user = f"{N['tarea']}\n\nArchivo actual {N['archivo']}:\n```{N['fmt']}\n{orig}```" + (f"\nResultado actual: {det0}" if det0 else "")
    if m["racha"] >= 3:  # pistas graduales
        m["pistas"] = min(m["pistas"] + 1, PISTAS_MAX); user += "\nPista: " + _pista(nv, m["pistas"], m.get("ult_det", det0))
    try:  # 26/11 (FitoGF: «ir desnudo a la batalla»): mochila = mirar mis diccionarios ANTES del primer intento
        import consulta as _CQ
        # 26/11 (FitoGF 13:54: «que sepa armar la mochila autónomamente»): Waix elige qué buscar
        _pq, _mo = _CQ.mochila(N["tarea"], N["fmt"], N["archivo"], L.chat, 250, 300)  # 27/11 optim: función común con proyectos.py
        m["mochila_palabras"] = _pq
        if _mo: user += "\nMi mochila (armada por mí buscando: " + _pq + "):\n" + _mo
        if m.get("reflexion"): user += "\nMi propio análisis de por qué no avanzaba y mi propuesta: " + m["reflexion"]
    except Exception: pass
    msgs = [{"role": "system", "content": SYS.format(fmt=N["fmt"])}, {"role": "user", "content": user}]
    ok, det, nuevo = False, "cancelado", ""
    for k in range(2):
        if cancelar(): break
        txt, _s = L.chat(msgs, maxt=700)
        nuevo = _bloque(txt, N["fmt"])
        if nuevo.strip() == orig.strip(): ok, det = False, "archivo idéntico al original"
        else:
            open(os.path.join(d, N["archivo"]), "w").write(nuevo)
            for f in ("a.log", "b.log", "init.log"):
                if os.path.exists(os.path.join(d, f)): os.remove(os.path.join(d, f))
            jerr = ""
            if N["fmt"] == "json":
                try: json.loads(nuevo)
                except Exception as e:
                    ln = getattr(e, "lineno", 0); lin = nuevo.splitlines()[ln - 1][:160] if ln and ln <= len(nuevo.splitlines()) else ""
                    jerr = f"JSONDecodeError: Tu JSON no es válido: {e}. Línea con el problema: {lin!r}. Dentro de un string JSON no puede haber saltos de línea reales; cada string se abre y se cierra en la misma línea."
            if jerr: ok, det = False, jerr
            else: ok, det = N["chk"](d)
        if ok: break
        _hp = ""
        try:  # 26/11 (FitoGF: «¿por qué no usó el pensamiento de hormiga?»): consulta propia en mis diccionarios antes de reintentar
            import proyectos as _PRH; _ht, _hf = _PRH._hormiga(det, N["fmt"])
            if _ht: _hp = f" Mi consulta hormiga en mis diccionarios dice: {_ht}"
            _PRH._hlog("maestria", bool(_ht), False, f"nivel={nv} fuente={_hf}")
        except Exception: pass
        msgs += [{"role": "assistant", "content": txt}, {"role": "user", "content": f"El checker real dice: {det}.{_hp} Cambia algo distinto; hacer lo mismo no trae resultados distintos."}]
    m["intentos"] += 1; m["ult_det"] = det
    m["historial"] = (m.get("historial", []) + [dict(t=time.time(), nivel=nv, ok=ok, det=det[:160], pista=m["pistas"] if m["racha"] >= 3 else 0)])[-30:]
    if ok:
        bk = os.path.join(WOS, N["archivo"] + f".bak-maestria-n{nv}")
        if orig: open(bk, "w").write(orig)
        shutil.copy2(os.path.join(d, N["archivo"]), os.path.join(WOS, N["archivo"]))
        open(DS, "a", encoding="utf-8").write(json.dumps({"messages": [msgs[0], {"role": "user", "content": user}, {"role": "assistant", "content": f"```{N['fmt']}\n{nuevo}```"}],
                                                        "lang": N["fmt"], "maestria": nv, "t": time.time()}, ensure_ascii=False) + "\n")
        _mentor(f"nivel {nv} APROBADO por checker real ({det[:100]}). Promovido a sandbox/waixos (backup {os.path.basename(bk)}).")
        try:
            import logros; logros.hito(f"🎓 Subí al nivel {nv + 1} de mi maestría WaixOS: pasé el nivel {nv} con el checker real" + (" (después de una pista)" if m["racha"] >= 3 else "") + ".")
        except Exception: pass
        m.update(nivel=nv + 1, racha=0, pistas=0)
    else:
        m["racha"] += 1
        if m["racha"] % 3 == 0:  # 26/11 (FitoGF 13:54): analizar por qué no avanzo y proponer una solución yo mismo
            try:
                _ult = "\n".join("- " + h.get("det", "")[:120] for h in m["historial"][-5:])
                _r, _ = L.chat([{"role": "user", "content": "Llevo varios intentos fallando en: " + N["tarea"][:250] + "\nMis últimos errores:\n" + _ult + "\n¿Por qué no avanzo? Responde en 2 líneas: 1) la causa que se repite, 2) UNA cosa distinta que haré en el próximo intento (por ejemplo, buscar en mis diccionarios, dividir el paso o cambiar una sola parte)."}], maxt=120)
                m["reflexion"] = (_r or "").strip()[:400]
                open(H("~/waix/work/reflexiones.jsonl"), "a", encoding="utf-8").write(json.dumps(dict(t=time.time(), origen="maestria", nivel=nv, reflexion=m["reflexion"]), ensure_ascii=False) + "\n")
                _mentor("Mi análisis propio (nivel " + str(nv) + "): " + m["reflexion"][:200])
            except Exception: pass
        if m["pistas"] >= PISTAS_MAX and m["racha"] >= 3 + PISTAS_MAX:
            m.update(pausa_hasta=time.time() + PAUSA, racha=0, pistas=0)
            _mentor(f"Pausa 24h: nivel {nv} falló con 3 fallos seguidos + 3 pistas sin progreso. Último checker: {det[:140]} — revisar juntos.")
    shutil.rmtree(d, ignore_errors=True)
    return dict(ok=ok, nivel=m["nivel"], nivel_intentado=nv, det=det, sbx=d, tarea=f"maestría WaixOS nivel {nv}", lang=N["fmt"], intentos=[], origen="maestria", area="17")
