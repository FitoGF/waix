#!/usr/bin/env python3
"""mantenimiento.py — 11/11 (OK usuario 08:07): mantenimiento y limpieza autónomos de Waix.
Nada se borra directo: todo va primero a ~/waix/papelera/AAAAMMDD/ con un índice (indice.jsonl) de dónde estaba
cada cosa; solo se vacían las carpetas de la papelera con más de 7 días. Solo actúa sobre esta LISTA BLANCA:
  1) prueba_* (archivos o carpetas) en ~/waix/work y $PREFIX/tmp, sin cambios hace más de 24 h
  2) temporales *.tmp y tmp* con más de 24 h (work, sandbox, $PREFIX/tmp, bin, modulos)
  3) logs de más de 5 MB: copia completa a la papelera y en su lugar queda el final (1 MB)
  4) .bak-* con más de 14 días, conservando SIEMPRE el más nuevo de cada archivo (y nunca *ultimo_aprobado*)
  5) __pycache__
Nunca toca: código vivo (archivos que sigue git o que el código nombra), modelos (~/waix/models, ~/waix/modelos, *.gguf),
diccionarios y json de datos, ~/.waix (proyectos, bóveda, ayuda_enlace.txt), .git, apk-src, ni las carpetas de proyectos de Waix.
Uso: python mantenimiento.py [--simular] [--json] [--incluir ~/waix/work/prueba_x] | --diario | --restaurar AAAAMMDD [--filtro TEXTO] [--simular]
Registro: ~/waix/work/mantenimiento.log; resumen en para_mentor.md solo si liberó/movió algo o falló algo."""
import fcntl, json, os, re, shutil, subprocess, sys, time
H = os.path.expanduser
W = H("~/waix"); WORK = os.path.join(W, "work"); PT = os.path.join(os.environ.get("PREFIX", "/data/data/com.termux/files/usr"), "tmp")
PAP = os.path.join(W, "papelera"); LOG = os.path.join(WORK, "mantenimiento.log"); LOCK = os.path.join(WORK, "mantenimiento.lock")
PM = H("~/.waix/entrenamiento/para_mentor.md"); PDIR = H("~/.waix/entrenamiento/proyectos")
DIA, H24, D14, D7 = 86400, 86400, 14 * 86400, 7 * 86400
LOG_MAX, LOG_QUEDA = 5 << 20, 1 << 20
RAM_MIN_MB = 400
PROTEGIDOS = [H("~/.waix"), os.path.join(W, ".git"), os.path.join(W, "models"), os.path.join(W, "modelos"), os.path.join(W, "apk-src"), PAP]
NUNCA_EXT = (".gguf",)

def _log(msg):
    try: open(LOG, "a", encoding="utf-8").write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except Exception: pass

def _tam(p):
    try:
        if os.path.islink(p) or os.path.isfile(p): return os.lstat(p).st_size
        t = 0
        for r, ds, fs in os.walk(p):
            for f in fs:
                try: t += os.lstat(os.path.join(r, f)).st_size
                except OSError: pass
        return t
    except OSError: return 0

def _mtime(p):
    """Última modificación (para carpetas, la más nueva de adentro)."""
    try: m = os.lstat(p).st_mtime
    except OSError: return time.time()
    if os.path.isdir(p) and not os.path.islink(p):
        for r, ds, fs in os.walk(p):
            for x in ds + fs:
                try: m = max(m, os.lstat(os.path.join(r, x)).st_mtime)
                except OSError: pass
    return m

def _mb(b): return f"{b / 1048576:.1f} MB"

