# -*- coding: utf-8 -*-
import json, os, shutil, time, ast, subprocess
from pathlib import Path

H = Path.home()
BIN = H / "waix/bin"
MOD = H / "waix/modulos"
EQ = H / ".waix/equipo"
TS = time.strftime("%Y%m%d%H%M%S")
stamp = "cursor-waix-1 17/11/2026"

def bak(p):
    p = Path(p)
    if not p.exists():
        return None
    dest = Path(str(p) + ".bak-buenas-" + TS)
    shutil.copy2(p, dest)
    return dest

ADD = {
  "python": [
    {
      "name": "definir antes de llamar",
      "module": "buenas_practicas_python",
      "args": "orden del archivo",
      "does": "Escribir primero el def y después las llamadas. Nunca llamar a una función que todavía no está definida: NameError. El nombre de la función es el del enunciado (comando, no py ni otros inventados).",
      "example": "def comando(args):\n    return len(args)\nprint(comando(['a']))",
      "keywords": ["nameerror", "py", "def", "llamar", "definir", "comando", "función", "funcion", "orden"],
      "probado": "ampliado " + stamp + "; practica_funcion_comando"
    },
    {
      "name": "entregar código no plan",
      "module": "buenas_practicas_python",
      "args": "respuesta del paso",
      "does": "Si el paso pide un .py, entregar el código Python completo y corto. No responder con un plan en JSON ni con explicaciones sin archivo. Después: python3 -m py_compile.",
      "example": "# util.py listo\ndef comando(args):\n    return len(args)",
      "keywords": ["plan", "json", "entregar", "código", "codigo", "paso", "py_compile"],
      "probado": "ampliado " + stamp
    },
  ],
  "html": [
    {
      "name": "insertar botón con parche",
      "module": "buenas_practicas_html",
      "args": "HTML existente",
      "does": "Para agregar un botón: localizar el bloque VIEJO alrededor del sitio, reemplazar solo ese tramo por VIEJO+botón (id único). No reescribir <!DOCTYPE> ni toda la página. Comprobar que el archivo sigue terminando en </html>.",
      "example": "<!-- parche -->\n<div id=\"acciones\">...<button id=\"btnReset\" type=\"button\">Reset</button></div>",
      "keywords": ["botón", "boton", "insertar", "parche", "button", "reescribir", "index.html", "html"],
      "probado": "ampliado " + stamp + "; practica_insertar_boton_html"
    },
  ],
  "javascript": [
    {
      "name": "no reescribir el HTML desde JS",
      "module": "buenas_practicas_javascript",
      "args": "cambios chicos",
      "does": "Para un botón o listener, editar solo el script o el nodo; no regenerar document.body.innerHTML entero (se pierden listeners e ids).",
      "example": "document.getElementById('btnReset').addEventListener('click', fn);",
      "keywords": ["innerHTML", "reescribir", "botón", "boton", "listener", "dom"],
      "probado": "ampliado " + stamp
    },
  ],
  "json": [
    {
      "name": "no inventar claves",
      "module": "buenas_practicas_json",
      "args": "esquema existente",
      "does": "Usar solo las claves que el archivo o el enunciado ya tienen (slug, pasos, name…). No inventar campos nuevos ni mezclar plan con código.",
      "example": "{\"slug\":\"x\",\"pasos\":[{\"id\":1,\"tarea\":\"...\"}]}",
      "keywords": ["claves", "schema", "slug", "inventar", "plan", "json"],
      "probado": "ampliado " + stamp
    },
  ],
  "zsh": [
    {
      "name": "comillas y agregar",
      "module": "buenas_practicas_zsh",
      "args": "variables y archivos",
      "does": "Igual que bash: \"$var\" con comillas; >> para agregar al final (un solo > borra). No rm/pkill -f; matar solo por PID exacto; .bak antes de editar.",
      "example": "echo \"ok\" >> \"$HOME/waix/work/nota.txt\"",
      "keywords": ["comillas", "variable", "agregar", "borrar", "zsh", "bak"],
      "probado": "ampliado " + stamp
    },
    {
      "name": "cortar si falla",
      "module": "buenas_practicas_zsh",
      "args": "scripts",
      "does": "Usar set -e o && para no seguir después de un fallo. Comprobar con zsh -n antes de ejecutar.",
      "example": "zsh -n script.zsh && zsh script.zsh",
      "keywords": ["set", "falla", "verificar", "zsh", "script"],
      "probado": "ampliado " + stamp
    },
  ],
  "powershell": [
    {
      "name": "no borrar sin OK",
      "module": "buenas_practicas_powershell",
      "args": "Remove-Item",
      "does": "Nunca Remove-Item / borrar sin OK de FitoGF. Probar con -WhatIf. Para editar: copia .bak antes.",
      "example": "Remove-Item -Path archivo.txt -WhatIf",
      "keywords": ["borrar", "remove-item", "whatif", "ok", "bak"],
      "probado": "ampliado " + stamp
    },
  ],
  "cpp": [
    {
      "name": "main y retorno",
      "module": "buenas_practicas_cpp",
      "args": "programa mínimo",
      "does": "Todo programa tiene int main() { ... return 0; }. Compilar y ejecutar solo después de -Wall sin errores.",
      "example": "int main(){ return 0; }",
      "keywords": ["main", "return", "compilar", "cpp"],
      "probado": "ampliado " + stamp
    },
  ],
  "bash": [
    {
      "name": "shebang Termux",
      "module": "buenas_practicas_bash",
      "args": "primera línea",
      "does": "Primera línea: #!/data/data/com.termux/files/usr/bin/bash (o #!/usr/bin/env bash). Después bash -n script.sh.",
      "example": "#!/data/data/com.termux/files/usr/bin/bash\nset -e",
      "keywords": ["shebang", "termux", "bash", "script"],
      "probado": "ampliado " + stamp
    },
  ],
}

