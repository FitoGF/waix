#!/usr/bin/env python3
"""Mis proyectos (FitoGF 25/11): lista los proyectos terminados y cómo usarlos.
Solo lectura: no ejecuta código de los proyectos."""
import os, json, glob, time
H = os.path.expanduser
PDIR = H("~/.waix/entrenamiento/proyectos")
USO_F = H("~/waix/www/mis_proyectos_uso.json")  # formas de uso manuales {slug:{tipo,url,texto}}
OCULTO = (".aprobado", ".ultimo_aprobado", ".descartado", ".bak", ".origen", ".pyc", ".roto_", "EJEMPLO_MENTOR", "PISTA_AHORA", "MENTOR_HINT", ".jsonl", "PASO", "MANANA")
PRACTICA = ("practica_", "contador_", "proyectos_propuestos_", "ejercicio", "entrenamiento")

def _wd(pr): return H(pr.get("dir") or "~/waix/work/proyecto_" + pr["slug"])

def _archivos(wd):
    out = []
    if not os.path.isdir(wd): return out
    for f in sorted(os.listdir(wd)):
        p = os.path.join(wd, f)
        if f.startswith((".", "__")) or f == "STATUS" or any(x in f for x in OCULTO) or not os.path.isfile(p): continue
        out.append(f)
    return out[:30]

def _usos():
    try: return json.load(open(USO_F))
    except Exception: return {}

def categoria(pr, slug):
    """Misma clasificacion que la ventana Actividades: Proyecto / Maestria / Entrenamiento."""
    if pr.get("tipo") == "maestria" or slug.startswith("maestria_"): return "maestria"
    if pr.get("tipo") == "entrenamiento" or slug.startswith(PRACTICA) or "emergencia" in slug or slug in ("ejercicio_local", "ciclo_reposo"): return "entrenamiento"
    return "proyecto"

def listar():
    usos = _usos(); res = []
    for fn in glob.glob(os.path.join(PDIR, "*.json")):
        try: pr = json.load(open(fn))
        except Exception: continue
        slug = pr.get("slug") or ""
        if pr.get("estado") != "produccion": continue
        cat = categoria(pr, slug)
        wd = _wd(pr); arch = _archivos(wd)
        uso = usos.get(slug)
        dest = pr.get("destino") or []
        if isinstance(dest, str): dest = [dest]
        if not uso and dest:
            uso = {"tipo": "app", "url": "", "texto": "Ya está dentro de la app"}
        if not uso: uso = detectar_uso(slug, wd, arch)
        if uso and uso.get("tipo") == "demo": uso = {k: v for k, v in uso.items() if k != "cmd"}  # el comando no sale a la web
        pasos = pr.get("pasos") or []
        res.append({"slug": slug, "nombre": pr.get("nombre") or slug.replace("_", " ").capitalize(),
                    "pedido": (pr.get("pedido") or "")[:220], "t": pr.get("completado_t") or pr.get("ult_t") or pr.get("creado") or 0,
                    "pasos": len(pasos), "archivos": arch, "uso": uso, "categoria": cat,
                    "sin_uso": (pr.get("sin_uso") or None) if not uso else None,
                    "recategorizado": pr.get("recategorizado") or None})
    res.sort(key=lambda x: (x["uso"] is None, -float(x["t"] or 0)))
    return res

def _pr(slug):
    if not slug or "/" in slug or slug.startswith("."): return None
    fn = os.path.join(PDIR, slug + ".json")
    try: return json.load(open(fn))
    except Exception: return None

def ruta(slug, rel):
    """Ruta segura dentro de la carpeta del proyecto (o None)."""
    pr = _pr(slug)
    if not pr or pr.get("estado") != "produccion": return None
    base = os.path.realpath(_wd(pr)); fp = os.path.realpath(os.path.join(base, rel))
    if fp.startswith(base + os.sep) and os.path.isfile(fp): return fp
    return None

def leer(slug, f, maxc=60000):
    fp = ruta(slug, f)
    if not fp: return None
    try: return open(fp, encoding="utf-8", errors="replace").read(maxc)
    except Exception: return None


