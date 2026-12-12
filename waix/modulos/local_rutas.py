"""Rutas locales sin modelo (08/11, OK usuario 17:33): diagnóstico del sistema y plantillas de scripts chicos."""
import os, re, json, subprocess, time, shutil
H = os.path.expanduser
SERV = [("API", "bin/waix-api.py"), ("Telegram", "bin/telegram.py"), ("Vigilante", "bin/watchdog.sh"), ("Modelo local", "llama-server"), ("Reposo", "bin/reposo.py")]
DIAG_RE = re.compile(r"(?i)^\s*(/diag\b|(revisa|diagnostica|chequea|verifica)\b[^.\n?]{0,40}\b(tu estado|estado|servicios|sistema|salud|errores|ram|bater[ií]a)\b|(diagn[oó]stico|estado) (del sistema|de waix|de los servicios)\b)")
def _sh(c, t=8):
    try: return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t).stdout
    except Exception: return ""
def diagnostico():
    ps = _sh("ps -eo pid,etime,args")
    L = ["🩺 Diagnóstico local (sin modelo ni nube) · " + time.strftime("%d/%m %H:%M")]
    for nom, pat in SERV:
        f = [l.split(None, 2) for l in ps.splitlines() if pat in l and "grep" not in l]
        L.append(f"- {nom}: " + (f"activo (PID {f[0][0]}, hace {f[0][1]})" if f else ("inactivo (lo lanza el vigilante cuando toca)" if nom in ("Reposo", "Modelo local") else "⚠️ NO está corriendo")))
    try:
        import urllib.request
        api = urllib.request.urlopen("http://127.0.0.1:8787/api/ui-version", timeout=4).status
    except Exception as e: api = f"sin respuesta ({str(e)[:40]})"
    try:
        raw = _sh("curl -s -m8 http://127.0.0.1:8080/lora-adapters", t=10).strip()
        if raw: lo = json.loads(raw); lo = os.path.basename(lo[0]["path"]) if lo else "ninguno"
        else:  # diaglora 11/11: llama-server ocupado (-np 1) no contesta; leo el --lora de su línea de comando
            ll = [l for l in ps.splitlines() if "llama-server" in l and "grep" not in l]
            m = re.search(r"--lora\s+(\S+)", ll[0]) if ll else None
            lo = (os.path.basename(m.group(1)) + " (según el proceso; el servidor estaba ocupado)") if m else ("ninguno" if ll else "sin modelo cargado")
    except Exception: lo = "?"
    L.append(f"- API responde: {api} · LoRA cargado: {lo}")
    try:
        m = open("/proc/meminfo").read(); av = int(re.search(r"MemAvailable:\s+(\d+)", m).group(1)) // 1024; tot = int(re.search(r"MemTotal:\s+(\d+)", m).group(1)) // 1024
        L.append(f"- RAM: {av} MB libres de {tot} MB" + (" ⚠️ poca" if av < 400 else ""))
    except Exception: L.append("- RAM: no pude leerla")
    try:
        b = json.loads(_sh("termux-battery-status", 10) or "{}")
        L.append(f"- Batería: {b.get('percentage','?')}% · {b.get('status','?')} · {b.get('temperature','?')} °C")
    except Exception: L.append("- Batería: no pude leerla")
    try:
        t = open(H("~/waix/api.log"), errors="ignore").read()[-60000:].splitlines()
        e = [l.strip() for l in t if re.search(r"(?i)error|traceback|exception", l)][-3:]
        L.append("- api.log, últimos errores: " + (" | ".join(x[:110] for x in e) if e else "ninguno"))
    except Exception: L.append("- api.log: no pude leerlo")
    try:
        ev = [json.loads(l) for l in open(H("~/.waix/events.jsonl")).read().splitlines()[-400:] if '"error"' in l]
        L.append("- events.jsonl, últimos errores: " + (" | ".join(time.strftime("%H:%M", time.localtime(x.get("ts", 0))) + " " + str(x.get("msg", ""))[:90] for x in ev[-3:]) if ev else "ninguno"))
    except Exception: L.append("- events.jsonl: no pude leerlo")
    return "\n".join(L)