added_counts = {}
for lang, extras in ADD.items():
    p = BIN / ("buenas_practicas_%s.json" % lang)
    bak(p)
    d = json.loads(p.read_text(encoding="utf-8"))
    names = {e.get("name") for e in d}
    n_add = 0
    for e in extras:
        if e["name"] not in names:
            d.append(e)
            n_add += 1
        else:
            for i, old in enumerate(d):
                if old.get("name") == e["name"]:
                    d[i] = e
                    break
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(str(tmp), str(p))
    added_counts[lang] = (n_add, len(d))
print("buenas expanded:", added_counts)

# ---- enrutador ----
enr_path = MOD / "enrutador.py"
bak(enr_path)
enr = enr_path.read_text(encoding="utf-8")

enr = enr.replace(
    'ALIAS = {"sh": "bash", "shell": "bash", "js": "javascript", "node": "javascript", "c++": "cpp", "g++": "cpp",\n'
    '         "ps1": "powershell", "pwsh": "powershell", "macos": "zsh", "mac": "zsh",\n'
    '         "py": "python", "python3": "python"}',
    'ALIAS = {"sh": "bash", "shell": "bash", "js": "javascript", "node": "javascript", "c++": "cpp", "g++": "cpp",\n'
    '         "ps1": "powershell", "pwsh": "powershell", "macos": "zsh", "mac": "zsh",\n'
    '         "py": "python", "python3": "python", "htm": "html", "html": "html", "json": "json"}',
    1,
)
enr = enr.replace(
    'LANGS = {"bash", "javascript", "cpp", "powershell", "zsh", "python"}',
    'LANGS = {"bash", "javascript", "cpp", "powershell", "zsh", "python", "html", "json"}',
    1,
)
old_senal = (
    '_SENAL = {"bash": r"\\bbash\\b|\\.sh\\b|unexpected token|command not found|\\bfi\\b|\\bdone\\b", "javascript": r"\\bnode\\b|\\.js\\b|syntaxerror|typeerror|referenceerror|\\bconst\\b|require\\(",\n'
    '          "cpp": r"\\bg\\+\\+|\\.cpp\\b|std::|#include", "powershell": r"powershell|cmdlet|\\.ps1\\b", "zsh": r"\\bzsh\\b", "": r"traceback|\\.py\\b|python"}'
)
new_senal = (
    '_SENAL = {"bash": r"\\bbash\\b|\\.sh\\b|unexpected token|command not found|\\bfi\\b|\\bdone\\b", "javascript": r"\\bnode\\b|\\.js\\b|syntaxerror|typeerror|referenceerror|\\bconst\\b|require\\(",\n'
    '          "cpp": r"\\bg\\+\\+|\\.cpp\\b|std::|#include", "powershell": r"powershell|cmdlet|\\.ps1\\b", "zsh": r"\\bzsh\\b",\n'
    '          "html": r"\\.html?\\b|<!doctype|<button\\b|<div\\b|</html>", "json": r"\\.json\\b|\\bjson\\b|plan.?json",\n'
    '          "": r"traceback|\\.py\\b|python"}'
)
if old_senal not in enr:
    raise SystemExit("SENAL not found")
