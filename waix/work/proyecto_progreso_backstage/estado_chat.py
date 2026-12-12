import glob, json, os, unicodedata

def _norm(texto):
    t = str(texto or "").lower()
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    for ch in "¿?¡!":
        t = t.replace(ch, "")
    return " ".join(t.split())

def es_pregunta_estado(texto):
    t = _norm(texto)
    if t.startswith("que es ") or t == "que es":
        return False
    if "busc" in t and "clima" in t:
        return False
    return any(k in t for k in (
        "que estas haciendo", "en que andas", "que tenes pendiente",
        "estas haciendo", "tenes pendiente",
    ))

def responder_estado(carpeta, tick, ahora):
    acts = []
    for path in glob.glob(os.path.join(carpeta, "*.json")):
        try:
            d = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        if d.get("estado") != "activo":
            continue
        pasos = d.get("pasos") or []
        pend = [p for p in pasos if p.get("estado") == "pendiente"]
        if not pend:
            continue
        acts.append((d.get("prioridad", 99), str(d.get("slug") or ""), pend, len(pasos), d))
    acts.sort(key=lambda x: (x[0], x[1]))
    n = len(acts)
    pr, slug, pend, total, d = acts[0]
    pid = pend[0].get("id")
    total = len(d.get("pasos") or [])
    entren = "sí" if (os.path.exists(tick) and (ahora - os.path.getmtime(tick)) < 300) else "no"
    return f"Proyecto en curso: {slug}, paso {pid}/{total}. Pendientes: {n} proyectos. Entrenando: {entren}."