# ---- plantillas de scripts chicos ----
_P = H("~/waix/work/plantillas")
def _q(s): return "'" + s.replace("'", "'\\''") + "'"
PLANT = [
 ("contar_lineas", r"(?i)cuent[ae]\w*\s+(las\s+)?l[ií]neas\s+(de|del|en)\s+(?:el\s+archivo\s+)?(?P<a>~?/?[\w./-]+)", lambda m: f"wc -l < {m['a']}"),
 ("listar_grandes", r"(?i)(list\w*|muestr\w*)\s+(los\s+)?archivos\s+(m[aá]s\s+grandes\s+)?(de|en)\s+(?P<d>~?/?[\w./-]+)", lambda m: f"ls -lhS {m['d']} | head -11"),
 ("buscar_texto", r"(?i)bus(?:c|qu)\w*\s+(el\s+texto\s+|la\s+palabra\s+)?[\"«']?(?P<t>[^\"»']+?)[\"»']?\s+en\s+(?P<d>~?/?[\w./-]+)", lambda m: f"grep -rn --color=never -- {_q(m['t'].strip())} {m['d']} | head -20"),
 ("uso_disco", r"(?i)(cu[aá]nto\s+(espacio\s+)?ocupa|tama[nñ]o\s+de)\s+(la\s+carpeta\s+)?(?P<d>~?/?[\w./-]+)", lambda m: f"du -sh {m['d']}"),
 ("respaldo", r"(?i)(haz|haga|crea|cree)\w*\s+(un\s+)?(respaldo|backup|copia)\s+(de|del)\s+(?P<a>~?/?[\w./-]+)", lambda m: f"cp -p {m['a']} {m['a']}.bak-$(date +%Y%m%d%H%M%S) && ls -l {m['a']}*.bak-* | tail -1"),
 ("cuenta_regresiva", r"(?i)cuenta\s+regresiva\s+de\s+(?P<n>\d{1,2})", lambda m: f"for i in $(seq {m['n']} -1 1); do echo $i; sleep 1; done; echo listo"),
 ("fecha_hora", r"(?i)(imprim|muestr|dime)\w*\s+la\s+(fecha|hora)", lambda m: "date '+%d/%m/%Y %H:%M:%S'"),
]
SCRIPT_RE = re.compile(r"(?i)\b(script|programa|comando)\b")
def plantilla(text, ejecutar):
    if not SCRIPT_RE.search(text or "") or len(text) > 220: return None
    for nom, rx, gen in PLANT:
        m = re.search(rx, text)
        if not m: continue
        cmd = gen(m.groupdict())
        if re.search(r"(?i)vault|boveda|bóveda|ayuda_enlace|\.ssh|cred|token|secret", cmd): return None
        os.makedirs(_P, exist_ok=True); f = os.path.join(_P, nom + ".sh")
        open(f, "w").write("#!/data/data/com.termux/files/usr/bin/bash\n# plantilla local de Waix: " + nom + "\n" + cmd + "\n"); os.chmod(f, 0o700)
        out = ejecutar("bash " + f)
        return f"Script local (plantilla «{nom}», sin modelo ni nube): {f}\n```bash\n{cmd}\n```\nSalida:\n{out.strip()[:1500]}"
    return None
if __name__ == "__main__":
    print(diagnostico())

# ---- proyectos, diag e intenciones 09/11 (OK usuario 18:25): diccionario humano, sin modelo ----
PDIR = H("~/.waix/entrenamiento/proyectos"); WORK = H("~/waix/work")
TIEM = H("~/waix/work/tiempos.jsonl"); EVF = H("~/.waix/events.jsonl")
INT_PATH = H("~/waix/modulos/intenciones.json")
CAND_PATH = H("~/waix/work/intenciones_pendientes.jsonl")
_VOS = [(r"\bagregá\b","agrega"),(r"\bAgregá\b","Agrega"),(r"\bcreá\b","crea"),(r"\bCreá\b","Crea"),(r"\bhacé\b","hace"),(r"\bHacé\b","Haz"),
        (r"\bdejá\b","deja"),(r"\bponé\b","pon"),(r"\btenés\b","tiene"),(r"\bsabés\b","sabe"),(r"\bpodés\b","puede"),
        (r"\bquerés\b","quiere"),(r"\bSos\b","Eres"),(r"\bsos\b","eres"),(r"\bRespondé\b","Responde"),(r"\bEscribí\b","Escribe"),
        (r"\bUsá\b","Usa"),(r"\busá\b","usa"),(r"\bMir[aá]\b","Mira"),(r"\bmezclá\b","mezcla"),(r"\bMezclá\b","Mezcla"),
        (r"\bcambiá\b","cambia"),(r"\bsacá\b","saca"),(r"\bguardá\b","guarda"),(r"\bleé\b","lee"),(r"\bpedí\b","pide"),
        (r"\bdecime\b","digame"),(r"\bmostrame\b","muestreme"),(r"\bdejame\b","dejeme")]
_INT_CACHE = {"mtime": None, "data": None}

