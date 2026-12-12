"""dividir_paso.py — 05/11 (OK usuario t666u): Waix divide un paso grande en subpasos propios.
No inventa el contenido del mentor: Waix propone la lista; cada subpaso aprobado deja respaldo sano.
No entrena ni activa LoRA."""
import os, re, json, time, shutil
H = os.path.expanduser
LINEAS_MAX = 40
RACHA_MIN = 3

def _lineas(ruta):
    try:
        if not os.path.exists(ruta): return 0
        return sum(1 for _ in open(ruta, errors="ignore"))
    except Exception: return 0

def necesita(pa, wd):
    """True si el paso merece dividirse: 3 fallos seguidos o archivo > ~40 líneas."""
    f = os.path.join(wd, pa.get("archivo", ""))
    if f.endswith(".json"): return False  # 28/11 grok: un .json no se parte en piezas de código (el pedido de "CODE file" hacía escribir Python dentro del .json)
    return (pa.get("racha", 0) >= RACHA_MIN) or (_lineas(f) > LINEAS_MAX) or bool(pa.get("subpasos"))

def sugerir_en_prompt(pa, wd):
    """Texto corto para el prompt: norma + cómo proponer subpasos. '' si no hace falta."""
    if not necesita(pa, wd): return ""
    cur = subpaso_actual(pa)
    if pa.get("subpasos") and not cur and pa.get("racha", 0) >= RACHA_MIN:  # 27/11 grok: trozos ok pero el paso sigue fallando
        hechos = "; ".join(x.get("tarea", "")[:60] for x in pa["subpasos"])
        return ("Your previous pieces compile but the FULL step still fails. Pieces done: " + hechos + "\n"
                "Split the step AGAIN into 3 to 5 NEW smaller pieces (one function each, ~15 lines), focused on what still fails:\n"
                "```json\n{\"subpasos\":[{\"tarea\":\"...\"},{\"tarea\":\"...\"},{\"tarea\":\"...\"}]}\n```\n"
                "Then, in the SAME answer, write the CODE file for the first new piece (real code, not a plan).\n")
    if cur:
        return (f"SUBPASO actual {cur['id']}/{len(pa['subpasos'])}: {cur['tarea']}\n"
                "Trabaja SOLO este subpaso. Al terminar, el checker del paso completo sigue mandando; "
                "si este trozo quedó sano se guarda como respaldo.\n")
    return (
        "PASO GRANDE: tras 3 fallos o archivo >~40 líneas, divídelo tú (norma «dividir pasos grandes»).\n"
        "Propón 3 a 5 subpasos propios en un bloque JSON así:\n"
        "```json\n{\"subpasos\":[{\"tarea\":\"...\"},{\"tarea\":\"...\"}]}\n```\n"
        "Then, in the SAME answer, write real CODE for ONLY the first one (never just the plan). Cada subpaso aprobado queda como respaldo sano "
        "(.ultimo_aprobado) si el archivo compila/pasa node --check.\n"
    )

def _extraer_lista(txt):
    """Saca la lista de subpasos que propuso Waix (él escribe las tareas)."""
    if not txt: return []
    m = re.search(r"```json\s*(\{.*?\}|\[.*?\])\s*```", txt, re.S)
    raw = m.group(1) if m else None
    if not raw:
        m = re.search(r"\{\s*\"subpasos\"\s*:\s*\[.*?\]\s*\}", txt, re.S)
        raw = m.group(0) if m else None
    if not raw: return []
    try: data = json.loads(raw)
    except Exception: return []
    items = data.get("subpasos") if isinstance(data, dict) else data
    out = []
    for i, it in enumerate(items or [], 1):
        if isinstance(it, str) and it.strip():
            out.append({"id": i, "tarea": it.strip()[:300], "estado": "pendiente"})
        elif isinstance(it, dict) and (it.get("tarea") or it.get("titulo")):
            out.append({"id": i, "tarea": (it.get("tarea") or it.get("titulo")).strip()[:300], "estado": "pendiente"})
    # 25/11 grok-bot: descartar ecos del contexto (módulos/normas/pistas) que el modelo copia como "subpasos"
    _eco = re.compile(r"^(M[ÓO]DULO DE WAIX|NORMA\b|MENTOR HINT|MICRO STEPS|LIBRARY|BIBLIOTECA)", re.I)
    out = [x for x in out if not _eco.search(x["tarea"]) and len(re.sub(r"[\W_]+", "", x["tarea"])) >= 8]
    for i, x in enumerate(out, 1): x["id"] = i
    return out[:8]

