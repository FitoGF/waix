# Bases 3D (Waix, 11/11/2026). Herramientas chicas para las 7 etapas de «bases_3d»; todo con numpy y Pillow, sin internet ni GPU.
# Convención: cámara en el origen mirando hacia +z; x a la derecha, y hacia ARRIBA. En la imagen, v crece hacia abajo.
# Memoria modular: lienzos chicos (160×160 en gris, uint8) y un cuadro por vez; nada queda en RAM entre ejercicios.
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dibujo"))
import trazos as _T  # reusa la etapa 1 de dibujo: líneas con grosor

def lienzo(ancho=160, alto=160, fondo=255):
    return np.full((alto, ancho), fondo, np.uint8)

def guardar(img, ruta):
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(ruta); return ruta

def cargar(ruta):
    return np.asarray(Image.open(ruta).convert("L"))

def linea(img, a, b, grosor=2):
    """Línea negra de a=(x, y) a b=(x, y) en píxeles."""
    return _T.linea(img, (float(a[0]), float(a[1])), (float(b[0]), float(b[1])), grosor)

# ---------- etapa 1: puntos, rotaciones y primitivas ----------
def rot_x(grados):
    a = math.radians(grados); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)
def rot_y(grados):
    a = math.radians(grados); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)
def rot_z(grados):
    a = math.radians(grados); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)

def transformar(pts, R=None, t=(0, 0, 0)):
    """Rota (matriz R 3×3) y después traslada (t) una lista de puntos N×3."""
    P = np.asarray(pts, float)
    if R is not None: P = P @ np.asarray(R, float).T
    return P + np.asarray(t, float)

def cubo(lado=2.0):
    """Cubo centrado en el origen: (vertices 8×3, aristas [(i, j)] x12, caras [(i, j, k)] x12 triángulos)."""
    h = lado / 2; V = np.array([[x, y, z] for x in (-h, h) for y in (-h, h) for z in (-h, h)], float)
    A = [(i, j) for i in range(8) for j in range(i + 1, 8) if np.sum(np.abs(V[i] - V[j]) > 1e-9) == 1]
    C = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return V, A, C

# ---------- etapas 2 y 3: rayos (un rayo por píxel) ----------
def normalizar(v):
    v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.where(n == 0, 1, n)

def rayos(ancho=160, alto=160, f=100.0, c=(80, 80)):
    """Dirección normalizada (alto×ancho×3) del rayo que sale de la cámara por cada píxel (u, v)."""
    v, u = np.mgrid[0:alto, 0:ancho].astype(float)
    return normalizar(np.stack([(u - c[0]) / f, -(v - c[1]) / f, np.ones_like(u)], -1))

def choque_esfera(o, d, centro, r):
    """Distancia t (>0) donde el rayo o + t·d toca la esfera; np.inf si no la toca. o: (3,) o (...,3); d: (...,3) normalizado."""
    oc = np.asarray(o, float) - np.asarray(centro, float); b = np.sum(oc * d, -1); cc = np.sum(oc * oc, -1) - r * r
    disc = b * b - cc; s = np.sqrt(np.maximum(disc, 0)); t1, t2 = -b - s, -b + s
    t = np.where(t1 > 1e-6, t1, np.where(t2 > 1e-6, t2, np.inf)); return np.where(disc >= 0, t, np.inf)

def choque_plano_y(o, d, y0):
    """Distancia t (>0) al plano horizontal y = y0 (el piso); np.inf si el rayo no baja hacia él."""
    oy = np.asarray(o, float)[..., 1]; dy = d[..., 1]
    with np.errstate(divide="ignore", invalid="ignore"): t = (y0 - oy) / dy
    return np.where((dy != 0) & (t > 1e-6), t, np.inf)

# ---------- etapa 3: texturas ----------
def damero(tam=256, celdas=8, claro=230, oscuro=40):
    """Textura de ajedrez tam×tam (uint8) con celdas×celdas casillas."""
    i = (np.arange(tam) * celdas // tam); return np.where((i[:, None] + i[None, :]) % 2 == 0, claro, oscuro).astype(np.uint8)

def muestrear(tex, u, v):
    """Lee la textura en coordenadas u, v entre 0 y 1 (vecino más cercano). u → columnas, v → filas."""
    h, w = tex.shape[:2]
    x = np.clip((np.asarray(u) * w).astype(int), 0, w - 1); y = np.clip((np.asarray(v) * h).astype(int), 0, h - 1); return tex[y, x]

# ---------- etapa 4: anatomía ----------
ARTICULACIONES = ["cabeza", "menton", "hombro_izq", "hombro_der", "codo_izq", "codo_der", "muneca_izq", "muneca_der",
                  "cadera_izq", "cadera_der", "rodilla_izq", "rodilla_der", "tobillo_izq", "tobillo_der"]
HUESOS = [("cabeza", "menton"), ("hombro_izq", "hombro_der"), ("hombro_izq", "codo_izq"), ("codo_izq", "muneca_izq"),
          ("hombro_der", "codo_der"), ("codo_der", "muneca_der"), ("cadera_izq", "cadera_der"), ("cadera_izq", "rodilla_izq"),
          ("rodilla_izq", "tobillo_izq"), ("cadera_der", "rodilla_der"), ("rodilla_der", "tobillo_der")]

def rss_mb():
    """RAM máxima usada por este proceso, en MB (para respetar la memoria modular)."""
    try:
        import resource; return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    except Exception: return 0.0
