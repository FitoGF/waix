import sys
sys.path.insert(0, "/home/waix/waix/modulos")
from diccionario_etimologico import ruta_definicion

def _es_pregunta_plural(pregunta: str) -> bool:
    q = pregunta.lower().strip()
    return q.startswith("qué son las ") or q.startswith("qué son los ") or q.startswith("que son las ") or q.startswith("que son los ")

def _extraer_palabra_plural(pregunta: str) -> str:
    q = pregunta.lower().strip()
    for prefijo in ("qué son las ", "qué son los ", "que son las ", "que son los "):
        if q.startswith(prefijo):
            resto = q[len(prefijo):].rstrip("?¡!.")
            return resto.split()[0]
    return ""

def _a_singular(palabra: str) -> str:
    if palabra.endswith("es"):
        return palabra[:-2]
    if palabra.endswith("s"):
        return palabra[:-1]
    return palabra

def explicar(pregunta: str) -> str:
    if not _es_pregunta_plural(pregunta):
        return "No es una pregunta de plural reconocida."
    plural = _extraer_palabra_plural(pregunta)
    if not plural:
        return "No se pudo extraer la palabra."
    lema = _a_singular(plural)
    definicion = ruta_definicion(lema)
    if not definicion:
        return f"No se encontró la raíz «{lema}» en el diccionario etimológico."
    return f"«{plural}» es una forma plural de «{lema}»: {definicion}"