class Reglas:
    """Lo que nunca se toca: rutas protegidas, archivos seguidos por git, carpetas de proyectos y nombres usados por el código."""
    def __init__(self):
        self.git = set()
        try:
            out = subprocess.run(["git", "-C", W, "ls-files", "-z"], capture_output=True, text=True, timeout=60).stdout
            self.git = {os.path.join(W, f) for f in out.split("\0") if f}
        except Exception: pass
        self.proy = set()
        try:
            for f in os.listdir(PDIR):
                if not f.endswith(".json"): continue
                try: pr = json.load(open(os.path.join(PDIR, f)))
                except Exception: continue
                self.proy.add(os.path.realpath(H(pr.get("dir") or f"~/waix/work/proyecto_{pr.get('slug', f[:-5])}")))
        except Exception: pass
        for d in os.listdir(WORK) if os.path.isdir(WORK) else []:  # carpetas proyecto_* aunque su json no esté
            if d.startswith("proyecto_"): self.proy.add(os.path.realpath(os.path.join(WORK, d)))
        txt = []
        for d, exts in ((os.path.join(W, "bin"), (".py", ".sh")), (os.path.join(W, "modulos"), (".py", ".sh")), (os.path.join(W, "boot"), (".sh",))):
            try:
                for f in os.listdir(d):
                    if f.endswith(exts) and ".bak" not in f:
                        try: txt.append(open(os.path.join(d, f), errors="ignore").read())
                        except Exception: pass
            except Exception: pass
        self.codigo = "\n".join(txt)
    def prohibida(self, p):
        """Rutas donde ni se entra: protegidas y carpetas de proyectos."""
        rp = os.path.realpath(p)
        if any(rp == x or rp.startswith(x + os.sep) for x in map(os.path.realpath, PROTEGIDOS)): return "ruta protegida"
        if any(rp == x or rp.startswith(x + os.sep) for x in self.proy): return "carpeta de proyecto"
        return ""
    def protegido(self, p):
        r = self.prohibida(p)
        if r: return r
        if p in self.git or os.path.realpath(p) in self.git: return "archivo seguido por git (código vivo)"
        if os.path.isdir(p) and any(g.startswith(p.rstrip(os.sep) + os.sep) for g in self.git): return "contiene archivos de git"
        b = os.path.basename(p)
        if b.endswith(NUNCA_EXT) or "ultimo_aprobado" in b: return "modelo o última versión aprobada"
        return ""
    def usado(self, nombre): return len(nombre) >= 6 and nombre in self.codigo

def _ls(d, prof=1):
    """(ruta, es_dir) hasta prof niveles, sin bajar a carpetas protegidas."""
    if not os.path.isdir(d): return
    try: xs = os.listdir(d)
    except OSError: return
    for x in xs:
        p = os.path.join(d, x)
        es = os.path.isdir(p) and not os.path.islink(p); yield p, es
        if es and prof > 1 and not x.startswith("tmp") and not x.startswith("prueba_") and x != "__pycache__":
            yield from _ls(p, prof - 1)

def planear(R=None, ahora=None, incluir=()):
    """Lista de acciones [{tipo, origen, motivo, bytes}] según la lista blanca. No cambia nada.
    incluir: rutas prueba_* (de work o $PREFIX/tmp) que el mentor pide limpiar ya, sin esperar las 24 h."""
    R = R or Reglas(); t = ahora or time.time(); plan, vistos = [], set()
    def add(tipo, p, motivo):
        if p in vistos or any(p.startswith(v + os.sep) for v in vistos): return  # ya va con su carpeta
        pr = R.protegido(p)
        if pr: return
        if os.path.isdir(p) and not os.path.islink(p) and any(f.endswith(NUNCA_EXT) for _, _, fs in os.walk(p) for f in fs): return  # nunca mover modelos
        vistos.add(p); plan.append({"tipo": tipo, "origen": p, "motivo": motivo, "bytes": _tam(p)})
    # 1) prueba_*
    for d in (WORK, PT):
        for p, es in _ls(d, 1):
            b = os.path.basename(p)
            if b.startswith("prueba_") and t - _mtime(p) > H24 and not R.usado(b): add("mover", p, "prueba_* con más de 24 h")
    for p in incluir:
        p = os.path.abspath(H(p))
        if os.path.basename(p).startswith("prueba_") and os.path.dirname(p) in (WORK, PT) and os.path.exists(p): add("mover", p, "prueba_* pedida por el mentor")
    # 2) temporales
    for d, prof in ((WORK, 2), (os.path.join(W, "sandbox"), 3), (PT, 1), (os.path.join(W, "bin"), 1), (os.path.join(W, "modulos"), 2)):
        for p, es in _ls(d, prof):
            b = os.path.basename(p)
            if (b.endswith(".tmp") and not es or b.startswith("tmp")) and t - _mtime(p) > H24 and not R.usado(b): add("mover", p, "temporal con más de 24 h")
    # 3) logs grandes
    for p in [os.path.join(W, "api.log")] + [q for d in (WORK, os.path.join(W, "logs")) for q, es in _ls(d, 1) if q.endswith(".log") and not es]:
        try:
            if os.path.isfile(p) and os.path.getsize(p) > LOG_MAX and p != LOG: add("rotar", p, f"log de más de {_mb(LOG_MAX)}")
        except OSError: pass
    # 4) .bak-* viejos (se conserva el más nuevo de cada archivo)
    grupos = {}
    for d, prof in ((os.path.join(W, "bin"), 1), (os.path.join(W, "modulos"), 3), (os.path.join(W, "www"), 2), (os.path.join(W, "boot"), 1), (os.path.join(W, "conocimiento"), 2), (WORK, 1)):
        for p, es in _ls(d, prof):
            b = os.path.basename(p)
            if ".bak-" in b and not es: grupos.setdefault((os.path.dirname(p), b.split(".bak-")[0]), []).append(p)
    for (dd, base), ps in grupos.items():
        ps.sort(key=lambda q: os.lstat(q).st_mtime)
        for p in ps[:-1]:  # el más nuevo siempre queda
            if t - os.lstat(p).st_mtime > D14: add("mover", p, ".bak-* con más de 14 días (queda el más nuevo)")
    # 5) __pycache__
    for r, ds, fs in os.walk(W):
        if R.prohibida(r): ds[:] = []; continue
        for x in list(ds):
            if x == "__pycache__": add("mover", os.path.join(r, x), "__pycache__"); ds.remove(x)
    return plan

