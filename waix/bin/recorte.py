"""cortes 10/11 (pedido del usuario): resumir tracebacks y textos largos SIN perder el final.
- resumir(tb, n): quita las líneas de ~~~^^^, conserva SIEMPRE la última línea no vacía (tipo de
  excepción + mensaje) y la línea 'File ..., line N' más interna del script del usuario (con su código).
- medio(s, n): si hay que recortar, recorta el MEDIO (principio + […] + final), nunca el final."""
import re
MARCA = " […] "
_SUB = re.compile(r"^[\s~^\-]+$")
_FILE = re.compile(r'^\s*File "([^"]+)", line \d+')
_LIB = ("/usr/lib/", "/lib/python", "site-packages", "<frozen", "/files/usr/")

def medio(s, n=300):
    s = "" if s is None else str(s)
    if n <= 0 or len(s) <= n: return s
    if n <= len(MARCA) + 20: return s[-n:]
    a = (n - len(MARCA)) // 3; b = n - len(MARCA) - a  # más final que principio: el final trae el error
    return s[:a] + MARCA + s[-b:]

_HOME = "/data/data/com.termux/files/home/"
def _lineas(tb):
    return [l.rstrip() for l in str(tb or "").replace(_HOME, "~/").replace("\\n", "\n").replace(" | ", "\n").splitlines() if l.strip() and not _SUB.match(l)]

def resumir(tb, n=300, sep=" | "):
    """Resumen corto de un error. Si no parece traceback, devuelve medio(texto)."""
    lin = _lineas(tb)
    if not lin: return ""
    if not any(_FILE.match(l) for l in lin) and "Traceback" not in str(tb): return medio(sep.join(lin), n)
    exc = lin[-1].strip()
    fi = [i for i, l in enumerate(lin) if _FILE.match(l)]
    us = [i for i in fi if not any(x in _FILE.match(lin[i]).group(1) for x in _LIB)] or fi
    us = [i for i in us if "/work/" in _FILE.match(lin[i]).group(1) or "<string>" in lin[i]] or us  # el script de Waix antes que un módulo
    keep = []
    if us:
        i = us[-1]; keep.append(lin[i].strip())  # File ... más interno del script del usuario
        if i + 1 < len(lin) and not _FILE.match(lin[i + 1]) and lin[i + 1].strip() != exc: keep.append(lin[i + 1].strip())  # su línea de código
    if fi and fi[-1] != (us[-1] if us else None):  # dónde explotó de verdad (si es otro archivo, ej. un módulo)
        j = fi[-1]; keep.append(lin[j].strip())
        if j + 1 < len(lin) and not _FILE.match(lin[j + 1]) and lin[j + 1].strip() != exc: keep.append(lin[j + 1].strip())
    keep.append(exc)
    out = sep.join(keep)
    if len(out) <= n: return out
    cab = sep.join(keep[:-1]); cupo = n - len(exc) - len(sep)  # la excepción entra entera; si no alcanza, recorto su medio
    if cupo < 40: return medio(exc, n)
    return medio(cab, cupo) + sep + exc
