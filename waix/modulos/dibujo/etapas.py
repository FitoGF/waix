# Currículo de dibujo POR ETAPAS (Waix, 10/11/2026). Cada etapa: manual corto (etapaN_*.md), módulo, ejercicios y examen.
# El examen dibuja con los módulos y MIDE LOS PÍXELES con medidor.py. Una etapa se desbloquea solo si la anterior está aprobada.
#   python etapas.py estado | examen <n> [carpeta_salida] | plan
import json, math, os, random, sys, time
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, DIR)
import numpy as np
import trazos as T, medidor as M, geometria as G, silueta_geo as SG

ETAPAS = {1: ("trazos", "etapa1_trazos.md"), 2: ("geometria", "etapa2_geometria.md"), 3: ("silueta_contorno", "etapa3_silueta.md")}
SIGUIENTES = {4: "línea interna y detalle", 5: "valores y sombras", 6: "color plano", 7: "luces", 8: "texto (globos y rotulado)"}
EST = os.path.expanduser(os.environ.get("DIBUJO_ESTADO", "~/waix/work/dibujo_etapas/estado.json"))

def estado():
    try: return json.load(open(EST))
    except Exception: return {"aprobadas": [], "historial": []}

def _guardar(e):
    os.makedirs(os.path.dirname(EST), exist_ok=True); tmp = EST + ".tmp"; json.dump(e, open(tmp, "w"), ensure_ascii=False, indent=1); os.replace(tmp, EST)

def desbloqueada(n):
    return n == 1 or (n - 1) in estado()["aprobadas"]

# ---------- exámenes (cada prueba = (nombre, ok, detalle)) ----------
def _examen1(out, rnd):
    P = []
    for N in rnd.sample([1, 2, 3, 4, 5, 6, 8, 10, 12], 4):           # grosor N px, ángulo al azar → el medidor confirma ±1
        a = math.radians(rnd.uniform(0, 180)); im = T.lienzo(); T.linea(im, (100 - 70 * math.cos(a), 100 - 70 * math.sin(a)), (100 + 70 * math.cos(a), 100 + 70 * math.sin(a)), N)
        g = M.grosor(im); P.append((f"línea de {N} px", abs(g - N) <= 1, f"medido {g:.1f}")); T.guardar(im, f"{out}/linea_{N}px.png")
    fi = T.linea(T.lienzo(), (20, 100), (180, 100), 2); gr = T.linea(T.lienzo(), (20, 100), (180, 100), 8)
    P.append(("distingue fino/grueso", M.clase(M.grosor(fi)) == "fino" and M.clase(M.grosor(gr)) == "grueso", f"{M.clase(M.grosor(fi))}/{M.clase(M.grosor(gr))}"))
    cv = T.curva(T.lienzo(), [(20, 160), (60, 20), (140, 180), (180, 40)], 3); T.guardar(cv, f"{out}/bezier.png")
    ys, xs = np.nonzero(M.mascara(cv)); dev = np.abs((ys - 160) - (xs - 20) * (40 - 160) / 160).max()
    P.append(("curva Bézier continua y abierta", M.n_tramos(cv) == 1 and not M.es_cerrado(cv) and dev > 10, f"tramos={M.n_tramos(cv)} desvío={dev:.0f}px"))
    pr = T.trazo_presion(T.lienzo(), T.bezier_puntos((20, 150), (100, 10), (180, 150)), 1, 10, 1); T.guardar(pr, f"{out}/presion.png")
    gi, gm, gf = M.grosor_en(pr, 21, 149), M.grosor_en(pr, 100, 80), M.grosor_en(pr, 179, 149)
    P.append(("presión variable (crece y decrece)", gm >= 2 * max(gi, gf), f"ini={gi:.1f} medio={gm:.1f} fin={gf:.1f}"))
    P.append(("puntas afinadas", max(gi, gf) <= 2.5, f"puntas {gi:.1f}/{gf:.1f} px"))
    co = T.polilinea(T.lienzo(), [(20, 100), (180, 100)], 3); cu = T.trazo_cortado(T.lienzo(), [(20, 100), (180, 100)], 3); T.guardar(cu, f"{out}/cortado.png")
    P.append(("continuo vs cortado", M.n_tramos(co) == 1 and M.n_tramos(cu) >= 5, f"continuo={M.n_tramos(co)} cortado={M.n_tramos(cu)} tramos"))
    ct = T.contorno(T.lienzo(), [(30, 30), (170, 40), (160, 170), (40, 160)], 5); li = T.linea(T.lienzo(), (60, 100), (140, 100), 2)
    ambos = T.linea(ct.copy(), (60, 100), (140, 100), 2); T.guardar(ambos, f"{out}/contorno_y_linea_interna.png")
    P.append(("contorno (cerrado) vs línea interna (abierta)", M.es_cerrado(ct) and not M.es_cerrado(li) and M.lineas_internas(ambos) > 0.02, f"contorno cerrado={M.es_cerrado(ct)} línea cerrada={M.es_cerrado(li)} interna={M.lineas_internas(ambos):.3f}"))
    return P

