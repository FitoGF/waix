"""investigar.py — 09/11: diseña un proyecto Waix a partir de una petición.
Primero consulta local (manual de arquitectura, diccionarios, proyectos finalizados).
Solo si falta algo, UNA consulta a la Colmena (cupo 500/día y máx. 2 por proyecto y día).
No instala, no crea ok_implementar, no edita waix-api.py ni proyectos.py.
Uso: investigar.disenar(peticion) -> dict con proyecto, fuente, existente.
"""
import os, re, json, time, unicodedata, hashlib

H = os.path.expanduser
MOD = H("~/waix/modulos")
PDIR = H("~/.waix/entrenamiento/proyectos")
MANUAL = os.path.join(MOD, "arquitectura_proyectos.md")
PLAT = H("~/waix/plataformas.md")
DIC_ARQ = H("~/waix/bin/diccionario_arquitectura.json")
NUBE_F = H("~/waix/work/nube_proyectos.json")
LOG_NUBE = H("~/waix/work/investigar_nube.jsonl")
APRENDIDO = H("~/waix/work/investigar_aprendido.jsonl")
NUBE_CUPO_DIA = 500
NUBE_MAX_PROY_DIA = 0  # 27/11 sintopes GROK (FitoGF 11:40): 0 = sin tope por proyecto y día (antes 2); NUBE_CUPO_DIA sigue

