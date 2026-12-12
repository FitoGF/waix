import re

BUILD_RE = re.compile(
    r"implement|program|investig|agreg|cre[aá]|hac[eé]|constru|instal|arregl|modific|autoprogram|script|herramienta|funci[oó]n|ejecut|pendient|tarea|segu[ií]|termin|repar|averigu|revis|monitor",
    re.I
)

def es_tarea(texto: str) -> bool:
    if not texto:
        return False
    if texto.strip().endswith('?'):
        return False
    return bool(BUILD_RE.search(texto))