def _norm(t):
    import unicodedata
    t = "".join(c for c in unicodedata.normalize("NFD", (t or "").lower()) if unicodedata.category(c) != "Mn")
    t = re.sub(r"[¿?¡!.,;:]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()

def _slugify(t):
    t = _norm(t)
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")

def _neutro(t):
    for a,b in _VOS: t = re.sub(a,b,t or "")
    return t

def _paso_corto(t, lim=100):
    t = _neutro(re.sub(r"\s+", " ", (t or "").strip()))
    if len(t) <= lim: return t
    corte = t[:lim].rsplit(" ", 1)[0]
    return (corte or t[:lim]) + "…"

def _cargar_intenciones():
    try:
        m = os.path.getmtime(INT_PATH)
        if _INT_CACHE["data"] is not None and _INT_CACHE["mtime"] == m:
            return _INT_CACHE["data"]
        d = json.load(open(INT_PATH, encoding="utf-8"))
        _INT_CACHE["mtime"] = m; _INT_CACHE["data"] = d
        return d
    except Exception:
        return {"intenciones": {}}

def registrar_candidato(frase, motivo, intencion_sugerida=None, extra=None):
    """Anota frase humana para revisión manual (no auto-agrega a intenciones.json)."""
    try:
        os.makedirs(os.path.dirname(CAND_PATH), exist_ok=True)
        rec = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "frase": (frase or "")[:240],
               "motivo": motivo, "sugerida": intencion_sugerida}
        if extra: rec["extra"] = str(extra)[:200]
        # evitar duplicados exactos recientes
        if os.path.isfile(CAND_PATH):
            ult = open(CAND_PATH, encoding="utf-8").read().splitlines()[-40:]
            for l in ult:
                try:
                    if json.loads(l).get("frase") == rec["frase"] and json.loads(l).get("motivo") == motivo:
                        return False
                except Exception: pass
        open(CAND_PATH, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
        return True
    except Exception:
        return False

def _frase_a_patron(frase):
    """Convierte frase del diccionario en (regex, tiene_captura). {nombre} -> grupo."""
    n = _norm(frase)
    if "{nombre}" in n:
        # escapar literal alrededor del placeholder
        partes = n.split("{nombre}")
        rx = r"^\s*" + re.escape(partes[0]) + r"(?P<nombre>[\w\- ]{2,40}?)" + (re.escape(partes[1]) if len(partes) > 1 else "") + r"\s*$"
        return re.compile(rx, re.I), True
    return n, False

def detectar_intencion(text):
    """Devuelve (nombre_intencion, meta_dict, frase_match) o None. Normaliza acentos/mayúsculas."""
    raw = (text or "").strip()
    if not raw or len(raw) > 240: return None
    t = _norm(raw)
    data = _cargar_intenciones().get("intenciones") or {}
    mejores = []
    for nom, meta in data.items():
        for fr in meta.get("frases") or []:
            pat, cap = _frase_a_patron(fr)
            if cap:
                m = pat.search(raw) or pat.search(t)
                if m:
                    extras = dict(meta); extras["nombre"] = (m.group("nombre") or "").strip()
                    # 17/11 OK FitoGF: «y {nombre}» no debe tragarse preguntas de inventario
                    _nn = _norm(extras.get("nombre") or "")
                    if meta.get("accion") == "detalle_proyecto" and re.search(
                        r"\b(proyectos?|cuales|estas|trabajando|parados?|pendientes?|activos?|pausad|list|cuantos)\b", _nn):
                        continue
                    # longitud de la frase plantilla como score
                    mejores.append((len(_norm(fr).replace("{nombre}", "x" * len(extras["nombre"]))), nom, extras, fr))
            else:
                # coincidencia exacta o contención de frase completa (frase larga dentro del texto)
                if t == pat or (len(pat) >= 8 and pat in t) or (len(t) >= 8 and t in pat and abs(len(t) - len(pat)) <= 6):
                    score = len(pat) + (50 if t == pat else 0)
                    mejores.append((score, nom, dict(meta), fr))
    if not mejores: return None
    mejores.sort(key=lambda x: -x[0])
    return mejores[0][1], mejores[0][2], mejores[0][3]

def _cargar_proyectos():
    out = []
    for f in sorted(os.listdir(PDIR)) if os.path.isdir(PDIR) else []:
        if not f.endswith(".json") or ".bak" in f: continue
        try: p = json.load(open(os.path.join(PDIR, f), encoding="utf-8"))
        except Exception: continue
        if not isinstance(p, dict) or "pasos" not in p: continue
        slug = p.get("slug") or f[:-5]
        ps = p.get("pasos") or []
        ok = sum(1 for x in ps if x.get("estado") == "ok")
        pend = [x for x in ps if x.get("estado") == "pendiente"]
        # 09/11: fuente única = JSON del proyecto (misma regla que proyectos.estado_humano).
        # STATUS en work/ podía decir en_progreso mientras el JSON estaba en pausa/atascado.
        e = p.get("estado", "")
        if e == "produccion": est = "completado"
        elif e in ("archivado", "pausado"): est = "pausado"
        elif e == "propuesto" and ps and ok == len(ps): est = "completado" if not p.get("destino") else "por_revisar"  # 09/11: todos los pasos ok
        elif e in ("propuesto", "pendiente"): est = "pendiente"
        elif e in ("activo", "en_espera"): est = "en_progreso"
        else: est = "pendiente"
        prox = pend[0] if pend else None
        ult = ""
        for x in reversed(ps):
            if x.get("ult"): ult = str(x["ult"])[:160]; break
        out.append({"slug": slug, "nombre": p.get("nombre") or slug, "estado": est, "ok": ok, "total": len(ps),
                    "prox": (prox.get("tarea") if prox else "")[:200], "prox_id": prox.get("id") if prox else None,
                    "ult": ult, "pedido": str(p.get("pedido") or "")[:160],
                    "mtime": os.path.getmtime(os.path.join(PDIR, f))})
    return out

def _nom(p):
    return p["slug"].replace("_", " ")

def _linea(i, p):
    # 16/11 FitoGF «más legible»: viñetas, nombre sin guiones bajos, avance «paso X de Y».
    nombre = _nom(p)
    if p["prox_id"] and p["prox"] and p["total"]:
        return f"• {nombre} — paso {min(p['ok'] + 1, p['total'])} de {p['total']}"
    if p["total"] and p["ok"] < p["total"]:
        return f"• {nombre} — {p['ok']} de {p['total']} pasos"
    return f"• {nombre}"

_GRUPOS = [("en_progreso", "🔄", "En curso"), ("por_revisar", "👀", "Esperan su revisión"),
           ("pendiente", "🕒", "Pendientes"), ("pausado", "⏸️", "En pausa"), ("completado", "✅", "Terminados")]

def resumen_proyectos(filtro=None):
    """filtro: None=resumen; 'pendiente' incluye también por_revisar (OK FitoGF 14/11)."""
    P = _cargar_proyectos()
    etiq = {
        "por_revisar": "esperando su revisión",
        "pendiente": "pendientes o esperando su revisión",
        "en_progreso": "en curso",
        "completado": "terminados",
        "pausado": "en pausa",
    }
    if filtro:
        if filtro == "pendiente":
            # 17/11 OK FitoGF: «pendientes» en lenguaje humano = aún con trabajo (incluye en curso)
            sel = [p for p in P if p["estado"] in ("pendiente", "por_revisar", "en_progreso")]
            etiq = dict(etiq); etiq["pendiente"] = "pendientes (con trabajo por hacer)"
        else:
            sel = [p for p in P if p["estado"] == filtro]
        if not sel:
            return f"No hay proyectos {etiq.get(filtro, filtro)}."
        L = [f"Proyectos {etiq.get(filtro, filtro)} ({len(sel)}):", ""]
        if filtro == "completado":
            L.append(", ".join(_nom(p) for p in sorted(sel, key=lambda x: x["slug"])) + ".")
        else:
            for i, p in enumerate(sorted(sel, key=lambda x: (-(1 if x["estado"] == "por_revisar" else 0), -x["mtime"])), 1):
                L.append(_linea(i, p))
        return "\n".join(L)
    g = {}
    for p in P: g.setdefault(p["estado"], []).append(p)
    L = [f"Tengo {len(P)} proyectos:"]
    for e, ico, tit in _GRUPOS:
        if g.get(e): L.append(f"{ico} {len(g[e])} {tit.lower()}")
    for e, ico, tit in _GRUPOS:
        if not g.get(e): continue
        L.append(f"\n{ico} {tit} ({len(g[e])}):")
        if e == "completado":
            L.append(", ".join(_nom(p) for p in sorted(g[e], key=lambda x: x["slug"])) + ".")
        else:
            for i, p in enumerate(sorted(g[e], key=lambda x: -x["mtime"]), 1):
                L.append(_linea(i, p))
    return "\n".join(L)

def _filtro_ultimo_pedido_proyectos():
    """16/11: «más legible / organiza la respuesta anterior» usa el filtro del último pedido de proyectos."""
    try:
        rows = open(H("~/.waix/history.jsonl"), encoding="utf-8").read().splitlines()[-40:]
    except Exception:
        return None
    for l in reversed(rows):
        try: r = json.loads(l)
        except Exception: continue
        if r.get("role") != "user": continue
        tx = str(r.get("text", ""))
        if re.search(r"(?i)legible|organiza|ordena", tx): continue
        if _parece_proyecto(tx):
            return _inferir_filtro_proyectos(tx)
    return None

def detalle_proyecto(nombre):
    P = _cargar_proyectos(); q = _slugify(nombre)
    if not q: return None
    cand = [p for p in P if q == p["slug"] or q in p["slug"] or q in _slugify(p["nombre"])]
    if not cand:
        toks = [t for t in q.split("_") if len(t) > 2]
        cand = [p for p in P if all(t in p["slug"] or t in _slugify(p["nombre"]) for t in toks)] if toks else []
    if not cand: return f"No encontré el proyecto «{nombre.strip()}» entre {len(P)} proyectos."
    p = sorted(cand, key=lambda x: (-(q == x["slug"]), -x["mtime"]))[0]
    L = [f"Proyecto «{p['slug']}»" + (f" ({p['nombre']})" if p["nombre"] != p["slug"] else "") + ".",
         f"Estado: {p['estado']} · pasos {p['ok']}/{p['total']}."]
    if p["prox"]: L.append(f"Paso actual (#{p['prox_id']}): {_paso_corto(p['prox'], 160)}")
    elif p["estado"] == "completado": L.append("No quedan pasos pendientes; está marcado como completado.")
    if p["ult"]: L.append("Último resultado/error: " + _paso_corto(p["ult"], 160))
    if p["pedido"]: L.append("Pedido: " + _paso_corto(p["pedido"], 160))
    L.append(f"Actualizado: {time.strftime('%d/%m %H:%M', time.localtime(p['mtime']))} (hora de Brasilia).")
    return "\n".join(L)

def porque_nube():
    ultimo = None
    try:
        for l in open(TIEM, encoding="utf-8"):
            try: r = json.loads(l)
            except Exception: continue
            if r.get("via") != "chat": continue
            # no tomar la propia pregunta «por qué la nube»
            if _norm(str(r.get("msg", ""))).find("nube") >= 0 and _norm(str(r.get("msg", ""))).find("por que") >= 0: continue
            if _norm(str(r.get("msg", ""))).find("porque") >= 0 and _norm(str(r.get("msg", ""))).find("nube") >= 0: continue
            ultimo = r
    except Exception: pass
    if not ultimo:
        return "No tengo registrado todavía si la respuesta anterior fue local o por la nube (falta tiempos.jsonl)."
    fuente = ultimo.get("fuente", "?"); seg = ultimo.get("seg"); msg = ultimo.get("msg", "")[:120]
    modelo = ""; motivo = ""
    try:
        ft = time.mktime(time.strptime(ultimo["fecha"], "%Y-%m-%d %H:%M:%S"))
        for l in open(EVF, encoding="utf-8", errors="ignore"):
            try: e = json.loads(l)
            except Exception: continue
            t = e.get("ts") or 0
            if not isinstance(t, (int, float)) or abs(t - ft) > 180: continue
            if e.get("kind") == "model":
                m = str(e.get("msg", ""))
                if ":" in m and not m.startswith("ruta"): modelo = m.split(":", 1)[0].strip()
            if e.get("kind") == "tool": motivo = "el pedido usó herramientas (ejecutar/leer/escribir)"
            if e.get("kind") == "error" and "429" in str(e.get("msg")): motivo = (motivo + "; " if motivo else "") + "hubo límites 429 en proveedores"
    except Exception: pass
    if fuente == "nube":
        if not motivo: motivo = "el pedido se clasificó para la nube (código/herramientas, respuesta local pobre, o prefijo /nube)"
        return (f"La respuesta anterior («{msg}») salió por la nube"
                + (f" con el modelo {modelo}" if modelo else "")
                + (f" en {seg}s" if seg is not None else "")
                + f". Motivo: {motivo}."
                + " No fue por Telegram ni por instalar paquetes.")
    if fuente == "local":
        return (f"La respuesta anterior («{msg}») se resolvió en local"
                + (f" en {seg}s" if seg is not None else "")
                + ". No usé la nube en ese turno.")
    return f"La última vía registrada es «{fuente}» para «{msg}»."

def _parece_proyecto(t):
    n = _norm(t)
    return bool(re.search(
        r"\b(proyectos?|pendientes?|en proceso|en progreso|activos?|completados?|finalizados?|pausados?|parados?|"
        r"trabajando|propuestos?|bioguild|legible|/proyectos|esperando revision|por revisar|listos? para revisar|"
        r"pendientes? (a |de )?implementacion|para implementar|en produccion)\b", n))

def _inferir_filtro_proyectos(text):
    """Inventario local: nunca nube/STATUS de work. Aliases humanos → filtro."""
    n = _norm(text)
    if re.search(r"\b(esperando revision|por revisar|listos? para revisar|a implementar|de implementacion|"
                 r"pendientes? (a |de )?implementacion|para implementar|propuestos?)\b", n):
        return "por_revisar"
    if re.search(r"\b(finalizad\w*|completad\w*|terminad\w*|en produccion)\b", n):
        return "completado"
    # 17/11 OK FitoGF: «en qué estás trabajando» / activos → en curso
    if re.search(r"\b(en proceso|en progreso|activos?|en marcha|trabajando)\b", n):
        return "en_progreso"
    # 17/11 OK FitoGF: «parados» = pausados
    if re.search(r"\b(pausad\w*|archivad\w*|parados?)\b", n):
        return "pausado"
    if re.search(r"\bpendientes?\b", n):
        return "pendiente"
    return None

def _ejecutar_intencion(nom, meta):
    acc = meta.get("accion")
    if acc == "ping":
        return ping_estado(), "ping (local, sin modelo)"
    if acc == "diagnostico":
        return diagnostico(), "diagnostico (local, sin modelo)"
    if acc == "porque_nube":
        return porque_nube(), "porque_nube (local, sin modelo)"
    if acc == "detalle_proyecto":
        # 17/11 OK FitoGF: no tratar preguntas de lista («y en qué proyectos…», «parados») como nombre
        txt = meta.get("_texto") or ""
        nom = (meta.get("nombre") or "").strip()
        f = _inferir_filtro_proyectos(txt) or _inferir_filtro_proyectos(nom)
        n = _norm(nom)
        if f or re.search(r"\b(proyectos?|cuales|que|estas|trabajando|parados?|pendientes?|activos?|pausad)\b", n):
            if f:
                return resumen_proyectos(filtro=f), "proyectos (local, sin modelo; idea de lista)"
            if _parece_proyecto(txt) or _parece_proyecto(nom):
                return resumen_proyectos(filtro=_inferir_filtro_proyectos(txt)), "proyectos (local, sin modelo; idea de lista)"
        return detalle_proyecto(nom), "proyecto_detalle (local, sin modelo)"
    if acc == "resumen_proyectos":
        f = meta.get("filtro")
        if nom == "formato_legible":  # 16/11: no forzar «pendientes»; usar lo que pidió antes
            f = _inferir_filtro_proyectos(meta.get("_texto", "")) or _filtro_ultimo_pedido_proyectos()
        return resumen_proyectos(filtro=f), "proyectos (local, sin modelo)"
    return None

def ruta_local_por_intencion(text):
    """Ruta local vía diccionario de intenciones (proyectos, nube, diag)."""
    try:  # 17/11 FitoGF: «qué es X» → significado real y etimología, sin internet
        import diccionario_etimologico as _DE
        _de = _DE.ruta_definicion(text)
        if _de: return _de
    except Exception:
        pass
    try:  # 09/11: «implementa/auto programa X» -> proyecto propio, sin nube
        _im = ruta_implementar(text)
        if _im: return _im
    except Exception: pass
    det = detectar_intencion(text)
    if det:
        nom, meta, fr = det
        meta = dict(meta); meta["_texto"] = text
        out = _ejecutar_intencion(nom, meta)
        if out:
            return out
    # 14/11 OK FitoGF: inventario de proyectos siempre local (aunque la frase no esté en intenciones.json)
    if _parece_proyecto(text):
        f = _inferir_filtro_proyectos(text)
        return resumen_proyectos(filtro=f), "proyectos (local, sin modelo)"
    return None

def ruta_proyectos_o_nube(text):
    """Inventario de proyectos SIEMPRE local (JSON canónico). Sin nube ni STATUS de work/."""
    det = detectar_intencion(text)
    if det:
        nom, meta, fr = det
        meta = dict(meta); meta["_texto"] = text
        if meta.get("accion") == "diagnostico":
            return None
        out = _ejecutar_intencion(nom, meta)
        if out:
            return out
    if _parece_proyecto(text) or es_pregunta_proyectos(text):
        f = _inferir_filtro_proyectos(text)
        return resumen_proyectos(filtro=f), "proyectos (local, sin modelo)"
    return None

def es_pregunta_proyectos(text):
    det = detectar_intencion(text)
    if det and det[1].get("accion") in ("resumen_proyectos", "detalle_proyecto"):
        return True
    return _parece_proyecto(text)

def valorar_frase(texto, sirvio, reformulacion=None):
    """Hook 👎/👍: si no sirvió, registra la frase (y la reformulación si viene) como candidata."""
    if sirvio:
        return False
    registrar_candidato(texto, "voto_malo", None)
    if reformulacion:
        sug = None
        det = detectar_intencion(texto)
        if det: sug = det[0]
        registrar_candidato(reformulacion, "reformulacion_tras_voto_malo", sug)
        return True
    return True
# -*- coding: utf-8 -*-

# ---------- 09/11 23:5x (OK usuario): ping local y pedidos «implementa/auto programa X» -> proyecto local ----------
def ping_estado():
    """«ping» -> pong + estado breve, sin modelo ni nube."""
    bits = ["pong 🏓 (local, sin modelo)", "API: ok"]
    try:
        import urllib.request as _u
        _u.urlopen("http://127.0.0.1:8080/health", timeout=1.5).read(); bits.append("modelo local: arriba")
    except Exception:
        bits.append("modelo local: en reposo (se levanta al usarlo)")
    try:
        mi = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if ":" in l}
        bits.append(f"RAM libre: {mi.get('MemAvailable', 0)//1024} MB")
    except Exception: pass
    try:
        import sys as _s; _s.path.insert(0, H("~/waix/bin")); import proyectos as _P
        bits.append(f"proyectos listos para trabajar: {len(_P.elegibles())}")
    except Exception: pass
    bits.append("hora: " + time.strftime("%H:%M"))
    return " · ".join(bits)

