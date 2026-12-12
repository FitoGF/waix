# Crea el proyecto «bases_3d» en la cola de Waix (11/11/2026, pedido del usuario 07:09). No pisa uno existente.
import json, os, time
H = os.path.expanduser; DIR = os.path.dirname(os.path.abspath(__file__)); PD = H("~/.waix/entrenamiento/proyectos"); F = os.path.join(PD, "bases_3d.json")
CAB = "import sys, os; sys.path.insert(0, os.path.expanduser('~/waix/modulos/bases_3d'))\nimport numpy as np, json, math, b3d\n"
CHK = "import sys,os;sys.path.insert(0,os.path.expanduser('~/waix/modulos/bases_3d'));import ejercicios as X;print(X.etapa(%d,'.'))"
E = [  # (etapa, título, archivo, tarea, pistas)
 (1, "Dibujo 3D: proyección y primitivas", "b1_cubo.py",
  "Escribe b1_cubo.py: define TU función proyectar(p, f=100, cx=80, cy=80) que convierte puntos N×3 en N×2 con u = cx + f*x/z y v = cy - f*y/z. Toma el cubo de lado 2 (b3d.cubo(2)), rótalo con R = b3d.rot_x(20) @ b3d.rot_y(30), muévelo a z = 5 (b3d.transformar(V, R, (0, 0, 5))), proyéctalo y dibuja sus 12 aristas con grosor 2 en un lienzo de 160×160. Guarda b1_cubo.png y b1_cubo.json con {'puntos2d': [[u, v] x 8]}.",
  ["P = proyectar(b3d.transformar(V, b3d.rot_x(20) @ b3d.rot_y(30), (0, 0, 5)))", "for i, j in A: b3d.linea(img, P[i], P[j], 2)", "json.dump({'puntos2d': P.tolist()}, open('b1_cubo.json', 'w'))"]),
 (2, "Luz y sombra sobre objetos", "b2_luz.py",
  "Escribe b2_luz.py: con un rayo por píxel (b3d.rayos(160, 160, 100, (80, 80))) dibuja una esfera de centro (0, 0, 4) y radio 1 sobre un piso y = -1. Define TU función lambert(n, L) = max(0, n·L). Luz L = b3d.normalizar((-1, 1, -1)). Valores: fondo 255; esfera 255*(0.1 + 0.9*lambert); piso iluminado 200; piso en SOMBRA 90 (el rayo del punto del piso hacia L choca con la esfera). Guarda b2_luz.png (160×160, gris).",
  ["ts = b3d.choque_esfera(np.zeros(3), D, cen, 1.0); tp = b3d.choque_plano_y(np.zeros(3), D, -1.0); esf = np.isfinite(ts) & (ts <= tp)", "N = b3d.normalizar(D * np.where(esf, ts, 0)[..., None] - cen)", "P = D * np.where(pis, tp, 0)[..., None]; som = pis & np.isfinite(b3d.choque_esfera(P, np.broadcast_to(L, P.shape), cen, 1.0))"]),
 (3, "Texturizado (coordenadas UV)", "b3_textura.py",
  "Escribe b3_textura.py: la misma esfera (centro (0, 0, 4), r = 1) SIN piso y con fondo 255. Define TU función uv_esfera(n) que devuelve u = 0.5 + atan2(n_x, -n_z)/(2π) y v = 0.5 - asin(n_y)/π. Pega la textura tex = b3d.damero(256, 8) con b3d.muestrear(tex, u, v) y multiplícala por la luz (0.2 + 0.8*max(0, N·L)), L = b3d.normalizar((-1, 1, -1)). Guarda b3_textura.png (160×160).",
  ["u, v = uv_esfera(N); img[esf] = b3d.muestrear(tex, u[esf], v[esf]) * (0.2 + 0.8 * lam[esf])", "np.arctan2(n[..., 0], -n[..., 2]) y np.arcsin(np.clip(n[..., 1], -1, 1))", "Calcula N solo donde hay esfera: np.where(esf, ts, 0)."]),
 (4, "Anatomía (canon de 8 cabezas)", "b4_esqueleto.py",
  "Escribe b4_esqueleto.py: arma un esqueleto humano de frente con el canon de 8 cabezas. Guarda b4_esqueleto.json con {'altura_cabezas': 8, 'articulaciones': {nombre: [x, y]}} en unidades de cabeza (y = 0 arriba de la cabeza, y = 8 en los pies; x = 0 en el eje del cuerpo) para TODOS los nombres de b3d.ARTICULACIONES. Dibuja los huesos de b3d.HUESOS (1 cabeza = 22 px) en un lienzo de 120×200 y guarda b4_esqueleto.png.",
  ["Mentón y = 1; hombros y = 1.5 en x = ±1; codos y ≈ 3; muñecas y caderas y ≈ 4; rodillas y ≈ 6; tobillos y ≈ 7.8.", "Caderas en x = ±0.7; el lado izquierdo es el espejo del derecho (misma y, x con signo opuesto).", "px = lambda k: (60 + A[k][0] * 22, 8 + A[k][1] * 22); for a, b in b3d.HUESOS: b3d.linea(img, px(a), px(b), 3)"]),
 (5, "Física de partículas y fluidos", "b5_fisica.py",
  "Escribe b5_fisica.py con dos funciones: paso_particulas(pos, vel, dt, arrastre) que PRIMERO frena vel = vel*(1 - arrastre*dt) y DESPUÉS mueve pos = pos + vel*dt, y devuelve (pos, vel); difundir(c, k) que devuelve c + k*(arriba + abajo + izquierda + derecha - 4*c) con bordes cerrados (np.pad(c, 1, mode='edge')), conservando la masa. En if __name__ == '__main__': grilla 64×64 en cero con un cuadrado de 1.0 en [22:42, 22:42], 60 pasos de difundir(c, 0.2) y guarda b5_fluido.png = 255*(1 - c/c.max()).",
  ["p = np.pad(c, 1, mode='edge'); return c + k * (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] - 4 * c)", "vel = vel * (1 - arrastre * dt); pos = pos + vel * dt; return pos, vel", "El dibujo va dentro de if __name__ == '__main__': para que importar el archivo no lo ejecute."]),
 (6, "Gravedad", "b6_gravedad.py",
  "Escribe b6_gravedad.py con: caida(y0, v0, g, dt, t_max, e) que simula hasta t_max con v -= g*dt; y += v*dt; t += dt y devuelve la lista de (t, y); si y < 0 agrega (t, 0.0), pone y = 0 y v = -v*e (si e == 0, termina). alcance(v0, angulo_grados, g, dt) que simula un tiro desde (0, 0) y devuelve x cuando y < 0. En if __name__ == '__main__': dibuja la curva de caida(10, 0, 9.8, 0.01, 6, 0.8) en un lienzo de 160×120 y guarda b6_rebote.png.",
  ["Desde 10 m tiene que tocar el piso en ≈ 1.43 s; con e = 0.8 el primer rebote sube ≈ 6.4 m.", "a = math.radians(ang); vx, vy = v0*math.cos(a), v0*math.sin(a); en el bucle: vy -= g*dt; x += vx*dt; y += vy*dt", "pts = [(10 + t*23, 110 - y*10) for t, y in r]; une los puntos con b3d.linea."]),
 (7, "Animación", "b7_animacion.py",
  "Escribe b7_animacion.py con: interpolar(claves, t) lineal entre claves [(t, valor)] (antes de la primera vale la primera; después de la última, la última) y suavizar(x) = 3x² - 2x³. En if __name__ == '__main__': 24 cuadros (i = 0..23) del cubo de la etapa 1 girando en Y de 0 a 45 grados con ángulo = 45*suavizar(i/23) (y rot_x(20)), proyectado con f = 70 y centro (60, 60) en lienzos de 120×120; guarda cada cuadro APENAS lo dibujas en b7_frames/f_00.png … f_23.png y al final b7_animacion.json con {'angulos': [24 valores]}.",
  ["os.makedirs('b7_frames', exist_ok=True); guarda con b3d.guardar(img, f'b7_frames/f_{i:02d}.png')", "for (t0, v0), (t1, v1) in zip(c, c[1:]): if t <= t1: return v0 + (v1 - v0) * (t - t0) / (t1 - t0)", "No guardes los 24 lienzos en una lista: dibuja, guarda y pasa al siguiente (memoria modular)."]),
]
def manual(n):
    import ejercicios as X
    return open(os.path.join(DIR, X.ETAPAS[n][2]), encoding="utf-8").read()
