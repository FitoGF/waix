#!/usr/bin/env python3
"""Auto-revisión + conexión de proyectos terminados con permiso del mentor.

OK FitoGF 17/11 11:18; 25/11: «La regla era para que ustedes, como autónomos, dieran ese permiso».
Toma proyectos «propuesto» y también «aprobado» con todos los pasos ok.
Solo copia si es SEGURO: el archivo de la app no cambió desde que el proyecto tomó su copia base.
Si cambió (p.ej. waix-api.py / index.html, que se editan a diario) NO copia: marca
pr["conectar_a_mano"] y lo anota para el mentor. Tras copiar: compila + prueba la API; si falla, vuelve atrás.

Uso: python ~/waix/bin/auto_revision_mentor.py [--dry-run] [--slug X] [--por mentor-auto] [--silent]
No borra, no instala APK, no toca Titiritero pasos 7-8, ni destinos fuera de ~/waix.
"""
from __future__ import annotations
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, time, urllib.request
from datetime import datetime, timezone, timedelta

HOME = os.path.expanduser("~")
WAIX = os.path.realpath(os.path.join(HOME, "waix"))
PDIR = os.path.join(HOME, ".waix", "entrenamiento", "proyectos")
PM = os.path.join(HOME, ".waix", "entrenamiento", "para_mentor.md")
OKDIR = os.path.join(HOME, ".waix")
LOG = os.path.join(HOME, "waix", "work", "implementar.log")
BKDIR = os.path.join(HOME, "waix", "work", "backups")
MANO = os.path.join(HOME, "waix", "work", "conectar_a_mano.md")
CANAL = os.path.join(HOME, ".waix", "equipo", "canal.md")
API = os.path.join(HOME, "waix", "bin", "waix-api.py")
SALUD = "http://127.0.0.1:8787/api/status"
SP = timezone(timedelta(hours=-3))
BLOQUEADOS = {("titiritero", 7), ("titiritero", 8)}
HOLGURA = 5  # segundos de margen al comparar fechas


def _hora():
    return datetime.now(SP).strftime("%Y-%m-%dT%H:%M-03:00")


def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _load(slug):
    path = os.path.join(PDIR, slug + ".json")
    with open(path, encoding="utf-8") as f:
        pr = json.load(f)
    pr["slug"] = pr.get("slug") or slug
    return pr, path


def _destinos(pr):
    d = pr.get("destino") or []
    if isinstance(d, str):
        d = [d]
    return [os.path.expanduser(x) for x in d if isinstance(x, str) and x and x not in ("/", ".")]


def _wd(pr):
    return os.path.expanduser(pr.get("dir") or os.path.join(HOME, "waix", "work", "proyecto_" + pr["slug"]))


def _todos_ok(pr):
    pasos = pr.get("pasos") or []
    return bool(pasos) and all(x.get("estado") == "ok" for x in pasos)


def _conviene(pr):
    slug = pr["slug"]
    if slug == "piano_apk":
        return False, "instalar APK requiere OK explícito"
    dest = _destinos(pr)
    if not dest:
        return False, "sin destino (ya debería estar en produccion)"
    for d in dest:
        rd = os.path.realpath(d)
        if not rd.startswith(WAIX + os.sep):
            return False, f"destino fuera de waix: {d}"
        if d.lower().endswith(".apk"):
            return False, "destino APK"
    for i, pa in enumerate(pr.get("pasos") or [], 1):
        if (slug, i) in BLOQUEADOS and pa.get("estado") != "ok":
            return False, "Titiritero 7-8 bloqueado"
    if slug == "titiritero":
        return False, "Titiritero: se conecta a mano"
    if not _todos_ok(pr):
        return False, "aún hay pasos pendientes"
    return True, "ok"


def _aplicados_log():
    """slugs con 'aplicado' en implementar.log."""
    s = set()
    try:
        for ln in open(LOG, encoding="utf-8", errors="ignore"):
            try:
                j = json.loads(ln)
            except Exception:
                continue
            if j.get("resultado") == "aplicado":
                s.add(j.get("slug"))
    except FileNotFoundError:
        pass
    return s


