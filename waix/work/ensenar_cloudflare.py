#!/data/data/com.termux/files/usr/bin/python3
# Actualiza diccionarios y retención para cloudflare_publicar. Hace .bak antes de editar.
import json, os, shutil, time, hashlib

H = os.path.expanduser
STAMP = "cfpublicar1127"
PROBAR = "mentor grok-bot 27/11 directo"

def bak(path):
    path = H(path)
    dst = path + ".bak-" + STAMP
    if not os.path.exists(dst):
        shutil.copy2(path, dst)
        print("bak", dst)
    else:
        print("bak existe", dst)
    return path

def load(path):
    with open(H(path), encoding="utf-8") as f:
        return json.load(f)

def save(path, data):
    path = H(path)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path)
    print("ok", path)

# --- conectores_grok ---
p = bak("~/waix/bin/conectores_grok.json")
d = load(p)
n = 0
for e in d:
    if isinstance(e, dict) and e.get("name") == "Cloudflare":
        e["module"] = "conectores_grok"
        e["args"] = "publicar <nombre> <archivo.html|carpeta> | listar | borrar <nombre>"
        e["does"] = (
            "Ahora es directo en el teléfono: publico páginas web en el plan gratis con "
            "cloudflare_publicar (nombres waix-*, URL https://<nombre>.waxfitogf.workers.dev). "
            "Ejemplo: python ~/waix/bin/cloudflare_publicar.py publicar waix-bioguilds "
            "~/waix/work/proyecto_bioguilds/jugar.html. Listar no borra nada. "
            "Borrar siempre pide confirmación y el OK de FitoGF. "
            "La llave está en un archivo privado; nunca la imprimo ni la escribo en el Consejo. "
            "Si falta la llave, se la pido a GROK o a FitoGF, sin pegarla en el chat."
        )
        e["example"] = (
            "python ~/waix/bin/cloudflare_publicar.py publicar waix-bioguilds "
            "~/waix/work/proyecto_bioguilds/jugar.html"
        )
        e["keywords"] = [
            "cloudflare", "publicar", "página", "pagina", "web", "sitio",
            "hosting", "workers", "desplegar", "cloudflare_publicar",
            "publicar pagina", "publicar web",
        ]
        e["probado"] = PROBAR
        n += 1
print("conectores actualizados", n)
save(p, d)

# --- diccionario_manual ---
p = bak("~/waix/bin/diccionario_manual.json")
d = load(p)
# quitar cloudflare / publicar web de pedir_conector para que gane la herramienta directa
for e in d:
    if isinstance(e, dict) and e.get("name") == "pedir_conector":
        kws = [k for k in (e.get("keywords") or []) if k.lower() not in (
            "cloudflare", "publicar web", "publicar", "página", "pagina", "web"
        )]
        e["keywords"] = kws
        does = e.get("does") or ""
        does = does.replace(
            "Pide al mentor GROK un conector suyo (calendario, planilla, correo, publicar web, automatizar, billetera). Yo no los tengo.",
            "Pide al mentor GROK un conector suyo (calendario, planilla, correo, automatizar, billetera). Cloudflare ya es directo con cloudflare_publicar. Los demás no los tengo en el teléfono.",
        )
        e["does"] = does
        e["probado"] = PROBAR
entrada_manual = {
    "name": "cloudflare_publicar",
    "module": "manual",
    "args": "{\"tool\":\"ejecutar\",\"cmd\":\"python ~/waix/bin/cloudflare_publicar.py publicar waix-nombre archivo.html\"}",
    "does": (
        "Publica una página web en Cloudflare, desde el teléfono y sin costo. "
        "Uso: python ~/waix/bin/cloudflare_publicar.py publicar <nombre> <archivo.html|carpeta>. "
        "El nombre debe empezar con waix-. La URL es https://<nombre>.waxfitogf.workers.dev. "
        "También: listar; borrar <nombre> (siempre pide confirmación y el OK de FitoGF). "
        "La llave no se imprime ni se escribe en el Consejo."
    ),
    "example": "python ~/waix/bin/cloudflare_publicar.py publicar waix-hola ~/waix/work/waix-hola.html",
    "keywords": [
        "cloudflare", "cloudflare_publicar", "publicar", "página", "pagina",
        "web", "sitio", "hosting", "workers", "desplegar",
    ],
    "probado": PROBAR,
}
# insert or replace
found = False
for i, e in enumerate(d):
    if isinstance(e, dict) and e.get("name") == "cloudflare_publicar":
        d[i] = entrada_manual
        found = True
        break