IMPL_RE = re.compile(r"\b(implementa(r|lo|la|las|los)?|implementes|auto ?programa(r|cion|te|rte)?|autoprogramacion|"
                     r"debes (permitir|agregar|anadir|implementar|crear|hacer que|poder|tener)|deberias (permitir|agregar|anadir|tener|poder)|"
                     r"(agrega|agregale|anade|anadele|agregar|anadir) (una |la |un |el )?(funcion|funcionalidad|opcion|boton|forma|manera)|"
                     r"quiero que (la app|waix|puedas|se pueda|me dejes) )")
IMPL_NO = re.compile(r"^(como|que|por que|porque|cuando|donde|cual|cuales)\b")
REF_RE = re.compile(r"\b(esa|eso|esto|esta|ese|lo anterior|lo que te pedi|lo mismo)\b")
SWIPE_RE = re.compile(r"arrastr|desliz|swipe|hacia los lados|citar|responder a (un|ese|este) mensaje|referencia a (ese|un|este) mensaje")
_RELLENO = re.compile(r"\b(debes|deberias|quiero|que|implementa\w*|implementes|auto ?programa\w*|usando|tu|tus|capacidad|de|la|el|los|las|un|una|para|poder|permitir|agrega\w*|anade\w*|hacer|esa|ese|funcionalidad|funcion|por favor|waix|app)\b")