enr = enr.replace(old_senal, new_senal, 1)

old_elegir = '''def elegir(texto, lang=None, n=2):
    """[(puntos, entrada_indice)] de los 1-2 módulos con más coincidencias (sin normas/manual, que son fijos)."""
    p = _pal(texto); l = _lang(texto, lang); out = []
    for m in indice():
        if m["nombre"] in FIJOS or m["nombre"] in SKIP_ELEGIR: continue
        s = len(p & {k.lower() for k in m.get("palabras_clave", [])})
        suf = m["nombre"].split("_", 1)[1] if "_" in m["nombre"] else ""
        if l and suf in LANGS - {l}: continue  # 15/11: no mezclar módulos de otro lenguaje
        if l and suf == l: s += 3
        if l == "python" and not suf: s += 3  # Python usa los módulos generales
        if not suf: s += 0.5  # el general como respaldo
        if m["nombre"].startswith("errores") and re.search(r"error|exception|traceback|not found|unexpected|cannot", texto or "", re.I): s += 1
        if s > 0.5: out.append((s, m))
    out.sort(key=lambda x: -x[0]); return out[:n]'''

new_elegir = '''def _suf_lang(nombre):
    """Último trozo conocido (buenas_practicas_python -> python; diccionario_bash -> bash)."""
    parts = (nombre or "").split("_")
    if parts and parts[-1] in LANGS: return parts[-1]
    if len(parts) > 1 and parts[1] in LANGS: return parts[1]
    return ""
def elegir(texto, lang=None, n=2):
    """[(puntos, entrada_indice)] de los 1-2 módulos con más coincidencias (sin normas/manual, que son fijos)."""
    p = _pal(texto); l = _lang(texto, lang); out = []
    for m in indice():
        nom = m.get("nombre", "")
        if nom in FIJOS or nom in SKIP_ELEGIR or nom.startswith("buenas_practicas"): continue  # buenas: inyección fija en contexto
        s = len(p & {k.lower() for k in m.get("palabras_clave", [])})
        suf = _suf_lang(nom)
        if l and suf and suf in LANGS - {l}: continue  # 15/11: no mezclar módulos de otro lenguaje
        if l and suf == l: s += 3
        if l == "python" and not suf: s += 3  # Python usa los módulos generales
        if not suf: s += 0.5  # el general como respaldo
        if nom.startswith("errores") and re.search(r"error|exception|traceback|not found|unexpected|cannot", texto or "", re.I): s += 1
        if s > 0.5: out.append((s, m))
    out.sort(key=lambda x: -x[0]); return out[:n]'''
if old_elegir not in enr:
    raise SystemExit("elegir not found")
enr = enr.replace(old_elegir, new_elegir, 1)

old_ctx = '''def contexto(texto, lang=None, limite=300, nube=True, registrar=True):
    """Texto para el prompt, en orden fijo; '' si nada aplica salvo las normas mínimas."""
    L = []
    tx = texto or ""
    if re.search(r"(?i)\\btokens?\\b", tx) and not re.search(r"(?i)clave|api|contrase|password|secret|credencial", tx):
        tx = re.sub(r"(?i)\\btokens?\\b", " ", tx)  # 08/11: «token» solo activa secretos junto a clave/api/contraseña
    nor = entradas(os.path.join(BIN, "diccionario_normas.json"), tx, 2)
    L += ["NORMA " + e.get("name", "") + ": " + e.get("does", "")[:160] for e in nor[:2]] or [NORMA_GENERAL]
    el = elegir(texto, lang); usados = []
    el.sort(key=lambda x: (0 if "_" in x[1]["nombre"] else 1, -x[0]))  # lenguaje antes que general
    for _, m in el:
        es = entradas(m["archivo"], texto, 3)
        if es: usados.append(m["nombre"]); L += [m["nombre"].upper() + ": " + _linea(e)[:240] for e in es]
    man = entradas(os.path.join(BIN, "diccionario_manual.json"), texto, 2)
    if man: usados.append("diccionario_manual"); L += ["MANUAL " + e.get("name", "") + " " + e.get("args", "")[:60] + ": " + e.get("does", "")[:160] for e in man]
    if nube: L.append("Si nada de esto alcanza, recién entonces consulta la nube.")
    L = _recorta(L, limite)
    if registrar: uso(texto, ["diccionario_normas"] + usados)
    return ("MÓDULOS DE WAIX (normas primero; usa solo lo que aplique):\\n" + "\\n".join(L) + "\\n\\n") if L else ""'''

