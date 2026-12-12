# Etapa 1 — TRAZOS (Waix, 10/11/2026). Dibujo propio con numpy (sin difusión, sin internet).
# Lienzo: array uint8 (255 = papel, 0 = tinta). Coordenadas en píxeles, (x, y), y hacia abajo.
# Cada trazo es una polilínea con un grosor por punto: así se hace línea fina/gruesa, presión variable y puntas afinadas.
import math
import numpy as np
from PIL import Image

FINO_MAX = 3  # hasta 3 px es trazo fino; desde 5 px, grueso (4 px queda en "medio")

def lienzo(ancho=200, alto=200):
    return np.full((alto, ancho), 255, np.uint8)

def guardar(img, ruta):
    Image.fromarray(img).save(ruta); return ruta

def _segmento(img, a, b, ra, rb):
    """Pinta los píxeles cuya distancia al segmento a-b es menor que el radio (interpolado de ra a rb)."""
    h, w = img.shape; rm = max(ra, rb)
    x0, x1 = int(max(0, math.floor(min(a[0], b[0]) - rm - 1))), int(min(w, math.ceil(max(a[0], b[0]) + rm + 2)))
    y0, y1 = int(max(0, math.floor(min(a[1], b[1]) - rm - 1))), int(min(h, math.ceil(max(a[1], b[1]) + rm + 2)))
    if x0 >= x1 or y0 >= y1: return
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)   # centro de píxel = coordenada entera
    dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy
    t = np.zeros_like(xs) if L2 == 0 else np.clip(((xs - a[0]) * dx + (ys - a[1]) * dy) / L2, 0, 1)
    d = np.hypot(xs - (a[0] + t * dx), ys - (a[1] + t * dy)); r = ra + (rb - ra) * t
    img[y0:y1, x0:x1][d <= r] = 0

def polilinea(img, pts, grosor):
    """grosor: número (constante) o lista con un grosor por punto (presión). Grosor = diámetro en px."""
    g = [grosor] * len(pts) if np.isscalar(grosor) else list(grosor)
    if np.isscalar(grosor) and float(grosor).is_integer() and int(grosor) % 2 == 0:
        pts = [(x + 0.5, y + 0.5) for x, y in pts]  # grosor par: el centro va entre píxeles, así ocupa exactamente N filas
    if len(pts) == 1: _segmento(img, pts[0], pts[0], g[0] / 2, g[0] / 2)
    for i in range(len(pts) - 1): _segmento(img, pts[i], pts[i + 1], g[i] / 2, g[i + 1] / 2)
    return img

def linea(img, a, b, grosor=2):
    return polilinea(img, [a, b], grosor)

def bezier_puntos(p0, p1, p2, p3=None, n=60):
    """Curva de Bézier cuadrática (3 puntos) o cúbica (4 puntos)."""
    t = np.linspace(0, 1, n)[:, None]; P = [np.array(p, float) for p in (p0, p1, p2) + ((p3,) if p3 is not None else ())]
    if len(P) == 3: c = (1 - t) ** 2 * P[0] + 2 * (1 - t) * t * P[1] + t ** 2 * P[2]
    else: c = (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]
    return [tuple(q) for q in c]

def curva(img, puntos_control, grosor=3):
    return polilinea(img, bezier_puntos(*puntos_control), grosor)

def presion(n, g_ini, g_max, g_fin):
    """Perfil de presión: el grosor crece de g_ini a g_max (en la mitad) y decrece a g_fin."""
    t = np.linspace(0, 1, n); return list(np.where(t < 0.5, g_ini + (g_max - g_ini) * np.sin(t * math.pi), g_fin + (g_max - g_fin) * np.sin(t * math.pi)))

def trazo_presion(img, pts, g_ini=1, g_max=8, g_fin=1):
    """Trazo con presión variable; con g_ini y g_fin chicos quedan PUNTAS AFINADAS."""
    return polilinea(img, pts, presion(len(pts), g_ini, g_max, g_fin))

def _remuestrear(pts, paso=1.0):
    P = np.array(pts, float); seg = np.hypot(*np.diff(P, axis=0).T); s = np.concatenate([[0], np.cumsum(seg)])
    u = np.arange(0, s[-1] + 1e-9, paso); return np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1), u

def trazo_cortado(img, pts, grosor=3, largo=10, hueco=6):
    """Trazo CORTADO (discontinuo): tramos de 'largo' px separados por 'hueco' px. El continuo es polilinea()."""
    Q, u = _remuestrear(pts)
    on = (u % (largo + hueco)) < largo; i = 0
    while i < len(Q):
        if on[i]:
            j = i
            while j + 1 < len(Q) and on[j + 1]: j += 1
            polilinea(img, [tuple(q) for q in Q[i:j + 1]], grosor); i = j + 1
        else: i += 1
    return img

def contorno(img, pts, grosor=4):
    """CONTORNO: trazo cerrado (el último punto se une con el primero). La línea interna es un trazo abierto adentro."""
    return polilinea(img, list(pts) + [pts[0]], grosor)

def svg_polilinea(pts, grosor, cerrado=False):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if cerrado else "")
    g = grosor if np.isscalar(grosor) else float(np.mean(grosor))
    return f'<path d="{d}" fill="none" stroke="black" stroke-width="{g:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
