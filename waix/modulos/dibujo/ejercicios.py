# Ejercicios de las etapas de dibujo (Waix, 10/11/2026). Una sola fuente para el proyecto «dibujo_por_etapas» y para los exámenes.
# Cada ejercicio: Waix escribe un script que DIBUJA con los módulos y guarda un PNG; corregir() lo ejecuta y MIDE LOS PÍXELES.
import json, math, os, subprocess, sys
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, DIR)
import numpy as np
import medidor as M, geometria as G, silueta_geo as SG

CAB = "import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/dibujo'))  # trazos, geometria, silueta_geo, medidor"

def _m(wd, f):
    p = os.path.join(wd, f)
    if not os.path.isfile(p): raise FileNotFoundError(f"no existe {f}")
    return M.cargar(p)

def _c_grosor(wd):
    m = _m(wd, "e1_grosor.png"); a, b = M.grosor(m[:100]), M.grosor(m[100:])
    return abs(a - 2) <= 1 and abs(b - 8) <= 1 and M.clase(a) == "fino" and M.clase(b) == "grueso", f"arriba {a:.1f}px ({M.clase(a)}), abajo {b:.1f}px ({M.clase(b)}); se pedía 2 (fino) y 8 (grueso)"
def _c_curva(wd):
    m = _m(wd, "e1_curva.png"); ys, xs = np.nonzero(m); g = M.grosor(m)
    dev = float(np.abs((ys - 160) - (xs - 20) * (40 - 160) / 160).max()) if len(xs) else 0
    return M.n_tramos(m) == 1 and not M.es_cerrado(m) and abs(g - 4) <= 1 and dev > 10, f"tramos={M.n_tramos(m)} cerrada={M.es_cerrado(m)} grosor={g:.1f} desvío={dev:.0f}px"
