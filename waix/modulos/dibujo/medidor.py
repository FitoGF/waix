# Medidor de dibujos (Waix, 10/11/2026): mide sobre los PÍXELES reales, no sobre el código que los dibujó.
import math
import numpy as np
from PIL import Image

def cargar(ruta, umbral=128):
    """Devuelve la máscara de tinta (True = tinta) de un PNG/JPG."""
    return np.asarray(Image.open(ruta).convert("L")) < umbral

def mascara(img, umbral=128):
    return img < umbral if img.dtype != bool else img

def _corridas_filas(m):
    """Largo de la corrida horizontal de tinta a la que pertenece cada píxel (vectorizado)."""
    m = np.asarray(m, bool); h, w = m.shape
    z = np.zeros((h, 1), bool); p = np.concatenate([z, m, z], 1).ravel()
    ini = p & ~np.roll(p, 1); idx = np.cumsum(ini) * p
    lar = np.bincount(idx, minlength=int(idx.max()) + 1).astype(np.float32); lar[0] = 0
    return lar[idx].reshape(h, w + 2)[:, 1:-1]

def _sesgar(m, signo):
    """Corre cada fila y lugares (signo=+1) o -y (signo=-1): las diagonales quedan como columnas."""
    h, w = m.shape; S = np.zeros((h, w + h), m.dtype)
    for y in range(h):
        o = y if signo > 0 else h - 1 - y; S[y, o:o + w] = m[y]
    return S

def _desesgar(S, h, w, signo):
    out = np.zeros((h, w), S.dtype)
    for y in range(h):
        o = y if signo > 0 else h - 1 - y; out[y] = S[y, o:o + w]
    return out

def mapa_grosor(m):
    """Grosor local en cada píxel de tinta = la menor corrida en 4 direcciones (horizontal, vertical y 2 diagonales ×1,414)."""
    m = mascara(m); h, w = m.shape
    hor = _corridas_filas(m); ver = _corridas_filas(m.T).T
    d1 = _desesgar(_corridas_filas(_sesgar(m, 1).T).T, h, w, 1) * math.sqrt(2)
    d2 = _desesgar(_corridas_filas(_sesgar(m, -1).T).T, h, w, -1) * math.sqrt(2)
    g = np.minimum(np.minimum(hor, ver), np.minimum(d1, d2)); g[~m] = 0
    return g

def grosor(m):
    """Grosor típico del trazo en px: promedio del grosor local de cada píxel de tinta (error ≤ 0,5 px en rectas a cualquier ángulo)."""
    g = mapa_grosor(m); v = g[g > 0]
    if len(v) == 0: return 0.0
    return float(np.mean(v))

def grosor_en(m, x, y, radio=2):
    """Grosor local cerca del punto (x, y)."""
    g = mapa_grosor(m); y0, x0 = int(y), int(x); v = g[max(0, y0 - radio):y0 + radio + 1, max(0, x0 - radio):x0 + radio + 1]
    return float(v.max()) if v.size else 0.0

def clase(g):
    from trazos import FINO_MAX
    return "fino" if g <= FINO_MAX else ("grueso" if g >= FINO_MAX + 2 else "medio")

def _relleno(lib, semillas):
    """Relleno por inundación 4-conexo con numpy (dilatación restringida hasta que no cambia).
    lib = True donde se puede pasar; sin semillas, se parte de todo el borde de la imagen."""
    lib = np.asarray(lib, bool); r = np.zeros_like(lib)
    if semillas:
        for (y, x) in semillas: r[y, x] = lib[y, x]
    else:
        r[0, :] = lib[0, :]; r[-1, :] = lib[-1, :]; r[:, 0] = lib[:, 0]; r[:, -1] = lib[:, -1]
    n0 = -1
    while True:
        for _ in range(16):
            d = r.copy(); d[1:] |= r[:-1]; d[:-1] |= r[1:]; d[:, 1:] |= r[:, :-1]; d[:, :-1] |= r[:, 1:]; r = d & lib
        n = int(r.sum())
        if n == n0: return r
        n0 = n

