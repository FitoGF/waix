#!/usr/bin/env python3
"""28/11 GROK (WWAI-13, pedido de FitoGF: "más poder de desarrollador").
Herramientas de desarrollador manual para la app WAIX:
- cambios de diseño del usuario (www/usuario.json + www/usuario.css), aparte del código base;
- editor de archivos de www con copia .bak-dev-<fecha> automática, validación y revertir.
Nunca borra archivos: cada guardado o reversión deja copia antes."""
import os, re, json, time, shutil, subprocess, tempfile

WWW = os.path.expanduser("~/waix/www")
HIST = os.path.join(WWW, "usuario_historial.json")
UJSON = os.path.join(WWW, "usuario.json")
UCSS = os.path.join(WWW, "usuario.css")
EXT = (".html", ".css", ".js", ".json")
_NO = (".bak", ".mid-", ".nuevo", ".tmp")


def _ahora():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _sello():
    return time.strftime("%Y%m%d-%H%M%S")


def _permitido(f):
    f = str(f or "")
    if not f or "/" in f or "\\" in f or f.startswith("."):
        return False
    if not f.endswith(EXT) or any(x in f for x in _NO):
        return False
    return os.path.isfile(os.path.join(WWW, f)) or f in ("usuario.css", "usuario.json")


def _leer_json(p, defecto):
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return defecto


def _escribir(p, texto):
    d = os.path.dirname(p)
    fd, tmp = tempfile.mkstemp(prefix=".dev-", suffix=".tmp", dir=d)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(texto)
    os.replace(tmp, p)


def _copia(p):
    if not os.path.exists(p):
        return ""
    b = p + ".bak-dev-" + _sello()
    n = 1
    while os.path.exists(b):
        n += 1
        b = p + ".bak-dev-" + _sello() + "-" + str(n)
    shutil.copy2(p, b)
    return os.path.basename(b)


def _historial_add(e):
    h = _leer_json(HIST, [])
    if not isinstance(h, list):
        h = []
    e.setdefault("id", "a" + str(int(time.time() * 1000)) + str(len(h)))
    e.setdefault("hora", _ahora())
    e.setdefault("ts", int(time.time() * 1000))
    h.append(e)
    if os.path.exists(HIST):
        _copia(HIST) if len(h) % 20 == 0 else None
    _escribir(HIST, json.dumps(h[-300:], ensure_ascii=False, indent=1))
    return e


def _check_js(codigo):
    """Revisa sintaxis JS con node --check. Devuelve '' si está bien o el error."""
    try:
        fd, tmp = tempfile.mkstemp(suffix=".js")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(codigo)
        r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True, timeout=25)
        os.unlink(tmp)
        if r.returncode:
            err = r.stderr or ""
            m = re.search(re.escape(tmp) + r":(\d+)", err)
            msg = [x.strip() for x in err.splitlines() if re.match(r"\s*\w*Error:", x)]
            return ((m.group(1) if m else "?"), (msg[0] if msg else "error de sintaxis")[:200])
    except Exception:
        return None
    return None


def _validar(f, texto, anterior):
    if not texto.strip():
        return "El archivo quedaría vacío. No lo guardé."
    e = _validar_codigo(f, texto, anterior)
    if e:
        return e
    if anterior and len(texto) < 0.3 * len(anterior) and len(anterior) > 2000:
        return "El archivo nuevo es mucho más corto que el anterior (menos del 30 %). Por seguridad no lo guardé; si es a propósito, use «Guardar igual»."
    return ""


def _validar_codigo(f, texto, anterior):
    if f.endswith(".json"):
        try:
            json.loads(texto)
        except Exception as e:
            return "El JSON tiene un error: " + str(e)[:200]
    if f.endswith(".html"):
        if "</html>" in (anterior or "") and "</html>" not in texto:
            return "Falta el cierre </html>: parece que el archivo quedó cortado."
        for m in re.finditer(r"<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>", texto, re.S | re.I):
            if "module" in m.group(1) or "json" in m.group(1):
                continue
            err = _check_js(m.group(2))
            if err:
                base = texto[: m.start(2)].count("\n")
                ln = (base + int(err[0])) if err[0].isdigit() else base + 1
                return "Hay un error de código cerca de la línea %d: %s" % (ln, err[1])
    if f.endswith(".js"):
        err = _check_js(texto)
        if err:
            return "Hay un error de código en la línea %s: %s" % err
    return ""