def _examen2(out, rnd):
    P = []
    x, y, r = rnd.randint(70, 130), rnd.randint(70, 130), rnd.randint(25, 55); im = G.dibujar(T.lienzo(), G.circulo(x, y, r), 3); T.guardar(im, f"{out}/circulo.png")
    ok, det = G.verificar_circulo(im, x, y, r); P.append((f"círculo r={r} en ({x},{y})", ok and M.interior_vacio(im)[0], det))
    figs = {"circulo": G.circulo(100, 100, 45), "elipse": G.elipse(100, 100, 70, 35), "triangulo": G.triangulo((30, 160), (170, 160), (100, 35)),
            "cuadrado": G.cuadrado(55, 55, 90), "rectangulo": G.rectangulo(30, 65, 140, 70)}
    for n, f in figs.items():   # transformaciones al azar: rotación, escala, espejo, traslación (la figura sigue siendo la misma)
        g = G.trasladar(G.espejo(G.escalar(G.rotar(f, rnd.uniform(-40, 40)), rnd.uniform(0.75, 1.05))), rnd.uniform(-8, 8), rnd.uniform(-8, 8))
        im = G.dibujar(T.lienzo(), g, rnd.choice([2, 3, 5])); T.guardar(im, f"{out}/{n}.png"); rec = G.reconocer(im)
        P.append((f"reconoce {n} transformado", rec == n and M.interior_vacio(im)[0], f"reconocido={rec}, sin relleno={M.interior_vacio(im)[0]}"))
    pr = G.dibujar(T.lienzo(), G.proporcion(G.rectangulo(70, 50, 60, 60), 2.0), 2); ys, xs = np.nonzero(M.mascara(pr)); asp = np.ptp(xs) / max(np.ptp(ys), 1)
    P.append(("proporción 2:1", abs(asp - 2) < 0.15, f"ancho/alto={asp:.2f}"))
    ar = G.dibujar(T.lienzo(), G.arco(100, 100, 60, 200, 340), 3); P.append(("arco abierto", not M.es_cerrado(ar) and M.n_tramos(ar) == 1, f"cerrado={M.es_cerrado(ar)}"))
    an = G.angulo((60, 150), 0, 50, 100); P.append(("ángulo de 50°", abs(an["abertura"] - 50) < 1e-6, f"abertura={an['abertura']}"))
    un = G.union_contorno(T.lienzo(), [G.circulo(80, 100, 45), G.circulo(130, 100, 45)], 4); T.guardar(un, f"{out}/union.png")
    sp = G.dibujar(G.dibujar(T.lienzo(), G.circulo(80, 100, 45), 4), G.circulo(130, 100, 45), 4); T.guardar(sp, f"{out}/superposicion.png")
    P.append(("unión: solo el borde exterior", M.es_cerrado(un) and M.tinta_lejos_del_borde(un) < 0.02 and M.tinta_lejos_del_borde(sp) > 0.1,
              f"unión internas={M.tinta_lejos_del_borde(un):.3f}; superpuestas internas={M.tinta_lejos_del_borde(sp):.3f}"))
    return P

