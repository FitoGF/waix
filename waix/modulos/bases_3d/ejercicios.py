# Ejercicios y corrector de «bases_3d» (Waix, 11/11/2026). Una etapa = un ejercicio medido (píxeles o números), sin internet.
# Etapa n se desbloquea solo si la n-1 está aprobada (estado en <carpeta>/estado_bases3d.json).
#   python ejercicios.py            → lista de etapas
#   python ejercicios.py etapa N [carpeta]
import importlib.util, json, math, os, re, subprocess, sys, time
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, DIR)
import numpy as np
import b3d as B

RAM_MAX_MB = 200   # memoria modular: el script de Waix no debe pasar de esto (RSS máximo)
TIEMPO_MAX = 15    # segundos por script (el chequeo entero tiene 20 s)
F, C = 100.0, (80, 80)
L2 = B.normalizar((-1.0, 1.0, -1.0))  # luz: arriba a la izquierda y hacia la cámara

# ---------- referencias (lo que el corrector espera) ----------
def _ref_cubo():
    V, A, _ = B.cubo(2.0); P3 = B.transformar(V, B.rot_x(20) @ B.rot_y(30), (0, 0, 5))
    return np.stack([C[0] + F * P3[:, 0] / P3[:, 2], C[1] - F * P3[:, 1] / P3[:, 2]], 1), A

def _ref_luz(piso=True, tex=None):
    D = B.rayos(160, 160, F, C); o = np.zeros(3); cen = np.array([0.0, 0.0, 4.0])
    ts = B.choque_esfera(o, D, cen, 1.0); tp = B.choque_plano_y(o, D, -1.0) if piso else np.full(ts.shape, np.inf)
    img = np.full(ts.shape, 255.0); esf = np.isfinite(ts) & (ts <= tp); pis = np.isfinite(tp) & (tp < ts)
    N = B.normalizar(D * np.where(esf, ts, 0)[..., None] - cen); lam = np.maximum(0, np.sum(N * L2, -1))
    if tex is None: img[esf] = 255 * (0.1 + 0.9 * lam[esf])
    else:
        u = 0.5 + np.arctan2(N[..., 0], -N[..., 2]) / (2 * math.pi); v = 0.5 - np.arcsin(np.clip(N[..., 1], -1, 1)) / math.pi
        img[esf] = B.muestrear(tex, u[esf], v[esf]) * (0.2 + 0.8 * lam[esf])
    sombra = np.zeros(ts.shape, bool)
    if piso:
        Pp = D * np.where(pis, tp, 0)[..., None]; sombra = pis & np.isfinite(B.choque_esfera(Pp, np.broadcast_to(L2, Pp.shape), cen, 1.0))
        img[pis] = 200; img[sombra] = 90
    return img, esf, sombra

# ---------- utilidades ----------
def _png(wd, f):
    p = os.path.join(wd, f)
    if not os.path.isfile(p): raise FileNotFoundError(f"no existe {f} (el script tiene que guardarlo)")
    return B.cargar(p).astype(float)

def _mod(wd, archivo):
    """Importa el script de Waix como módulo (sin ejecutar su bloque if __name__ == '__main__')."""
    sp = importlib.util.spec_from_file_location("waix_" + archivo[:-3], os.path.join(wd, archivo)); m = importlib.util.module_from_spec(sp)
    cwd = os.getcwd(); os.chdir(wd)
    try: sp.loader.exec_module(m)
    finally: os.chdir(cwd)
    return m

def _iou(a, b): u = (a | b).sum(); return float((a & b).sum() / u) if u else 1.0

