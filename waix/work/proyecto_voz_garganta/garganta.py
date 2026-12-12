"""Modelo de garganta sintética con diccionario fonético por idioma."""
import os, json, re

def _fonetica(idioma="es"):
    p = os.path.expanduser("~/.waix/fonetica/%s.json" % (idioma or "es"))
    if not os.path.isfile(p):
        p = os.path.expanduser("~/.waix/fonetica/es.json")
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return {}

def nombres_especiales(texto, idioma="es"):
    d = _fonetica(idioma).get("nombres_especiales") or {}
    out = str(texto or "")
    # reemplazos largos primero
    for k in sorted(d.keys(), key=len, reverse=True):
        out = re.sub(re.escape(k), str(d[k]), out, flags=re.I)
    return out

def fonema_a_params(fonema: str, idioma: str = "es") -> dict:
    f = (fonema or "").strip().lower()
    base = {"pulmones": 0.5, "cuerdas": 0.5, "lengua": 0.5, "labios": 0.5}
    d = _fonetica(idioma)
    for bucket in ("vocales", "consonantes"):
        ent = (d.get(bucket) or {}).get(f)
        if isinstance(ent, dict) and any(k in ent for k in ("pulmones","cuerdas","lengua","labios")):
            p = dict(base)
            for k in ("pulmones", "cuerdas", "lengua", "labios"):
                if k in ent:
                    p[k] = float(ent[k])
            p["fonema"] = f or "?"
            if "ipa" in ent:
                p["ipa"] = ent["ipa"]
            return p
    tabla = {
        "a": {"lengua": 0.3, "labios": 0.6, "cuerdas": 0.7},
        "e": {"lengua": 0.45, "labios": 0.5, "cuerdas": 0.7},
        "i": {"lengua": 0.7, "labios": 0.35, "cuerdas": 0.75},
        "o": {"lengua": 0.35, "labios": 0.75, "cuerdas": 0.65},
        "u": {"lengua": 0.4, "labios": 0.85, "cuerdas": 0.65},
        "m": {"labios": 0.9, "cuerdas": 0.6, "pulmones": 0.4},
        "s": {"lengua": 0.8, "cuerdas": 0.1, "pulmones": 0.55},
    }
    p = dict(base)
    p.update(tabla.get(f, {}))
    p["fonema"] = f or "?"
    return p

def texto_a_fonemas(texto: str, idioma: str = "es"):
    """Tokeniza digrafos conocidos del idioma + letras."""
    t = nombres_especiales(texto, idioma).lower()
    digrafos = {
        "es": ["ch","ll","rr","qu","gu"],
        "en": ["ch","sh","th","ng","ph"],
        "pt-BR": ["ch","lh","nh","rr","qu","gu"],
        "it": ["ch","gh","gl","gn","sc"],
        "fr": ["ch","gn","ou","an","on","eu"],
    }.get(idioma, ["ch","ll","rr"])
    digrafos = sorted(digrafos, key=len, reverse=True)
    out=[]; i=0
    while i < len(t):
        if not t[i].isalpha() and t[i] not in "ãõçéèàùâêîôûäëïöüñ":
            i += 1
            continue
        hit=None
        for d in digrafos:
            if t.startswith(d, i):
                hit=d; break
        if hit:
            out.append(hit); i += len(hit)
        else:
            out.append(t[i]); i += 1
    return out
