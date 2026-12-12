# Etapa 2 — GEOMETRÍA (Waix, 10/11/2026). Figuras como listas de puntos; se dibujan SOLO EN CONTORNO (sin relleno).
# Una figura: {"tipo": "circulo", "pts": [(x, y), ...], "cerrada": True}. Las transformaciones devuelven figuras nuevas.
import math
import numpy as np
import trazos as T

def _fig(tipo, pts, cerrada=True, **extra): return {"tipo": tipo, "pts": [(float(x), float(y)) for x, y in pts], "cerrada": cerrada, **extra}

# ---------- figuras ----------
def punto(x, y): return _fig("punto", [(x, y)], False)
def segmento(a, b): return _fig("linea", [a, b], False)
def elipse(cx, cy, rx, ry, rot=0, n=None):
    n = n or max(24, int(2 * math.pi * max(rx, ry) / 2)); a = math.radians(rot)
    pts = [(cx + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a), cy + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a))
           for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return _fig("circulo" if rx == ry else "elipse", pts, c=(cx, cy), r=(rx, ry))
def circulo(cx, cy, r): return elipse(cx, cy, r, r)
def arco(cx, cy, r, ang_ini, ang_fin, n=40):
    return _fig("arco", [(cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))) for t in np.linspace(ang_ini, ang_fin, n)], False)
def poligono(pts, tipo="poligono"): return _fig(tipo, pts)
def poligono_regular(cx, cy, r, lados, rot=-90):
    return _fig({3: "triangulo", 4: "cuadrado"}.get(lados, "poligono"), [(cx + r * math.cos(math.radians(rot + 360 * i / lados)), cy + r * math.sin(math.radians(rot + 360 * i / lados))) for i in range(lados)])
def triangulo(a, b, c): return _fig("triangulo", [a, b, c])
def rectangulo(x, y, ancho, alto): return _fig("cuadrado" if ancho == alto else "rectangulo", [(x, y), (x + ancho, y), (x + ancho, y + alto), (x, y + alto)])
def cuadrado(x, y, lado): return rectangulo(x, y, lado, lado)
def angulo(vertice, ang1, ang2, largo=60):
    """Ángulo: dos rayos desde el vértice + arco que marca la abertura (abierto)."""
    v = vertice; p = lambda a, l: (v[0] + l * math.cos(math.radians(a)), v[1] - l * math.sin(math.radians(a)))
    return _fig("angulo", [p(ang1, largo), v, p(ang2, largo)], False, abertura=abs(ang2 - ang1), arco=[p(a, largo * 0.3) for a in np.linspace(ang1, ang2, 16)])

# ---------- transformaciones ----------
def centro(f): P = np.array(f["pts"]); return tuple(P.mean(0))
def _map(f, fn): g = dict(f); g["pts"] = [fn(x, y) for x, y in f["pts"]]; (g.__setitem__("arco", [fn(x, y) for x, y in f["arco"]]) if "arco" in f else None); return g
def trasladar(f, dx, dy): return _map(f, lambda x, y: (x + dx, y + dy))
def escalar(f, sx, sy=None, c=None):
    sy = sx if sy is None else sy; c = c or centro(f); return _map(f, lambda x, y: (c[0] + (x - c[0]) * sx, c[1] + (y - c[1]) * sy))
def rotar(f, grados, c=None):
    c = c or centro(f); a = math.radians(grados); co, si = math.cos(a), math.sin(a)
    return _map(f, lambda x, y: (c[0] + (x - c[0]) * co - (y - c[1]) * si, c[1] + (x - c[0]) * si + (y - c[1]) * co))
def espejo(f, eje_x=None):
    """Espejo horizontal respecto de la vertical x = eje_x (por defecto, el centro de la figura)."""
    e = centro(f)[0] if eje_x is None else eje_x; return _map(f, lambda x, y: (2 * e - x, y))
def proporcion(f, ancho_sobre_alto):
    """Cambia la proporción manteniendo el alto."""
    P = np.array(f["pts"]); w, h = np.ptp(P[:, 0]) or 1, np.ptp(P[:, 1]) or 1
    return escalar(f, ancho_sobre_alto * h / w, 1)

# ---------- dibujo (solo contorno) ----------
def dibujar(img, f, grosor=3):
    """Dibuja SOLO EL CONTORNO de la figura (nunca rellena)."""
    if f["tipo"] == "punto": return T.polilinea(img, f["pts"], max(grosor, 3))
    T.polilinea(img, f["pts"] + ([f["pts"][0]] if f["cerrada"] else []), grosor)
    if "arco" in f: T.polilinea(img, f["arco"], max(1, grosor - 1))
    return img

def mascara_llena(figs, alto, ancho):
    """Región ocupada por las figuras cerradas (se usa para calcular uniones, no para dibujar relleno)."""
    from PIL import Image, ImageDraw
    im = Image.new("L", (ancho, alto), 0); d = ImageDraw.Draw(im)
    for f in figs:
        if f["cerrada"] and len(f["pts"]) >= 3: d.polygon(f["pts"], fill=255)
    return np.asarray(im) > 0