# ---------- correctores ----------
def _c1(wd):
    src = open(os.path.join(wd, "b1_cubo.py"), errors="ignore").read()
    if not re.search(r"def\s+proyectar\s*\(", src): return False, "falta tu propia función def proyectar(p, f, cx, cy) en b1_cubo.py"
    P, A = _ref_cubo(); j = json.load(open(os.path.join(wd, "b1_cubo.json")))
    Q = np.asarray(j.get("puntos2d"), float)
    if Q.shape != (8, 2): return False, f"b1_cubo.json debe tener 'puntos2d' con 8 pares [x, y]; tiene forma {Q.shape}"
    d = np.sqrt(((P[:, None] - Q[None]) ** 2).sum(-1)); err = d.min(1).max()
    m = _png(wd, "b1_cubo.png") < 128; h, w = m.shape; malos = 0; tot = 0
    for i, k in A:
        for t in np.linspace(0.1, 0.9, 9):
            x, y = P[i] * (1 - t) + P[k] * t; xi, yi = int(round(x)), int(round(y)); tot += 1
            if not (0 <= xi < w and 0 <= yi < h and m[max(0, yi - 1):yi + 2, max(0, xi - 1):xi + 2].any()): malos += 1
    ok = err <= 1.0 and malos <= tot * 0.1
    return ok, f"error máximo de los vértices={err:.2f}px (≤1); puntos de aristas sin tinta={malos}/{tot} (≤10%)"

def _c2(wd):
    ref, esf, som = _ref_luz(True); im = _png(wd, "b2_luz.png")
    if im.shape != ref.shape: return False, f"b2_luz.png debe ser 160×160; es {im.shape[1]}×{im.shape[0]}"
    me = (im < 250) & (np.abs(im - 200) > 3) & (np.abs(im - 90) > 3)  # no es fondo, ni piso, ni sombra
    ie = _iou(me, esf); dif = float(np.abs(im - ref)[esf].mean()); ms = np.abs(im - 90) <= 3; isom = _iou(ms & ~esf, som)
    ys, xs = np.nonzero(esf); cy, cx = ys.mean(), xs.mean(); ul = im[esf & (np.mgrid[0:160, 0:160][0] < cy) & (np.mgrid[0:160, 0:160][1] < cx)].mean()
    lr = im[esf & (np.mgrid[0:160, 0:160][0] > cy) & (np.mgrid[0:160, 0:160][1] > cx)].mean(); mn = im[esf].min()
    ok = ie >= 0.9 and dif <= 12 and isom >= 0.8 and ul > lr + 60 and mn >= 15
    return ok, f"esfera IoU={ie:.2f} (≥0,9); diferencia de luz={dif:.1f} (≤12); sombra IoU={isom:.2f} (≥0,8); arriba-izq {ul:.0f} vs abajo-der {lr:.0f} (+60); más oscuro {mn:.0f} (≥15, ambiente)"

def _c3(wd):
    src = open(os.path.join(wd, "b3_textura.py"), errors="ignore").read()
    if not re.search(r"def\s+uv_esfera\s*\(", src): return False, "falta tu propia función def uv_esfera(n) en b3_textura.py"
    ref, esf, _ = _ref_luz(False, B.damero(256, 8)); im = _png(wd, "b3_textura.png")
    if im.shape != ref.shape: return False, f"b3_textura.png debe ser 160×160; es {im.shape[1]}×{im.shape[0]}"
    ie = _iou(im < 250, esf); d = np.abs(im - ref)[esf]; dif = float(d.mean()); malos = float((d > 60).mean())
    fila = im[80][esf[80]]; cambios = int((np.abs(np.diff(fila)) > 40).sum())
    ok = ie >= 0.9 and dif <= 15 and malos <= 0.05 and cambios >= 3
    return ok, f"esfera IoU={ie:.2f} (≥0,9); diferencia={dif:.1f} (≤15); píxeles muy distintos={malos:.1%} (≤5%); cambios de casilla en el ecuador={cambios} (≥3)"