def archivos():
    out = []
    for n in sorted(os.listdir(WWW)):
        p = os.path.join(WWW, n)
        if os.path.isfile(p) and _permitido(n):
            out.append({"f": n, "bytes": os.path.getsize(p), "mod": time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(p)))})
    return {"ok": True, "archivos": out}


def leer(f):
    if not _permitido(f):
        return {"ok": False, "error": "Ese archivo no se puede editar desde aquí."}
    p = os.path.join(WWW, f)
    try:
        with open(p, encoding="utf-8") as fh:
            return {"ok": True, "f": f, "texto": fh.read()}
    except FileNotFoundError:
        return {"ok": True, "f": f, "texto": ""}


def copias(f):
    if not _permitido(f):
        return {"ok": False, "error": "archivo no permitido"}
    bs = sorted([n for n in os.listdir(WWW) if n.startswith(f + ".bak-")], key=lambda n: os.path.getmtime(os.path.join(WWW, n)), reverse=True)
    return {"ok": True, "copias": [{"bak": n, "mod": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(os.path.join(WWW, n)))), "bytes": os.path.getsize(os.path.join(WWW, n))} for n in bs[:40]]}


def guardar(f, texto, motivo="", forzar=False):
    if not _permitido(f) or f in ("usuario.json", "usuario_historial.json"):
        return {"ok": False, "error": "Ese archivo no se puede editar desde aquí."}
    texto = str(texto or "")
    p = os.path.join(WWW, f)
    anterior = leer(f).get("texto", "")
    if texto == anterior:
        return {"ok": True, "sin_cambios": True, "texto": "No había cambios."}
    err = _validar(f, texto, anterior)
    if err and not (forzar and "vacío" not in err and "error de código" not in err and "JSON" not in err):
        return {"ok": False, "error": err}
    bak = _copia(p)
    _escribir(p, texto)
    e = _historial_add({"tipo": "archivo", "archivo": f, "bak": bak, "desc": (motivo or "Editó el código de " + f)[:200]})
    return {"ok": True, "bak": bak, "cambio": e}


def revertir(f, bak=""):
    if not _permitido(f):
        return {"ok": False, "error": "archivo no permitido"}
    p = os.path.join(WWW, f)
    if bak:
        if not (bak.startswith(f + ".bak-") and "/" not in bak):
            return {"ok": False, "error": "copia no válida"}
    else:
        pend = [x for x in historial()["historial"] if x.get("tipo") == "archivo" and x.get("archivo") == f and x.get("bak") and not x.get("deshecho")]
        if pend:
            bak = pend[-1]["bak"]
        else:
            return {"ok": False, "error": "No hay cambios suyos para deshacer en este archivo."}
    pb = os.path.join(WWW, bak)
    if not os.path.isfile(pb) or os.path.getsize(pb) == 0:
        return {"ok": False, "error": "La copia no existe o está vacía."}
    seguro = _copia(p)
    shutil.copy2(pb, p)
    h = _leer_json(HIST, [])
    if isinstance(h, list):
        for x in h:
            if x.get("tipo") == "archivo" and x.get("archivo") == f and x.get("bak") == bak:
                x["deshecho"] = True
        _escribir(HIST, json.dumps(h[-300:], ensure_ascii=False, indent=1))
    e = _historial_add({"tipo": "reversion", "archivo": f, "bak": seguro, "desde": bak, "desc": "Volvió " + f + " a la copia " + bak})
    return {"ok": True, "restaurado_desde": bak, "copia_previa": seguro, "cambio": e}


_HEX = re.compile(r"^#[0-9a-fA-F]{3,8}$")