def aplicar(pr, pa, txt, guardar):
    """Si Waix propuso subpasos en txt y el paso aún no tiene, los guarda. True si aplicó."""
    if pa.get("subpasos") and subpaso_actual(pa): return False  # 27/11 grok: si todos quedaron ok y el paso sigue fallando, puede re-dividir
    lista = _extraer_lista(txt)
    if len(lista) < 2: return False
    if pa.get("subpasos"):
        pa.setdefault("subpasos_previos", []).append(pa["subpasos"]); pa["subpasos_previos"] = pa["subpasos_previos"][-3:]
        pa["redivisiones"] = pa.get("redivisiones", 0) + 1
    pa["subpasos"] = lista
    try: guardar(pr)
    except Exception: pass
    try:
        open(H("~/.waix/entrenamiento/para_mentor.md"), "a", encoding="utf-8").write(
            f"\n- [{time.strftime('%d/%m %H:%M')}] Waix dividió {pr.get('slug')} paso {pa.get('id')} en {len(lista)} subpasos propios.\n")
    except Exception: pass
    return True

def subpaso_actual(pa):
    for s in pa.get("subpasos") or []:
        if s.get("estado") != "ok": return s
    return None

def _compila(ruta):
    if not os.path.exists(ruta) or not open(ruta, errors="ignore").read().strip(): return False
    try:
        if ruta.endswith(".py"):
            import subprocess
            return subprocess.run(["python", "-m", "py_compile", ruta], capture_output=True, timeout=20).returncode == 0
        if ruta.endswith(".js"):
            import subprocess
            return subprocess.run(["node", "--check", ruta], capture_output=True, timeout=20).returncode == 0
        return len(open(ruta, errors="ignore").read()) > 20
    except Exception: return False


def _es_solo_propuesta(src):
    """True si el archivo es (casi) solo el JSON de subpasos, no código real."""
    t = (src or "").strip()
    if not t: return True
    # quita comentarios JS/py simples
    t2 = re.sub(r"//.*?$|#.*?$", "", t, flags=re.M)
    t2 = re.sub(r"/\*.*?\*/", "", t2, flags=re.S).strip()
    if not t2: return True
    try:
        data = json.loads(t2)
        if isinstance(data, dict) and "subpasos" in data: return True
        if isinstance(data, list) and data and all(isinstance(x, (str, dict)) for x in data): return True
    except Exception:
        pass
    # objeto suelto con clave subpasos aunque falle json estricto
    if t2.lstrip().startswith("{") and "subpasos" in t2[:80]: return True
    return False

def _parece_codigo(ruta, src):
    """Exige señales mínimas de código del lenguaje, no solo literales/JSON."""
    if _es_solo_propuesta(src): return False
    if ruta.endswith(".js"):
        return bool(re.search(r"\b(require|function|const|let|var|=>|vm\.|readFileSync)\b", src))
    if ruta.endswith(".py"):
        return bool(re.search(r"\b(def|import|class|return)\b", src))
    return len(src.strip()) > 40

def aprobar_subpaso_si_sano(pr, pa, wd, guardar):
    """Si hay subpaso pendiente y el archivo actual es código real que compila, lo marca ok y copia respaldo sano.
    06/11 (OK t667s2975): no aprobar si el archivo es solo el JSON de propuesta de subpasos."""
    cur = subpaso_actual(pa)
    if not cur: return False
    f = os.path.join(wd, pa.get("archivo", ""))
    if f.endswith(".json"): return False  # 28/11 grok: antes cualquier texto >40 letras se guardaba como "aprobado" en un .json
    src = open(f, errors="ignore").read() if os.path.exists(f) else ""
    if _es_solo_propuesta(src) or not _parece_codigo(f, src): return False
    if not _compila(f): return False
    cur["estado"] = "ok"
    try:
        shutil.copy(f, f + ".ultimo_aprobado")
        open(f + f".aprobado_sub{cur['id']}", "w").write(open(f, errors="ignore").read())
        open(f + ".ultimo_aprobado.origen", "w").write(
            f"subpaso {cur['id']} de {pr.get('slug')} paso {pa.get('id')} ({time.strftime('%d/%m %H:%M')})\n")
    except Exception: pass
    try: guardar(pr)
    except Exception: pass
    return True