def _c4(wd):
    j = json.load(open(os.path.join(wd, "b4_esqueleto.json"))); a = {k: np.asarray(v, float) for k, v in (j.get("articulaciones") or {}).items()}
    falta = [k for k in B.ARTICULACIONES if k not in a]
    if falta: return False, f"faltan articulaciones: {falta}"
    y = lambda k: float(a[k][1]); x = lambda k: float(a[k][0]); P = []
    def rango(nombre, v, lo, hi): P.append((nombre, lo <= v <= hi, f"{nombre}={v:.2f} (entre {lo} y {hi})"))
    rango("altura_cabezas", float(j.get("altura_cabezas", 0)), 7.5, 8.5); rango("menton.y", y("menton"), 0.85, 1.15)
    for lado in ("izq", "der"):
        rango(f"hombro_{lado}.y", y(f"hombro_{lado}"), 1.2, 1.8); rango(f"codo_{lado}.y", y(f"codo_{lado}"), 2.6, 3.4)
        rango(f"muneca_{lado}.y", y(f"muneca_{lado}"), 3.6, 4.4); rango(f"cadera_{lado}.y", y(f"cadera_{lado}"), 3.6, 4.4)
        rango(f"rodilla_{lado}.y", y(f"rodilla_{lado}"), 5.6, 6.4); rango(f"tobillo_{lado}.y", y(f"tobillo_{lado}"), 7.5, 8.0)
        d = lambda p, q: float(np.linalg.norm(a[p] - a[q]))
        rango(f"brazo/antebrazo {lado}", d(f"hombro_{lado}", f"codo_{lado}") / max(d(f"codo_{lado}", f"muneca_{lado}"), 1e-6), 0.9, 1.6)
        rango(f"muslo/pierna {lado}", d(f"cadera_{lado}", f"rodilla_{lado}") / max(d(f"rodilla_{lado}", f"tobillo_{lado}"), 1e-6), 0.8, 1.3)
    rango("ancho de hombros", abs(x("hombro_izq") - x("hombro_der")), 1.6, 2.4); rango("ancho de caderas", abs(x("cadera_izq") - x("cadera_der")), 1.0, 2.0)
    for p in ("hombro", "codo", "muneca", "cadera", "rodilla", "tobillo"):
        s = abs((x(p + "_izq") + x(p + "_der")) / 2 - x("cabeza")); P.append((f"simetría {p}", s <= 0.15 and abs(y(p + "_izq") - y(p + "_der")) <= 0.15, f"simetría {p}: desvío {s:.2f}"))
    m = _png(wd, "b4_esqueleto.png") < 128; ys, xs = np.nonzero(m)
    asp = np.ptp(ys) / max(np.ptp(xs), 1) if len(xs) else 0; P.append(("dibujo", asp > 1.8, f"dibujo alto/ancho={asp:.2f} (>1,8)"))
    malos = [p[2] for p in P if not p[1]]
    return not malos, ("canon de 8 cabezas ok" if not malos else "; ".join(malos[:6]))