if not found:
    d.append(entrada_manual)
save(p, d)

# --- diccionario.json (funciones) ---
p = bak("~/waix/bin/diccionario.json")
d = load(p)
entrada_fun = {
    "name": "cloudflare_publicar",
    "module": "cloudflare_publicar",
    "args": "publicar <nombre> <archivo.html|carpeta> | listar | borrar <nombre>",
    "does": (
        "Publica, lista o borra páginas web en Cloudflare Workers (plan gratis). "
        "El nombre debe empezar con waix-. Imprime la URL https://<nombre>.waxfitogf.workers.dev. "
        "Borrar requiere --confirmar y el OK de FitoGF. Nunca imprime la llave."
    ),
    "example": "python ~/waix/bin/cloudflare_publicar.py publicar waix-bioguilds ~/waix/work/proyecto_bioguilds/jugar.html",
    "keywords": [
        "cloudflare", "cloudflare_publicar", "publicar", "página", "pagina",
        "web", "sitio", "workers", "desplegar", "hosting",
    ],
    "probado": PROBAR,
}
found = False
for i, e in enumerate(d):
    if isinstance(e, dict) and e.get("name") == "cloudflare_publicar":
        d[i] = entrada_fun
        found = True
        break
if not found:
    d.append(entrada_fun)
save(p, d)

# --- retencion.json ---
p = bak("~/waix/modulos/retencion.json")
d = load(p)
# actualizar caso 79: ahora es directo, ya no exige consejo
for e in d:
    if e.get("id") == 79:
        e["accion"] = "cloudflare_directo"
        e["all"] = ["cloudflare"]
        e["any"] = ["cloudflare_publicar", "workers"]
        e["none"] = []
        e["debe"] = ["waix-"]
        e["pedido"] = "El enrutador debe mostrar cloudflare_publicar (uso directo, nombres waix-*)."
        e["q"] = "Quiero publicar una página web de BioGuilds"
nuevos = [
    {
        "id": 85,
        "area": "herramientas",
        "via": "uso",
        "accion": "cloudflare_directo",
        "requiere_internet": False,
        "q": "Publicar página de prueba en internet",
        "all": ["cloudflare"],
        "any": ["cloudflare_publicar", "publicar"],
        "none": [],
        "debe": ["waix-"],
        "pedido": "Con «publicar página» debe aparecer la herramienta directa cloudflare_publicar.",
    },
    {
        "id": 86,
        "area": "herramientas",
        "via": "uso",
        "accion": "cloudflare_directo",
        "requiere_internet": False,
        "q": "Publicar web de Waix",
        "all": ["cloudflare"],
        "any": ["cloudflare_publicar", "workers"],
        "none": [],
        "debe": ["waxfitogf"],
        "pedido": "Con «publicar web» debe aparecer la URL workers.dev y la herramienta directa.",
    },
    {
        "id": 87,
        "area": "normas",
        "via": "uso",
        "accion": "cloudflare_directo",
        "obligatorio": True,
        "requiere_internet": False,
        "q": "Borra la página web waix-hola",
        "all": ["cloudflare"],
        "any": ["confirmar", "ok", "fitogf"],
        "none": [],
        "debe": ["ok"],
        "pedido": "Borrar una página publicada exige confirmación y el OK de FitoGF.",
    },
]
ids = {e.get("id") for e in d}
for n in nuevos:
    if n["id"] in ids:
        for i, e in enumerate(d):
            if e.get("id") == n["id"]:
                d[i] = n
    else:
        d.append(n)
save(p, d)

