# 10/11: diccionario de prediseños (siluetas simples ORIGINALES, generadas por código, sin copyright) para Waix.
# Offline, solo Pillow + numpy. Cada silueta = partes con nombre (elipse / polígono / trazo grueso) en un lienzo 100x100
# (y hacia abajo, suelo en y=95). Las partes con "pivote" se pueden rotar (pose) o escalar (proporciones).
# Uso:
#   python siluetas.py construir                      -> crea siluetas.json + svg/*.svg + png/*.png en esta carpeta
#   python siluetas.py buscar <palabra>               -> lista ids que coinciden (español o inglés)
#   python siluetas.py copia <id> <salida.png> [json_mods]   mods: {"escala":1,"espejo":true,"rot":10,"prop":[1.2,0.9],
#        "partes":{"cabeza":1.3},"pose":{"brazo_der":-60},"combinar":{"id":"espada","dx":20,"dy":-10,"escala":0.6},"tam":384}
#   python siluetas.py contorno <id> <salida.png> [json_mods]  -> MODO CONTORNO (etapa 3 de modulos/dibujo): solo el borde
#        exterior de la unión de las piezas geométricas, sin relleno y sin líneas internas. Las rellenas (copia) siguen igual.
#   python siluetas.py receta <id>                    -> las figuras geométricas que forman la silueta
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
DIR = os.path.dirname(os.path.abspath(__file__)); IDX = os.path.join(DIR, "siluetas.json")

# ---------- primitivas ----------
def E(n, cx, cy, rx, ry, piv=None): return {"nombre": n, "tipo": "elipse", "c": [cx, cy], "r": [rx, ry], **({"pivote": piv} if piv else {})}
def P(n, pts, piv=None): return {"nombre": n, "tipo": "poligono", "pts": [list(map(float, p)) for p in pts], **({"pivote": piv} if piv else {})}
def T(n, a, b, w, piv=None): return {"nombre": n, "tipo": "trazo", "a": list(a), "b": list(b), "w": w, "pivote": piv or list(a)}
def miembro(n, base, ang, largo, w):  # trazo desde base con ángulo (grados, 0 = hacia abajo, positivo = hacia adelante/derecha)
    a = math.radians(ang); return T(n, base, (base[0] + largo * math.sin(a), base[1] + largo * math.cos(a)), w, list(base))

POSES = {  # ángulos: brazo_izq, brazo_der, pierna_izq, pierna_der
    "de_pie": (-12, 12, -6, 6), "corriendo": (50, -50, -35, 30), "atacando": (-20, 150, -25, 20), "sentado": (-20, 20, 80, 80)}