def union_contorno(img, figs, grosor=4):
    """UNIÓN / SUPERPOSICIÓN: traza solo el borde exterior de la unión de figuras (sin las líneas que quedan adentro)."""
    import medidor as M
    U = M.region(mascara_llena(figs, *img.shape))  # se tapan los huecos que quedan entre piezas: solo cuenta el borde EXTERIOR
    borde = U & ~M.erosionar(U, grosor)
    img[borde] = 0; return img

def svg(figs, ancho=200, alto=200, grosor=3):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}"><rect width="{ancho}" height="{alto}" fill="white"/>'
            + "".join(T.svg_polilinea(f["pts"], grosor, f["cerrada"]) for f in figs) + "</svg>")

# ---------- reconocer (desde píxeles) ----------
def _casco(P):
    P = sorted(set(map(tuple, P)))
    if len(P) < 3: return P
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def _dp(P, eps):
    """Douglas-Peucker sobre una polilínea abierta."""
    if len(P) < 3: return P
    a, b = P[0], P[-1]; ab = b - a; L = np.hypot(*ab) or 1e-9
    d = np.abs(ab[0] * (P[:, 1] - a[1]) - ab[1] * (P[:, 0] - a[0])) / L; i = int(np.argmax(d))
    if d[i] <= eps: return np.array([a, b])
    return np.vstack([_dp(P[:i + 1], eps)[:-1], _dp(P[i:], eps)])

def _densificar(H, n=240):
    H = np.array(H, float); C = np.vstack([H, H[:1]]); seg = np.hypot(*np.diff(C, axis=0).T); s = np.concatenate([[0], np.cumsum(seg)])
    u = np.linspace(0, s[-1], n, endpoint=False); return np.stack([np.interp(u, s, C[:, 0]), np.interp(u, s, C[:, 1])], 1)

def vertices(H, frac=0.03):
    """Esquinas del casco convexo simplificado (Douglas-Peucker, tolerancia = frac × perímetro; esquinas de giro < 25° no cuentan)."""
    D = _densificar(H); per = np.sum(np.hypot(*np.diff(np.vstack([D, D[:1]]), axis=0).T)); eps = frac * per
    i = int(np.argmax(np.hypot(*(D - D.mean(0)).T))); D = np.roll(D, -i, 0); j = int(np.argmax(np.hypot(*(D - D[0]).T)))
    S = np.vstack([_dp(D[:j + 1], eps)[:-1], _dp(np.vstack([D[j:], D[:1]]), eps)[:-1]])
    out = []
    for k in range(len(S)):
        p, q, r = S[k - 1], S[k], S[(k + 1) % len(S)]; v1, v2 = q - p, r - q
        if abs(math.degrees(math.atan2(v1[0] * v2[1] - v1[1] * v2[0], v1 @ v2))) >= 25: out.append(q)
    return np.array(out)

def _ajuste_elipse(xs, ys, H):
    """Elipse por momentos; devuelve la dispersión del radio normalizado de los puntos del casco (≈0 si es elipse) y la razón de ejes."""
    P = np.stack([xs, ys], 1).astype(float); c = P.mean(0); ev, V = np.linalg.eigh(np.cov(P.T)); ax = 2 * np.sqrt(np.maximum(ev, 1e-9))
    Q = (np.array(H, float) - c) @ V; rho = np.hypot(Q[:, 0] / ax[0], Q[:, 1] / ax[1])
    return float(rho.max() - rho.min()), float(ax[1] / ax[0])

def reconocer(m):
    """Reconoce la figura de un contorno: circulo, elipse, triangulo, cuadrado, rectangulo, poligono o abierta."""
    import medidor as M
    m = M.mascara(m)
    if not M.es_cerrado(m): return "abierta"
    R = M.region(m); ys, xs = np.nonzero(R)
    B = R & ~M.erosionar(R, 1); by, bx = np.nonzero(B); H = _casco(np.stack([bx, by], 1).tolist())
    disp, ratio = _ajuste_elipse(xs, ys, _densificar(H))
    if disp < 0.12: return "circulo" if ratio < 1.12 else "elipse"
    V = vertices(H); k = len(V)
    if k == 3: return "triangulo"
    if k == 4:
        lados = np.hypot(*(V - np.roll(V, -1, 0)).T); l = sorted([(lados[0] + lados[2]) / 2, (lados[1] + lados[3]) / 2])
        return "cuadrado" if l[1] / max(l[0], 1) < 1.12 else "rectangulo"
    return "poligono"

def verificar_circulo(m, cx, cy, r, tol=2.0):
    """Verifica por píxeles un círculo de radio r en (cx, cy): la tinta está a distancia r (±tol), cubre los 360° y el centro está vacío."""
    import medidor as M
    m = M.mascara(m); ys, xs = np.nonzero(m)
    if len(xs) == 0: return False, "sin tinta"
    d = np.hypot(xs - cx, ys - cy); ang = (np.degrees(np.arctan2(ys - cy, xs - cx)) // 10).astype(int) % 36
    med = float(np.median(d)); cubre = len(set(ang.tolist())); lejos = float((np.abs(d - r) > tol + M.grosor(m) / 2).mean())
    ok = abs(med - r) <= tol and cubre == 36 and lejos < 0.02
    return ok, f"radio_medido={med:.1f} cobertura={cubre * 10}° fuera_de_banda={lejos:.3f}"