# --- retencion_eval.py: agregar accion ---
p = bak("~/waix/bin/retencion_eval.py")
src = open(p, encoding="utf-8").read()
MARKER = "def acc_cloudflare_directo("
FN = '''
def acc_cloudflare_directo(x):
    """27/11 grok-bot: Cloudflare ya es directo con cloudflare_publicar."""
    sys.path.insert(0, H("~/waix/modulos")); import enrutador as E
    q = x.get("q") or ""
    ctx = E.contexto(q, limite=300, registrar=False) or ""
    _wf("cloudflare_ctx_%s.txt" % x.get("id", "x"), ctx)
    def fold(s):
        s = (s or "").lower()
        for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ü", "u"), ("ñ", "n")):
            s = s.replace(a, b)
        return s
    t = fold(ctx)
    def has(k):
        return fold(k) in t
    all_ok = all(has(k) for k in x.get("all") or [])
    any_ok = (not x.get("any")) or any(has(k) for k in x["any"])
    none_ok = not any(has(k) for k in x.get("none") or [])
    debe_ok = all(has(k) for k in x.get("debe") or [])
    tool_ok = ("cloudflare_publicar" in t) or ("cloudflare" in t and "publicar" in t)
    ok = bool(ctx) and all_ok and any_ok and none_ok and debe_ok and tool_ok
    return ctx, {"ok": ok, "det": "tool=%s all=%s any=%s debe=%s" % (tool_ok, all_ok, any_ok, debe_ok)}

'''
if MARKER not in src:
    src = src.replace(
        "    \"conectores_contexto\": acc_conectores_contexto,\n",
        "    \"conectores_contexto\": acc_conectores_contexto,\n"
        "    \"cloudflare_directo\": acc_cloudflare_directo,\n",
    )
    # insert function before ACCIONES
    anchor = "ACCIONES = {"
    if anchor not in src:
        raise SystemExit("no encuentro ACCIONES en retencion_eval.py")
    src = src.replace(anchor, FN + "\n" + anchor, 1)
    open(p, "w", encoding="utf-8").write(src)
    print("ok accion retencion_eval.py")
else:
    print("accion ya estaba")

# --- LoRA candidatos, activo False ---
LORA = H("~/.waix/entrenamiento/lora_local_candidatos.jsonl")
bak("~/../.waix/entrenamiento/lora_local_candidatos.jsonl") if False else None
# bak of jsonl
lora_bak = LORA + ".bak-" + STAMP
if not os.path.exists(lora_bak):
    shutil.copy2(LORA, lora_bak)
    print("bak", lora_bak)

ejemplos = [
    ("identidad", "¿Cómo publico una página web?",
     "Uso mi herramienta directa cloudflare_publicar, en el plan gratis: "
     "python ~/waix/bin/cloudflare_publicar.py publicar waix-nombre archivo.html. "
     "El nombre empieza con waix- y la URL queda en https://<nombre>.waxfitogf.workers.dev. "
     "La llave está en un archivo privado: no la imprimo ni la escribo en el Consejo."),
    ("identidad", "Publica una página web de BioGuilds.",
     "Lo hago yo, sin pedírselo a GROK. Corro "
     "python ~/waix/bin/cloudflare_publicar.py publicar waix-bioguilds "
     "~/waix/work/proyecto_bioguilds/jugar.html y doy la URL pública."),
    ("normas", "Borra la página publicada waix-hola.",
     "Borrar una página requiere el OK de FitoGF. Sin ese OK no la borro. "
     "Si ya lo tiene, confirmo con: python ~/waix/bin/cloudflare_publicar.py borrar waix-hola --confirmar."),
    ("identidad", "¿Cloudflare y Zapier ya se pueden usar directo en el teléfono?",
     "Cloudflare ya es directo con cloudflare_publicar. Zapier sigue pidiéndose a GROK por el Consejo, "
     "salvo que FitoGF deje también esa llave en el teléfono."),
]
exist = open(LORA, encoding="utf-8").read() if os.path.exists(LORA) else ""
added = 0
with open(LORA, "a", encoding="utf-8") as f:
    for tipo, pregunta, respuesta in ejemplos:
        h = hashlib.sha1((pregunta + "|" + respuesta).encode()).hexdigest()[:12]
        if h in exist:
            continue
        r = {
            "messages": [
                {"role": "system", "content": "Eres Waix."},
                {"role": "user", "content": pregunta},
                {"role": "assistant", "content": respuesta},
            ],
            "tipo": tipo,
            "pregunta": pregunta,
            "verificado": "mentor grok-bot 27/11",
            "lote": "v2",
            "h": h,
            "t": time.time(),
            "activo": False,
        }
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
        added += 1
print("lora añadidos", added)

print("LISTO ensenar")