def _c5(wd):
    m = _mod(wd, "b5_fisica.py"); P = []
    p, v = m.paso_particulas(np.array([[0.0, 0.0]]), np.array([[1.0, 2.0]]), 0.1, 0.5); p, v = np.asarray(p, float), np.asarray(v, float)
    P.append(("paso_particulas", np.allclose(v, [[0.95, 1.9]]) and np.allclose(p, [[0.095, 0.19]]), f"paso_particulas dio pos={p.round(4).tolist()} vel={v.round(4).tolist()} (se esperaba pos=[[0.095, 0.19]] vel=[[0.95, 1.9]])"))
    rng = np.random.default_rng(0); c = rng.random((16, 16)); c2 = np.asarray(m.difundir(c.copy(), 0.2), float)
    P.append(("masa", c2.shape == c.shape and abs(c2.sum() - c.sum()) < 1e-6 * c.sum(), f"difundir cambió la masa: {c.sum():.4f} → {c2.sum():.4f} (bordes cerrados)"))
    g = np.zeros((9, 9)); g[4, 4] = 1; g2 = np.asarray(m.difundir(g, 0.2), float)
    P.append(("vecinos", abs(g2[4, 4] - 0.2) < 1e-9 and abs(g2[3, 4] - 0.2) < 1e-9 and abs(g2[4, 5] - 0.2) < 1e-9, f"gota en el centro: centro={g2[4, 4]:.3f} vecino={g2[3, 4]:.3f} (se esperaba 0,2 y 0,2)"))
    im = _png(wd, "b5_fluido.png"); ys, xs = np.nonzero(im < 250)
    an = int(np.ptp(xs)) + 1 if len(xs) else 0; cen = im[im.shape[0] // 2, im.shape[1] // 2]
    P.append(("fluido", im.shape == (64, 64) and an > 24 and cen < 60, f"b5_fluido.png {im.shape[1]}×{im.shape[0]} (64×64), mancha de {an}px (>24, se esparció), centro={cen:.0f} (<60)"))
    malos = [q[2] for q in P if not q[1]]; return not malos, ("partículas y fluido ok" if not malos else "; ".join(malos))

def _c6(wd):
    m = _mod(wd, "b6_gravedad.py"); P = []
    r = [(float(t), float(y)) for t, y in m.caida(10.0, 0.0, 9.8, 0.001, 2.0, 0.0)]; tc = next((t for t, y in r if y <= 0), None)
    P.append(("caida", tc is not None and abs(tc - 1.4286) < 0.01, f"caida desde 10 m tocó el piso en t={tc} s (se esperaba 1,429 s ±0,01)"))
    r = [float(y) for t, y in m.caida(10.0, 0.0, 9.8, 0.001, 6.0, 0.8)]; pic = [r[i] for i in range(1, len(r) - 1) if r[i] >= r[i - 1] and r[i] > r[i + 1] and r[i] > 0.05]
    P.append(("rebote", len(pic) >= 2 and abs(pic[0] - 6.4) < 0.35 and all(pic[i] > pic[i + 1] for i in range(len(pic) - 1)), f"alturas máximas={[round(x, 2) for x in pic[:4]]} (tras el 1.er rebote ≈ 6,4 m y cada vez menos)"))
    al = float(m.alcance(20.0, 45.0, 9.8, 0.001)); P.append(("alcance", abs(al - 40.816) < 0.6, f"alcance(20 m/s, 45°)={al:.2f} m (se esperaba 40,8 ±0,6)"))
    im = _png(wd, "b6_rebote.png"); ys, xs = np.nonzero(im < 128); an = np.ptp(xs) if len(xs) else 0
    P.append(("dibujo", an > 100, f"b6_rebote.png: la curva ocupa {an}px de ancho (>100)"))
    malos = [q[2] for q in P if not q[1]]; return not malos, ("gravedad ok" if not malos else "; ".join(malos))

def _c7(wd):
    m = _mod(wd, "b7_animacion.py"); P = []
    k = [(0, 0.0), (10, 100.0), (20, 50.0)]; vals = [float(m.interpolar(k, t)) for t in (-5, 0, 5, 10, 15, 20, 30)]
    P.append(("interpolar", np.allclose(vals, [0, 0, 50, 100, 75, 50, 50]), f"interpolar dio {[round(v, 2) for v in vals]} (se esperaba [0, 0, 50, 100, 75, 50, 50])"))
    s = [float(m.suavizar(x)) for x in (0, 0.5, 1, 0.01, 0.99)]
    P.append(("suavizar", abs(s[0]) < 1e-9 and abs(s[1] - 0.5) < 1e-9 and abs(s[2] - 1) < 1e-9 and s[3] < 0.001 and s[4] > 0.999, f"suavizar(0; 0,5; 1)={[round(v, 4) for v in s[:3]]}; puntas {s[3]:.5f}/{s[4]:.5f} (arranque y frenado suaves)"))
    j = json.load(open(os.path.join(wd, "b7_animacion.json"))); an = np.asarray(j.get("angulos", []), float); d = np.diff(an) if len(an) > 1 else np.array([0])
    P.append(("angulos", len(an) == 24 and abs(an[0]) < 1e-6 and abs(an[-1] - 45) < 1e-6 and (d >= -1e-9).all() and d[0] < d[len(d) // 2] / 3, f"angulos: {len(an)} valores (24), de {an[:1]} a {an[-1:]} (0 → 45), suave al empezar"))
    fr = [os.path.join(wd, "b7_frames", f"f_{i:02d}.png") for i in range(24)]; faltan = [os.path.basename(f) for f in fr if not os.path.isfile(f)]
    if faltan: P.append(("cuadros", False, f"faltan cuadros en b7_frames/: {faltan[:3]}…"))
    else:
        a0, a1 = B.cargar(fr[0]), B.cargar(fr[-1]); iguales = sum(np.array_equal(B.cargar(fr[i]), B.cargar(fr[i + 1])) for i in range(1, 22))
        P.append(("cuadros", a0.shape == (120, 120) and not np.array_equal(a0, a1) and iguales <= 2 and (a0 < 128).any(), f"cuadros {a0.shape[1]}×{a0.shape[0]} (120×120), primero≠último={not np.array_equal(a0, a1)}, cuadros seguidos iguales={iguales}"))
    malos = [q[2] for q in P if not q[1]]; return not malos, ("animación ok" if not malos else "; ".join(malos))

ETAPAS = {  # n: (nombre, archivo, manual, corrector)
 1: ("dibujo 3D: proyección y primitivas", "b1_cubo.py", "etapa1_proyeccion.md", _c1),
 2: ("luz y sombra sobre objetos", "b2_luz.py", "etapa2_luz_sombra.md", _c2),
 3: ("texturizado (coordenadas UV)", "b3_textura.py", "etapa3_textura.md", _c3),
 4: ("anatomía (canon de 8 cabezas)", "b4_esqueleto.py", "etapa4_anatomia.md", _c4),
 5: ("física de partículas y fluidos", "b5_fisica.py", "etapa5_particulas_fluidos.md", _c5),
 6: ("gravedad", "b6_gravedad.py", "etapa6_gravedad.md", _c6),
 7: ("animación", "b7_animacion.py", "etapa7_animacion.md", _c7),
}

def _resumir(err, n=300):
    try:
        sys.path.insert(0, os.path.expanduser("~/waix/bin")); import recorte; return recorte.resumir(err, n)
    except Exception: return err.strip().replace("\n", " | ")[-n:]

def ejecutar(n, wd="."):
    """Corre el script de la etapa en su carpeta (máx. TIEMPO_MAX s) y mide su RAM máxima."""
    f = ETAPAS[n][1]
    if not os.path.isfile(os.path.join(wd, f)): return 1, f"no existe {f}", 0
    pre = "import resource,runpy,sys;sys.argv=[%r];runpy.run_path(%r,run_name='__main__');sys.stderr.write('\\nRSS_MB=%%.0f\\n'%%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024))" % (f, f)
    try: r = subprocess.run([sys.executable, "-c", pre], cwd=wd, capture_output=True, text=True, timeout=TIEMPO_MAX)
    except subprocess.TimeoutExpired: return 1, f"el script tardó más de {TIEMPO_MAX} s (usa lienzos chicos y numpy, sin bucles por píxel)", 0
    mm = re.search(r"RSS_MB=(\d+)", r.stderr or ""); mb = int(mm.group(1)) if mm else 0
    return r.returncode, re.sub(r"\n?RSS_MB=\d+\n?", "", r.stderr or r.stdout or ""), mb

def _est_ruta(wd): return os.path.join(os.path.abspath(wd), "estado_bases3d.json")
def estado(wd="."):
    try: return json.load(open(_est_ruta(wd)))
    except Exception: return {"aprobadas": [], "historial": []}
def desbloqueada(n, wd="."): return n == 1 or (n - 1) in estado(wd)["aprobadas"]

def corregir(n, wd=".", correr=True):
    if correr:
        rc, err, mb = ejecutar(n, wd)
        if rc != 0: return "FALLA: el script dio error: " + _resumir(err, 360)
        if mb > RAM_MAX_MB: return f"FALLA: el script usó {mb} MB de RAM (máximo {RAM_MAX_MB}); trabaja de a un cuadro y libera lo que no uses"
    try: ok, det = ETAPAS[n][3](wd)
    except Exception as x: return f"FALLA: {type(x).__name__}: {x}"[:400]
    return "OK" if ok else "FALLA: " + det

def etapa(n, wd="."):
    """Chequeo del paso n del proyecto: respeta el orden (BLOQUEADA si falta la anterior); si da OK, aprueba la etapa y desbloquea la siguiente."""
    n = int(n)
    if n not in ETAPAS: return f"NO_EXISTE: etapas 1 a {len(ETAPAS)}"
    if not desbloqueada(n, wd): return f"BLOQUEADA: primero aprobar la etapa {n - 1}"
    r = corregir(n, wd); e = estado(wd)
    e["historial"] = (e.get("historial", []) + [{"t": time.strftime("%Y-%m-%d %H:%M:%S"), "etapa": n, "resultado": r[:120]}])[-50:]
    if r == "OK" and n not in e["aprobadas"]: e["aprobadas"] = sorted(e["aprobadas"] + [n])
    tmp = _est_ruta(wd) + ".tmp"; json.dump(e, open(tmp, "w"), ensure_ascii=False, indent=1); os.replace(tmp, _est_ruta(wd))
    return r

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "etapa": print(etapa(int(a[1]), a[2] if len(a) > 2 else "."))
    else: print("\n".join(f"{n}. {v[0]} → {v[1]} (manual {v[2]})" for n, v in ETAPAS.items()))