def _manifiesto_reciente(dest, desde):
    """Último manifiesto de copia_seguridad (autodiag) de ese archivo, tomado después de 'desde'."""
    mejor = None
    for mp in glob.glob(os.path.join(BKDIR, os.path.basename(dest) + ".*.manifiesto.json")):
        try:
            m = json.load(open(mp, encoding="utf-8"))
            if os.path.realpath(m.get("original", "")) != os.path.realpath(dest):
                continue
            t = time.mktime(time.strptime(m["t"], "%Y-%m-%d %H:%M:%S"))
        except Exception:
            continue
        if t >= desde and (mejor is None or t > mejor[0]):
            mejor = (t, m)
    return mejor


def _nombres_py(p):
    try:
        src = open(p, encoding="utf-8", errors="ignore").read()
    except Exception:
        return set()
    return set(re.findall(r"^(?:def|class)\s+([A-Za-z_]\w*)", src, re.M))


def _evaluar_destino(pr, origen, dest):
    """Devuelve (estado, motivo). estado: nuevo | igual | contenido | seguro | cambio."""
    if not os.path.exists(dest):
        return "nuevo", "archivo nuevo en la app"
    if os.path.isdir(dest):
        return "cambio", "el destino es una carpeta"
    so, sd = _sha(origen), _sha(dest)
    if so == sd:
        return "igual", "la app ya tiene esta versión"
    if dest.endswith(".py"):
        n = _nombres_py(origen)
        if n and n <= _nombres_py(dest):
            return "contenido", "la app ya tiene sus funciones (" + ", ".join(sorted(n)[:5]) + ")"
    base_t = float(pr.get("creado") or 0)
    mt = os.path.getmtime(dest)
    if not base_t:
        return "cambio", "no se sabe cuándo el proyecto tomó su copia base"
    if mt > base_t + HOLGURA:
        return "cambio", "la app cambió después de que el proyecto tomó su copia (" + time.strftime("%d/%m %H:%M", time.localtime(mt)) + ")"
    man = _manifiesto_reciente(dest, base_t)
    if man and man[1].get("sha256_original") and man[1]["sha256_original"] != sd:
        return "cambio", "no coincide con la copia de seguridad del cierre"
    try:
        if os.path.getsize(origen) < 0.5 * os.path.getsize(dest):
            return "cambio", "la versión del proyecto es un pedazo, no el archivo entero"
    except OSError:
        pass
    return "seguro", "la app no cambió desde la copia base"


def _analizar(pr):
    """Plan seguro o motivo para conectar a mano."""
    sys.path.insert(0, os.path.join(HOME, "waix", "bin"))
    import implementar
    wd = _wd(pr)
    dests = _destinos(pr)
    plan = implementar.plan(wd, dests)
    detalle = []
    for o, d in plan:
        e, m = _evaluar_destino(pr, o, d)
        detalle.append({"destino": d, "estado": e, "motivo": m})
    return wd, dests, plan, detalle


# ---------- verificación y API ----------

def _api_ok(espera=40):
    t0 = time.time()
    while time.time() - t0 < espera:
        try:
            with urllib.request.urlopen(SALUD, timeout=8) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(3)
    return False


def _api_pid():
    out = subprocess.run(["ps", "-eo", "pid,args"], capture_output=True, text=True).stdout
    for ln in out.splitlines()[1:]:
        parts = ln.strip().split(None, 1)
        if len(parts) == 2 and "waix-api.py" in parts[1] and "auto_revision" not in parts[1]:
            return int(parts[0])
    return None


def _reiniciar_api():
    pid = _api_pid()
    if pid:
        try:
            os.kill(pid, 15)
        except Exception:
            pass
        time.sleep(3)
    logf = os.path.join(HOME, "waix", "logs", "api.log")
    os.makedirs(os.path.dirname(logf), exist_ok=True)
    subprocess.Popen(["python", API], cwd=HOME, stdout=open(logf, "a"), stderr=subprocess.STDOUT,
                     stdin=subprocess.DEVNULL, start_new_session=True)
    return _api_ok(60)


