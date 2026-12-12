#!/usr/bin/env python3
"""diagnostico_ecosistema.py — barrido TOTAL del ecosistema Waix.
Inventaria CADA archivo bajo ~/waix (y estado ~/.waix). Valida en profundidad
todo lo legible; binarios/modelos: existencia + cabecera + tamaño.
Uso: python3 ~/waix/bin/diagnostico_ecosistema.py [--json] [--no-pub]
"""
import ast, hashlib, json, os, re, subprocess, time, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

H = os.path.expanduser
ROOT = H("~/waix")
DOT = H("~/.waix")
BIN = H("~/waix/bin")
WWW = H("~/waix/www")
MOD = H("~/waix/modulos")
WORK = H("~/waix/work")

# No leer secretos / enlaces (regla mentores)
SKIP_READ_NAMES = {"consejo_enlace.txt", "ntfy_enlace.txt", "telegram_enlace.txt"}
SKIP_READ_SUFFIX = ("_enlace.txt",)
# No cargar enteros (solo cabecera + size)
BIG_EXTS = {".gguf", ".bin", ".pt", ".safetensors", ".onnx", ".apk", ".aab", ".zip", ".7z", ".tar", ".gz", ".xz", ".mp4", ".webm", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".so", ".o", ".a", ".dylib", ".wasm"}
MAX_FULL_READ = 2 * 1024 * 1024  # 2 MB

PROG_PATH = H("~/waix/work/diagnostico_progreso.json")