def _dest(dia, base):
    d = os.path.join(PAP, dia); os.makedirs(d, exist_ok=True); n = len(os.listdir(d))
    while True:
        q = os.path.join(d, f"{n:04d}_{base}")
        if not os.path.exists(q): return q
        n += 1

def _indice(dia, reg):
    with open(os.path.join(PAP, dia, "indice.jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps(reg, ensure_ascii=False) + "\n")

def vaciar_papelera(simular=False, ahora=None):
    """Borra (de verdad) solo las carpetas AAAAMMDD de la papelera con más de 7 días. Devuelve (bytes, carpetas)."""
    t = ahora or time.time(); lib, quit = 0, []
    if not os.path.isdir(PAP): return 0, []
    for d in sorted(os.listdir(PAP)):
        if not re.fullmatch(r"\d{8}", d): continue
        try: f = time.mktime(time.strptime(d, "%Y%m%d"))
        except ValueError: continue
        if t - f > D7:
            p = os.path.join(PAP, d); b = _tam(p)
            if not simular: shutil.rmtree(p)
            lib += b; quit.append(d)
    return lib, quit

def ejecutar(simular=False, R=None, incluir=()):
    """Aplica el plan (o solo lo muestra con simular=True). Devuelve el resumen."""
    dia = time.strftime("%Y%m%d"); plan = planear(R, incluir=incluir); hecho, err = [], []
    for a in plan:
        if simular: hecho.append(a); continue
        try:
            o = a["origen"]
            if not os.path.lexists(o): continue  # ya no está (lo movió otro paso o el dueño)
            if a["tipo"] == "mover":
                q = _dest(dia, os.path.basename(o)); shutil.move(o, q)
            else:  # rotar: copia completa a la papelera y en su lugar queda el final
                q = _dest(dia, os.path.basename(o)); shutil.copy2(o, q)
                with open(o, "r+b") as f:
                    f.seek(max(0, os.path.getsize(o) - LOG_QUEDA)); cola = f.read(); i = cola.find(b"\n")
                    cola = cola[i + 1:] if 0 <= i < len(cola) - 1 else cola
                    f.seek(0); f.write(b"[... log rotado por mantenimiento " + time.strftime("%Y-%m-%d %H:%M").encode() + b"; completo en " + q.encode() + b"]\n" + cola); f.truncate()
                a = dict(a, bytes=a["bytes"] - os.path.getsize(o))
            reg = dict(a, destino=q, t=time.strftime("%Y-%m-%d %H:%M:%S")); _indice(dia, reg); hecho.append(reg)
        except Exception as e: err.append(f"{a['origen']}: {type(e).__name__}: {e}"[:200])
    lib, vac = vaciar_papelera(simular)
    res = {"simular": simular, "acciones": len(hecho), "movido_bytes": sum(a["bytes"] for a in hecho), "liberado_bytes": lib,
           "papelera_vaciada": vac, "errores": err, "por_motivo": {}}
    for a in hecho: res["por_motivo"][a["motivo"]] = res["por_motivo"].get(a["motivo"], 0) + 1
    pref = "SIMULAR " if simular else ""
    res["lista"] = [{k: a[k] for k in ("tipo", "origen", "motivo", "bytes")} for a in hecho]
    if not simular:  # la simulación solo deja el resumen (si no, el log crece con miles de líneas)
        for a in hecho: _log(f"{a['tipo']} {a['origen']} ({_mb(a['bytes'])}) — {a['motivo']}" + (f" → {a['destino']}" if a.get("destino") else ""))
    for d in vac: _log(f"{pref}vaciar papelera/{d} (más de 7 días)")
    for e in err: _log(f"{pref}ERROR {e}")
    _log(f"{pref}resumen: {len(hecho)} acciones, a la papelera {_mb(res['movido_bytes'])}, liberado {_mb(lib)}, errores {len(err)}")
    if not simular and (res["movido_bytes"] or lib or err):
        try:
            with open(PM, "a", encoding="utf-8") as f:
                f.write(f"\n- [{time.strftime('%d/%m %H:%M')}] Mantenimiento: {len(hecho)} cosas a ~/waix/papelera/{dia} ({_mb(res['movido_bytes'])}), "
                        f"liberado {_mb(lib)} al vaciar papelera vieja" + (f"; {len(err)} errores (ver work/mantenimiento.log)" if err else "") + ".\n")
        except Exception: pass
    return res

def restaurar(dia, filtro=None, simular=False):
    """Devuelve a su lugar lo que se movió el día AAAAMMDD (si el original ya existe, queda como <origen>.restaurado)."""
    idx = os.path.join(PAP, dia, "indice.jsonl"); out = []
    if not os.path.isfile(idx): return out
    for l in open(idx, encoding="utf-8"):
        try: r = json.loads(l)
        except Exception: continue
        if r.get("restaurado") or not r.get("destino") or (filtro and filtro not in r["origen"]): continue
        if not os.path.exists(r["destino"]): continue
        o = r["origen"] + (".restaurado" if os.path.exists(r["origen"]) else "")
        if not simular:
            os.makedirs(os.path.dirname(o), exist_ok=True); shutil.move(r["destino"], o)
            _indice(dia, {"restaurado": True, "origen": r["origen"], "a": o, "t": time.strftime("%Y-%m-%d %H:%M:%S")}); _log(f"restaurar {r['destino']} → {o}")
        out.append((r["destino"], o))
    return out

def _ram_mb():
    try: return int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read()).group(1)) // 1024
    except Exception: return 0