def _c_presion(wd):
    m = _m(wd, "e1_presion.png"); ys, xs = np.nonzero(m)
    if len(xs) == 0: return False, "sin tinta"
    gm = M.mapa_grosor(m); x0, x1 = xs.min(), xs.max(); ini = gm[:, x0:x0 + 4].max(); fin = gm[:, x1 - 3:x1 + 1].max(); med = gm[:, (x0 + x1) // 2 - 3:(x0 + x1) // 2 + 4].max()
    return med >= 2 * max(ini, fin) and max(ini, fin) <= 2.5 and med >= 6, f"grosor inicio={ini:.1f} medio={med:.1f} fin={fin:.1f} (medio ≥ 2×puntas, puntas ≤ 2,5, medio ≥ 6)"
def _c_cortado(wd):
    m = _m(wd, "e1_cortado.png"); a, b = M.n_tramos(m[:100]), M.n_tramos(m[100:])
    return a >= 5 and b == 1, f"arriba {a} tramos (cortado, se piden ≥5), abajo {b} (continuo, se pide 1)"
def _c_contorno(wd):
    m = _m(wd, "e1_contorno.png"); li = M.lineas_internas(m); ext = m & M.dilatar(M.fondo_exterior(m), 1)
    lab, n = M.componentes(m); gi = M.grosor(m & ~np.isin(lab, list(set(np.unique(lab[ext])) - {0}))) if n > 1 else 0
    return M.es_cerrado(m) and li > 0.02 and M.grosor(m) >= 4 and 0 < gi <= 3, f"cerrado={M.es_cerrado(m)} contorno={M.grosor(m):.1f}px interna={li:.3f} grosor interna={gi:.1f}px"
def _c_circulo(wd):
    m = _m(wd, "e2_circulo.png"); ok, d = G.verificar_circulo(m, 100, 100, 40); rec = G.reconocer(m); vac = M.interior_vacio(m)[0]
    return ok and rec == "circulo" and vac, f"{d} reconocido={rec} sin_relleno={vac}"
def _c_figuras(wd):
    r = {}
    for n in ("triangulo", "cuadrado", "rectangulo", "elipse"):
        try: m = _m(wd, f"e2_{n}.png"); r[n] = (G.reconocer(m), bool(M.interior_vacio(m)[0]))
        except Exception as e: r[n] = (str(e), False)
    return all(v[0] == k and v[1] for k, v in r.items()), "reconocidos: " + ", ".join(f"{k}→{v[0]}{'' if v[1] else ' (con relleno)'}" for k, v in r.items())
def _c_union(wd):
    m = _m(wd, "e2_union.png"); li = M.tinta_lejos_del_borde(m); vac = M.interior_vacio(m)[0]; ys, xs = np.nonzero(m)
    ancho = int(np.ptp(xs)) if len(xs) else 0
    return M.es_cerrado(m) and li < 0.02 and vac and ancho > 120, f"cerrado={M.es_cerrado(m)} líneas internas={li:.3f} sin_relleno={vac} ancho={ancho}px (dos círculos unidos ≈ 140)"
def _c_casa(wd):
    m = _m(wd, "e3_casa.png"); ok, d = SG.verificar(m); rec = G.reconocer(m)
    return ok and rec not in ("cuadrado", "triangulo", "abierta"), f"{json.dumps(d, ensure_ascii=False)} forma={rec} (no debe ser solo un cuadrado ni solo un triángulo)"
def _c_persona(wd):
    m = _m(wd, "e3_persona.png"); ok, d = SG.verificar(m); ys, xs = np.nonzero(m); asp = np.ptp(ys) / max(np.ptp(xs), 1) if len(xs) else 0
    return ok and asp > 1.2, f"{json.dumps(d, ensure_ascii=False)} alto/ancho={asp:.2f} (persona: > 1,2)"
def _c_dic(wd):
    m = _m(wd, "e3_dragon.png"); ok, d = SG.verificar(m)
    sys.path.insert(0, os.path.join(os.path.dirname(DIR), "siluetas")); import siluetas as S
    a, _ = S.contorno_img("dragon", {"tam": m.shape[0]}); dif = float((M.mascara(a) != m).mean()) if a.shape == m.shape else 1.0
    return ok and dif > 0.005, f"{json.dumps(d, ensure_ascii=False)} diferencia con el dragón original={dif:.3f} (debe ser una copia modificada)"

EJ = [  # (id, etapa, archivo, enunciado, corrector, pistas)
 ("e1_grosor", 1, "e1_grosor.py", "Escribe e1_grosor.py: con trazos.lienzo(200, 200) dibuja una línea horizontal FINA de 2 px en y=50 (de x=20 a x=180) y una GRUESA de 8 px en y=150; guarda con trazos.guardar(img, 'e1_grosor.png').", _c_grosor,
  ["trazos.linea(img, (20, 50), (180, 50), 2)", "La gruesa: trazos.linea(img, (20, 150), (180, 150), 8)", "Al final: trazos.guardar(img, 'e1_grosor.png')."]),
 ("e1_curva", 1, "e1_curva.py", "Escribe e1_curva.py: dibuja una curva de Bézier cúbica de 4 px con puntos de control (20,160), (60,20), (140,180), (180,40) y guárdala en e1_curva.png.", _c_curva,
  ["trazos.curva(img, [(20,160), (60,20), (140,180), (180,40)], 4)", "Usa un lienzo nuevo de 200×200.", "Guarda con trazos.guardar(img, 'e1_curva.png')."]),
 ("e1_presion", 1, "e1_presion.py", "Escribe e1_presion.py: un trazo con PRESIÓN variable de izquierda a derecha (por ejemplo la curva bezier_puntos((20,150),(100,20),(180,150))) cuyo grosor crezca de 1 px a 10 px en el medio y vuelva a 1 px (puntas afinadas). Guarda e1_presion.png.", _c_presion,
  ["pts = trazos.bezier_puntos((20,150), (100,20), (180,150))", "trazos.trazo_presion(img, pts, 1, 10, 1)", "Puntas afinadas = grosor inicial y final chicos."]),
 ("e1_cortado", 1, "e1_cortado.py", "Escribe e1_cortado.py: arriba (y=50) un trazo CORTADO de 3 px de x=20 a x=180 con al menos 5 tramos; abajo (y=150) el mismo trazo CONTINUO. Guarda e1_cortado.png.", _c_cortado,
  ["trazos.trazo_cortado(img, [(20,50),(180,50)], 3, 10, 6)", "El continuo: trazos.polilinea(img, [(20,150),(180,150)], 3)", "Largo 10 y hueco 6 dan unos 10 tramos."]),
 ("e1_contorno", 1, "e1_contorno.py", "Escribe e1_contorno.py: un CONTORNO cerrado grueso (5 px) de un cuadrilátero, por ejemplo [(30,30),(170,40),(160,170),(40,160)], y adentro una LÍNEA INTERNA fina de 2 px que no toque el contorno. Guarda e1_contorno.png.", _c_contorno,
  ["trazos.contorno(img, pts, 5) cierra la figura sola.", "La línea interna: trazos.linea(img, (60,100), (140,100), 2)", "Que la línea interna no toque el contorno."]),
 ("e2_circulo", 2, "e2_circulo.py", "Escribe e2_circulo.py: con geometria dibuja SOLO EL CONTORNO de un círculo de radio 40 con centro (100,100) y grosor 3, sin relleno. Guarda e2_circulo.png.", _c_circulo,
  ["f = geometria.circulo(100, 100, 40)", "geometria.dibujar(img, f, 3) traza solo el borde.", "Lienzo: trazos.lienzo(200, 200)."]),
 ("e2_figuras", 2, "e2_figuras.py", "Escribe e2_figuras.py: cuatro archivos, cada uno con UNA figura en contorno (grosor 3) y usando transformaciones: e2_triangulo.png (triángulo), e2_cuadrado.png (cuadrado ROTADO 30°), e2_rectangulo.png (rectángulo 140×70 en ESPEJO y TRASLADADO 5 px) y e2_elipse.png (elipse 70×35).", _c_figuras,
  ["geometria.rotar(geometria.cuadrado(55,55,90), 30)", "geometria.trasladar(geometria.espejo(geometria.rectangulo(30,65,140,70)), 5, 0)", "Un lienzo nuevo por cada archivo."]),
 ("e2_union", 2, "e2_union.py", "Escribe e2_union.py: dos círculos superpuestos de radio 45 en (80,100) y (130,100) UNIDOS: dibuja solo el borde exterior de la unión (sin las líneas que se cruzan adentro), grosor 4. Guarda e2_union.png.", _c_union,
  ["geometria.union_contorno(img, [c1, c2], 4)", "No uses dibujar() dos veces: eso deja las líneas internas.", "c1 = geometria.circulo(80,100,45)."]),
 ("e3_casa", 3, "e3_casa.py", "Escribe e3_casa.py: arma una CASA como conjunto geométrico (cuadrado + triángulo de techo, con chimenea si quieres) y dibuja solo el borde exterior grueso con silueta_geo.dibujar_contorno(figs, grosor=5). Guarda e3_casa.png.", _c_casa,
  ["figs = silueta_geo.receta_casa() o tu propia lista [('paredes', geometria.cuadrado(...)), ('techo', geometria.triangulo(...))]", "img = silueta_geo.dibujar_contorno(figs, grosor=5)", "trazos.guardar(img, 'e3_casa.png')."]),
 ("e3_persona", 3, "e3_persona.py", "Escribe e3_persona.py: arma una PERSONA con figuras (círculo de cabeza + rectángulo de torso + rectángulos para brazos y piernas) y dibuja solo el contorno exterior unido, sin relleno ni líneas internas. Guarda e3_persona.png.", _c_persona,
  ["silueta_geo.receta_personaje() ya devuelve las figuras.", "Puedes cambiar los brazos: receta_personaje(brazos=(40, -40)).", "img = silueta_geo.dibujar_contorno(figs, grosor=5)."]),
 ("e3_diccionario", 3, "e3_diccionario.py", "Escribe e3_diccionario.py: toma la silueta 'dragon' del diccionario (~/waix/modulos/siluetas) y guarda una COPIA MODIFICADA en MODO CONTORNO (por ejemplo espejo y cabeza 1,4 veces) en e3_dragon.png con siluetas.contorno.", _c_dic,
  ["sys.path.insert(0, os.path.expanduser('~/waix/modulos/siluetas')); import siluetas", "siluetas.contorno('dragon', 'e3_dragon.png', {'espejo': True, 'partes': {'cabeza': 1.4}})", "El tamaño por defecto es 384 px."]),
]
POR_ID = {e[0]: e for e in EJ}

def _resumir(err, n=250):
    """cortes 10/11: excepción + línea más interna del script; sin ~~~^^^; recorta el medio."""
    try:
        sys.path.insert(0, os.path.expanduser("~/waix/bin")); import recorte; return recorte.resumir(err, n)
    except Exception: return err.strip().replace("\n", " | ")[-n:]

def ejecutar(ej_id, wd="."):
    """Corre el script de Waix (en su carpeta, 60 s máx.)."""
    e = POR_ID[ej_id]; f = os.path.join(wd, e[2])
    if not os.path.isfile(f): return 1, f"no existe {e[2]}"
    r = subprocess.run([sys.executable, e[2]], cwd=wd, capture_output=True, text=True, timeout=60)
    return r.returncode, (r.stderr or r.stdout)  # cortes 10/11: entero; corregir() lo resume

def corregir(ej_id, wd=".", correr=True):
    """'OK' si el dibujo cumple, si no 'FALLA: <qué se midió>'."""
    e = POR_ID[ej_id]
    if correr:
        rc, err = ejecutar(ej_id, wd)
        if rc != 0: return "FALLA: el script dio error: " + _resumir(err, 360)
    try: ok, det = e[4](wd)
    except Exception as x: return f"FALLA: {x}"
    return "OK" if ok else "FALLA: " + det

def examen_etapa(n, wd=".", correr=False):
    """Examen de la etapa n para el proyecto: todos los ejercicios de la etapa OK (se re-miden sus PNG; correr=True los vuelve a ejecutar)
    + examen de módulo (etapas.examen), con desbloqueo."""
    os.environ["DIBUJO_ESTADO"] = os.path.join(os.path.abspath(wd), "estado_etapas.json")
    import importlib, etapas; importlib.reload(etapas)
    if not etapas.desbloqueada(n): return f"BLOQUEADA: primero aprobar la etapa {n - 1}"
    malos = [(e[0], corregir(e[0], wd, correr)) for e in EJ if e[1] == n]; malos = [m for m in malos if m[1] != "OK"]
    if malos: return "REPROBADA: " + "; ".join(f"{a}: {b}" for a, b in malos)[:400]
    r = etapas.examen(n, os.path.join(wd, f"examen_etapa{n}"))
    return "APROBADA" if r["resultado"] == "APROBADA" else f"{r['resultado']}: " + "; ".join(p["prueba"] + " " + p["detalle"] for p in r.get("pruebas", []) if not p["ok"])[:400]

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "corregir": print(corregir(a[1], a[2] if len(a) > 2 else "."))
    elif a and a[0] == "examen": print(examen_etapa(int(a[1]), a[2] if len(a) > 2 else "."))
    else: print("\n".join(f"{e[0]} (etapa {e[1]}): {e[3]}" for e in EJ))