def detectar_uso(slug, wd=None, arch=None):
    """Busca sola una forma de usar el proyecto (FitoGF 25/11: que Waix los coloque solo)."""
    if arch is None:
        pr = _pr(slug)
        if not pr: return None
        wd = _wd(pr); arch = _archivos(wd)
    if "index.html" in arch:
        return {"tipo": "web", "url": "/proyecto/%s/index.html" % slug, "texto": "Abrir", "auto": True}
    apk = [f for f in arch if f.lower().endswith(".apk")]
    if apk:
        return {"tipo": "apk", "url": "/proyecto/%s/%s" % (slug, apk[0]), "texto": "Bajar e instalar", "auto": True}
    html = [f for f in arch if f.lower().endswith(".html")]
    if html:
        return {"tipo": "web", "url": "/proyecto/%s/%s" % (slug, html[0]), "texto": "Abrir", "auto": True}
    return None

def registrar(slug):
    """Al terminar un proyecto: si tiene forma de uso, la anota en mis_proyectos_uso.json.
    Devuelve None si no se detecta ninguna forma de uso (revision_auto lo marca «sin uso»)."""
    usos = _usos()
    if slug in usos: return usos[slug]
    pr = _pr(slug) or {}
    dest = pr.get("destino") or []
    if dest: return {"tipo": "app", "url": "", "texto": "Ya está dentro de la app"}
    if categoria(pr, slug) != "proyecto": return {"tipo": "practica", "texto": "Práctica"}
    u = detectar_uso(slug)
    if not u: return None
    u = dict(u, t=time.time())
    usos[slug] = u
    tmp = USO_F + ".tmp"
    json.dump(usos, open(tmp, "w"), ensure_ascii=False, indent=1); os.replace(tmp, USO_F)
    return u


# 25/11 GROK (FitoGF 10:58): «un proyecto no está terminado hasta que se pueda usar».
SIN_USO_LOG = H("~/waix/work/sin_uso.jsonl")

def marcar_sin_uso(pr, nota="Aprobado sin forma de usarlo desde la app: el mentor debe buscarle un uso (botón, pantalla o integración) o pasarlo a práctica."):
    """Marca el proyecto (dict) como «sin uso»; quien llama guarda el proyecto."""
    pr["sin_uso"] = {"t": time.time(), "nota": nota}
    try:
        open(SIN_USO_LOG, "a", encoding="utf-8").write(json.dumps({"t": time.time(), "slug": pr.get("slug"), "nota": nota}, ensure_ascii=False) + "\n")
    except Exception:
        pass
    return pr

def sin_uso():
    """Lista de proyectos terminados (categoría proyecto) que todavía no tienen forma de uso."""
    return [x["slug"] for x in listar() if x["categoria"] == "proyecto" and not x["uso"]]

def probar(slug, entrada=""):
    """Corre la demo de un proyecto (solo las anotadas por el mentor en mis_proyectos_uso.json con tipo demo).
    Sin shell, en la carpeta del proyecto, con tiempo máximo; devuelve {texto, audio?, imagen?}."""
    import subprocess
    u = _usos().get(slug) or {}
    pr = _pr(slug)
    if not pr or pr.get("estado") != "produccion" or u.get("tipo") != "demo": return {"error": "Este proyecto no tiene prueba."}
    cmd = list(u.get("cmd") or [])
    wd = os.path.realpath(_wd(pr))
    if len(cmd) != 2 or cmd[0] not in ("python3", "node"): return {"error": "prueba mal anotada"}
    f = os.path.realpath(os.path.join(wd, cmd[1]))
    if not f.startswith(wd + os.sep) or not os.path.isfile(f): return {"error": "falta el archivo de prueba"}
    try:
        r = subprocess.run([cmd[0], f, str(entrada or "")[:600]], cwd=wd, capture_output=True, text=True, timeout=int(u.get("timeout") or 30))
    except subprocess.TimeoutExpired:
        return {"error": "Tardó demasiado."}
    out = (r.stdout or "").strip()
    try:
        j = json.loads(out.splitlines()[-1]) if out else {}
        if isinstance(j, dict) and "texto" in j:
            return {k: str(j[k])[:6000] for k in ("texto", "audio", "imagen") if j.get(k)}
    except Exception:
        pass
    if r.returncode != 0: return {"error": ((r.stderr or "").strip().splitlines() or ["falló"])[-1][:300]}
    return {"texto": out[:6000] or "(sin salida)"}