def diario():
    """Una vez por día, cuando hay RAM (≥ 400 MB). La llama reposo.py cuando Waix está ocioso."""
    marca = os.path.join(WORK, f"mantenimiento-{time.strftime('%Y-%m-%d')}.ok")
    if os.path.exists(marca): return None
    if _ram_mb() < RAM_MIN_MB: _log(f"diario omitido: RAM {_ram_mb()} MB < {RAM_MIN_MB}"); return None
    open(marca, "w").write(time.strftime("%H:%M:%S")); return ejecutar(False)

if __name__ == "__main__":
    a = sys.argv[1:]; sim = "--simular" in a
    lk = open(LOCK, "w")
    try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print("otro mantenimiento en curso"); sys.exit(0)
    if "--restaurar" in a:
        dia = a[a.index("--restaurar") + 1]; fil = a[a.index("--filtro") + 1] if "--filtro" in a else None
        r = restaurar(dia, fil, sim); print(json.dumps({"restaurados": r}, ensure_ascii=False, indent=1)); sys.exit(0)
    inc = [a[i + 1] for i, x in enumerate(a) if x == "--incluir" and i + 1 < len(a)]
    res = diario() if "--diario" in a else ejecutar(sim, incluir=inc)
    if res is None: print("diario: ya corrió hoy o falta RAM"); sys.exit(0)
    if "--json" in a: print(json.dumps(res, ensure_ascii=False)); sys.exit(0)
    print(("SIMULACIÓN (no se cambió nada)\n" if sim else "") + f"acciones: {res['acciones']}; a la papelera: {_mb(res['movido_bytes'])}; liberado: {_mb(res['liberado_bytes'])}; errores: {len(res['errores'])}")
    for k, v in res["por_motivo"].items(): print(f"  {v} × {k}")
    for e in res["errores"]: print("  ERROR", e)