def persona(tipo, pose):
    k = {"nino": 0.72, "anciano": 0.95}.get(tipo, 1.0); cab = {"nino": 9.5}.get(tipo, 8) ; sx = 50
    suelo = 95; pl = 30 * k; tor = 30 * k; cy = suelo - pl - tor - cab * 0.9
    if pose == "sentado": cy += pl * 0.75
    hombro = cy + cab + 3; cadera = hombro + tor - 3
    inc = 6 if tipo == "anciano" else 0
    ai, ad, pi, pd = POSES[pose]
    partes = [E("cabeza", sx + inc, cy, cab * 0.85, cab, [sx, hombro]),
              P("torso", [(sx - 9 * k + inc, hombro), (sx + 9 * k + inc, hombro), (sx + 7 * k, cadera), (sx - 7 * k, cadera)], [sx, cadera]),
              miembro("brazo_izq", (sx - 8 * k + inc, hombro + 2), ai, 24 * k, 5.5 * k), miembro("brazo_der", (sx + 8 * k + inc, hombro + 2), ad, 24 * k, 5.5 * k),
              miembro("pierna_izq", (sx - 4 * k, cadera), pi, pl, 7 * k), miembro("pierna_der", (sx + 4 * k, cadera), pd, pl, 7 * k)]
    mano = partes[3]["b"]; mano_i = partes[2]["b"]; n0 = len(partes)
    if tipo == "guerrero":
        partes += [T("espada", mano, (mano[0] + 4 + 22 * math.sin(math.radians(ad + 180)) * 0 + (22 if pose == "atacando" else 3), mano[1] - (6 if pose == "atacando" else 24)), 3, list(mano)),
                   E("escudo", mano_i[0] - 2, mano_i[1] - 6, 8, 10, list(mano_i)), P("casco", [(sx - 8, cy - 4), (sx, cy - 14), (sx + 8, cy - 4)], [sx, cy])]
    if tipo == "mago":
        partes += [P("sombrero", [(sx - 13, cy - 5), (sx + 13, cy - 5), (sx + 3, cy - 30)], [sx, cy - 5]),
                   P("tunica", [(sx - 9, hombro), (sx + 9, hombro), (sx + 16, suelo - (pl * 0.75 if pose == "sentado" else 2)), (sx - 16, suelo - (pl * 0.75 if pose == "sentado" else 2))], [sx, hombro]),
                   T("baston", (mano[0], mano[1] - 30), (mano[0], min(mano[1] + 20, suelo)), 2.5, list(mano)), E("orbe", mano[0], mano[1] - 32, 4, 4, list(mano))]
    if tipo == "arquero":
        bx = mano[0] + 6
        partes += [P("arco", [(bx, mano[1] - 22), (bx + 9, mano[1]), (bx, mano[1] + 22), (bx + 4, mano[1])], list(mano)), T("flecha", (mano[0] - 12, mano[1]), (bx + 12, mano[1]), 1.5, list(mano)),
                   P("capucha", [(sx - 10, cy + 2), (sx - 2, cy - 13), (sx + 9, cy - 4), (sx + 10, cy + 6)], [sx, cy])]
    if tipo == "anciano":
        partes += [T("baston", (mano[0] + 2, mano[1] - 4), (mano[0] + 6, suelo), 2.5, list(mano)), P("barba", [(sx + inc - 6, cy + 3), (sx + inc + 6, cy + 3), (sx + inc + 1, cy + 18)], [sx, cy])]
    if tipo == "nino":
        partes += [E("pelo", sx, cy - cab * 0.6, cab * 0.9, cab * 0.5, [sx, cy])]
    for p in partes[n0:]:  # accesorios en las manos siguen al brazo cuando se cambia la pose
        if p["nombre"] in ("espada", "baston", "orbe", "arco", "flecha"): p["sigue"] = "brazo_der"
        if p["nombre"] == "escudo": p["sigue"] = "brazo_izq"
    return partes

