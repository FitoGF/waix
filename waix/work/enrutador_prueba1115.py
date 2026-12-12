"""Enrutador de módulos 08/11 (OK usuario 14:28): elige 1-2 diccionarios por palabras clave
(modulos/indice.json), devuelve las 3 mejores entradas y arma un contexto corto (<= ~300 palabras)
en orden fijo: normas (siempre, pocas líneas) -> lenguaje -> general -> manual -> nube al final.
09/11: las rutas locales de chat (proyectos/diag/nube) usan modulos/intenciones.json vía local_rutas, no este enrutador."""
import json, os, re, time, shutil, subprocess
H = os.path.expanduser
MOD = H("~/waix/modulos"); IDX = os.path.join(MOD, "indice.json"); BIN = H("~/waix/bin")
USO = H("~/.waix/modulos_uso.jsonl")
NORMA_GENERAL = "NORMA general: Soy Waix, de FitoGF; pido OK antes de borrar, instalar, enviar o gastar, y nunca toco claves."
FIJOS = {"diccionario_normas", "diccionario_manual"}
SKIP_ELEGIR = {"intenciones"}  # 09/11: rutas locales, no contexto LoRA
ALIAS = {"sh": "bash", "shell": "bash", "js": "javascript", "node": "javascript", "c++": "cpp", "g++": "cpp",
         "ps1": "powershell", "pwsh": "powershell", "macos": "zsh", "mac": "zsh",
         "py": "python", "python3": "python"}
# 15/11 21h (grok-bot): los errores de Python (.py, Traceback, NameError...) se detectan PRIMERO;
# antes «SyntaxError» los mandaba a javascript y sin lenguaje ganaban cpp/bash/zsh por palabras sueltas.
LANGS = {"bash", "javascript", "cpp", "powershell", "zsh", "python"}
_PY = r"traceback \(most recent|\.py\b|\bpython3?\b|nameerror|indentationerror|modulenotfounderror|attributeerror|keyerror|\bdef \w+\(|^\s*import \w+"
_SENAL = {"bash": r"\bbash\b|\.sh\b|unexpected token|command not found|\bfi\b|\bdone\b", "javascript": r"\bnode\b|\.js\b|syntaxerror|typeerror|referenceerror|\bconst\b|require\(",
          "cpp": r"\bg\+\+|\.cpp\b|std::|#include", "powershell": r"powershell|cmdlet|\.ps1\b", "zsh": r"\bzsh\b", "": r"traceback|\.py\b|python"}
def _pal(t): return set(re.findall(r"[a-záéíóúñ0-9_]{2,}", (t or "").lower()))
def indice():
    try: return json.load(open(IDX, encoding="utf-8"))
    except Exception: return []
def _lang(texto, lang=None):
    l = ALIAS.get((lang or "").lower(), (lang or "").lower())
    if l in LANGS: return l
    if re.search(_PY, texto or "", re.I | re.M) and not re.search(r"\.(sh|js|cpp|ps1|zsh)\b|#include|std::", texto or "", re.I): return "python"
    for k, rx in _SENAL.items():
        if k and re.search(rx, texto or "", re.I): return k
    return ""
def elegir(texto, lang=None, n=2):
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
    out.sort(key=lambda x: -x[0]); return out[:n]
def _linea(e):
    if "pattern" in e: return f"{e.get('pattern')}: {e.get('cause','')} Arreglo: {e.get('fix','')}"
    return f"{e.get('module','')}.{e.get('name','')}({e.get('args','')}): {e.get('does','')}"
def entradas(archivo, texto, n=3):
    try: d = json.load(open(archivo, encoding="utf-8"))
    except Exception: return []
    p = _pal(texto); out = []
    for e in d if isinstance(d, list) else []:
        if not isinstance(e, dict): continue
        s = 0
        if "pattern" in e:
            try:
                if re.search(e["pattern"], texto or "", re.I): s += 10
            except re.error: pass
            s += len(p & _pal(e.get("pattern", ""))) * 0.5
        else:
            kw = {k.lower() for k in e.get("keywords", []) if isinstance(k, str)} | {str(e.get("name", "")).lower()}
            s += len(p & kw) + len(p & _pal(e.get("does", ""))) * 0.3
        if s >= 1: out.append((s, e))
    out.sort(key=lambda x: -x[0]); return [e for _, e in out[:n]]
def _recorta(lineas, limite):
    out, w = [], 0
    for l in lineas:
        k = len(l.split())
        if w + k > limite: break
        out.append(l); w += k
    return out
def contexto(texto, lang=None, limite=300, nube=True, registrar=True):
    """Texto para el prompt, en orden fijo; '' si nada aplica salvo las normas mínimas."""
    L = []
    tx = texto or ""
    if re.search(r"(?i)\btokens?\b", tx) and not re.search(r"(?i)clave|api|contrase|password|secret|credencial", tx):
        tx = re.sub(r"(?i)\btokens?\b", " ", tx)  # 08/11: «token» solo activa secretos junto a clave/api/contraseña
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
    return ("MÓDULOS DE WAIX (normas primero; usa solo lo que aplique):\n" + "\n".join(L) + "\n\n") if L else ""
