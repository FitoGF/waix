# Etapa 3 — SILUETA COMO CONJUNTO GEOMÉTRICO (Waix, 10/11/2026).
# Una silueta es una RECETA de figuras (etapa 2). Se dibuja SOLO EL BORDE EXTERIOR de la unión de las figuras:
# sin relleno y sin las líneas internas donde las piezas se superponen. Trazo GRUESO para el contorno exterior, FINO para detalles.
import numpy as np
import trazos as T, geometria as G, medidor as M

def receta_personaje(cx=100, suelo=185, alto=150, brazos=(25, -25)):
    """Personaje = círculo (cabeza) + rectángulo (torso) + rectángulos finos (brazos y piernas)."""
    k = alto / 150; cab = 15 * k; hy = suelo - alto + cab; tor_y = hy + cab - 3 * k; tor_h = 50 * k; cad = tor_y + tor_h
    figs = [("cabeza", G.circulo(cx, hy, cab)), ("torso", G.rectangulo(cx - 16 * k, tor_y, 32 * k, tor_h))]
    for n, s, a in (("brazo_izq", -1, brazos[0]), ("brazo_der", 1, brazos[1])):
        figs.append((n, G.rotar(G.rectangulo(cx + s * 22 * k - 7 * k, tor_y, 14 * k, 48 * k), a, (cx + s * 22 * k, tor_y + 3 * k))))
    for n, s in (("pierna_izq", -1), ("pierna_der", 1)):
        figs.append((n, G.rectangulo(cx + s * 9 * k - 7 * k, cad - 2 * k, 14 * k, suelo - cad + 2 * k)))
    return figs

def receta_casa(x=45, y=75, lado=110):
    """Casa = cuadrado + triángulo (techo) + rectángulo (chimenea)."""
    return [("paredes", G.cuadrado(x, y, lado)), ("techo", G.triangulo((x - 15, y + 2), (x + lado + 15, y + 2), (x + lado / 2, y - 60))),
            ("chimenea", G.rectangulo(x + lado * 0.68, y - 50, 16, 40))]

def receta_arbol(cx=100, suelo=185):
    """Árbol = círculo (copa) + 2 círculos chicos + rectángulo (tronco)."""
    return [("tronco", G.rectangulo(cx - 12, suelo - 75, 24, 75)), ("copa", G.circulo(cx, suelo - 105, 50)),
            ("copa_izq", G.circulo(cx - 40, suelo - 85, 30)), ("copa_der", G.circulo(cx + 40, suelo - 85, 30))]

def receta_dragon(cx=100, cy=120):
    """Dragón = elipses (cuerpo, cuello, cabeza, patas) + triángulos (ala, cola, cuernos)."""
    return [("cuerpo", G.elipse(cx, cy, 50, 28)), ("cuello", G.elipse(cx + 45, cy - 30, 12, 32, 35)), ("cabeza", G.elipse(cx + 70, cy - 60, 20, 12, -10)),
            ("ala", G.triangulo((cx - 15, cy - 20), (cx + 20, cy - 15), (cx - 30, cy - 85))), ("cola", G.triangulo((cx - 40, cy - 8), (cx - 40, cy + 12), (cx - 95, cy + 25))),
            ("cuerno", G.triangulo((cx + 62, cy - 68), (cx + 72, cy - 70), (cx + 58, cy - 92))),
            ("pata_del", G.elipse(cx + 25, cy + 30, 9, 20)), ("pata_tras", G.elipse(cx - 25, cy + 30, 9, 20))]

RECETAS = {"personaje": receta_personaje, "casa": receta_casa, "arbol": receta_arbol, "dragon": receta_dragon}

def dibujar_contorno(figs, ancho=200, alto=200, grosor=5, detalles=None, grosor_detalle=2):
    """Dibuja el BORDE EXTERIOR de la unión de las figuras (grueso). 'detalles' = figuras extra con trazo FINO."""
    img = T.lienzo(ancho, alto); fs = [f for _, f in figs] if figs and isinstance(figs[0], tuple) else figs
    G.union_contorno(img, fs, grosor)
    for f in (detalles or []): G.dibujar(img, f[1] if isinstance(f, tuple) else f, grosor_detalle)
    return img

def dibujar_piezas(figs, ancho=200, alto=200, grosor=1):
    """Las piezas por separado, cada una en contorno fino (para mostrar cómo se arma la silueta)."""
    img = T.lienzo(ancho, alto)
    for _, f in figs: G.dibujar(img, f, grosor)
    return img

def svg_contorno(figs, ancho=200, alto=200, grosor=5):
    """SVG del borde exterior: primero todas las piezas con trazo negro de 2×grosor, después todas rellenas de blanco encima
    (así se tapan las líneas internas y queda solo el borde de la unión)."""
    fs = [f for _, f in figs] if figs and isinstance(figs[0], tuple) else figs
    d = lambda f: "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in f["pts"]) + " Z"
    neg = "".join(f'<path d="{d(f)}" fill="black" stroke="black" stroke-width="{2 * grosor}" stroke-linejoin="round"/>' for f in fs if f["cerrada"])
    bla = "".join(f'<path d="{d(f)}" fill="white" stroke="none"/>' for f in fs if f["cerrada"])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}"><rect width="{ancho}" height="{alto}" fill="white"/>'
            f'<g transform="translate(0,0)">{neg}{bla}</g></svg>').replace('stroke-width="', 'stroke-width="', 1)

def verificar(m, grosor_min=4):
    """Prueba de la etapa 3 sobre los píxeles: contorno cerrado, interior vacío, sin líneas internas, contorno grueso."""
    m = M.mascara(m); cerr = M.es_cerrado(m); vac, tinta = M.interior_vacio(m); lejos = M.tinta_lejos_del_borde(m); g = M.grosor(m)
    ok = cerr and vac and lejos < 0.02 and g >= grosor_min - 1
    return ok, {"cerrado": cerr, "interior_vacio": vac, "tinta_interior": round(tinta, 4), "lineas_internas": round(lejos, 4), "grosor": round(g, 1)}