def componentes(m, valor=True):
    """Etiqueta componentes de tinta 8-conexas (las que se tocan en diagonal cuentan como una). Devuelve (etiquetas, n).
    Propagación del máximo con numpy hasta que no cambia."""
    m = mascara(m) if valor else ~mascara(m); h, w = m.shape
    lab = np.where(m, np.arange(1, h * w + 1, dtype=np.int64).reshape(h, w), 0)
    prev = None
    while True:
        for _ in range(16):
            p = np.pad(lab, 1); v = lab.copy()
            for dy in (0, 1, 2):
                for dx in (0, 1, 2):
                    if dy == 1 and dx == 1: continue
                    v = np.maximum(v, p[dy:dy + h, dx:dx + w])
            lab = np.where(m, v, 0)
        if prev is not None and np.array_equal(lab, prev): break
        prev = lab.copy()
    u, inv = np.unique(lab, return_inverse=True); inv = inv.reshape(h, w)
    if u[0] == 0: return inv.astype(np.int32), len(u) - 1
    return (inv + 1).astype(np.int32), len(u)

def n_tramos(m):
    """Cantidad de tramos de tinta separados (1 = trazo continuo; >1 = cortado)."""
    return componentes(m)[1]

def fondo_exterior(m):
    """Papel conectado con el borde de la imagen (4-conexo)."""
    return _relleno(~mascara(m), [])

def huecos(m):
    """Papel encerrado por la tinta (no llega al borde). Si hay, el trazo es un CONTORNO CERRADO."""
    m = mascara(m); return ~m & ~fondo_exterior(m)

def es_cerrado(m, minimo=20):
    return int(huecos(m).sum()) >= minimo

def region(m):
    """Tinta + todo lo que encierra (la figura 'llena' que define el contorno)."""
    return ~fondo_exterior(m)

def erosionar(r, k):
    """Erosión (fuera de la imagen cuenta como vacío, así una figura que toca el borde igual queda con contorno)."""
    r = np.pad(r, 1, constant_values=False)
    for i in range(int(k)):
        s = r.copy(); s[1:] &= r[:-1]; s[:-1] &= r[1:]; s[:, 1:] &= r[:, :-1]; s[:, :-1] &= r[:, 1:]
        if i % 2: s[1:, 1:] &= r[:-1, :-1]; s[:-1, :-1] &= r[1:, 1:]; s[1:, :-1] &= r[:-1, 1:]; s[:-1, 1:] &= r[1:, :-1]
        r = s
    return r[1:-1, 1:-1]

def dilatar(r, k):
    r = np.pad(r, int(k) + 1, constant_values=False); p = int(k) + 1
    return ~_erosionar_crudo(~r, k)[p:-p, p:-p]

def _erosionar_crudo(r, k):
    r = r.copy()
    for i in range(int(k)):
        s = r.copy(); s[1:] &= r[:-1]; s[:-1] &= r[1:]; s[:, 1:] &= r[:, :-1]; s[:, :-1] &= r[:, 1:]
        if i % 2: s[1:, 1:] &= r[:-1, :-1]; s[:-1, :-1] &= r[1:, 1:]; s[1:, :-1] &= r[:-1, 1:]; s[:-1, 1:] &= r[1:, :-1]
        r = s
    return r

def interior_vacio(m, margen=None):
    """True si dentro del contorno no hay relleno: el interior (región erosionada más allá del trazo) es papel en un 99 %."""
    m = mascara(m); g = grosor(m); k = int(math.ceil(margen if margen is not None else g + 2))
    inner = erosionar(region(m), k)
    if inner.sum() == 0: return False, 0.0
    tinta = float(m[inner].mean()); return tinta < 0.01, tinta

def lineas_internas(m):
    """Fracción de tinta que NO toca el fondo exterior (líneas internas / detalles dentro del contorno)."""
    m = mascara(m); ext = fondo_exterior(m); borde = dilatar(ext, 1) & m
    lab, n = componentes(m); toca = set(np.unique(lab[borde])) - {0}
    internas = m & ~np.isin(lab, list(toca)) if toca else m
    return float(internas.sum()) / max(1, int(m.sum()))

def tinta_lejos_del_borde(m):
    """Fracción de tinta a más de (grosor+2) px del papel exterior: debería ser ~0 en un contorno de silueta sin líneas internas."""
    m = mascara(m); g = grosor(m); cerca = dilatar(fondo_exterior(m), int(math.ceil(g)) + 2)
    return float((m & ~cerca).sum()) / max(1, int(m.sum()))