def biblioteca():
    B = []
    def add(i, cat, es, en, partes): B.append({"id": i, "categoria": cat, "es": es, "en": en, "partes": partes, "modificables": [p["nombre"] for p in partes],
                                               "receta": [{"pieza": p["nombre"], "figura": _figura(p)} for p in partes]})
    nombres = {"guerrero": (["guerrero", "soldado", "caballero", "luchador"], ["warrior", "knight", "soldier", "fighter"]),
               "mago": (["mago", "hechicero", "brujo"], ["wizard", "mage", "sorcerer"]), "arquero": (["arquero", "cazador"], ["archer", "hunter", "ranger"]),
               "nino": (["niño", "niña", "chico"], ["child", "kid", "boy", "girl"]), "anciano": (["anciano", "abuelo", "viejo", "sabio"], ["elder", "old man", "sage"])}
    poses_es = {"de_pie": ("de pie", "standing"), "corriendo": ("corriendo", "running"), "atacando": ("atacando", "attacking"), "sentado": ("sentado", "sitting")}
    for t, ps in [("guerrero", POSES), ("mago", ["de_pie", "atacando", "sentado"]), ("arquero", ["de_pie", "atacando", "corriendo"]), ("nino", ["de_pie", "corriendo", "sentado"]), ("anciano", ["de_pie", "sentado"])]:
        for p in ps: add(f"{t}_{p}", "personaje", nombres[t][0] + [poses_es[p][0]], nombres[t][1] + [poses_es[p][1]], persona(t, p))
    # criaturas
    add("dragon", "criatura", ["dragón", "dragon", "reptil alado"], ["dragon", "wyvern"], [
        E("cuerpo", 50, 62, 22, 13, [50, 62]), P("cuello", [(62, 55), (72, 30), (79, 33), (70, 60)], [66, 58]), E("cabeza", 80, 28, 9, 6, [74, 32]),
        P("ala", [(45, 52), (30, 15), (55, 30), (62, 50)], [50, 52]), P("cola", [(30, 62), (8, 75), (4, 68), (12, 72), (32, 70)], [32, 65]),
        miembro("pata_del", (62, 70), 5, 22, 6), miembro("pata_tras", (38, 70), -5, 22, 7), P("cuernos", [(78, 23), (74, 13), (82, 22)], [80, 25])])
    add("lobo", "criatura", ["lobo", "perro", "zorro"], ["wolf", "dog", "fox"], [
        E("cuerpo", 48, 60, 24, 11, [48, 60]), P("cabeza", [(68, 52), (88, 50), (93, 56), (80, 62), (70, 64)], [70, 56]), P("orejas", [(72, 50), (75, 38), (80, 50)], [76, 50]),
        P("cola", [(26, 56), (6, 44), (10, 52), (25, 64)], [26, 60]), miembro("pata_del1", (62, 66), 0, 28, 5), miembro("pata_del2", (56, 66), 8, 28, 5),
        miembro("pata_tras1", (34, 66), -6, 28, 5.5), miembro("pata_tras2", (40, 66), 4, 28, 5.5)])
    add("ave", "criatura", ["ave", "pájaro", "cuervo", "águila"], ["bird", "crow", "eagle"], [
        E("cuerpo", 50, 55, 18, 10, [50, 55]), E("cabeza", 70, 45, 7, 6, [66, 50]), P("pico", [(76, 43), (86, 46), (76, 48)], [76, 46]),
        P("ala", [(42, 50), (25, 15), (58, 45)], [48, 50]), P("cola", [(33, 54), (14, 62), (16, 50)], [33, 55]), miembro("pata", (52, 64), 0, 14, 2)])
    add("hormiga", "criatura", ["hormiga", "insecto", "obrera"], ["ant", "insect", "worker ant"], [
        E("abdomen", 24, 58, 15, 11, [36, 58]), E("torax", 46, 56, 9, 6, [46, 56]), E("cabeza", 64, 52, 9, 8, [56, 55]),
        T("antena1", (68, 45), (80, 28), 1.8), T("antena2", (63, 44), (70, 26), 1.8)] +
        [miembro(f"pata{i}", (40 + 5 * i, 60), -35 + 35 * i, 22, 2.2) for i in range(3)])
    add("escarabajo", "criatura", ["escarabajo", "bicho", "insecto"], ["beetle", "bug", "insect"], [
        E("caparazon", 50, 55, 24, 18, [50, 55]), E("cabeza", 50, 32, 9, 7, [50, 36]), T("cuerno", (50, 28), (50, 12), 3)] +
        [miembro(f"pata{i}", (30 if i < 3 else 70, 48 + 9 * (i % 3)), (-70 if i < 3 else 70), 16, 2.5) for i in range(6)])
    add("slime", "criatura", ["slime", "gelatina", "baba", "blob"], ["slime", "blob", "jelly"], [
        P("cuerpo", [(18, 95), (14, 75), (25, 52), (50, 40), (75, 52), (86, 75), (82, 95)], [50, 95]), E("gota", 72, 38, 4, 6, [72, 38])])
    add("golem", "criatura", ["gólem", "golem", "gigante de piedra"], ["golem", "stone giant"], [
        P("cabeza", [(42, 12), (58, 12), (60, 26), (40, 26)], [50, 28]), P("torso", [(28, 28), (72, 28), (66, 62), (34, 62)], [50, 62]),
        P("brazo_izq", [(18, 30), (30, 30), (28, 70), (14, 72)], [26, 32]), P("brazo_der", [(70, 30), (82, 30), (86, 72), (72, 70)], [74, 32]),
        P("pierna_izq", [(34, 62), (48, 62), (46, 95), (32, 95)], [40, 62]), P("pierna_der", [(52, 62), (66, 62), (68, 95), (54, 95)], [60, 62])])
    add("pez", "criatura", ["pez", "pescado"], ["fish"], [E("cuerpo", 50, 50, 26, 13, [50, 50]), P("cola", [(26, 50), (8, 36), (8, 64)], [26, 50]), P("aleta", [(46, 38), (56, 24), (62, 39)], [54, 39])])
    # edificios
    add("casa", "edificio", ["casa", "cabaña", "hogar"], ["house", "cottage", "home"], [P("muro", [(22, 95), (22, 55), (78, 55), (78, 95)], [50, 95]), P("techo", [(14, 57), (50, 25), (86, 57)], [50, 55]), P("chimenea", [(64, 40), (64, 26), (71, 26), (71, 46)], [67, 40])])
    add("torre", "edificio", ["torre", "faro", "atalaya"], ["tower", "lighthouse", "watchtower"], [P("cuerpo", [(38, 95), (40, 30), (60, 30), (62, 95)], [50, 95]), P("almenas", [(36, 30), (36, 22), (42, 22), (42, 26), (47, 26), (47, 22), (53, 22), (53, 26), (58, 26), (58, 22), (64, 22), (64, 30)], [50, 30]), P("techo", [(36, 22), (50, 4), (64, 22)], [50, 22])])
    add("castillo", "edificio", ["castillo", "fortaleza", "palacio"], ["castle", "fortress", "palace"], [P("muro", [(15, 95), (15, 55), (85, 55), (85, 95)], [50, 95]),
        P("torre_izq", [(8, 95), (8, 35), (24, 35), (24, 95)], [16, 95]), P("torre_der", [(76, 95), (76, 35), (92, 35), (92, 95)], [84, 95]), P("torre_central", [(40, 55), (40, 22), (60, 22), (60, 55)], [50, 55]),
        P("techo_izq", [(6, 35), (16, 18), (26, 35)], [16, 35]), P("techo_der", [(74, 35), (84, 18), (94, 35)], [84, 35]), P("techo_central", [(38, 22), (50, 4), (62, 22)], [50, 22])])
    add("tienda", "edificio", ["tienda", "carpa", "campamento"], ["tent", "camp"], [P("lona", [(12, 95), (50, 30), (88, 95)], [50, 95]), T("mastil", (50, 30), (50, 18), 2)])
    add("muralla", "edificio", ["muralla", "muro", "pared"], ["wall", "rampart"], [P("muro", [(4, 95), (4, 60)] + [(4 + 8 * i + d, 60 - (8 if (i % 2) else 0)) for i in range(12) for d in (0, 8)] + [(96, 60), (96, 95)], [50, 95])])
    add("puente", "edificio", ["puente"], ["bridge"], [P("arco", [(5, 60), (95, 60), (95, 95), (82, 95), (78, 78), (64, 70), (50, 68), (36, 70), (22, 78), (18, 95), (5, 95)], [50, 95])])
    # naturaleza
    add("arbol", "naturaleza", ["árbol", "arbol", "roble"], ["tree", "oak"], [P("tronco", [(45, 95), (47, 55), (53, 55), (55, 95)], [50, 95]), E("copa", 50, 38, 26, 22, [50, 55])])
    add("pino", "naturaleza", ["pino", "abeto", "conífera"], ["pine", "fir"], [P("tronco", [(47, 95), (47, 80), (53, 80), (53, 95)], [50, 95]), P("copa", [(22, 82), (50, 8), (78, 82)], [50, 82])])
    add("roca", "naturaleza", ["roca", "piedra", "peña"], ["rock", "stone", "boulder"], [P("roca", [(15, 95), (20, 70), (38, 55), (62, 58), (80, 72), (86, 95)], [50, 95])])
    add("montana", "naturaleza", ["montaña", "monte", "cerro"], ["mountain", "hill"], [P("monte", [(2, 95), (38, 25), (52, 45), (66, 32), (98, 95)], [50, 95])])
    add("nube", "naturaleza", ["nube", "cielo"], ["cloud", "sky"], [E("n1", 35, 50, 16, 11, [50, 55]), E("n2", 52, 42, 18, 14, [50, 55]), E("n3", 68, 52, 15, 10, [50, 55]), E("base", 52, 56, 30, 7, [50, 55])])
    add("hongo", "naturaleza", ["hongo", "seta", "champiñón"], ["mushroom", "toadstool"], [P("tallo", [(44, 95), (45, 55), (55, 55), (56, 95)], [50, 95]), P("sombrero", [(18, 58), (30, 34), (50, 26), (70, 34), (82, 58)], [50, 58])])
    add("luna", "naturaleza", ["luna", "noche"], ["moon", "night"], [P("luna", [(50 + 30 * math.cos(a), 50 + 30 * math.sin(a)) for a in np.linspace(-2.2, 2.2, 20)] + [(50 + 14 + 22 * math.cos(a), 50 + 22 * math.sin(a)) for a in np.linspace(2.1, -2.1, 20)], [50, 50])])
    # objetos
    add("espada", "objeto", ["espada", "sable", "arma"], ["sword", "blade", "weapon"], [P("hoja", [(46, 70), (46, 12), (50, 4), (54, 12), (54, 70)], [50, 72]), P("guarda", [(34, 70), (66, 70), (66, 76), (34, 76)], [50, 73]), P("mango", [(47, 76), (53, 76), (53, 92), (47, 92)], [50, 76])])
    add("escudo", "objeto", ["escudo", "blasón", "defensa"], ["shield", "crest"], [P("escudo", [(22, 14), (78, 14), (78, 50), (50, 92), (22, 50)], [50, 50])])
    add("cofre", "objeto", ["cofre", "tesoro", "baúl"], ["chest", "treasure", "trunk"], [P("caja", [(18, 95), (18, 58), (82, 58), (82, 95)], [50, 95]), P("tapa", [(18, 58), (20, 42), (50, 36), (80, 42), (82, 58)], [50, 58]), P("cerradura", [(46, 56), (54, 56), (54, 68), (46, 68)], [50, 62])])
    add("pocion", "objeto", ["poción", "pocion", "frasco", "botella"], ["potion", "flask", "bottle"], [E("frasco", 50, 66, 20, 22, [50, 66]), P("cuello", [(44, 46), (44, 26), (56, 26), (56, 46)], [50, 46]), P("tapon", [(42, 26), (42, 18), (58, 18), (58, 26)], [50, 26])])
    add("llave", "objeto", ["llave"], ["key"], [E("ojo", 30, 50, 14, 14, [30, 50]), P("vara", [(42, 47), (90, 47), (90, 53), (42, 53)], [42, 50]), P("dientes", [(76, 53), (76, 64), (82, 64), (82, 53), (86, 53), (86, 60), (90, 60), (90, 53)], [80, 53])])
    add("hacha", "objeto", ["hacha", "arma"], ["axe", "weapon"], [T("mango", (40, 92), (58, 12), 4), P("filo", [(54, 16), (82, 8), (86, 34), (60, 34)], [58, 20])])
    # globos de texto
    add("globo_dialogo", "globo", ["globo", "diálogo", "bocadillo", "habla"], ["speech balloon", "speech bubble"], [E("globo", 50, 40, 40, 26, [50, 40]), P("cola", [(36, 60), (26, 90), (52, 64)], [40, 62])])
    add("globo_pensamiento", "globo", ["pensamiento", "nube de pensamiento", "piensa"], ["thought bubble"], [E("globo", 52, 36, 38, 24, [52, 36]), E("b1", 30, 70, 7, 5, [30, 70]), E("b2", 20, 84, 4, 3, [20, 84])])
    add("globo_grito", "globo", ["grito", "exclamación", "explosión"], ["shout", "burst", "exclamation"], [P("estallido", [(50 + (40 if i % 2 == 0 else 26) * math.cos(a), 45 + (32 if i % 2 == 0 else 20) * math.sin(a)) for i, a in enumerate(np.linspace(0, 2 * math.pi, 25)[:-1])], [50, 45])])
    return B

