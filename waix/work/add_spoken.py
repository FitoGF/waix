path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(path, 'r') as f:
    lines = f.readlines()

new_lines = []
inserted = False
for line in lines:
    if 'class H(SimpleHTTPRequestHandler):' in line and not inserted:
        new_lines.append('''
def spoken_text(text, lang="es-MX"):
    if not text:
        return ""
    import re
    t = re.sub(r'```[\\s\\S]*?```', '', text)
    t = re.sub(r'`[^`]*`', '', t)
    t = re.sub(r'~/[\\w\\./-]+', '', t)
    t = re.sub(r'/data/[\\w\\./-]+', '', t)
    t = re.sub(r'\\{[^}]*\\}', '', t)
    t = re.sub(r'#+|\\*+|>+', '', t)
    t = re.sub(r'\[nube:[^\]]*\]', '', t)
    clean_lines = []
    for l in t.splitlines():
        if not re.search(r'^(TOOLS|herramientas:|cmd:|exec)', l, re.IGNORECASE):
            clean_lines.append(l)
    limpio = "\\n".join(clean_lines).strip()
    if not limpio:
        return text[:300]
    try:
        prompt = f"Resumí en 1 a 3 oraciones naturales para decir en voz alta, en el idioma {lang}, sin código ni rutas:\\n" + limpio[:1500]
        res = _ask(prompt, "Sos un resumidor para síntesis de voz conciso.")
        if res and len(res.strip()) > 5:
            return res.strip()
    except Exception:
        pass
    return limpio[:300]

''')
        inserted = True
    new_lines.append(line)

with open(path, 'w') as f:
    f.writelines(new_lines)
print("Insertado spoken_text OK")
