#!/usr/bin/env python3
"""Rastreador de uso de Waix (GROK 12/12/2026, pedido de FitoGF 08:21).
Guarda fecha y hora de la ultima vez que Waix uso cada herramienta, diccionario,
manual y programa, para ver que no esta usando. Solo lee registros; no cambia nada mas.
Uso: python3 rastreador_uso.py            -> actualiza y publica www/uso_recursos.json
     python3 rastreador_uso.py --resumen  -> imprime resumen
Desde codigo: import rastreador_uso; rastreador_uso.marcar("herramienta", "buscar")
"""
import os, json, re, time, glob, sys
try: import fcntl
except Exception: fcntl = None
H = os.path.expanduser
W = H("~/waix"); D = H("~/.waix")
EST = os.path.join(D, "uso_recursos.json")
PUB = os.path.join(W, "www", "uso_recursos.json")
LOCK = EST + ".lock"
EVENTS = os.path.join(D, "events.jsonl")
MODUSO = os.path.join(D, "modulos_uso.jsonl")

def _bak(p): return re.search(r"\.bak|\.orig|~$|\.desactivado", os.path.basename(p)) is not None
def _ts(v):
    try: return float(v or 0)
    except Exception: pass
    try:
        import calendar
        return calendar.timegm(time.strptime(str(v)[:19], "%Y-%m-%dT%H:%M:%S"))
    except Exception: return 0
def _fmt(t): return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))

def inventario():
    inv = {}
    def add(tipo, nombre, ruta=""):
        inv.setdefault(tipo + ":" + nombre, {"tipo": tipo, "nombre": nombre, "ruta": ruta})
    try:
        src = open(os.path.join(W, "bin", "waix-api.py"), encoding="utf-8").read()
        m = re.search(r'TOOLS_DOC = """(.*?)"""', src, re.S)
        for n in re.findall(r"^- ([a-z_]+)\b", m.group(1) if m else "", re.M): add("herramienta", n)
    except Exception: pass
    try:
        for e in json.load(open(os.path.join(W, "modulos", "indice.json"), encoding="utf-8")):
            if isinstance(e, dict) and e.get("nombre"): add("diccionario", e["nombre"], e.get("archivo", ""))
    except Exception: pass
    for pat in ("bin/biblioteca_*.json", "bin/buenas_practicas_*.json", "bin/diccionario*.json", "modulos/*.json"):
        for p in glob.glob(os.path.join(W, pat)):
            if not _bak(p): add("diccionario", os.path.splitext(os.path.basename(p))[0], p)
    for pat in ("*.md", "modulos/*.md", "modulos/*/*.md", "conocimiento/*.md", "bin/*.md"):
        for p in glob.glob(os.path.join(W, pat)):
            if not _bak(p): add("manual", os.path.basename(p), p)
    for pat in ("*.md", "lecciones/*.md"):
        for p in glob.glob(os.path.join(D, pat)):
            if not _bak(p) and "enlace" not in p: add("manual", os.path.basename(p), p)
    for pat in ("bin/*.py", "bin/*.sh", "modulos/*.py"):
        for p in glob.glob(os.path.join(W, pat)):
            b = os.path.basename(p)
            if not _bak(p) and not b.startswith(("parche", "patch", "tmp_")): add("programa", b, p)
    return inv

def _cargar():
    try: return json.load(open(EST, encoding="utf-8"))
    except Exception: return {"recursos": {}, "pos": {}}
def _guardar(s):
    tmp = EST + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(s, f, ensure_ascii=False)
    os.replace(tmp, EST)
def _toca(s, tipo, nombre, ts, origen=""):
    k = tipo + ":" + nombre
    r = s["recursos"].setdefault(k, {"tipo": tipo, "nombre": nombre, "veces": 0, "ultimo_t": 0})
    r["veces"] = r.get("veces", 0) + 1
    if ts >= r.get("ultimo_t", 0):
        r["ultimo_t"] = ts; r["ultimo"] = _fmt(ts); r["origen"] = origen[:120]

class _Lock:
    def __enter__(self):
        self.f = open(LOCK, "a")
        if fcntl: fcntl.flock(self.f, fcntl.LOCK_EX)
    def __exit__(self, *a):
        if fcntl: fcntl.flock(self.f, fcntl.LOCK_UN)
        self.f.close()

def marcar(tipo, nombre, origen="directo"):
    """Para que cualquier parte de Waix anote un uso al instante."""
    try:
        with _Lock():
            s = _cargar(); _toca(s, tipo, str(nombre), time.time(), origen); _guardar(s)
    except Exception: pass