new_ctx = '''def buenas_ruta(lang):
    l = ALIAS.get((lang or "").lower(), (lang or "").lower())
    if l not in LANGS: return ""
    p = os.path.join(BIN, "buenas_practicas_%s.json" % l)
    return p if os.path.exists(p) else ""
def buenas_entradas(texto, lang=None, n=2):
    """1-2 reglas del manual del lenguaje en curso (keywords); si no hay match, las 2 primeras."""
    l = _lang(texto, lang)
    ruta = buenas_ruta(l) if l else ""
    if not ruta: return [], ""
    es = entradas(ruta, texto, n)
    if not es:
        try: d = json.load(open(ruta, encoding="utf-8"))
        except Exception: d = []
        es = [e for e in d if isinstance(e, dict)][:n]
    return es, ("buenas_practicas_" + l)
def _recorta_bytes(lineas, limite_bytes):
    """Recorta por bytes UTF-8 (para inyectar 1-2 BUENA sin pasarse)."""
    out, b = [], 0
    for l in lineas:
        k = len(l.encode("utf-8")) + (1 if out else 0)
        if b + k > limite_bytes: break
        out.append(l); b += k
    return out
def contexto(texto, lang=None, limite=300, nube=True, registrar=True, buenas_bytes=220):
    """Texto para el prompt; normas -> 1-2 BUENA del lenguaje -> diccionarios -> manual -> nube."""
    L = []
    tx = texto or ""
    if re.search(r"(?i)\\btokens?\\b", tx) and not re.search(r"(?i)clave|api|contrase|password|secret|credencial", tx):
        tx = re.sub(r"(?i)\\btokens?\\b", " ", tx)  # 08/11: «token» solo activa secretos junto a clave/api/contraseña
    nor = entradas(os.path.join(BIN, "diccionario_normas.json"), tx, 2)
    L += ["NORMA " + e.get("name", "") + ": " + e.get("does", "")[:160] for e in nor[:2]] or [NORMA_GENERAL]
    usados = []
    bp, bnom = buenas_entradas(texto, lang, 2)
    if bp:
        blines = ["BUENA " + e.get("name", "") + ": " + e.get("does", "")[:140] for e in bp]
        blines = _recorta_bytes(blines, max(80, int(buenas_bytes) if buenas_bytes else 220))
        if blines:
            usados.append(bnom); L += blines
    el = elegir(texto, lang)
    el.sort(key=lambda x: (0 if "_" in x[1]["nombre"] else 1, -x[0]))  # lenguaje antes que general
    for _, m in el:
        es = entradas(m["archivo"], texto, 3)
        if es: usados.append(m["nombre"]); L += [m["nombre"].upper() + ": " + _linea(e)[:240] for e in es]
    man = entradas(os.path.join(BIN, "diccionario_manual.json"), texto, 2)
    if man: usados.append("diccionario_manual"); L += ["MANUAL " + e.get("name", "") + " " + e.get("args", "")[:60] + ": " + e.get("does", "")[:160] for e in man]
    if nube: L.append("Si nada de esto alcanza, recién entonces consulta la nube.")
    L = _recorta(L, limite)
    if registrar: uso(texto, ["diccionario_normas"] + usados)
    return ("MÓDULOS DE WAIX (normas primero; usa solo lo que aplique):\\n" + "\\n".join(L) + "\\n\\n") if L else ""'''

if old_ctx not in enr:
    raise SystemExit("contexto not found")
enr = enr.replace(old_ctx, new_ctx, 1)
enr = enr.replace(
    "en orden fijo: normas (siempre, pocas líneas) -> lenguaje -> general -> manual -> nube al final.",
    "en orden fijo: normas -> 1-2 buenas_practicas_<lang> -> lenguaje -> general -> manual -> nube.",
    1,
)
ast.parse(enr)
enr_path.write_text(enr, encoding="utf-8")
print("enrutador OK")