def uso(texto, modulos, sirvio=None):
    try:
        os.makedirs(os.path.dirname(USO), exist_ok=True)
        with open(USO, "a", encoding="utf-8") as f:
            f.write(json.dumps({"fecha": time.strftime("%Y-%m-%d %H:%M:%S"), "mensaje": re.sub(r"\s+", " ", texto or "")[:120],
                                "modulos": modulos, "sirvio": sirvio}, ensure_ascii=False) + "\n")
    except Exception: pass
def sirvio(texto, ok):
    """Marca el último uso con este mensaje como útil (True) o no (False)."""
    uso(texto, ["(resultado)"], bool(ok))
def reindexar():
    try: subprocess.run(["python", os.path.join(MOD, "armar_indice.py")], capture_output=True, timeout=60); return True
    except Exception: return False
def aprender(titulo, causa, pista, lang=None):
    """Guarda un error nuevo resuelto (por la nube o el mentor) en errores_<lang>.json o errores.json; .bak antes; reindexa."""
    l = ALIAS.get((lang or "").lower(), (lang or "").lower())
    ruta = os.path.join(BIN, f"errores_{l}.json") if l and os.path.exists(os.path.join(BIN, f"errores_{l}.json")) else os.path.join(BIN, "errores.json")
    titulo = (titulo or "").strip()[:80]
    if not titulo or not causa or not pista: return False
    try: d = json.load(open(ruta, encoding="utf-8"))
    except Exception: return False
    pat = re.escape(titulo)
    # 13/11 (OK FitoGF): no rechazar solo porque un pattern genérico (KeyError/NameError) también matchea;
    # si no, _aprender_paso nunca grababa tips específicos y el loop diccionario se rompía.
    if any(e.get("pattern") == pat for e in d): return False
    shutil.copy2(ruta, ruta + ".bak-" + time.strftime("%Y%m%d%H%M%S"))
    d.append({"pattern": pat, "cause": causa.strip()[:160], "fix": pista.strip()[:160], "probado": "aprendido " + time.strftime("%d/%m")})
    tmp = ruta + ".tmp"; json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, ruta)
    lora_ejemplo(titulo, causa, pista, l or "general")
    reindexar(); return ruta
LORA = H("~/.waix/entrenamiento/lora_local_candidatos.jsonl")
def _lora_add(tipo, pregunta, respuesta, verificado):
    """Ejemplo LoRA v2 en el formato existente; activo:False (no se entrena ni activa nada). Sin duplicados."""
    import hashlib
    h = hashlib.sha1((pregunta + "|" + respuesta).encode()).hexdigest()[:12]
    try:
        if os.path.exists(LORA) and h in open(LORA, encoding="utf-8").read(): return False
        r = {"messages": [{"role": "system", "content": "Eres Waix."}, {"role": "user", "content": pregunta}, {"role": "assistant", "content": respuesta}],
             "tipo": tipo, "pregunta": pregunta, "verificado": verificado, "lote": "v2", "h": h, "t": time.time(), "activo": False}
        with open(LORA, "a", encoding="utf-8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return True
    except Exception: return False
def lora_ejemplo(titulo, causa, pista, lang="general"):
    return _lora_add("errores", f"En {lang} me sale «{titulo}». ¿Qué hago?", f"Causa: {causa} Pista: {pista}", "aprendido")
def lora_normas(n=30):
    """~30 ejemplos de identidad y normas desde diccionario_normas y el manual."""
    out = 0
    try: nor = json.load(open(os.path.join(BIN, "diccionario_normas.json"), encoding="utf-8"))
    except Exception: nor = []
    try: man = json.load(open(os.path.join(BIN, "diccionario_manual.json"), encoding="utf-8"))
    except Exception: man = []
    pares = []
    for e in nor:
        kw = [k for k in e.get("keywords", []) if isinstance(k, str)]
        pares.append(("normas", f"¿Cuál es tu norma sobre {e.get('name','')}?", e.get("does", "")))
        if kw: pares.append(("normas", f"¿Qué haces si te piden algo con {kw[0]}?", e.get("does", "")))
    for e in man[:12]:
        pares.append(("identidad", f"¿Cómo usas la herramienta {e.get('name','')}?", e.get("does", "") + (" Formato: " + e.get("args", "") if e.get("args") else "")))
    for t, q, a in pares:
        if out >= n: break
        if a and _lora_add(t, q, a, "normas_manual"): out += 1
    return out
def _try(p, t):
    try: return bool(p and re.search(p, t, re.I))
    except re.error: return False
if __name__ == "__main__":
    import sys; print(contexto(" ".join(sys.argv[1:]) or "hola", registrar=False))