def _limpiar_cambio(c):
    if not isinstance(c, dict):
        return None
    sel = str(c.get("selector") or "").strip()
    if not sel or len(sel) > 400 or re.search(r"[{}<;@\\]", sel):
        return None
    o = {"id": str(c.get("id") or ("c" + str(int(time.time() * 1000))))[:40], "hora": str(c.get("hora") or _ahora())[:20],
         "selector": sel, "desc": str(c.get("desc") or "")[:200]}
    if isinstance(c.get("texto"), str):
        o["texto"] = c["texto"][:2000]
        if c.get("parcial"):
            o["parcial"] = True
    for k in ("color", "fondo"):
        v = str(c.get(k) or "")
        if _HEX.match(v):
            o[k] = v
    for k, lo, hi in (("letra", 8, 48), ("margen", 0, 80)):
        try:
            if c.get(k) not in (None, ""):
                o[k] = max(lo, min(hi, int(float(c[k]))))
        except Exception:
            pass
    if c.get("oculto"):
        o["oculto"] = True
    try:
        d = c.get("desp")
        if isinstance(d, dict):
            dx = max(-3000, min(3000, int(float(d.get("x") or 0))))
            dy = max(-3000, min(3000, int(float(d.get("y") or 0))))
            ds = max(0.2, min(5.0, round(float(d.get("s") or 1), 2)))
            dr = max(-360, min(360, int(round(float(d.get("r") or 0)))))
            if dx or dy or ds != 1 or dr:  # 28/11 GROK: escala y giro (pedido de FitoGF 20:54)
                o["desp"] = {"x": dx, "y": dy}
                if ds != 1:
                    o["desp"]["s"] = ds
                if dr:
                    o["desp"]["r"] = dr
    except Exception:
        pass
    try:
        mv = int(c.get("mover") or 0)
        if mv:
            o["mover"] = max(-20, min(20, mv))
    except Exception:
        pass
    return o


def _css(cambios):
    out = ["/* Cambios de diseño hechos por FitoGF desde el Menú de desarrollador. Se genera solo: edite desde la app. */"]
    for c in cambios:
        r = []
        if c.get("color"):
            r.append("color:%s !important" % c["color"])
        if c.get("fondo"):
            r.append("background:%s !important" % c["fondo"])
        if c.get("letra"):
            r.append("font-size:%dpx !important" % c["letra"])
        if c.get("margen") is not None and "margen" in c:
            r.append("margin:%dpx !important" % c["margen"])
        if c.get("oculto"):
            r.append("display:none !important")
        if isinstance(c.get("desp"), dict):
            r.append("translate:%dpx %dpx !important" % (c["desp"].get("x", 0), c["desp"].get("y", 0)))
            if c["desp"].get("s"):
                r.append("scale:%s !important" % c["desp"]["s"])
            if c["desp"].get("r"):
                r.append("rotate:%ddeg !important" % c["desp"]["r"])
        if r:
            out.append("/* %s · %s */\n%s{%s}" % (c.get("hora", ""), (c.get("desc") or "").replace("*/", ""), c["selector"], ";".join(r)))
    return "\n".join(out) + "\n"


def estilos_guardar(cambios, motivo=""):
    if not isinstance(cambios, list):
        return {"ok": False, "error": "formato no válido"}
    limpios = [x for x in (_limpiar_cambio(c) for c in cambios[:300]) if x]
    b1 = _copia(UJSON)
    _copia(UCSS)
    _escribir(UJSON, json.dumps({"cambios": limpios, "actualizado": _ahora()}, ensure_ascii=False, indent=1))
    _escribir(UCSS, _css(limpios))
    _historial_add({"tipo": "diseno", "bak": b1, "desc": (motivo or "Cambio de diseño")[:200], "n": len(limpios)})
    return {"ok": True, "cambios": limpios, "bak": b1}


def historial():
    h = _leer_json(HIST, [])
    return {"ok": True, "historial": h[-100:] if isinstance(h, list) else []}


def api_get(path, q):
    g = lambda k: (q.get(k) or [""])[0]
    if path == "/api/dev/archivos":
        return archivos()
    if path == "/api/dev/leer":
        return leer(g("f"))
    if path == "/api/dev/copias":
        return copias(g("f"))
    if path == "/api/dev/historial":
        return historial()
    if path == "/api/dev/estilos":
        return {"ok": True, **(_leer_json(UJSON, {"cambios": []}) or {"cambios": []})}
    return {"ok": False, "error": "no existe"}


def api_post(path, d):
    if path == "/api/dev/guardar":
        return guardar(d.get("f"), d.get("texto"), d.get("motivo") or "", bool(d.get("forzar")))
    if path == "/api/dev/revertir":
        return revertir(d.get("f"), d.get("bak") or "")
    if path == "/api/dev/estilos":
        return estilos_guardar(d.get("cambios"), d.get("motivo") or "")
    return {"ok": False, "error": "no existe"}