# ---- consulta ----
con_path = BIN / "consulta.py"
bak(con_path)
con = con_path.read_text(encoding="utf-8")
old_a = (
    '_ALIAS = {"sh": "bash", "bash": "bash", "shell": "bash", "js": "javascript", "javascript": "javascript", "node": "javascript",\n'
    '          "cpp": "cpp", "c++": "cpp", "cxx": "cpp", "g++": "cpp", "clang++": "cpp", "powershell": "powershell", "ps1": "powershell", "pwsh": "powershell",\n'
    '          "zsh": "zsh", "macos": "zsh", "mac": "zsh", "apple": "zsh", "swift": "zsh", "cc": "cpp"}'
)
new_a = (
    '_ALIAS = {"sh": "bash", "bash": "bash", "shell": "bash", "js": "javascript", "javascript": "javascript", "node": "javascript",\n'
    '          "cpp": "cpp", "c++": "cpp", "cxx": "cpp", "g++": "cpp", "clang++": "cpp", "powershell": "powershell", "ps1": "powershell", "pwsh": "powershell",\n'
    '          "zsh": "zsh", "macos": "zsh", "mac": "zsh", "apple": "zsh", "swift": "zsh", "cc": "cpp",\n'
    '          "py": "python", "python": "python", "python3": "python", "html": "html", "htm": "html", "json": "json"}'
)
if old_a not in con:
    raise SystemExit("ALIAS consulta not found")
con = con.replace(old_a, new_a, 1)

old_ruta = '''def ruta_err(lang):
    p = os.path.join(_BD, "errores_" + lang_norm(lang) + ".json")
    return p if lang_norm(lang) and os.path.exists(p) else ERRORES'''
new_ruta = '''def ruta_err(lang):
    p = os.path.join(_BD, "errores_" + lang_norm(lang) + ".json")
    return p if lang_norm(lang) and os.path.exists(p) else ERRORES
def ruta_buenas(lang):
    ln = lang_norm(lang)
    p = os.path.join(_BD, "buenas_practicas_" + ln + ".json")
    return p if ln and os.path.exists(p) else ""
def buenas_pista(texto, lang, n=2, limite_bytes=220):
    """1-2 reglas del manual del lenguaje, dentro de limite_bytes."""
    r = ruta_buenas(lang)
    if not r: return ""
    ents = _entradas(texto or "", r, n)
    if not ents:
        try: ents = json.load(open(r, encoding="utf-8"))[:n]
        except Exception: return ""
    lines, b = [], 0
    for e in ents:
        line = "BUENA " + e.get("name", "") + ": " + e.get("does", "")[:140]
        k = len(line.encode("utf-8")) + (1 if lines else 0)
        if b + k > limite_bytes: break
        lines.append(line); b += k
    return "\\n".join(lines)'''
if old_ruta not in con:
    raise SystemExit("ruta_err not found")
con = con.replace(old_ruta, new_ruta, 1)

old_ppl = '''_ppl_viejo = para_pedido_lang
def para_pedido_lang(texto, lang, tarea="", archivo="", limite=300):
    s = _ppl_viejo(texto, lang, tarea, archivo, limite)
    try:
        r = _enr().contexto((texto or "") + " " + (tarea or ""), lang, limite=60, nube=False).strip()
        if r: s = r + ("\\n" + s if s else "")
    except Exception: pass
    return s'''
new_ppl = '''_ppl_viejo = para_pedido_lang
def para_pedido_lang(texto, lang, tarea="", archivo="", limite=300):
    s = _ppl_viejo(texto, lang, tarea, archivo, limite)
    try:
        r = _enr().contexto((texto or "") + " " + (tarea or ""), lang, limite=60, nube=False, buenas_bytes=180).strip()
        if r: s = r + ("\\n" + s if s else "")
    except Exception:
        try:
            bp = buenas_pista((texto or "") + " " + (tarea or ""), lang, 2, 180)
            if bp: s = bp + ("\\n" + s if s else "")
        except Exception: pass
    return s'''
if old_ppl not in con:
    raise SystemExit("ppl not found")
con = con.replace(old_ppl, new_ppl, 1)
ast.parse(con)
con_path.write_text(con, encoding="utf-8")
print("consulta OK")