def _ultimo_pedido_usuario(excluir):
    try:
        L = [json.loads(l) for l in open(H("~/.waix/history.jsonl"), encoding="utf-8").read().splitlines()[-20:] if l.strip()]
    except Exception: return ""
    ex = _norm(excluir)
    for m in reversed(L):
        if m.get("role") != "user": continue
        t = m.get("text") or ""; n = _norm(t)
        if n == ex or len(n) < 25 or (REF_RE.search(n) and IMPL_RE.search(n) and len(n) < 70): continue
        if detectar_intencion(t) or _parece_proyecto(t): continue  # consultas de estado no son pedidos
        return t
    return ""

def es_pedido_implementar(text):
    n = _norm(text)
    return bool(n and len(n) <= 400 and IMPL_RE.search(n) and not IMPL_NO.match(n) and not n.startswith("/"))

def _log_disenar(det):
    try: open(H("~/waix/work/investigar_ruta.log"), "a", encoding="utf-8").write(time.strftime("%d/%m %H:%M:%S ") + det[:300] + "\n")
    except Exception: pass

def _disenar_proyecto(pedido, slug, _P):
    """investigar.disenar -> ('existente', (resp, herr)) | ('nuevo', pr, fuente) | None (usar plantilla)."""
    try:
        import sys as _s
        if H("~/waix/modulos") not in _s.path: _s.path.insert(0, H("~/waix/modulos"))
        import investigar as _I
        r = _I.disenar(pedido, nube=True, registrar=False, slug=slug)
    except Exception as e:
        _log_disenar(f"{slug}: error {type(e).__name__}: {e}"); return None
    if not isinstance(r, dict):
        _log_disenar(f"{slug}: respuesta no dict"); return None
    if r.get("existente"):
        pr = _I.proyecto_existente(slug)
        if not pr:
            _log_disenar(f"{slug}: existente pero ilegible"); return None
        ok = sum(1 for x in pr.get("pasos") or [] if x.get("estado") == "ok")
        if pr.get("estado") in ("en_espera", "pendiente", "propuesto") and ok < len(pr.get("pasos") or []):
            pr["estado"] = "activo"; pr["ult_t"] = 0; _P.guardar(pr)
        _log_disenar(f"{slug}: existente ({ok}/{len(pr.get('pasos') or [])})")
        return "existente", ((f"Eso ya es un proyecto mío: «{pr['slug']}» ({ok}/{len(pr.get('pasos') or [])} pasos hechos). "
                "Lo trabajo yo en local, paso a paso, en una copia (sin tocar la app en uso), y lo puse primero en la cola."), "proyecto_existente (local, investigar)")
    pr = r.get("proyecto")
    if not r.get("ok") or not isinstance(pr, dict) or not pr.get("pasos"):
        _log_disenar(f"{slug}: sin diseño válido ({r.get('det')})"); return None
    try:
        pr["slug"] = slug
        pr["estado"] = "activo"; pr["ult_t"] = 0
        pr["pedido"] = "Pedido del usuario " + time.strftime("%d/%m %H:%M") + ": " + pedido
        pr.setdefault("creado", time.time()); pr.setdefault("copiar", []); pr.setdefault("destino", [])
        pr["diseno"] = {"fuente": r.get("fuente"), "consultas_nube": r.get("consultas_nube", 0), "t": time.time()}
        for x in pr["pasos"]:
            c = x.get("contexto") or ""
            if "Pedido del usuario" not in c: x["contexto"] = (c + " Pedido del usuario: " + pedido).strip()
            for k, v in (("estado", "pendiente"), ("racha", 0), ("pistas_dadas", 0), ("intentos", 0), ("pistas", [])): x.setdefault(k, v)
        pr = _P.crear(pr)
    except Exception as e:
        _log_disenar(f"{slug}: error al registrar {type(e).__name__}: {e}"); return None
    _log_disenar(f"{slug}: nuevo {len(pr.get('pasos') or [])} pasos, fuente={r.get('fuente')}, nube={r.get('consultas_nube', 0)}")
    return "nuevo", pr, r.get("fuente") or "local"