def _sintaxis(dests):
    import py_compile
    for d in dests:
        try:
            if d.endswith(".py"):
                py_compile.compile(d, doraise=True)
            elif d.endswith(".sh"):
                if subprocess.run(["sh", "-n", d], capture_output=True, timeout=20).returncode:
                    return False
            elif d.endswith(".js") and shutil.which("node"):
                if subprocess.run(["node", "--check", d], capture_output=True, timeout=30).returncode:
                    return False
            elif d.endswith(".json"):
                json.load(open(d, encoding="utf-8"))
        except Exception:
            return False
    return True


def _verificador(dests):
    toca_api = any(os.path.realpath(d) == os.path.realpath(API) for d in dests)
    estado = {"reinicio": False}

    def verificar():
        if not _sintaxis(dests):
            return False
        if toca_api:
            estado["reinicio"] = True
            return _reiniciar_api()
        return _api_ok(20)
    return verificar, estado


# ---------- anotar ----------

def _anotar_mano(pr, detalle, dry):
    malos = [x for x in detalle if x["estado"] == "cambio"]
    if dry:
        return
    pr["conectar_a_mano"] = {"t": time.time(), "hora": _hora(), "por": "auto_revision_mentor",
                             "destinos": malos, "nota": "La app cambió después de la copia del proyecto: el mentor debe mezclar a mano."}
    lin = (f"\n- [{time.strftime('%d/%m %H:%M')}] 🔧 Proyecto «{pr['slug']}» terminado pero NO conectado solo: "
           + "; ".join(f"{os.path.basename(x['destino'])}: {x['motivo']}" for x in malos)
           + f". Mezclar a mano desde {_wd(pr)} (*.ultimo_aprobado).\n")
    for f in (MANO, PM):
        try:
            with open(f, "a", encoding="utf-8") as fh:
                fh.write(lin)
        except Exception:
            pass


def _a_produccion(pr, nota):
    import proyectos as P
    pr["estado"] = "produccion"
    pr.setdefault("completado_t", time.time())
    pr.pop("conectar_a_mano", None)
    pr["conexion"] = {"t": time.time(), "por": "auto_revision_mentor", "nota": nota}
    try:
        import mis_proyectos as MP
        if MP.registrar(pr["slug"]):
            pr.pop("sin_uso", None)
    except Exception:
        pass
    P.guardar(pr)


