"""Detector de repetición: hacer lo mismo no trae resultados distintos."""
import re, json, hashlib

AVISO = "SISTEMA: Ya intentaste esto y falló (mismo intento, mismo resultado). Hacer lo mismo no trae resultados distintos: prueba algo DISTINTO (otra estrategia, herramienta, parámetros) o avisa que necesitas ayuda."

def _norm(l): return re.sub(r"\s+", " ", l.strip().lower())

# 16/11 21h (grok-bot, autonomía): bucles DENTRO de una línea sin separadores («FitoGFitoGFitoG…»),
# que degenerada/cortar no veían (el modelo local los dio en la retención). Solo prosa, nunca código.
_RUN = re.compile(r"(.{2,40}?)\1{5,}", re.S)
def _bucle_interno(texto):
    """Devuelve el match del primer trozo (>=2 letras) repetido 6+ veces seguidas, o None."""
    for m in _RUN.finditer(texto or ""):
        if sum(c.isalpha() for c in m.group(1)) >= 2 and len(m.group(0)) >= 30: return m
    return None

def degenerada(texto, umbral=3):
    """True si una línea/frase no trivial se repite >= umbral veces."""
    if not texto: return False
    texto = re.sub(r"```[\s\S]*?```", " ", texto)  # 04/11: el código repite líneas (</div>, }) sin ser bucle
    if not es_codigo(texto) and _bucle_interno(texto): return True  # 16/11 bucle dentro de la línea
    cuenta = {}
    for l in re.split(r"[\n.;]+", texto):
        n = _norm(l)
        if len(n) < 6: continue
        cuenta[n] = cuenta.get(n, 0) + 1
        if cuenta[n] >= umbral: return True
    return False

_COD = re.compile(r"^\s*(def |class |import |from \S+ import|function\b|const |let |var |return\b|if\b|for\b|while\b|else\b|elif\b|try\b|except\b|#!|#include|<[!/A-Za-z]|[}\])]|@|\w+(\.\w+)*\s*(=|\+=|-=|\())|[;{}:,(\[]\s*$")
def es_codigo(texto):
    """cortes 11/11 (OK usuario 07:55): True si la respuesta es código sin ``` (la mayoría de las líneas parecen código)."""
    ls = [l for l in (texto or "").splitlines() if l.strip()]
    return len(ls) >= 3 and sum(bool(_COD.search(l)) for l in ls) >= 0.6 * len(ls)

def cortar(texto, umbral=2):
    """Corta la salida donde una línea no trivial aparece por umbral+1-ésima vez.
    cortes 11/11 (OK usuario 07:55): nunca dentro de un bloque ```...``` ni si la respuesta entera es código
    (el código repite líneas legítimas como `} else {` o `</div>`); los bucles de prosa se siguen cortando."""
    if not texto: return texto
    if "```" not in texto and es_codigo(texto): return texto
    if "```" not in texto:  # 16/11: bucle dentro de una línea -> dejo una sola copia del trozo y corto
        _m = _bucle_interno(texto)
        if _m: texto = texto[:_m.start()] + _m.group(1) + " […salida repetitiva cortada]"
    vistas, out, en_codigo = {}, [], False
    for l in texto.splitlines():
        if l.lstrip().startswith("```"):
            en_codigo = not en_codigo; out.append(l); continue
        if en_codigo:
            out.append(l); continue
        n = _norm(l)
        if len(n) >= 6:
            vistas[n] = vistas.get(n, 0) + 1
            if vistas[n] > umbral:
                out.append("[…salida repetitiva cortada]"); break
        out.append(l)
    return "\n".join(out)

class Vigia:
    """Cuenta (herramienta+args, resultado) iguales. 2ª vez -> 'aviso', 3ª -> 'parar'."""
    def __init__(self): self.c = {}
    def ver(self, t, res):
        k = hashlib.sha1((json.dumps(t, sort_keys=True, ensure_ascii=False) + "\x00" + str(res)[:4000]).encode()).hexdigest()
        self.c[k] = self.c.get(k, 0) + 1
        n = self.c[k]
        return "parar" if n >= 3 else ("aviso" if n == 2 else None)