def ruta_implementar(text):
    """Pedido de construir/implementar algo -> proyecto propio de Waix (sin nube). Devuelve (respuesta, herramienta) o None."""
    if not es_pedido_implementar(text): return None
    n = _norm(text); pedido = text.strip()
    if REF_RE.search(n) and len(n) < 160:
        prev = _ultimo_pedido_usuario(text)
        if prev: pedido = prev.strip() + " (" + text.strip() + ")"
    import sys as _s; _s.path.insert(0, H("~/waix/bin")); import proyectos as _P
    np_ = _norm(pedido)
    # ¿ya es un proyecto mío?
    for pr in _P.listar():
        claves = [c.lower() for c in (pr.get("chat_claves") or [])] + [pr["slug"].replace("_", " ")]
        if SWIPE_RE.search(np_) and pr["slug"] == "deslizar_para_citar" or any(len(c) >= 5 and _norm(c) in np_ for c in claves):
            ok = sum(1 for x in pr["pasos"] if x["estado"] == "ok")
            if pr.get("estado") in ("en_espera", "pendiente", "propuesto") and ok < len(pr["pasos"]):
                pr["estado"] = "activo"; pr["ult_t"] = 0; _P.guardar(pr)
            return (f"Eso ya es un proyecto mío: «{pr['slug']}» ({ok}/{len(pr['pasos'])} pasos hechos). "
                    "Lo trabajo yo en local, paso a paso, en una copia (sin tocar la app en uso), y lo puse primero en la cola."), "proyecto_existente (local, sin modelo)"
    titulo = " ".join(w for w in _RELLENO.sub(" ", np_).split() if len(w) > 2)[:5 * 12]
    titulo = " ".join(titulo.split()[:5]) or "pedido"
    # 10/11: diseño con investigar.disenar (manual arquitectura_proyectos.md; local primero, Colmena 1 vez solo si falta,
    # cupo 500/día y máx. 2/proyecto/día). Si falla, plantilla desde_pedido como antes.
    _d = _disenar_proyecto(pedido, _P._slug(titulo), _P)
    if _d and _d[0] == "existente":
        return _d[1]
    if _d and _d[0] == "nuevo":
        pr, fuente = _d[1], _d[2]
        return (f"Listo: lo registré como proyecto propio «{pr['slug']}» con {len(pr['pasos'])} pasos chicos, "
                f"diseñado según mi manual de arquitectura ({'local' if fuente == 'local' else 'local + una consulta a la Colmena'}). "
                "Lo programo yo en local, en mi ciclo de proyectos, trabajando en copias; cuando pase sus pruebas te lo dejo para revisar."), f"proyecto_nuevo (diseño {fuente}, investigar)"
    pr = _P.desde_pedido(titulo)  # slug corto y legible; el pedido completo va en pedido/contexto
    if pr.get("pedido") == titulo:
        pr["pedido"] = "Pedido del usuario " + time.strftime("%d/%m %H:%M") + ": " + pedido
        for x in pr.get("pasos", []): x["contexto"] = "Pedido del usuario: " + pedido
        _P.guardar(pr)
    return (f"Listo: lo registré como proyecto propio «{pr['slug']}» con {len(pr['pasos'])} pasos chicos (plan, núcleo y prueba). "
            "Lo programo yo en local, en mi ciclo de proyectos, trabajando en copias; cuando pase sus pruebas te lo dejo para revisar."), "proyecto_nuevo (local, sin modelo)"
