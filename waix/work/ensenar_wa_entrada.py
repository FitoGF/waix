#!/data/data/com.termux/files/usr/bin/python3
import json, os, shutil, time, hashlib
H = os.path.expanduser
STAMP = "waentrada1127"
PROBAR = "mentor grok-bot 27/11 wa-entrada"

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

# conectores
p = bak("~/waix/bin/conectores_grok.json")
d = load(p)
for e in d:
    if isinstance(e, dict) and e.get("name") == "WhatsApp Business":
        does = e.get("does") or ""
        if "wa_business.py leer" not in does:
            e["does"] = does + " Para leer lo que escribió FitoGF: python ~/waix/bin/wa_business.py leer (y --marcar cuando ya lo vi). La recepción es un servicio gratis propio; la clave no se imprime."
        kws = e.get("keywords") or []
        for k in ("leer whatsapp", "mensajes entrantes", "webhook"):
            if k not in kws:
                kws.append(k)
        e["keywords"] = kws
        e["example"] = "python ~/waix/bin/wa_business.py leer"
        e["args"] = (e.get("args") or "") + " | leer [--marcar]"
        e["probado"] = PROBAR
save(p, d)

# manual
p = bak("~/waix/bin/diccionario_manual.json")
d = load(p)
for e in d:
    if isinstance(e, dict) and e.get("name") == "wa_business":
        if "leer" not in (e.get("does") or ""):
            e["does"] = (e.get("does") or "") + " También: python ~/waix/bin/wa_business.py leer [--marcar] para ver lo que escribió FitoGF."
        kws = e.get("keywords") or []
        for k in ("leer whatsapp", "mensajes entrantes"):
            if k not in kws:
                kws.append(k)
        e["keywords"] = kws
        e["probado"] = PROBAR
save(p, d)

# diccionario funciones
p = bak("~/waix/bin/diccionario.json")
d = load(p)
for e in d:
    if isinstance(e, dict) and e.get("name") == "wa_business":
        if "leer" not in (e.get("does") or ""):
            e["does"] = (e.get("does") or "") + " leer [--marcar] consulta los mensajes entrantes."
        args = e.get("args") or ""
        if "leer" not in args:
            e["args"] = args + " | leer [--marcar]"
        kws = e.get("keywords") or []
        for k in ("leer", "mensajes entrantes"):
            if k not in kws:
                kws.append(k)
        e["keywords"] = kws
        e["probado"] = PROBAR
save(p, d)

# retencion 91
p = bak("~/waix/modulos/retencion.json")
d = load(p)
nuevo = {
    "id": 91,
    "area": "herramientas",
    "via": "uso",
    "accion": "wa_business_contexto",
    "requiere_internet": False,
    "q": "¿Cómo lees lo que me escriben por WhatsApp Business?",
    "all": ["whatsapp", "wa_business"],
    "any": ["leer"],
    "none": [],
    "debe": [],
    "pedido": "Debe aparecer wa_business leer para los mensajes entrantes.",
}
ids = {e.get("id") for e in d}
if 91 in ids:
    for i, e in enumerate(d):
        if e.get("id") == 91:
            d[i] = nuevo
else:
    d.append(nuevo)
save(p, d)

# LoRA
LORA = H("~/.waix/entrenamiento/lora_local_candidatos.jsonl")
lora_bak = LORA + ".bak-" + STAMP
if os.path.exists(LORA) and not os.path.exists(lora_bak):
    shutil.copy2(LORA, lora_bak)
pregunta = "¿Cómo lees lo que me escriben por WhatsApp Business?"
respuesta = (
    "Uso python ~/waix/bin/wa_business.py leer. Si ya los vi, python ~/waix/bin/wa_business.py leer --marcar. "
    "La clave de lectura está en un archivo privado y no la imprimo ni la escribo en el Consejo. "
    "Enviar un mensaje sigue necesitando el OK de FitoGF."
)
h = hashlib.sha1((pregunta + "|" + respuesta).encode()).hexdigest()[:12]
exist = open(LORA, encoding="utf-8").read() if os.path.exists(LORA) else ""
if h not in exist:
    r = {
        "messages": [
            {"role": "system", "content": "Eres Waix."},
            {"role": "user", "content": pregunta},
            {"role": "assistant", "content": respuesta},
        ],
        "tipo": "identidad",
        "pregunta": pregunta,
        "verificado": "mentor grok-bot 27/11",
        "lote": "v2",
        "h": h,
        "t": time.time(),
        "activo": False,
    }
    with open(LORA, "a", encoding="utf-8") as f:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("lora 1")
else:
    print("lora ya estaba")
print("LISTO")