def _norm(t):
    t = "".join(c for c in unicodedata.normalize("NFD", (t or "").lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", t).strip()

def slugify(texto):
    t = _norm(texto)
    t = re.sub(r"[^a-z0-9]+", "_", t).strip("_")
    return (t[:48] or "proyecto_nuevo")

def _offline():
    return os.environ.get("WAIX_RETENCION_OFFLINE") == "1"

def _cargar_json(ruta, default):
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return default

def listar_finalizados():
    out = []
    if not os.path.isdir(PDIR):
        return out
    for f in sorted(os.listdir(PDIR)):
        if not f.endswith(".json") or ".bak" in f:
            continue
        try:
            p = json.load(open(os.path.join(PDIR, f), encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(p, dict) or "pasos" not in p:
            continue
        if p.get("estado") == "produccion":
            out.append(p)
    return out

def buscar_local(peticion, n=5):
    """Recursos locales útiles: proyectos finalizados parecidos, fragmentos del manual, diccionarios."""
    q = set(re.findall(r"[a-z0-9_]{3,}", _norm(peticion)))
    hits = []
    for p in listar_finalizados():
        blob = _norm((p.get("pedido") or "") + " " + p.get("slug", "") + " " +
                     " ".join(str(s.get("tarea") or "") for s in p.get("pasos") or []))
        pal = set(re.findall(r"[a-z0-9_]{3,}", blob))
        score = len(q & pal)
        if score:
            hits.append({"tipo": "proyecto_finalizado", "slug": p.get("slug"),
                         "score": score, "pedido": (p.get("pedido") or "")[:200],
                         "archivos": sorted({s.get("archivo") for s in p.get("pasos") or [] if s.get("archivo")}),
                         "n_pasos": len(p.get("pasos") or [])})
    hits.sort(key=lambda x: -x["score"])
    manual = ""
    try:
        manual = open(MANUAL, encoding="utf-8").read()
    except Exception:
        pass
    dic_hits = []
    for ruta, campo in (
        (H("~/waix/bin/diccionario_manual.json"), "does"),
        (H("~/waix/bin/diccionario_normas.json"), "does"),
        (DIC_ARQ, "does"),
    ):
        for e in _cargar_json(ruta, []):
            if not isinstance(e, dict):
                continue
            pal = set(re.findall(r"[a-z0-9_]{3,}", _norm(" ".join(str(e.get(k, "")) for k in ("name", "does", "keywords")))))
            if q & pal:
                dic_hits.append({"tipo": "diccionario", "archivo": os.path.basename(ruta),
                                 "name": e.get("name"), "does": str(e.get(campo) or e.get("fix") or "")[:200]})
    return {
        "proyectos": hits[:n],
        "manual": bool(manual),
        "manual_titulo": "Arquitectura de proyectos de Waix" if manual else "",
        "diccionario": dic_hits[:n],
        "plataformas": os.path.isfile(PLAT),
    }

def proyecto_existente(slug):
    ruta = os.path.join(PDIR, slug + ".json")
    if os.path.isfile(ruta):
        try:
            return json.load(open(ruta, encoding="utf-8"))
        except Exception:
            return None
    return None

def _cupo_nube_ok():
    if _offline():
        return False
    hoy = time.strftime("%Y-%m-%d")
    d = _cargar_json(NUBE_F, {})
    usados = d.get("n", 0) if d.get("dia") == hoy else 0
    return usados < NUBE_CUPO_DIA

def _nube_usar():
    hoy = time.strftime("%Y-%m-%d")
    d = _cargar_json(NUBE_F, {})
    d = d if d.get("dia") == hoy else {"dia": hoy, "n": 0}
    d["n"] = int(d.get("n") or 0) + 1
    tmp = NUBE_F + ".tmp"
    json.dump(d, open(tmp, "w"), ensure_ascii=False)
    os.replace(tmp, NUBE_F)

def _consultas_hoy(slug):
    hoy = time.strftime("%Y-%m-%d")
    n = 0
    try:
        for l in open(LOG_NUBE, encoding="utf-8"):
            try:
                r = json.loads(l)
            except Exception:
                continue
            if r.get("slug") == slug and str(r.get("ts", "")).startswith(hoy):
                n += 1
    except FileNotFoundError:
        pass
    return n

def _log_nube(slug, resultado, det=""):
    os.makedirs(os.path.dirname(LOG_NUBE), exist_ok=True)
    rec = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "slug": slug, "resultado": resultado, "det": det[:200]}
    open(LOG_NUBE, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")

def _paso(i, tarea, archivo, fmt, prueba, esperado, ctx=""):
    return {
        "id": i, "tarea": tarea, "archivo": archivo, "fmt": fmt,
        "check": {"tipo": "py_func", "prueba": prueba, "esperado": esperado},
        "contexto": ctx or "Diseño local según arquitectura_proyectos.md. Trabaja en la COPIA del proyecto; .bak antes de editar. No instales nada ni crees ok_implementar.",
        "pistas": [], "estado": "pendiente", "racha": 0, "pistas_dadas": 0, "intentos": 0,
    }

def _diseno_local(peticion, slug, local):
    """Arma pasos chicos verificables usando el manual y proyectos finalizados parecidos."""
    n = _norm(peticion)
    similares = [x["slug"] for x in local.get("proyectos") or []]
    ctx = "Manual arquitectura_proyectos.md. Similares: " + (", ".join(similares[:3]) or "ninguno") + ". COPIA+.bak; no crear ok_implementar."
    pasos = []
    fmt = "python"
    archivo = slug + ".py"
    if re.search(r"\b(bash|script \.sh|unir|shell)\b", n) or "mayusculas" in n or "comas" in n and "script" in n:
        fmt, archivo = "bash", (slug if slug else "unir") + ".sh"
        if "unir" in n or ("comas" in n and "palabra" in n):
            archivo = "unir.sh"
            pasos = [
                _paso(1, "Crea unir.sh: imprime sus argumentos unidos por ', ' (coma+espacio) y nada más. Ejemplo: bash unir.sh luna tren -> luna, tren",
                      archivo, fmt,
                      "import subprocess;print(subprocess.run('bash unir.sh luna tren',shell=True,capture_output=True,text=True).stdout.strip())",
                      "luna, tren", ctx),
                _paso(2, "Agrega a unir.sh: si el primer argumento es -M, imprime el resto en MAYÚSCULAS unido por ', '. Sin -M sigue igual.",
                      archivo, fmt,
                      "import subprocess;print(subprocess.run('bash unir.sh -M sol mar; bash unir.sh a b',shell=True,capture_output=True,text=True).stdout.strip())",
                      "SOL, MAR\na, b", ctx),
            ]
    elif re.search(r"\b(linea|lineas|contar|archivo que no existe|no existe)\b", n) and re.search(r"\b(archivo|fichero|ruta|leer|cuenta)\b", n):
        archivo = "seguro.py"
        pasos = [
            _paso(1, "Crea seguro.py con leer(ruta): devuelve el texto del archivo, o 'NO_EXISTE' si no existe. Nunca lances excepción.",
                  archivo, fmt,
                  "import seguro;open('a.txt','w').write('hola');print(seguro.leer('a.txt'),seguro.leer('f.txt'))",
                  "hola NO_EXISTE", ctx),
            _paso(2, "Agrega a seguro.py contar_lineas(ruta): número de líneas, 0 si el archivo no existe.",
                  archivo, fmt,
                  "import seguro;open('b.txt','w').write('1\\n2\\n3\\n');print(seguro.contar_lineas('b.txt'),seguro.contar_lineas('no.txt'))",
                  "3 0", ctx),
        ]
    elif re.search(r"\b(esencia|enunciado largo|resumen|25 palabras)\b", n):
        archivo = "resumen.py"
        pasos = [
            _paso(1, "Crea resumen.py con partes(texto): devuelve un dict {'verbo','archivo','funcion'}. verbo: primera palabra en minúsculas. archivo: primera palabra que termine en .py/.sh/.js si aparece, si no ''.",
                  archivo, fmt,
                  "import resumen;print(resumen.partes('Agrega a ventana.py la funcion proximos')['verbo'],resumen.partes('Agrega a ventana.py la funcion proximos')['archivo'])",
                  "agrega ventana.py", ctx),
            _paso(2, "Agrega a resumen.py esencia(texto, max_palabras=25): un str que empieza con 'verbo archivo' y no supera max_palabras.",
                  archivo, fmt,
                  "import resumen;s=resumen.esencia('Agrega a ventana.py la funcion proximos: devuelve los proximos n desafios de la cola.');print(len(s.split())<=25, 'ventana.py' in s)",
                  "True True", ctx),
        ]
    elif re.search(r"\b(desliz|swipe|citar|cita|costado|mensaje)\b", n):
        fmt, archivo = "javascript", "citar.js"
        pasos = [
            _paso(1, "Crea citar.js con gesto_a_cita(dx, texto): si dx es un número <= -60 (desliz a la izquierda), devuelve el texto citado; si no, devuelve null. No uses red ni toques el DOM aquí.",
                  archivo, "javascript",
                  "const m=require('./citar.js'); const f=m.gesto_a_cita||m.gestoACita; console.log(JSON.stringify([f(-80,'hola mundo'), f(-10,'hola mundo'), f(80,'hola')]))",
                  "[\"hola mundo\",null,null]", ctx + " UI después, sobre COPIA de www/index.html."),
            _paso(2, "En citar.js agrega umbral(px): devuelve 60 (píxeles mínimos del gesto). Mantén gesto_a_cita.",
                  archivo, "javascript",
                  "const m=require('./citar.js'); console.log(m.umbral(), m.gesto_a_cita(-60,'x'))",
                  "60 x", ctx),
            _paso(3, "En una COPIA de index.html (no el archivo vivo), documenta el hook: al deslizar un mensaje hacia el costado se llama gesto_a_cita y se rellena la caja de cita. La prueba solo verifica que la copia mencione gesto_a_cita y un listener de touch o pointer.",
                  "index.html", "html",
                  "import re,os;t=open('index.html',encoding='utf-8').read();print('gesto_a_cita' in t, bool(re.search(r'touch|pointer|swipe',t,re.I)))",
                  "True True", ctx + " Trabaja solo la copia del proyecto."),
        ]
    else:
        fun = "run"
        pasos = [
            _paso(1, "Crea %s con %s(texto): recibe la petición en texto, devuelve un dict {'ok': True, 'eco': texto.strip()[:120]}. Nunca lances excepción ni uses red." % (archivo, fun),
                  archivo, fmt,
                  "import %s as M;print(M.%s('  hola  ')['ok'], M.%s('  hola  ')['eco'])" % (slug[:20] if archivo.endswith('.py') else 'mod', fun, fun),
                  "True hola", ctx),
            _paso(2, "Agrega a %s una prueba de borde: %s('') devuelve {'ok': False, 'eco': ''}." % (archivo, fun),
                  archivo, fmt,
                  "import %s as M;print(M.%s('')['ok'], M.%s('')['eco']=='')" % ((slug[:20] if archivo.endswith('.py') else 'mod'), fun, fun),
                  "False True", ctx),
        ]
        # fix import name to module file
        mod = os.path.splitext(os.path.basename(archivo))[0]
        for s in pasos:
            s["check"]["prueba"] = s["check"]["prueba"].replace("import %s as M" % (slug[:20]), "import %s as M" % mod)
            s["check"]["prueba"] = re.sub(r"import \w+ as M", "import %s as M" % mod, s["check"]["prueba"])

    pedido = (peticion or "").strip()
    return {
        "slug": slug,
        "nombre": slug,
        "pedido": pedido,
        "estado": "pendiente",
        "prioridad": 2,
        "urgente": False,
        "creado": time.time(),
        "pasos": pasos,
        "copiar": [],
        "destino": [],
        "nota_diseno": "Diseño local (investigar.disenar). Analogía del virus: no reescribir el núcleo; no crear ok_implementar.",
    }

def _consultar_colmena(peticion, slug, local):
    """UNA consulta a la Colmena pidiendo un diseño en el formato del manual. None si no se puede."""
    if _offline() or not _cupo_nube_ok() or (NUBE_MAX_PROY_DIA and _consultas_hoy(slug) >= NUBE_MAX_PROY_DIA):
        return None
    try:
        import sys
        if H("~/waix/bin") not in sys.path:
            sys.path.insert(0, H("~/waix/bin"))
        import colmena as C
    except Exception:
        return None
    manual = ""
    try:
        manual = open(MANUAL, encoding="utf-8").read()[:2500]
    except Exception:
        manual = "Formato: JSON con slug, pedido, pasos[{id,tarea,archivo,fmt,check{tipo,prueba,esperado},estado}]."
    sim = ", ".join(x["slug"] for x in (local.get("proyectos") or [])[:4]) or "ninguno"
    sistema = "Eres la Colmena de Waix. Responde SOLO un JSON de proyecto (slug, pedido, estado, pasos). Pasos chicos, check medible, sin voseo, sin instalar, sin crear ok_implementar. Español neutro. REGLA (16/11 FitoGF): un paso toca UN solo archivo; si hace falta cambiar dos archivos, son DOS pasos (primero uno y se prueba; el segundo después o lo avisa al mentor)."
    user = ("Petición del usuario:\n%s\n\nProyectos finalizados parecidos: %s\n\nSigue este manual:\n%s\n" % (peticion, sim, manual))
    try:
        k = C.load_keys()
        prov = []
        if k.get("GROQ_API_KEY"):
            prov.append((C.groq_models(k["GROQ_API_KEY"]), lambda m: C.ask_openai(C.GROQ_URL, k["GROQ_API_KEY"], m, user, system=sistema)))
        if k.get("GEMINI_API_KEY"):
            prov.append((C.gemini_models(k["GEMINI_API_KEY"]), lambda m: C.ask_gemini(k["GEMINI_API_KEY"], m, user, system=sistema)))
        if k.get("OPENROUTER_API_KEY"):
            prov.append((C.openrouter_models()[:2], lambda m: C.ask_openai(C.OR_URL, k["OPENROUTER_API_KEY"], m, user, system=sistema, extra=getattr(C, "OR_H", None))))
        txt = None
        for ms, fn in prov:
            try:
                txt, _mod = C.try_models(ms, fn)
                if txt:
                    break
            except Exception:
                continue
        if not txt:
            _log_nube(slug, "sin_respuesta")
            return None
        _nube_usar()
        _log_nube(slug, "ok", "len=%d" % len(txt))
        m = re.search(r"\{.*\}", txt, re.S)
        if not m:
            return None
        d = json.loads(m.group(0))
        if isinstance(d, dict) and d.get("pasos"):
            return d
    except Exception as e:
        _log_nube(slug, "error", str(e)[:120])
    return None

def _validar(pr):
    if not isinstance(pr, dict) or not pr.get("slug") or not pr.get("pasos"):
        return False
    for s in pr["pasos"]:
        if not isinstance(s, dict):
            return False
        # 16/11 FitoGF: un paso = un archivo
        _arch = (s.get("archivo") or "").strip()
        _otros = re.findall(r"[\w./-]+\.(?:py|js|sh|html|md)", (s.get("tarea") or ""), flags=re.I)
        _otros = [o for o in _otros if os.path.basename(o).lower() != os.path.basename(_arch).lower()]
        if _arch and _otros:
            s["tarea"] = (s.get("tarea") or "").rstrip() + " (Solo este archivo: " + _arch + "; lo demás va en otro paso o al mentor)."
        if not s.get("tarea") or not s.get("archivo"):
            return False
        tarea = str(s.get("tarea") or "")
        # Prohibido pedir que se cree ok_implementar (mencionarlo como límite está bien).
        if re.search(r"\b(?:crea(?:r|e)?|escribe|deja|genera)\b.{0,40}ok_implementar", tarea, re.I) and not re.search(r"\bno\s+(?:creas?|crees|generes?|escribas)\b", tarea, re.I):
            return False
        ch = s.get("check") or {}
        if not isinstance(ch, dict) or not ch.get("tipo"):
            return False
        if ch.get("tipo") == "py_func" and not ch.get("prueba"):
            return False
        s.setdefault("estado", "pendiente")
        s.setdefault("fmt", "python")
    pr.setdefault("estado", "pendiente")
    pr.setdefault("pedido", "")
    return True


def _aprender(peticion, pr, fuente):
    """Guarda una entrada breve en el diccionario de arquitectura (.bak si el archivo existe)."""
    try:
        os.makedirs(os.path.dirname(DIC_ARQ), exist_ok=True)
        d = _cargar_json(DIC_ARQ, [])
        if not isinstance(d, list):
            d = []
        name = "diseno:" + pr.get("slug", "")
        if any(isinstance(e, dict) and e.get("name") == name for e in d):
            rec = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "slug": pr.get("slug"), "fuente": fuente, "ya": True}
            open(APRENDIDO, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
            return False
        if os.path.isfile(DIC_ARQ):
            import shutil
            shutil.copy2(DIC_ARQ, DIC_ARQ + ".bak-" + time.strftime("%Y%m%d%H%M%S"))
        d.append({
            "name": name,
            "module": "arquitectura",
            "args": "peticion",
            "does": "Petición «%s» → proyecto %s con %d pasos (%s). No reescribir el núcleo; no crear ok_implementar." % (
                (peticion or "")[:80], pr.get("slug"), len(pr.get("pasos") or []), fuente),
            "keywords": re.findall(r"[a-z0-9_]{3,}", _norm(peticion))[:8],
            "probado": "investigar.disenar " + time.strftime("%d/%m"),
        })
        tmp = DIC_ARQ + ".tmp"
        json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.replace(tmp, DIC_ARQ)
        rec = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "slug": pr.get("slug"), "fuente": fuente, "dic": DIC_ARQ}
        os.makedirs(os.path.dirname(APRENDIDO), exist_ok=True)
        open(APRENDIDO, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
        return True
    except Exception:
        return False

def comparar(a, b):
    """Diff breve entre un proyecto existente y un diseño nuevo (no pisa nada)."""
    def sig(p):
        return [(s.get("id"), s.get("archivo"), (s.get("tarea") or "")[:80]) for s in (p or {}).get("pasos") or []]
    sa, sb = sig(a), sig(b)
    return {
        "mismo_slug": (a or {}).get("slug") == (b or {}).get("slug"),
        "n_pasos_existente": len(sa),
        "n_pasos_nuevo": len(sb),
        "pasos_iguales": sa == sb,
        "existente_estado": (a or {}).get("estado"),
    }

def disenar(peticion, nube=True, registrar=False, slug=None, aprender=True):
    """Diseña un proyecto Waix para la petición.

    Returns dict: ok, proyecto, fuente ('local'|'nube'), existente, comparacion,
    consultas_nube, registrado, local (hallazgos).

    registrar=True solo escribe si el slug NO existe ya en la cola.
    nube=False o WAIX_RETENCION_OFFLINE=1: nunca llama a la Colmena.
    aprender=False: no escribe en el diccionario (pruebas).
    """
    peticion = (peticion or "").strip()
    if not peticion:
        return {"ok": False, "proyecto": None, "fuente": "local", "existente": False,
                "consultas_nube": 0, "registrado": False, "det": "petición vacía"}
    slug = slug or slugify(peticion)
    # slug corto y estable para peticiones largas
    if len(slug) > 40:
        # preferir palabras clave
        if re.search(r"desliz|citar|costado", _norm(peticion)):
            slug = "deslizar_para_citar"
        else:
            slug = slug[:40].rstrip("_")
    ya = proyecto_existente(slug)
    local = buscar_local(peticion)
    fuente = "local"
    consultas = 0
    pr = _diseno_local(peticion, slug, local)
    falta = not local.get("proyectos") and not re.search(
        r"\b(linea|lineas|unir|comas|esencia|enunciado|desliz|citar|seguro|contar)\b", _norm(peticion))
    if nube and not _offline() and falta and _cupo_nube_ok() and (not NUBE_MAX_PROY_DIA or _consultas_hoy(slug) < NUBE_MAX_PROY_DIA):
        nube_pr = _consultar_colmena(peticion, slug, local)
        consultas = 1 if _consultas_hoy(slug) else 0
        if nube_pr and _validar(nube_pr):
            nube_pr.setdefault("slug", slug)
            nube_pr.setdefault("pedido", peticion)
            pr = nube_pr
            fuente = "nube"
            consultas = 1
    comparacion = comparar(ya, pr) if ya else None
    if not _validar(pr):
        return {"ok": False, "proyecto": pr, "fuente": fuente, "existente": bool(ya),
                "comparacion": comparacion, "consultas_nube": consultas, "registrado": False,
                "det": "diseño inválido", "local": local}
    if aprender:
        _aprender(peticion, pr, fuente)
    registrado = False
    if registrar and not ya:
        os.makedirs(PDIR, exist_ok=True)
        ruta = os.path.join(PDIR, pr["slug"] + ".json")
        tmp = ruta + ".tmp"
        json.dump(pr, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.replace(tmp, ruta)
        registrado = True
    return {
        "ok": True,
        "proyecto": pr,
        "fuente": fuente,
        "existente": bool(ya),
        "comparacion": comparacion,
        "consultas_nube": consultas,
        "registrado": registrado,
        "local": {k: local[k] for k in ("proyectos", "manual", "plataformas") if k in local},
        "det": "existente, solo comparación" if ya else "diseño %s" % fuente,
    }

if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "Haz un módulo que cuente las líneas de un archivo y devuelva 0 si no existe"
    r = disenar(q, nube=False, registrar=False)
    print(json.dumps({k: r[k] for k in r if k != "local"}, ensure_ascii=False, indent=1)[:2000])