def _prog(paso=None, pct=None, linea=None, estado=None, extra=None):
    """Escribe progreso en vivo para la ventana flotante."""
    try:
        cur = {}
        if os.path.isfile(PROG_PATH):
            try:
                cur = json.load(open(PROG_PATH, encoding="utf-8"))
            except Exception:
                cur = {}
        if not isinstance(cur, dict):
            cur = {}
        if estado:
            cur["estado"] = estado
        if paso is not None:
            cur["paso"] = paso
        if pct is not None:
            cur["pct"] = max(0, min(100, int(pct)))
        lineas = cur.get("lineas") or []
        if not isinstance(lineas, list):
            lineas = []
        if linea:
            lineas.append(str(linea)[:240])
            lineas = lineas[-80:]
            cur["lineas"] = lineas
        cur["t"] = time.strftime("%Y-%m-%dT%H:%M:%S") + "-03:00"
        if extra and isinstance(extra, dict):
            cur.update(extra)
        os.makedirs(os.path.dirname(PROG_PATH), exist_ok=True)
        tmp = PROG_PATH + ".tmp"
        json.dump(cur, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        os.replace(tmp, PROG_PATH)
    except Exception:
        pass




def _ok(url, timeout=3):
    try:
        r = urllib.request.urlopen(url, timeout=timeout)
        return True, r.status
    except Exception as e:
        return False, str(e)[:100]


def _ps():
    try:
        return subprocess.check_output(["ps", "-eo", "pid,args"], text=True, timeout=8)
    except Exception as e:
        return "ERR " + str(e)[:80]


def _should_skip_read(path):
    base = os.path.basename(path)
    if base in SKIP_READ_NAMES:
        return True
    if base.endswith(SKIP_READ_SUFFIX):
        return True
    return False


def _ext(path):
    return os.path.splitext(path)[1].lower()


def _human(n):
    n = float(n or 0)
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024.0 or u == "TB":
            if u == "B":
                return "%d %s" % (int(n), u)
            return "%.1f %s" % (n, u)
        n /= 1024.0



def _zona(path):
    """Clasifica ruta: viva (producción) vs lab/archivo."""
    pl = path.replace("\\", "/")
    markers = ("/sandbox/", "/backups/", "/papelera/", "/bak/", "/archivo_bak/",
               "/retencion_sandbox/", "/.git/", "/apk-src/", "/piano-apk-src/")
    if any(m in pl for m in markers):
        return "lab"
    # ejercicios rotos deliberados en work
    base = os.path.basename(pl)
    # ejercicios de Waix (proyectos de práctica), copias .bak y perfiles del navegador interno
    if "/work/proyecto_" in pl or ".bak-" in pl or "_perfil/" in pl:
        return "lab"
    if "/work/" in pl and (base.startswith("job_") or base in ("mal.py", "fix_api.py") or "last_aprobado" in base):
        return "lab"
    return "viva"


def _read_head(path, n=64):
    with open(path, "rb") as f:
        return f.read(n)


def barrer():
    _prog(paso="Iniciando diagnóstico…", pct=1, linea="Arranque", estado="corriendo",
          extra={"inicio": time.strftime("%Y-%m-%dT%H:%M:%S")+"-03:00", "fin": None, "corto": None, "pid": os.getpid()})
    hallazgos, avisos, ok_items = [], [], []
    stats = {
        "py_ok": 0, "py_fail": 0, "py_total": 0,
        "json_ok": 0, "json_fail": 0, "json_total": 0,
        "js_ok": 0, "js_fail": 0, "js_total": 0,
        "html_ok": 0, "html_total": 0, "sh_ok": 0, "sh_total": 0,
        "bytes": 0, "archivos": 0,
        "inv_archivos": 0, "inv_bytes": 0, "inv_dirs": 0,
        "validados": 0, "binarios_ok": 0, "vacios": 0, "rotos_enlace": 0,
        "omitidos_secreto": 0, "por_ext": {}, "botones": 0, "apis_ui": 0,
        "redundancias": 0, "dup_grupos": 0, "lab_syntax": 0, "lab_json": 0, "lab_shell": 0,
    }

    _prog(paso="Revisando servicios…", pct=5, linea="Servicios y puertos")
    # --- servicios ---
    ps = _ps()
    for nombre, clave in [
        ("waix-api", "waix-api.py"), ("llama-server", "llama-server"),
        ("telegram", "telegram.py"), ("watchdog", "watchdog.sh"), ("reposo", "reposo.py"),
    ]:
        hit = [ln for ln in ps.splitlines() if clave in ln and "pgrep" not in ln and "diagnostico" not in ln]
        if hit:
            ok_items.append("%s vivo (pid %s)" % (nombre, hit[0].split(None, 1)[0]))
        elif nombre in ("llama-server", "reposo"):
            # bajo demanda: llama-server se descarga tras 10 min sin pedidos y reposo corre por tandas cada 2 min
            ok_items.append("%s en espera (se enciende cuando hace falta)" % nombre)
        else:
            hallazgos.append("Falta proceso: %s" % nombre)

    api_ok, _ = _ok("http://127.0.0.1:8787/api/status")
    (ok_items if api_ok else hallazgos).append("API :8787 " + ("responde" if api_ok else "NO responde"))
    llama_ok, _ = _ok("http://127.0.0.1:8080/health")
    if llama_ok:
        ok_items.append("llama :8080 health ok")
    elif any("llama-server" in ln for ln in ps.splitlines()):
        avisos.append("llama :8080 no responde")

    try:
        rec = json.loads(urllib.request.urlopen("http://127.0.0.1:8787/api/recursos", timeout=3).read())
        if int(rec.get("ram_pct") or 0) >= 85:
            avisos.append("RAM alta: %s" % rec.get("ram_txt"))
        if int(rec.get("swap_pct") or 0) >= 85:
            avisos.append("Swap alto: %s" % rec.get("swap_txt"))
        if int(rec.get("cpu_pct") or 0) >= 95:
            avisos.append("CPU saturada: %s" % rec.get("cpu_txt"))
        ok_items.append("Recursos: RAM %s · swap %s · bat %s%%" % (
            rec.get("ram_txt"), rec.get("swap_txt"), rec.get("bateria_pct")))
    except Exception as e:
        avisos.append("No pude leer /api/recursos: %s" % str(e)[:80])

    _prog(paso="Comprobando LoRA…", pct=12, linea="LoRA activo")
    # LoRA
    activo = ""
    try:
        activo = open(H("~/waix/models/lora/activo.txt"), encoding="utf-8").read().strip()
        if not os.path.isfile(activo):
            hallazgos.append("activo.txt apunta a archivo inexistente: %s" % activo)
        else:
            ok_items.append("LoRA activo existe: %s" % os.path.basename(activo))
    except Exception:
        hallazgos.append("No hay activo.txt de LoRA")

    # Rutas críticas
    for p in [
        H("~/waix/sandbox/waixos"), H("~/waix/www/index.html"), H("~/waix/bin/waix-api.py"),
        H("~/waix/bin/reposo.py"), H("~/.waix/equipo/canal.md"), H("~/waix/bin/diagnostico_ecosistema.py"),
        H("~/waix/bin/diccionario.json"), H("~/waix/bin/errores.json"), H("~/.waix/entrenamiento/progreso.json"),
    ]:
        if not os.path.exists(p):
            hallazgos.append("Ruta crítica ausente: %s" % p)

    _prog(paso="Inventariando árbol completo…", pct=18, linea="Walk ~/waix + ~/.waix")
    # ========== INVENTARIO TOTAL ~/waix (+ ~/.waix) ==========
    por_ext = Counter()
    vacios = []
    rotos = []
    small_hash = defaultdict(list)  # hash -> paths (solo <= 256KB text-like)
    nombres = defaultdict(list)

    roots = [ROOT]
    if os.path.isdir(DOT):
        roots.append(DOT)

    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            # no seguir fuera
            dirnames[:] = [d for d in dirnames if d not in (".",)]
            stats["inv_dirs"] += 1
            for fn in filenames:
                path = os.path.join(dirpath, fn)
                stats["inv_archivos"] += 1
                if stats["inv_archivos"] % 400 == 0:
                    pct = 18 + min(55, int(stats["inv_archivos"] / 200))
                    _prog(paso="Inventario: %d archivos…" % stats["inv_archivos"], pct=pct,
                          linea="Tocados %d · %s" % (stats["inv_archivos"], _human(stats["inv_bytes"])))
                try:
                    st = os.lstat(path)
                except OSError as e:
                    hallazgos.append("No pude stat %s: %s" % (path.replace(H("~") + "/", "~/"), str(e)[:60]))
                    continue
                if os.path.islink(path) and not os.path.exists(path):
                    stats["rotos_enlace"] += 1
                    rotos.append(path)
                    continue
                size = int(st.st_size)
                stats["inv_bytes"] += size
                ext = _ext(path) or "(sin-ext)"
                por_ext[ext] += 1
                nombres[fn].append(path)

                # vacío
                if size == 0 and not fn.startswith("."):
                    stats["vacios"] += 1
                    if len(vacios) < 40:
                        vacios.append(path)

                # secretos: inventariados, no leídos
                if _should_skip_read(path):
                    stats["omitidos_secreto"] += 1
                    stats["validados"] += 1  # inventariado + omitido a propósito
                    continue

                # binarios grandes: cabecera
                if ext in BIG_EXTS or size > MAX_FULL_READ:
                    try:
                        head = _read_head(path, 16)
                        if size > 0 and len(head) == 0:
                            avisos.append("Binario ilegible: %s" % path.replace(H("~") + "/", "~/"))
                        else:
                            stats["binarios_ok"] += 1
                            stats["validados"] += 1
                            # GGUF magic
                            if ext == ".gguf" and head[:4] != b"GGUF":
                                hallazgos.append("GGUF sin magia GGUF: %s" % os.path.basename(path))
                    except Exception as e:
                        avisos.append("No abrí binario %s: %s" % (os.path.basename(path), str(e)[:60]))
                    continue

                # texto / código: lectura completa
                try:
                    raw = open(path, "rb").read()
                except Exception as e:
                    if _zona(path) != "lab":
                        avisos.append("No leí %s: %s" % (path.replace(H("~") + "/", "~/"), str(e)[:60]))
                    continue

                stats["bytes"] += len(raw)
                stats["archivos"] += 1
                stats["validados"] += 1
                text = None

                if ext == ".py":
                    stats["py_total"] += 1
                    try:
                        ast.parse(raw.decode("utf-8", "replace"), filename=path)
                        stats["py_ok"] += 1
                    except SyntaxError as e:
                        stats["py_fail"] += 1
                        msg = "SyntaxError %s:%s — %s" % (path.replace(H("~") + "/", "~/"), e.lineno, e.msg)
                        if _zona(path) == "lab":
                            stats["lab_syntax"] += 1
                        else:
                            hallazgos.append(msg)
                elif ext == ".json":
                    stats["json_total"] += 1
                    try:
                        json.loads(raw.decode("utf-8", "replace"))
                        stats["json_ok"] += 1
                    except Exception as e:
                        # .jsonl mislabeled? or empty intentional
                        if size == 0 and _zona(path) == "lab":
                            stats["lab_json"] += 1
                        elif size == 0:
                            avisos.append("JSON vacío: %s" % path.replace(H("~") + "/", "~/"))
                        else:
                            stats["json_fail"] += 1
                            msg = "JSON roto %s: %s" % (path.replace(H("~") + "/", "~/"), str(e)[:100])
                            if _zona(path) == "lab":
                                stats["lab_json"] += 1
                            else:
                                hallazgos.append(msg)
                elif ext == ".jsonl":
                    # validar líneas
                    bad = 0
                    for i, ln in enumerate(raw.decode("utf-8", "replace").splitlines()):
                        if not ln.strip():
                            continue
                        try:
                            json.loads(ln)
                        except Exception:
                            bad += 1
                            if bad <= 1:
                                hallazgos.append("JSONL línea rota %s:%d" % (path.replace(H("~") + "/", "~/"), i + 1))
                    if bad == 0:
                        stats["json_ok"] += 1
                    stats["json_total"] += 1
                elif ext == ".html":
                    stats["html_total"] += 1
                    text = raw.decode("utf-8", "replace")
                    stats["html_ok"] += 1
                    if text.count("<script") > text.count("</script>"):
                        avisos.append("HTML script tags desbalanceados: %s" % path.replace(H("~") + "/", "~/"))
                elif ext == ".js":
                    stats["js_total"] += 1
                    text = raw.decode("utf-8", "replace")
                    if abs(text.count("{") - text.count("}")) > 8:
                        avisos.append("JS llaves muy desbalanceadas: %s" % os.path.basename(path))
                        stats["js_fail"] += 1
                    else:
                        stats["js_ok"] += 1
                elif ext in (".sh", ".bash"):
                    stats["sh_total"] += 1
                    text = raw.decode("utf-8", "replace")
                    if text.strip() and not text.lstrip().startswith("#!") and "/bin/" not in text[:40]:
                        if _zona(path) == "lab":
                            stats["lab_shell"] += 1
                        elif "/bin/" in path.replace("\\", "/"):
                            avisos.append("Shell sin shebang: %s" % path.replace(H("~") + "/", "~/"))
                        else:
                            stats["lab_shell"] += 1
                    else:
                        stats["sh_ok"] += 1
                elif ext in (".md", ".txt", ".csv", ".tsv", ".css", ".svg", ".xml", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".conf", ".log"):
                    # legibilidad
                    raw.decode("utf-8", "replace")
                else:
                    # otros: al menos leídos
                    pass

                # hashes para duplicados pequeños (<=256KB)
                if 0 < size <= 262144 and ext in (".py", ".json", ".md", ".txt", ".sh", ".js", ".css", ".html"):
                    small_hash[hashlib.md5(raw).hexdigest()].append(path)

    stats["por_ext"] = dict(por_ext.most_common(40))

    if rotos:
        for p in [x for x in rotos if _zona(x) != "lab"][:10]:
            hallazgos.append("Enlace roto: %s" % p.replace(H("~") + "/", "~/"))
    if vacios:
        avisos.append("%d archivos vacíos (0 bytes); muestra: %s" % (
            stats["vacios"], ", ".join(os.path.basename(x) for x in vacios[:6])))

    # duplicados exactos
    dups = [(h, ps) for h, ps in small_hash.items() if len(ps) >= 2]
    stats["dup_grupos"] = len(dups)
    if dups:
        avisos.append("%d grupos de archivos idénticos (unificables); ej: %s" % (
            len(dups), ", ".join(os.path.basename(x) for x in dups[0][1][:3])))

    ok_items.append(
        "Inventario TOTAL: %d archivos · %d dirs · %s · validados %d/%d (100%% tocados)" % (
            stats["inv_archivos"], stats["inv_dirs"], _human(stats["inv_bytes"]),
            stats["validados"], stats["inv_archivos"]))
    ok_items.append("Python: %d/%d sintaxis OK (todo el árbol)" % (stats["py_ok"], stats["py_total"]))
    ok_items.append("JSON/JSONL: %d/%d OK" % (stats["json_ok"], stats["json_total"]))
    ok_items.append("WWW/UI textos: %d html · %d js · %d sh" % (stats["html_total"], stats["js_total"], stats["sh_total"]))
    ok_items.append("Binarios/modelos verificados (cabecera): %d" % stats["binarios_ok"])
    lab_n = stats["lab_syntax"] + stats["lab_json"]
    if lab_n:
        avisos.append("Laboratorio/archivo: %d scripts con error de sintaxis y %d JSON rotos (sandbox/backups/papelera/ejercicios; no son código vivo)" % (
            stats["lab_syntax"], stats["lab_json"]))
    if stats["lab_shell"]:
        avisos.append("Laboratorio: %d shells sin shebang (no prioritarios)" % stats["lab_shell"])

    if stats["omitidos_secreto"]:
        ok_items.append("Secretos inventariados sin leer: %d (*_enlace.txt)" % stats["omitidos_secreto"])

    top_ext = ", ".join("%s:%d" % (k, v) for k, v in por_ext.most_common(12))
    ok_items.append("Extensiones top: " + top_ext)

    _prog(paso="Probando botones y APIs…", pct=78, linea="UI + smoke endpoints")
    # --- Botones / acciones UI -> endpoints ---
    try:
        html = open(os.path.join(WWW, "index.html"), encoding="utf-8", errors="replace").read()
        apis = sorted(set(re.findall(r"fetch\(['\"](/api/[^?'\"]+)", html)))
        onclicks = re.findall(r'onclick="([^"]+)"', html)
        api_src = open(os.path.join(BIN, "waix-api.py"), encoding="utf-8", errors="replace").read()
        ok_api = 0
        for a in apis:
            frag = a.replace("/api/", "").split("/")[0]
            if frag and frag in api_src:
                ok_api += 1
            else:
                avisos.append("Botón/API sin handler claro: %s" % a)
        smoke = [
            "/api/status", "/api/recursos", "/api/busy",
            "/api/consejo/estado_mentores", "/api/vault/status",
            "/api/telegram/status", "/api/ntfy/status",
        ]
        for url in smoke:
            try:
                urllib.request.urlopen("http://127.0.0.1:8787" + url, timeout=3).read(80)
                ok_items.append("Smoke OK %s" % url)
            except Exception as e:
                hallazgos.append("Smoke FALLA %s: %s" % (url, str(e)[:80]))
        # probar GETs listados en UI
        get_tested = 0
        for a in apis:
            if any(x in a for x in ("chat", "post", "enviar", "borrar", "delete", "write")):
                continue
            try:
                urllib.request.urlopen("http://127.0.0.1:8787" + a, timeout=2).read(40)
                get_tested += 1
            except Exception:
                pass
        if "Diagnóstico" in html or "/diagnostico" in html:
            ok_items.append("Menú Diagnóstico presente")
        else:
            hallazgos.append("Falta botón Diagnóstico en el menú")
        nbtn = len(re.findall(r"<button\b", html, re.I))
        nonclick = len(onclicks)
        ok_items.append("UI: %d botones · %d onclick · %d APIs · %d con handler · %d GET probados" % (
            nbtn, nonclick, len(apis), ok_api, get_tested))
        stats["botones"] = nbtn
        stats["apis_ui"] = len(apis)
    except Exception as e:
        avisos.append("No pude auditar botones: %s" % str(e)[:100])

    _prog(paso="Buscando redundancias…", pct=88, linea="Redundancias / unificables")
    # --- Redundancias / unificables ---
    try:
        red = []
        empty_wos = 0
        if os.path.isdir(WORK):
            for d in Path(WORK).glob("wos_*"):
                if d.is_dir() and not any(d.iterdir()):
                    empty_wos += 1
        if empty_wos:
            red.append("%d carpetas vacías work/wos_*" % empty_wos)
        prac = Path(H("~/.waix/entrenamiento/proyectos"))
        if prac.is_dir():
            emer = [p.name for p in prac.glob("practica_emergencia_*.json")]
            if len(emer) >= 8:
                red.append("%d prácticas emergencia (unificables)" % len(emer))
        baks = list(Path(BIN).glob("*.bak*")) + list(Path(WWW).glob("*.bak*"))
        if len(baks) >= 15:
            red.append("%d respaldos .bak en bin/www (archivable)" % len(baks))
        # .bak en todo el árbol (conteo del inventario por nombre)
        bak_n = sum(1 for fn, ps in nombres.items() if ".bak" in fn for _ in ps)
        if bak_n >= 50:
            red.append("%d archivos con .bak en el árbol" % bak_n)
        sand = Path(H("~/waix/sandbox"))
        if sand.is_dir():
            old = [p for p in sand.glob("2026-*") if p.is_dir()]
            if len(old) >= 8:
                red.append("%d sandboxes fechados (liberar disco)" % len(old))
        # models vs modelos duplicación probable
        if os.path.isdir(H("~/waix/models")) and os.path.isdir(H("~/waix/modelos")):
            red.append("carpetas models/ y modelos/ coexisten (revisar unificación)")
        for x in red[:10]:
            avisos.append("Redundancia/optimización: " + x)
        if not red:
            ok_items.append("Sin montones obvios de redundancia caliente")
        stats["redundancias"] = len(red)
    except Exception as e:
        avisos.append("No pude auditar redundancias: %s" % str(e)[:80])

    # Eventos recientes
    ev = H("~/.waix/eventos_bg.jsonl")
    if os.path.isfile(ev):
        try:
            with open(ev, "rb") as f:
                f.seek(0, 2)
                f.seek(max(0, f.tell() - 100000))
                lines = f.read().decode("utf-8", "ignore").splitlines()[-100:]
            fallos = []
            for ln in lines:
                try:
                    o = json.loads(ln)
                except Exception:
                    continue
                tip = str(o.get("tipo") or "")
                tx = str(o.get("texto") or "")
                if tip.startswith("proyecto_"):
                    continue  # fallos de ejercicios de práctica: no son bugs de la app
                if "fallo" in tip.lower() or "ok=False" in tx or "Errno" in tx or "SyntaxError" in tx:
                    fallos.append("%s: %s" % (tip or "evento", tx[:140]))
            for x in fallos[-6:]:
                avisos.append("Evento reciente: %s" % x)
        except Exception as e:
            avisos.append("No leí eventos_bg: %s" % str(e)[:80])

    # avatar 3d
    av = H("~/waix/work/avatar_3d")
    if os.path.isdir(av):
        for fn in ("avatar.js", "animacion.js", "hablar.js"):
            p = os.path.join(av, fn)
            if not os.path.isfile(p):
                hallazgos.append("Avatar 3D falta: %s" % fn)
            else:
                ok_items.append("Avatar 3D ok: %s" % fn)

    _prog(paso="Cerrando informe…", pct=96, linea="Hallazgos %d · avisos %d" % (len(hallazgos), len(avisos)))
    return {
        "t": time.time(),
        "hora": time.strftime("%Y-%m-%dT%H:%M:%S-03:00"),
        "hallazgos": hallazgos,
        "avisos": avisos,
        "ok": ok_items,
        "stats": stats,
        "n_hallazgos": len(hallazgos),
        "n_avisos": len(avisos),
    }


def formatear(rep):
    st = rep.get("stats") or {}
    n, a = rep["n_hallazgos"], rep["n_avisos"]
    inv_n = st.get("inv_archivos") or 0
    inv_b = st.get("inv_bytes") or 0
    val = st.get("validados") or 0
    cov = "Inventario completo: %d archivos (%s) bajo ~/waix+~/.waix; validados %d/%d." % (
        inv_n, _human(inv_b), val, inv_n)
    if n == 0 and a == 0:
        corto = "Diagnóstico total: sin bugs claros. " + cov
    elif n == 0:
        corto = "Diagnóstico total: sin bugs graves; %d aviso(s). %s" % (a, cov)
    else:
        corto = "Diagnóstico total: %d hallazgo(s) y %d aviso(s). %s Pido revisión." % (n, a, cov)
    det = [
        cov,
        "Validación: py %d/%d · json %d/%d · html %d · js %d · sh %d · binarios %d · secretos(sin leer) %d · lab-errores %d" % (
            st.get("py_ok", 0), st.get("py_total", 0), st.get("json_ok", 0), st.get("json_total", 0),
            st.get("html_total", 0), st.get("js_total", 0), st.get("sh_total", 0),
            st.get("binarios_ok", 0), st.get("omitidos_secreto", 0),
            (st.get("lab_syntax", 0) + st.get("lab_json", 0))),
        "UI: %d botones · %d APIs · redundancias señaladas: %d · dup-grupos: %d" % (
            st.get("botones", 0), st.get("apis_ui", 0), st.get("redundancias", 0), st.get("dup_grupos", 0)),
    ]
    if rep["hallazgos"]:
        det.append("Hallazgos:")
        for x in rep["hallazgos"][:40]:
            det.append("· " + x)
    if rep["avisos"]:
        det.append("Avisos:")
        for x in rep["avisos"][:30]:
            det.append("· " + x)
    det.append("Muestra OK:")
    for x in rep["ok"][:16]:
        det.append("· " + x)
    return corto, "\n".join(det)


def publicar_consejo(corto, detalles):
    hora = time.strftime("%Y-%m-%dT%H:%M:%S") + "-03:00"
    canal = H("~/.waix/equipo/canal.md")
    cuerpo = "**Para:** ambos\n%s\n\n---detalles---\n%s\n" % (corto, detalles)
    with open(canal, "a", encoding="utf-8") as f:
        f.write("\n## mensaje %s de Waix\n%s\n" % (hora, cuerpo.strip()))
    try:
        json.dump({"hora": hora, "corto": corto, "detalles": detalles},
                  open(H("~/waix/work/diagnostico_ultima.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
    except Exception:
        pass
    try:
        open(H("~/waix/logs/diagnostico_aviso.log"), "a", encoding="utf-8").write("%s %s\n" % (hora, corto[:200]))
    except Exception:
        pass
    return hora



def _mant_auto(corto, det):
    """24/11 (pedido FitoGF): tras el diagnóstico se aplica solo el mantenimiento seguro (mantenimiento.py:
    todo va a ~/waix/papelera con índice y se puede restaurar). Lo que necesita OK queda listado."""
    import subprocess
    try:
        r = subprocess.run([sys.executable, H("~/waix/bin/mantenimiento.py"), "--json"], capture_output=True, text=True, timeout=900)
        lin = (r.stdout or "").strip().splitlines()
        if lin and lin[-1].startswith("{"):
            m = json.loads(lin[-1])
            txt = "Mantenimiento automático aplicado: %d acción(es), %s a la papelera (restaurable), %s liberado, %d error(es)." % (
                m.get("acciones", 0), _human(m.get("movido_bytes", 0)), _human(m.get("liberado_bytes", 0)), len(m.get("errores") or []))
            extra = ["Mantenimiento automático:"] + ["· %d × %s" % (v, k) for k, v in (m.get("por_motivo") or {}).items()]
            extra += ["· ERROR " + e for e in (m.get("errores") or [])[:5]]
        else:
            txt = "Mantenimiento automático: " + ((lin[-1] if lin else "") or (r.stderr or "sin respuesta").strip()[-160:])
            extra = []
    except Exception as e:
        txt = "Mantenimiento automático falló: %s" % str(e)[:160]
        extra = []
    extra.append("Necesita OK de FitoGF (no se hace solo): borrar copias repetidas, unificar models/ y modelos/, mover copias anidadas en bak/.")
    return corto + " " + txt, det + "\n" + "\n".join(extra)



def _tamano_repo(corto, det):
    """24/11 (pedido FitoGF 10:29): buscar cómo optimizar el tamaño del repositorio y de ~/waix.
    Solo mide y propone; no borra nada (borrar necesita OK)."""
    import subprocess, hashlib
    base = H("~/waix")
    lin = ["Tamaño y cómo achicarlo:"]
    props = []
    # 1) repositorio git
    try:
        r = subprocess.run(["git", "-C", base, "count-objects", "-v"], capture_output=True, text=True, timeout=60)
        kv = dict(l.split(": ", 1) for l in r.stdout.splitlines() if ": " in l)
        git_kb = int(kv.get("size", 0)) + int(kv.get("size-pack", 0))
        lin.append("· Repositorio git: %s (%s objetos sueltos)" % (_human(git_kb * 1024), kv.get("count", "?")))
        if int(kv.get("count", 0)) > 500:
            props.append("compactar el repositorio git (git gc), seguro")
        r2 = subprocess.run(["git", "-C", base, "ls-files", "-z"], capture_output=True, text=True, timeout=60)
        grandes = []
        for f in r2.stdout.split("\0"):
            p = os.path.join(base, f)
            if f and os.path.isfile(p) and os.path.getsize(p) > 2 * 1024 * 1024:
                grandes.append((os.path.getsize(p), f))
        for s, f in sorted(grandes, reverse=True)[:5]:
            lin.append("· En git, archivo grande: %s (%s)" % (f, _human(s)))
        if grandes:
            props.append("sacar del repositorio los archivos grandes de arriba (agregarlos a .gitignore)")
    except Exception as e:
        lin.append("· git: no se pudo medir (%s)" % str(e)[:80])
    # 2) carpetas más pesadas
    tam = {}
    try:
        for d in os.listdir(base):
            p = os.path.join(base, d)
            if os.path.isdir(p) and not os.path.islink(p):
                t = 0
                for raiz, _, fs in os.walk(p):
                    for f in fs:
                        try:
                            t += os.lstat(os.path.join(raiz, f)).st_size
                        except OSError:
                            pass
                tam[d] = t
        tot = sum(tam.values())
        lin.append("· Total ~/waix: %s" % _human(tot))
        for d, t in sorted(tam.items(), key=lambda x: -x[1])[:8]:
            lin.append("· %s/: %s" % (d, _human(t)))
        cop = sum(tam.get(d, 0) for d in ("bak", "archivo_bak", "papelera", "work", "inbox"))
        if cop > 100 * 1024 * 1024:
            props.append("copias, papelera, trabajo e inbox suman %s: revisar y borrar lo viejo con OK" % _human(cop))
    except Exception as e:
        lin.append("· carpetas: error %s" % str(e)[:80])
    # 3) archivos enormes, modelos apagados y repetidos (huella parcial: inicio+final)
    big = []
    for raiz, _, fs in os.walk(base):
        if "/.git" in raiz:
            continue
        for f in fs:
            p = os.path.join(raiz, f)
            try:
                s = os.lstat(p).st_size
            except OSError:
                continue
            if s > 50 * 1024 * 1024:
                big.append((s, p))
    for s, p in big:
        if p.endswith(".off"):
            lin.append("· Modelo apagado (.off): %s (%s)" % (os.path.relpath(p, base), _human(s)))
            props.append("borrar o mover fuera el modelo apagado %s (%s) con OK" % (os.path.basename(p), _human(s)))
    def huella(p, s):
        h = hashlib.sha1()
        with open(p, "rb") as fh:
            h.update(fh.read(4 << 20)); fh.seek(max(0, s - (4 << 20))); h.update(fh.read(4 << 20))
        return h.hexdigest()
    vistos = {}
    for s, p in big:
        try:
            k = (s, huella(p, s))
        except Exception:
            continue
        if k in vistos:
            lin.append("· Probable repetido: %s = %s (%s)" % (os.path.relpath(p, base), os.path.relpath(vistos[k], base), _human(s)))
            props.append("dejar una sola copia de %s (%s) con OK" % (os.path.basename(p), _human(s)))
        else:
            vistos[k] = p
    if tam.get("models") and tam.get("modelos"):
        props.append("unificar models/ y modelos/ en una sola carpeta")
    if props:
        lin.append("Propuestas para achicar (las que borran piden OK):")
        lin += ["· " + x for x in props]
    return corto + " Revisé el tamaño: %d propuesta(s) para achicar." % len(props), det + "\n" + "\n".join(lin)


if __name__ == "__main__":
    import sys
    try:
        rep = barrer()
        corto, det = formatear(rep)
        if "--sin-mant" not in sys.argv:
            corto, det = _mant_auto(corto, det)
        if "--sin-tam" not in sys.argv:
            corto, det = _tamano_repo(corto, det)
        if "--no-pub" not in sys.argv:
            hora = publicar_consejo(corto, det)
            print(corto)
            print("publicado", hora)
        else:
            print(corto)
            print(det)
        _prog(paso="Listo", pct=100, linea=corto[:200], estado="listo",
              extra={"fin": time.strftime("%Y-%m-%dT%H:%M:%S")+"-03:00", "corto": corto, "detalles": det[:4000]})
        if "--json" in sys.argv:
            print(json.dumps(rep, ensure_ascii=False, indent=2))
    except Exception as e:
        _prog(paso="Error", pct=100, linea=str(e)[:200], estado="error",
              extra={"fin": time.strftime("%Y-%m-%dT%H:%M:%S")+"-03:00", "corto": "Error: "+str(e)[:160]})
        raise