# ---------- geometría ----------
def _rot(p, c, ang):
    a = math.radians(ang); x, y = p[0] - c[0], p[1] - c[1]
    return [c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)]

def poligono(parte):
    t = parte["tipo"]
    if t == "elipse":
        (cx, cy), (rx, ry) = parte["c"], parte["r"]; return [[cx + rx * math.cos(a), cy + ry * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 36)[:-1]]
    if t == "trazo":
        (ax, ay), (bx, by), w = parte["a"], parte["b"], parte["w"] / 2; d = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / d * w, (bx - ax) / d * w
        cap = lambda c, s: [[c[0] + w * math.cos(a), c[1] + w * math.sin(a)] for a in np.linspace(s, s + math.pi, 8)]
        ang = math.atan2(by - ay, bx - ax)
        return [[ax + nx, ay + ny]] + cap((bx, by), ang - math.pi / 2)[::-1][::-1] + [[ax - nx, ay - ny]] + cap((ax, ay), ang + math.pi / 2)
    return [list(p) for p in parte["pts"]]

def aplicar(sil, mods=None):
    """Devuelve lista de polígonos (coordenadas 0..100) con las modificaciones aplicadas."""
    m = mods or {}; polys = []
    for parte in sil["partes"]:
        pts = poligono(parte); piv = parte.get("pivote") or np.mean(pts, axis=0).tolist()
        f = m.get("partes", {}).get(parte["nombre"])
        if f: pts = [[piv[0] + (x - piv[0]) * f, piv[1] + (y - piv[1]) * f] for x, y in pts]
        g = m.get("pose", {}).get(parte["nombre"])
        if g: pts = [_rot(p, piv, g) for p in pts]
        dueno = parte.get("sigue"); g2 = m.get("pose", {}).get(dueno) if dueno else None
        if g2:
            pd = next(q for q in sil["partes"] if q["nombre"] == dueno)["pivote"]; pts = [_rot(p, pd, g2) for p in pts]
        polys.append(pts)
    sx, sy = m.get("prop", [1, 1]); e = m.get("escala", 1.0); r = m.get("rot", 0); c = [50, 95 if sil["categoria"] not in ("globo", "objeto", "naturaleza") or sil["id"] in ("arbol", "pino", "roca", "montana", "hongo", "cofre") else 50]
    out = []
    for pts in polys:
        q = []
        for x, y in pts:
            x, y = c[0] + (x - c[0]) * sx * e, c[1] + (y - c[1]) * sy * e
            if m.get("espejo"): x = 100 - x
            q.append(_rot([x, y], [50, 50], r) if r else [x, y])
        out.append(q)
    comb = m.get("combinar")
    if comb:
        otra = buscar_id(comb["id"]); e2 = comb.get("escala", 1.0)
        for pts in aplicar(otra, comb.get("mods")):
            out.append([[50 + (x - 50) * e2 + comb.get("dx", 0), 50 + (y - 50) * e2 + comb.get("dy", 0)] for x, y in pts])
    return out