def proyecto():
    import sys; sys.path.insert(0, DIR)
    pasos = []
    for n, tit, arch, tarea, pistas in E:
        pasos.append(dict(id=n, etapa=n, titulo=f"Etapa {n}: {tit}", tarea=f"[Etapa {n}] {tarea} Las dos primeras líneas del archivo deben ser:\n{CAB}",
                          archivo=arch, fmt="python", check=dict(tipo="py_func", prueba=CHK % n, esperado="OK"),
                          contexto=f"Manual de la etapa {n} (resumen):\n" + manual(n)[:900], pistas=pistas, estado="pendiente", racha=0, pistas_dadas=0, intentos=0))
    return dict(slug="bases_3d", nombre="Bases 3D por etapas (antes del avatar 3D)", prioridad=2, urgente=False,
                pedido="Pedido del usuario 11/11 07:09: avatar_3d es para más adelante; primero aprender a dibujar en 3D, proyección de luz y sombra en objetos, texturizar, anatomía, física de partículas y fluidos, gravedad y animación. Una etapa por paso, en orden, con manual y corrector offline (numpy/Pillow, RAM ≤ 200 MB).",
                creado=time.time(), estado="activo", etapa_activa=1, desbloquea="avatar_3d", copiar=[], destino=[], saltar=False,
                plan="~/waix/modulos/bases_3d/plan.md", dir="~/waix/work/proyecto_bases_3d", chat_claves=["bases 3d", "bases_3d", "dibujo 3d"], pasos=pasos)
if __name__ == "__main__":
    if os.path.exists(F): print("ya existe", F); raise SystemExit(0)
    pr = proyecto(); os.makedirs(H(pr["dir"]), exist_ok=True)
    tmp = F + ".tmp-bases3d"; json.dump(pr, open(tmp, "w"), ensure_ascii=False, indent=1); json.load(open(tmp)); os.replace(tmp, F)
    print("creado", F, len(pr["pasos"]), "pasos")