def revisar(slug=None, dry_run=False, por="mentor-auto", reintentar=False):
    sys.path.insert(0, os.path.join(HOME, "waix", "bin"))
    import integra, implementar

    aplicados = _aplicados_log()
    hechos = []
    for name in sorted(os.listdir(PDIR)):
        if not name.endswith(".json"):
            continue
        s = name[:-5]
        if slug and s != slug:
            continue
        try:
            pr, path = _load(s)
        except Exception:
            continue
        est = pr.get("estado")
        if est not in ("propuesto", "aprobado"):
            continue
        if est == "aprobado" and not _todos_ok(pr):
            continue
        if pr.get("conectar_a_mano") and not reintentar and not slug:
            continue  # ya anotado; espera al mentor
        ok, motivo = _conviene(pr)
        if not ok:
            hechos.append({"slug": s, "accion": "omitido", "motivo": motivo})
            continue
        wd, dests, plan, detalle = _analizar(pr)
        estados = {x["estado"] for x in detalle}
        if not plan:
            if s in aplicados:
                acc, mot = "ya_conectado", "implementar.log ya dice «aplicado»"
            else:
                acc, mot = "conectar_a_mano", "no hay versión aprobada (*.ultimo_aprobado) para copiar"
                detalle = [{"destino": d, "estado": "cambio", "motivo": "sin archivo aprobado"} for d in dests]
        elif "cambio" in estados:
            if s in aplicados and estados <= {"cambio", "igual", "contenido"} and all(
                    os.path.getmtime(x["destino"]) > float(pr.get("creado") or 0) for x in detalle if x["estado"] == "cambio"):
                acc, mot = "ya_conectado", "ya se aplicó antes (implementar.log) y la app siguió mejorando después"
            else:
                acc, mot = "conectar_a_mano", "la app cambió después de la copia del proyecto"
        elif estados <= {"igual", "contenido"}:
            acc, mot = "ya_conectado", "la app ya tiene lo del proyecto"
        else:
            acc, mot = "conectar", "copia segura"
        h = {"slug": s, "estado": est, "accion": acc, "motivo": mot,
             "destinos": [f"{os.path.basename(x['destino'])}: {x['estado']} ({x['motivo']})" for x in detalle]}
        if dry_run:
            h["accion"] = "dry-run:" + acc
            hechos.append(h)
            continue
        shutil.copy2(path, path + f".bak-autoimpl-{time.strftime('%Y%m%d%H%M%S')}")
        if acc == "ya_conectado":
            _a_produccion(pr, mot)
        elif acc == "conectar_a_mano":
            _anotar_mano(pr, detalle, dry=False)
            import proyectos as P
            P.guardar(pr)
        else:
            seguros = [d for o, d in plan if any(x["destino"] == d and x["estado"] in ("nuevo", "seguro") for x in detalle)]
            okp = os.path.join(OKDIR, f"ok_implementar_{s}")
            with open(okp, "w", encoding="utf-8") as f:
                f.write(f"{por} {_hora()}\n")
            verificar, st = _verificador(seguros)
            try:
                r = implementar.implementar(s, wd, seguros, OKDIR, verificar=verificar)
            except Exception as e:
                r = f"error: {e}"
            if r != "aplicado" and st["reinicio"]:
                _reiniciar_api()  # quedó la copia anterior: volver a levantar la API con ella
            try:
                integra.registrar(LOG, s, r)
            except Exception:
                pass
            pr2, _ = _load(s)
            if r == "aplicado":
                _a_produccion(pr2, "conectado solo por " + por)
                h["accion"] = "implementado"
            else:
                h["accion"] = "fallo"; h["motivo"] = f"{r}; se volvió atrás"
                if os.path.exists(okp):
                    os.remove(okp)  # permiso que este script creó hace segundos; no dejarlo suelto
                _anotar_mano(pr2, [{"destino": d, "estado": "cambio", "motivo": "falló la prueba al conectar; se volvió atrás"} for d in seguros], dry=False)
                import proyectos as P
                P.guardar(pr2)
        hechos.append(h)
    return hechos


def _anunciar(hechos, por):
    utiles = [h for h in hechos if h.get("accion") in ("implementado", "fallo", "conectar_a_mano", "ya_conectado")]
    if not utiles:
        return  # no hizo nada: no escribir al canal
    txt = {"implementado": "conectado a la app", "fallo": "falló y se volvió atrás",
           "conectar_a_mano": "hay que conectarlo a mano", "ya_conectado": "ya estaba en la app"}
    lines = [f"\n## mensaje {_hora()} de {por}", "**Para:** FitoGF",
             "Revisé proyectos terminados y di el permiso yo mismo:"]
    for h in utiles:
        lines.append(f"- {h['slug']}: {txt[h['accion']]}")
    lines += ["", "---detalles---"]
    for h in utiles:
        lines.append(f"- {h['slug']}: {h['accion']} — {h.get('motivo')}; " + "; ".join(h.get("destinos") or []))
    lines += ["Sin APK, sin borrar; Titiritero 7–8 bloqueado; con copia y vuelta atrás.", ""]
    with open(CANAL, "a", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--slug")
    ap.add_argument("--por", default="mentor-auto")
    ap.add_argument("--silent", action="store_true", help="no escribir canal")
    ap.add_argument("--reintentar", action="store_true", help="volver a evaluar los ya marcados conectar_a_mano")
    args = ap.parse_args()
    hechos = revisar(slug=args.slug, dry_run=args.dry_run, por=args.por, reintentar=args.reintentar)
    print(json.dumps(hechos, ensure_ascii=False, indent=2))
    if not args.silent and not args.dry_run:
        _anunciar(hechos, args.por)


if __name__ == "__main__":
    main()