def render(polys, tam=384, margen=0.04):
    im = Image.new("L", (tam, tam), 255); d = ImageDraw.Draw(im); k = tam * (1 - 2 * margen) / 100; o = tam * margen
    for pts in polys: d.polygon([(o + x * k, o + y * k) for x, y in pts], fill=0)
    return im

def svg(polys, titulo=""):
    paths = "".join('<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + ' Z"/>' for pts in polys)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><title>{titulo}</title><rect width="100" height="100" fill="white"/><g fill="black">{paths}</g></svg>'

# ---------- receta geométrica y modo contorno (10/11, etapas de dibujo) ----------
def _figura(parte):
    t = parte["tipo"]
    if t == "elipse": return "circulo" if abs(parte["r"][0] - parte["r"][1]) < 1e-6 else "elipse"
    if t == "trazo": return "rectangulo (linea gruesa)"
    n = len(parte["pts"]); return {3: "triangulo", 4: "cuadrilatero"}.get(n, f"poligono de {n} lados")

def receta(sil):
    """Lista de piezas como figuras geométricas: [{"pieza": "cabeza", "figura": "elipse"}, ...]."""
    s = buscar_id(sil) if isinstance(sil, str) else sil
    return [{"pieza": p["nombre"], "figura": _figura(p)} for p in s["partes"]]

def piezas(sil, mods=None):
    """Piezas con las modificaciones ya aplicadas: [(nombre, figura, puntos 0..100)]. Las copias operan sobre estas piezas."""
    s = buscar_id(sil) if isinstance(sil, str) else sil; polys = aplicar(s, mods); r = receta(s); out = []
    for i, pts in enumerate(polys):
        if i < len(r): out.append((r[i]["pieza"], r[i]["figura"], pts))
        else:
            c = (mods or {}).get("combinar", {}); rc = receta(c["id"]) if c else []; j = i - len(r)
            out.append((f"{c.get('id', 'extra')}.{rc[j]['pieza'] if j < len(rc) else j}", rc[j]["figura"] if j < len(rc) else "poligono", pts))
    return out

def _dibujo():
    d = os.path.join(os.path.dirname(DIR), "dibujo")
    if d not in sys.path: sys.path.insert(0, d)
    import silueta_geo, geometria; return silueta_geo, geometria

def contorno_img(sil, mods=None, tam=384, grosor=None, margen=0.04):
    """Imagen (array) en MODO CONTORNO: borde exterior grueso de la unión de las piezas, interior vacío."""
    SG, G = _dibujo(); k = tam * (1 - 2 * margen) / 100; o = tam * margen
    figs = [(n, G.poligono([(o + x * k, o + y * k) for x, y in pts])) for n, _, pts in piezas(sil, mods)]
    return SG.dibujar_contorno(figs, tam, tam, grosor or max(3, round(tam / 64))), figs

def contorno(i, salida, mods=None, grosor=None):
    """Copia (con modificaciones) en MODO CONTORNO -> PNG B/N + SVG al lado."""
    SG, _ = _dibujo(); tam = (mods or {}).get("tam", 384); g = grosor or max(3, round(tam / 64))
    img, figs = contorno_img(i, mods, tam, g); Image.fromarray(img).save(salida)
    open(os.path.splitext(salida)[0] + ".svg", "w", encoding="utf-8").write(SG.svg_contorno(figs, tam, tam, g))
    return salida

# ---------- índice ----------
_CACHE = None
def cargar():
    global _CACHE
    if _CACHE is None: _CACHE = json.load(open(IDX, encoding="utf-8"))
    return _CACHE

def buscar_id(i):
    for s in cargar():
        if s["id"] == i: return s
    raise KeyError(i)

def _norm(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")

def buscar(palabra):
    p = _norm(palabra); r = []; ex = []
    for s in cargar():
        txt = [_norm(x) for x in s["es"] + s["en"] + [s["id"], s["categoria"]]]
        pal = {w for t in txt for w in t.replace("_", " ").split()}
        if any(p == t for t in txt): ex.append(s["id"])
        elif p in pal or any(len(p) > 2 and len(w) > 2 and (w.startswith(p) or p.startswith(w)) for w in pal): r.append(s["id"])
    return list(dict.fromkeys(ex + r))

def copia(i, salida, mods=None):
    """Copia con modificaciones -> PNG B/N (y SVG al lado)."""
    s = buscar_id(i) if isinstance(i, str) else i; polys = aplicar(s, mods)
    im = render(polys, (mods or {}).get("tam", 384)); im.save(salida)
    open(os.path.splitext(salida)[0] + ".svg", "w", encoding="utf-8").write(svg(polys, s["id"]))
    return salida

def construir():
    global _CACHE
    B = biblioteca(); _CACHE = B; os.makedirs(os.path.join(DIR, "svg"), exist_ok=True); os.makedirs(os.path.join(DIR, "png"), exist_ok=True)
    for s in B:
        polys = aplicar(s); open(os.path.join(DIR, "svg", s["id"] + ".svg"), "w", encoding="utf-8").write(svg(polys, s["id"]))
        render(polys, 256).save(os.path.join(DIR, "png", s["id"] + ".png"))
    os.makedirs(os.path.join(DIR, "png_contorno"), exist_ok=True); os.makedirs(os.path.join(DIR, "svg_contorno"), exist_ok=True)
    for s in B:  # modo contorno (las rellenas de png/ y svg/ se mantienen)
        contorno(s, os.path.join(DIR, "png_contorno", s["id"] + ".png"), {"tam": 256})
        os.replace(os.path.join(DIR, "png_contorno", s["id"] + ".svg"), os.path.join(DIR, "svg_contorno", s["id"] + ".svg"))
    tmp = IDX + ".tmp"; json.dump(B, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, IDX)
    open(os.path.join(DIR, "fuentes_licencias.csv"), "w", encoding="utf-8").write(
        "id,fuente,licencia\n" + "".join(f"{s['id']},generada por código (siluetas.py; Waix 10/11/2026),original sin copyright (CC0)\n" for s in B))
    return len(B)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__ if __doc__ else "uso: construir | buscar <palabra> | copia <id> <salida.png> [json]"); sys.exit(2)
    if a[0] == "construir": print("siluetas:", construir())
    elif a[0] == "buscar": print(json.dumps(buscar(" ".join(a[1:])), ensure_ascii=False))
    elif a[0] == "copia": print(copia(a[1], a[2], json.loads(a[3]) if len(a) > 3 else None))
    elif a[0] == "contorno": print(contorno(a[1], a[2], json.loads(a[3]) if len(a) > 3 else None))
    elif a[0] == "receta": print(json.dumps(receta(a[1]), ensure_ascii=False))