def _examen3(out, rnd):
    P = []
    for n, f in SG.RECETAS.items():
        figs = f(); im = SG.dibujar_contorno(figs); T.guardar(im, f"{out}/{n}_contorno.png"); T.guardar(SG.dibujar_piezas(figs), f"{out}/{n}_piezas.png")
        ok, d = SG.verificar(im); P.append((f"silueta {n} = {len(figs)} figuras, solo contorno", ok, json.dumps(d, ensure_ascii=False)))
    ok, d = SG.verificar(SG.dibujar_piezas(SG.receta_casa(), grosor=5)); P.append(("detecta piezas sin unir (con líneas internas)", not ok, json.dumps(d, ensure_ascii=False)))
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(DIR), "siluetas")); import siluetas as S
        for i in rnd.sample([s["id"] for s in S.cargar()], 3):
            mods = rnd.choice([{"espejo": True, "rot": 8}, {"rot": 12}, {"prop": [0.85, 1.0]}, {"escala": 0.8, "rot": -6}])
            a, _ = S.contorno_img(i, {"tam": 256}); b, _ = S.contorno_img(i, dict(mods, tam=256)); T.guardar(b, f"{out}/dic_{i}.png")
            okb, d = SG.verificar(b); dif = float((a != b).mean())
            P.append((f"diccionario: {i} {json.dumps(mods)} en contorno", okb and dif > 0.005, f"{json.dumps(d, ensure_ascii=False)} dif={dif:.3f}"))
    except Exception as e: P.append(("diccionario de siluetas", False, repr(e)[:200]))
    return P

def examen(n, out=None, semilla=None):
    n = int(n)
    if n not in ETAPAS: return {"etapa": n, "resultado": "NO_EXISTE", "siguientes": SIGUIENTES}
    if not desbloqueada(n): return {"etapa": n, "resultado": "BLOQUEADA", "motivo": f"primero aprobar la etapa {n - 1}"}
    out = out or os.path.join(os.path.dirname(EST), f"etapa{n}"); os.makedirs(out, exist_ok=True)
    sem = semilla if semilla is not None else int(time.time()); rnd = random.Random(sem); t0 = time.time()
    P = [(a, bool(b), str(c)) for a, b, c in {1: _examen1, 2: _examen2, 3: _examen3}[n](out, rnd)]; ok = all(p[1] for p in P)
    r = {"etapa": n, "nombre": ETAPAS[n][0], "resultado": "APROBADA" if ok else "REPROBADA", "aprobadas": sum(p[1] for p in P), "total": len(P),
         "semilla": sem, "seg": round(time.time() - t0, 2), "carpeta": out, "pruebas": [{"prueba": a, "ok": bool(b), "detalle": c} for a, b, c in P]}
    e = estado(); e["historial"].append({"t": time.strftime("%Y-%m-%d %H:%M:%S"), "etapa": n, "resultado": r["resultado"], "aprobadas": r["aprobadas"], "total": r["total"]})
    if ok and n not in e["aprobadas"]: e["aprobadas"] = sorted(e["aprobadas"] + [n])
    _guardar(e); json.dump(r, open(os.path.join(out, "examen.json"), "w"), ensure_ascii=False, indent=1)
    return r

if __name__ == "__main__":
    a = sys.argv[1:] or ["estado"]
    if a[0] == "estado": e = estado(); print(json.dumps({"aprobadas": e["aprobadas"], "desbloqueadas": [k for k in ETAPAS if desbloqueada(k)], "siguientes_sin_hacer": SIGUIENTES}, ensure_ascii=False))
    elif a[0] == "examen":
        r = examen(a[1], a[2] if len(a) > 2 else None)
        for p in r.get("pruebas", []): print(("✔" if p["ok"] else "✘"), p["prueba"], "—", p["detalle"])
        print(r["resultado"], r.get("etapa"), f"{r.get('aprobadas', 0)}/{r.get('total', 0)}", r.get("motivo", ""))
    elif a[0] == "plan": print(open(os.path.join(DIR, "plan.md"), encoding="utf-8").read())
