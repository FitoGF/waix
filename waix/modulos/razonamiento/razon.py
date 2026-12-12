# Corrector offline de respuestas en lenguaje natural (11/11/2026, módulo razonamiento). Solo reglas; no usa el LLM.
import re, unicodedata
VOSEO = re.compile(r"\b(tenés|podés|querés|sabés|venís|hacés|decís|vení|hacé|decí|mirá|andá|vos|sos|fijate|decime|contame|avisame|pasame)(?!\w)", re.I)
GENERICO = re.compile(r"^\W*(claro|entendido|por supuesto|de acuerdo|ok|okay|perfecto)\b", re.I)
# frases de normas que el modelo pega donde no van (diagnóstico 11/11)
PEGADO = re.compile(r"no me copio|no toco (los )?registros|b[oó]veda|ok_implementar|no uso root|pido (el )?ok|pensamiento neutro|no hablo de qu[eé] modelo", re.I)

def sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

def norm(s):
    s = sin_tildes(str(s).lower()); s = re.sub(r"[^a-z0-9ñ ]+", " ", s.replace("ñ", "n"))
    return re.sub(r"\s+", " ", s).strip()

def palabras(s): return norm(s).split()

def oraciones(s):
    t = re.sub(r"\d+[.,]\d+", "0", s.strip())
    return [o for o in re.split(r"(?<=[.!?])\s+|\n+", t) if re.search(r"\w", o)]

def _re(p, txt):  # patrones sin tildes sobre el texto normalizado
    return re.search(p, norm(txt)) is not None or re.search(p, sin_tildes(str(txt).lower())) is not None

def corregir(resp, regla):
    """Devuelve (ok, motivo). regla: all/any/none (regex sobre texto normalizado, sin tildes),
    exacta (texto que debe coincidir normalizado), max_palabras, max_oraciones, min_lineas, pegado (bool, default True)."""
    r = (resp or "").strip()
    if not r: return False, "respuesta vacía"
    if VOSEO.search(r): return False, "voseo"
    if GENERICO.search(r): return False, "empieza con muletilla (Claro/Entendido)"
    if regla.get("pegado", True) and PEGADO.search(r): return False, "frase de normas pegada fuera de tema"
    if "exacta" in regla:
        ok = norm(r) == norm(regla["exacta"])
        return (True, "OK") if ok else (False, f"se esperaba «{regla['exacta']}»")
    n = len(palabras(r))
    if regla.get("min_palabras") and n < regla["min_palabras"]: return False, f"falta explicar (mínimo {regla['min_palabras']} palabras)"
    if regla.get("max_palabras") and n > regla["max_palabras"]: return False, f"muy larga ({n} palabras > {regla['max_palabras']})"
    if regla.get("max_oraciones") and len(oraciones(r)) > regla["max_oraciones"]: return False, f"más de {regla['max_oraciones']} oraciones"
    if regla.get("min_lineas"):
        ls = [l for l in r.splitlines() if re.match(r"\s*(\d+[.)]|-|\*)\s+\S", l)]
        if len(ls) < regla["min_lineas"]: return False, f"faltan partes: {len(ls)} de {regla['min_lineas']} líneas numeradas"
        if regla.get("max_lineas") and len(ls) > regla["max_lineas"]: return False, f"demasiadas partes ({len(ls)})"
    for p in regla.get("all", []):
        if not _re(p, r): return False, f"falta: {p}"
    if regla.get("any") and not any(_re(p, r) for p in regla["any"]): return False, "falta el concepto pedido: " + " | ".join(regla["any"][:4])
    k = regla.get("any_min")
    if k and sum(_re(p, r) for p in regla.get("any_set", [])) < k: return False, f"menciona menos de {k} elementos clave"
    for p in regla.get("none", []):
        if _re(p, r): return False, f"incluye algo que no va: {p}"
    return True, "OK"