# ---- armar_indice ----
arm_path = MOD / "armar_indice.py"
bak(arm_path)
arm = arm_path.read_text(encoding="utf-8")
arm = arm.replace(
    "def make_desc(archivo, tipo, lang):\n"
    "    if tipo == 'errores':\n"
    "        return f'Errores frecuentes de {lang} con causa y solución.'\n"
    "    elif tipo == 'manual':\n"
    "        return 'Manual de capacidades de Waix: herramientas y cómo usarlas.'\n"
    "    elif lang == 'normas':\n"
    "        return 'Normas e identidad de Waix: permisos y reglas.'\n"
    "    else:\n"
    "        return f'Diccionario de {lang}: comandos y patrones.'",
    "def make_desc(archivo, tipo, lang):\n"
    "    if tipo == 'errores':\n"
    "        return f'Errores frecuentes de {lang} con causa y solución.'\n"
    "    elif tipo == 'buenas':\n"
    "        return f'Buenas prácticas de programación en {lang}: sintaxis y prevención de errores.'\n"
    "    elif tipo == 'manual':\n"
    "        return 'Manual de capacidades de Waix: herramientas y cómo usarlas.'\n"
    "    elif lang == 'normas':\n"
    "        return 'Normas e identidad de Waix: permisos y reglas.'\n"
    "    else:\n"
    "        return f'Diccionario de {lang}: comandos y patrones.'",
    1,
)
arm = arm.replace(
    "tipo = 'errores' if base.startswith('errores') else ('manual' if 'manual' in base else 'diccionario')",
    "tipo = 'errores' if base.startswith('errores') else ('buenas' if base.startswith('buenas_practicas') else ('manual' if 'manual' in base else 'diccionario'))",
    1,
)
needle = "nuevos = []\nfor entrada in indice:"
insert = (
    "# 17/11 cursor-waix-1: descubrir buenas_practicas_*.json que falten en el índice\n"
    "_exist = {os.path.abspath(e.get('archivo','')) for e in indice}\n"
    "for _bp in sorted(os.listdir(os.path.expanduser('~/waix/bin'))):\n"
    "    if not (_bp.startswith('buenas_practicas_') and _bp.endswith('.json')): continue\n"
    "    _abs = os.path.abspath(os.path.join(os.path.expanduser('~/waix/bin'), _bp))\n"
    "    if _abs in _exist: continue\n"
    "    indice.append({'nombre': os.path.splitext(_bp)[0], 'archivo': _abs, 'palabras_clave': [], 'descripcion': ''})\n"
    "    _exist.add(_abs)\n"
    "\n"
    "nuevos = []\n"
    "for entrada in indice:"
)
if needle not in arm:
    raise SystemExit("armar needle missing")
arm = arm.replace(needle, insert, 1)
arm_path.write_text(arm, encoding="utf-8")
print("armar_indice OK")

# seed + reindex
idx_path = MOD / "indice.json"
bak(idx_path)
idx = json.loads(idx_path.read_text(encoding="utf-8"))
have = {m["nombre"] for m in idx}
for f in sorted(BIN.glob("buenas_practicas_*.json")):
    nom = f.stem
    if nom not in have:
        idx.append({
            "nombre": nom,
            "archivo": str(f.resolve()),
            "palabras_clave": [],
            "descripcion": "Buenas prácticas " + nom.split("_")[-1],
        })
        have.add(nom)
idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
r = subprocess.run(["python", str(MOD / "armar_indice.py")], capture_output=True, text=True, timeout=60)
print("reindex code", r.returncode)
print((r.stdout or "")[-1000])
print((r.stderr or "")[-300])

# procedures
block = (
    "\n\n### Manuales buenas prácticas (OK FitoGF 17/11 20:17)\n"
    "Incorporado 2026-11-17T20:30-03:00 (cursor-waix-1).\n"
    "- Al crear una `practica_<tema>` por error de programación, **agregar también** una regla corta en "
    "`~/waix/bin/buenas_practicas_<lenguaje>.json` (mismo formato name/module/args/does/example/keywords; `.bak` antes).\n"
    "- Waix ya consulta 1-2 BUENA del lenguaje vía enrutador/consulta al programar.\n"
)
for proc_name in ["procedimiento_auto_revision.md", "procedimiento_mentoria.md"]:
    pp = EQ / proc_name
    bak(pp)
    t = pp.read_text(encoding="utf-8")
    if "### Manuales buenas prácticas" not in t:
        pp.write_text(t.rstrip() + "\n" + block + "\n", encoding="utf-8")
        print("proc", proc_name, "updated")
    else:
        print("proc", proc_name, "already")

print("ALL PREP DONE")