def _lineas(s, ruta):
    """Lee solo lo nuevo de un .jsonl (recuerda hasta donde leyo)."""
    try: tam = os.path.getsize(ruta)
    except Exception: return []
    pos = s["pos"].get(ruta, 0)
    if tam < pos: pos = 0  # el archivo se roto
    out = []
    with open(ruta, "rb") as f:
        f.seek(pos)
        for b in f:
            if not b.endswith(b"\n"): break
            pos += len(b)
            try: out.append(json.loads(b.decode("utf-8", "replace")))
            except Exception: pass
    s["pos"][ruta] = pos
    return out

def actualizar():
    inv = inventario()
    herr = {v["nombre"] for v in inv.values() if v["tipo"] == "herramienta"}
    por_archivo = {}
    for v in inv.values():
        if v["tipo"] in ("programa", "manual"): por_archivo[v["nombre"]] = v["tipo"]
        elif v["tipo"] == "diccionario": por_archivo[v["nombre"] + ".json"] = "diccionario"
    rx_arch = re.compile(r"([A-Za-z0-9_.\-]+\.(?:py|sh|md|json))")
    with _Lock():
        s = _cargar()
        primera = not s["pos"]
        if primera and os.path.exists(EVENTS + ".1"):
            for e in _lineas(s, EVENTS + ".1"): pass
            s["pos"].pop(EVENTS + ".1", None)
            fuentes_ev = [EVENTS + ".1", EVENTS]
        else: fuentes_ev = [EVENTS]
        for e in _lineas(s, MODUSO):
            try: ts = time.mktime(time.strptime(e.get("fecha", ""), "%Y-%m-%d %H:%M:%S"))
            except Exception: continue
            for m in e.get("modulos") or []:
                if m and not m.startswith("("): _toca(s, "diccionario", m, ts, (e.get("mensaje") or "")[:80])
        for ruta in fuentes_ev:
            evs = _lineas(s, ruta)
            if ruta.endswith(".1"): s["pos"].pop(ruta, None)
            for e in evs:
                k = e.get("kind"); msg = str(e.get("msg", "")); ts = _ts(e.get("ts"))
                if not ts: continue
                if k == "tool":
                    m = re.match(r"(?:paso \d+/\d+: )?([a-z_]+)\b", msg)
                    if m and m.group(1) in herr: _toca(s, "herramienta", m.group(1), ts, msg[:100])
                elif k == "result":
                    m = re.match(r"([a-z_]+):", msg)
                    if m and m.group(1) in herr: _toca(s, "herramienta", m.group(1), ts, msg[:100])
                elif k in ("exec", "code", "diff"):
                    n = {"exec": "ejecutar", "code": "leer_codigo", "diff": "modificarse"}[k]
                    if n in herr: _toca(s, "herramienta", n, ts, msg[:100])
                if k in ("tool", "exec", "code", "diff", "result"):
                    for a in set(rx_arch.findall(msg)):
                        t = por_archivo.get(a)
                        if t: _toca(s, t, a if t != "diccionario" else a[:-5], ts, msg[:100])
        _guardar(s)
    return publicar(s, inv)

def publicar(s, inv):
    ahora = time.time(); items = []
    claves = set(inv) | set(s["recursos"])
    for k in claves:
        base = inv.get(k) or {"tipo": k.split(":", 1)[0], "nombre": k.split(":", 1)[1], "ruta": ""}
        r = s["recursos"].get(k, {})
        t = r.get("ultimo_t", 0)
        items.append({"tipo": base["tipo"], "nombre": base["nombre"], "ultimo": r.get("ultimo") if t else None,
                      "hace_h": round((ahora - t) / 3600, 1) if t else None, "veces": r.get("veces", 0),
                      "origen": r.get("origen", ""), "en_inventario": k in inv})
    items.sort(key=lambda x: (x["tipo"], x["hace_h"] is not None, -(x["hace_h"] or 0)))
    res = {}
    for x in items:
        q = res.setdefault(x["tipo"], {"total": 0, "hoy": 0, "semana": 0, "nunca": 0})
        q["total"] += 1
        if x["hace_h"] is None: q["nunca"] += 1
        elif x["hace_h"] <= 24: q["hoy"] += 1
        elif x["hace_h"] <= 168: q["semana"] += 1
    out = {"generado": _fmt(ahora), "resumen": res, "recursos": items,
           "nota": "Fuentes: registro de modulos del enrutador y eventos de herramientas. Lo que nunca aparece en esos registros sale como 'nunca'."}
    tmp = PUB + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(out, f, ensure_ascii=False)
    os.replace(tmp, PUB)
    return out

if __name__ == "__main__":
    o = actualizar()
    if "--resumen" in sys.argv:
        print("generado", o["generado"])
        for t, q in sorted(o["resumen"].items()): print(t, q)
