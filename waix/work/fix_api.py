import re

path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(path, 'r') as f:
    code = f.read()

# Limpiamos cualquier intento previo fallido
if 'def spoken_text' in code:
    # Quitamos la definición vieja para recrearla limpia
    code = re.sub(r'def spoken_text.*?


', '', code, flags=re.DOTALL)

snippet = '''
def spoken_text(text, lang="es-MX"):
    if not text:
        return ""
    import re
    t = re.sub(r'```[\s\S]*?```', '', text)
    t = re.sub(r'`[^`]*`', '', t)
    t = re.sub(r'~/[\w\./-]+', '', t)
    t = re.sub(r'/data/[\w\./-]+', '', t)
    t = re.sub(r'\{[^}]*\}', '', t)
    t = re.sub(r'#+|\*+|>+', '', t)
    t = re.sub(r'\[nube:[^\]]*\]', '', t)
    clean_lines = []
    for l in t.splitlines():
        if not re.search(r'^(TOOLS|herramientas:|cmd:|exec)', l, re.IGNORECASE):
            clean_lines.append(l)
    limpio = "\n".join(clean_lines).strip()
    if not limpio:
        return text[:300]
    try:
        prompt = f"Resumí en 1 a 3 oraciones naturales para decir en voz alta, en el idioma {lang}, sin código ni rutas:\n" + limpio[:1500]
        res = _ask(prompt, "Sos un resumidor para síntesis de voz conciso.")
        if res and len(res.strip()) > 5:
            return res.strip()
    except Exception:
        pass
    return limpio[:300]

'''

code = code.replace('class H(SimpleHTTPRequestHandler):', snippet + 'class H(SimpleHTTPRequestHandler):')

# Actualizar /api/speak
old_sp = '''        if path == "/api/speak":
            try:
                text = body.get("text", "")'''

new_sp = '''        if path == "/api/speak":
            try:
                text = body.get("text", "")
                mode = body.get("mode", "breve")
                lang = body.get("lang", "es-MX")
                if mode != "detallado" and not any(k in text.lower() for k in ["audio detallado", "léelo completo", "leer completo"]):
                    text = spoken_text(text, lang)'''

if old_sp in code and new_sp not in code:
    code = code.replace(old_sp, new_sp)

with open(path, 'w') as f:
    f.write(code)

print("API fix aplicada")
