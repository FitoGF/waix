#!/usr/bin/env python3
"""Proyectos LOCALES: lo que se puede hacer sin internet, Waix lo hace él, aunque sea lento.
Un pedido se parte en micro-pasos (1 por ejercicio) con checker automático; se trabaja en
~/waix/work/proyecto_<slug>/ (nunca en archivos reales). Pistas graduales tras 3 fallos.
Al terminar: copia_seguridad (manifiesto sha256) + propuesta de integración en para_mentor.md."""
import os
import re, re, json, time, shutil, subprocess
H = os.path.expanduser
try:
    import monologo as _MONO
except Exception:
    _MONO=None
import local_llm as L
import recorte as _RT  # cortes 10/11: resumir errores sin perder la excepción
REP = H("~/.waix/entrenamiento"); PDIR = os.path.join(REP, "proyectos"); PM = os.path.join(REP, "para_mentor.md")


def _ruta_segura_escritura(f):
    """Evita open('/', 'w') y similares (Errno 13)."""
    try:
        if not f or f in ("/", ".", "") or os.path.isdir(f):
            return False
        # rechazo rutas absolutas fuera de work/ (salvo destino explícito ya filtrado)
        return True
    except Exception:
        return False

def _destinos(pr):
    """Siempre lista de rutas. Si destino era str, iterarlo daba '/' (Errno 13)."""
    d = (pr or {}).get("destino")
    if d is None or d == "" or d == []:
        return []
    if isinstance(d, (list, tuple)):
        return [x for x in d if isinstance(x, str) and x and x not in ("/", ".") and not x.endswith(os.sep)]
    if isinstance(d, str):
        if d in ("/", ".") or d.endswith(os.sep):
            return []
        return [d]
    return []

def _leer_para_mentor():
    """16/11 OK FitoGF: cuaderno actual + archivos por mes, sin perder pistas viejas."""
    try:
        import para_mentor_io as _PMIO
        return _PMIO.leer()
    except Exception:
        try:
            return open(PM, encoding="utf-8").read()
        except Exception:
            return ""
DS = os.path.join(REP, "dataset.jsonl"); PISTAS_MAX = 3
LECCION = "Si algo se puede hacer sin internet, lo hago yo aunque sea lento: lo parto en pasos chicos y los voy resolviendo."
_EJ = {"python": "print(1)", "bash": "echo 1", "sh": "echo 1", "zsh": "echo 1", "javascript": "console.log(1);", "js": "console.log(1);",
       "cpp": "int main() { return 0; }", "swift": "print(1)", "powershell": "Write-Output 1", "batch": "@echo 1", "html": "<p>1</p>", "markdown": "# 1", "json": "{}"}
class _Sys(str):  # formato 04/11b (OK usuario): ejemplo concreto de una línea en vez del marcador <…> que el modelo copiaba
    def format(self, *a, **k):
        k.setdefault("ej", _EJ.get(str(k.get("fmt", "")).lower(), "1")); return str.format(self, *a, **k)
SYS = _Sys("Eres Waix trabajando en un proyecto propio, un paso por vez. Responde SOLO con el archivo COMPLETO pedido, sin explicaciones: primera línea tres comillas invertidas y {fmt}; después todas las líneas del código real que resuelve el paso; última línea tres comillas invertidas.")  # 04/11c: sin ejemplo copiable
os.makedirs(PDIR, exist_ok=True)
# 1a 16/11 (OK FitoGF, Consejo 10:17): con archivo ya escrito y grande, o fallas por corte/plan JSON, pedir SOLO el parche
SYS_PARCHE = _Sys("Eres Waix trabajando en un proyecto propio, un paso por vez. El archivo ya existe: NO lo reescribas entero. Responde SOLO con uno o más parches, sin explicaciones, cada uno así: una línea <<<<<<< VIEJO, después las líneas EXACTAS del archivo actual que cambian (copiadas tal cual, pocas pero únicas), una línea =======, después las líneas nuevas que las reemplazan, y una línea >>>>>>> NUEVO. Para agregar código, en VIEJO pon la línea donde se inserta y en NUEVO esa misma línea más las nuevas. Código en {fmt}.")
SYS_FUNC = _Sys("Eres Waix trabajando en un proyecto propio, un paso por vez. El archivo ya existe y se conserva solo. NO lo reescribas entero. Responde SOLO con UN bloque de código {fmt} (primera línea tres comillas invertidas y {fmt}, última línea tres comillas invertidas) con la función pedida, nueva o corregida, completa (def entera, máximo unas 40 líneas) y los import que le falten. No repitas las otras funciones. Sin explicaciones.")  # 11/12 GROK: solo la función; el programa la pega en el archivo
_PARCHE_RE = re.compile(r"<<<<<<< ?VIEJO[^\n]*\n(.*?)\n?=======[^\n]*\n(.*?)\n?>>>>>>> ?NUEVO", re.S)
def _modo_parche(pa, actual):
    """True si conviene pedir parche: archivo existente no trivial y (grande, o el último fallo fue corte/plan JSON)."""
    a = actual or ""; u = pa.get("ult", "") or ""
    if not a.strip() or a.lstrip().startswith("# Archivo nuevo:"): return False
    return len(a) > 1500 or "cortada" in u or "plan JSON" in u
def _aplicar_parches(base, txt):
    """(texto_nuevo, n) si todos los parches VIEJO/NUEVO calzan exactos una sola vez; (None, motivo) si alguno no; (None, '') si no hay parches."""
    ps = _PARCHE_RE.findall(txt or "")
    if not ps: return None, ""
    t = base or ""
    for v, n in ps:
        c = t.count(v) if v.strip() else 0
        if c != 1: return None, ("parche: el bloque VIEJO no está tal cual en el archivo" if c == 0 else f"parche: el bloque VIEJO aparece {c} veces") + " (copiar las líneas exactas, con algo más de contexto)"
        t = t.replace(v, n, 1)
    return t, len(ps)

def _slug(t): return re.sub(r"[^a-z0-9]+", "_", t.lower())[:40].strip("_") or f"p{int(time.time())}"
def _wd(pr): d = H(pr.get("dir") or f"~/waix/work/proyecto_{pr['slug']}"); os.makedirs(d, exist_ok=True); return d
def _sync_status(pr):
    """14/11 OK FitoGF: STATUS en work/ coincide con el JSON canónico (no STATUS viejo)."""
    try:
        slug = pr.get("slug")
        if not slug: return
        wd = os.path.join(os.path.expanduser("~/waix/work"), "proyecto_" + slug)
        if not os.path.isdir(wd): return
        open(os.path.join(wd, "STATUS"), "w", encoding="utf-8").write(str(pr.get("estado") or "") + "\n" + _micro_status(pr))  # 27/11 GROK: + micro-paso
    except Exception:
        pass

def guardar(pr):
    json.dump(pr, open(os.path.join(PDIR, pr["slug"] + ".json"), "w"), ensure_ascii=False, indent=1)
    _sync_status(pr)
def _limpiar_pasos(pr):  # 03/11 (OK usuario 17:54): validar.py (pasos_validos) quita pasos vacíos/'?' → evita 'proyecto ?'
    try:
        import importlib.util as _iu
        _sp = _iu.spec_from_file_location("validar", os.path.expanduser("~/waix/work/pasos_validos/validar.py")); _v = _iu.module_from_spec(_sp); _sp.loader.exec_module(_v)
        n0 = len(pr.get("pasos", [])); pr["pasos"] = _v.limpiar(pr.get("pasos", []))
        if len(pr["pasos"]) < n0: open(os.path.expanduser("~/waix/work/implementar.log"), "a").write(json.dumps({"evento": "pasos_invalidos", "slug": pr.get("slug"), "quitados": n0 - len(pr["pasos"]), "t": time.time()}) + "\n")
    except Exception: pass
    return pr
def listar():
    out = []
    for f in sorted(os.listdir(PDIR)):
        if f.endswith(".json"):
            try: out.append(_limpiar_pasos(json.load(open(os.path.join(PDIR, f)))))
            except Exception: pass
    return out

# ---------- checkers genéricos ----------
def _run(cmd, cwd, to=20):
    # huerfanos 17/11 21h (grok-bot): grupo de procesos propio; al vencer el tiempo se mata el grupo entero.
    # Antes solo moría el hijo y el nieto quedaba vivo (aplicar_ahorro2.py corrió 7 h al 95 % de CPU).
    import signal as _sig
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = p.communicate(timeout=to); return p.returncode, out, _RT.resumir(err, 400)
    except subprocess.TimeoutExpired:
        try: os.killpg(p.pid, _sig.SIGKILL)
        except Exception: p.kill()
        try: p.communicate(timeout=5)
        except Exception: pass
        return 1, "", "timeout"

def _nombres_top(src):
    """nombres 26/11 GROK: funciones/clases definidas arriba del todo en un .py (para avisar si el nombre no es el pedido)."""
    import ast as _ast
    try: return [n.name for n in _ast.parse(src).body if isinstance(n, (_ast.FunctionDef, _ast.AsyncFunctionDef, _ast.ClassDef))]
    except Exception: return []
def _nombres_pedidos(pa):
    """nombres 26/11 GROK: los nombres que la prueba importa del archivo del paso (from mod import a, b as c)."""
    ck = pa.get("check") or {}; arch = pa.get("archivo", "")
    if ck.get("tipo") != "py_func" or not arch.endswith(".py"): return []
    out = []
    for m in re.finditer(r"from\s+" + re.escape(arch[:-3]) + r"\s+import\s+([\w ,]+)", ck.get("prueba", "")):
        for p in m.group(1).split(","):
            p = p.strip().split()
            if p and p[0] not in out: out.append(p[0])
    for m in re.finditer(r"_imp\(\s*['\"]" + re.escape(arch[:-3]) + r"['\"]\s*,\s*['\"](\w+)['\"]", ck.get("prueba", "")):  # 06/12 GROK: pruebas con motivo usan _imp('mod','fn')
        if m.group(1) not in out: out.append(m.group(1))
    return out
def _check0(paso, wd):
    c = paso["check"]; f = os.path.join(wd, paso["archivo"])
    if not os.path.exists(f) or not open(f, errors="ignore").read().strip(): return False, "el archivo quedó vacío o no existe"
    src = open(f, errors="ignore").read(); t = c["tipo"]
    if t == "py_func":  # importa el módulo y compara la salida contra datos de prueba
        rc, out, err = _run(["python", "-c", c["prueba"]], wd)
        _det = f"salida={(_RT.medio(out.strip(), 400) if 'dio error' in out else _RT.resumir(out, 300) if 'Traceback' in out else _RT.medio(out.strip(), 200))!r} error={_RT.resumir(err, 300)!r}"
        try:  # nombres 26/11 GROK: «cannot import name» se repetía días; digo qué nombre falta y qué nombres definió
            _mi = re.search(r"cannot import name '(\w+)'", (err or "") + (out or ""))
            if _mi: _det += f" | falta {_mi.group(1)} en {paso['archivo']}; tu archivo define: {_nombres_top(src) or 'nada'}; escribe def {_mi.group(1)}( arriba del todo, sin clase ni self"
            _mod = paso["archivo"][:-3] if paso["archivo"].endswith(".py") else ""
            if _mod and re.search(r"^\s*(from\s+" + re.escape(_mod) + r"\s+import|import\s+" + re.escape(_mod) + r"\b)", src, re.M):  # 27/11 autonomia GROK
                _det += f" | ImportError circular: {paso['archivo']} se importa a sí mismo (from {_mod} import ...); borra esa línea"
        except Exception: pass
        return rc == 0 and out.strip() == c["esperado"], _det
    if t == "html_ids":
        falt = [i for i in c["ids"] if not re.search(rf"id=[\"']{i}[\"']", src)]
        return not falt, f"faltan ids: {falt}" if falt else "ids ok"
    if t == "js":
        rc, _, err = _run(["node", "--check", f], wd)
        falt = [r for r in c["regex"] if not re.search(r, src)]
        return rc == 0 and not falt, f"node --check={'ok' if rc == 0 else _RT.resumir(err, 200)}; falta: {falt}"
    if t == "regex":
        malos = [r for r in c.get("no", []) if re.search(r, src, re.S)]; falt = [r for r in c.get("si", []) if not re.search(r, src, re.S)]
        return not malos and not falt, f"sobra: {malos}; falta: {falt}"
    if t == "plan":
        n = len(re.findall(r"^\s*(-|\d+[.)])\s+\S", src, re.M)); return n >= 3, f"pasos en el plan: {n} (mínimo 3)"
    if t == "compila":
        if f.endswith(".py"): rc, _, err = _run(["python", "-m", "py_compile", f], wd)
        elif f.endswith(".js"): rc, _, err = _run(["node", "--check", f], wd)
        else: rc, err = 0, ""
        return rc == 0 and len(src) > 40, f"compila={'ok' if rc == 0 else _RT.resumir(err, 250)}, tamaño={len(src)}"
    if t == "nube":  # 03/11 (OK usuario 16:02): pasa la prueba local y luego corre en GitHub Actions (Linux/Windows/macOS)
        if c.get("local"):
            ok0, d0 = _check0(dict(paso, check=c["local"]), wd)
            if not ok0: return False, "local: " + d0
        import nube_ci
        arch = {a: open(os.path.join(wd, a), errors="ignore").read() for a in c["archivos"] if os.path.exists(os.path.join(wd, a))}
        ok1, sha = nube_ci.subir(c["carpeta"], arch)
        if not ok1: return False, "nube: " + sha
        r = nube_ci.resultado(sha, esperar=c.get("esperar", 720))
        if not r: return False, f"nube: sin resultado todavía para {sha[:8]}"
        return r["ok"], f"nube {r['por_so']}: " + _RT.medio(r["texto"], 300)
    if t == "cmd":  # 22/11 GROK: corre un comando simple (node/python) y compara la salida exacta; antes daba "checker desconocido cmd"
        import shlex
        args = shlex.split(c["cmd"])
        if not args or args[0] not in ("node", "python", "python3"): return False, f"comando no permitido: {args[:1]}"
        rc, out, err = _run(args, wd)
        return rc == 0 and out.strip() == c["esperado"].strip(), f"salida={_RT.medio(out.strip(), 200)!r} esperado={c['esperado']!r} error={_RT.resumir(err, 300)!r}"
    return False, f"checker desconocido {t}"

# ---------- proyecto ventana de entrenamiento ----------
def _snip(path, a, b):
    try: return "".join(open(H(path), errors="ignore").readlines()[a:b])
    except Exception: return ""

def proyecto_ventana():
    hist_fmt = '{"t": 1793119350.4, "lang": "python", "tarea": "...", "clave": "...", "ok": false, "origen": "plantilla", "area": "17"}'
    cola_fmt = '{"lang":"python","tarea":"...","esperado":"751","item":"c17.3"}  (también hay líneas {"id":..., "tipo":"autodiagnostico", "desafio":"..."})'
    datos = ('import json;open("h.jsonl","w").write("\\n".join(json.dumps(dict(t=i,tarea=f"t{i}",ok=i%2==0,area="4")) for i in range(5)));'
             'open("c.jsonl","w").write(json.dumps(dict(tarea="p1"))+"\\n"+json.dumps(dict(desafio="p2"))+"\\n");')
    menu = _snip("~/waix/www/index.html", 116, 125); bs = _snip("~/waix/www/index.html", 135, 141)
    P = lambda i, tarea, archivo, fmt, check, ctx, pistas: dict(id=i, tarea=tarea, archivo=archivo, fmt=fmt, check=check, contexto=ctx, pistas=pistas, estado="pendiente", racha=0, pistas_dadas=0, intentos=0)
    pasos = [
     P(1, "En ventana.py escribe la función hechos(ruta, n) que lee el archivo JSONL de historial y devuelve una lista con los últimos n registros como dicts {tarea, ok, area}, del más nuevo al más viejo.",
       "ventana.py", "python", dict(tipo="py_func", prueba=datos + "import ventana;print(json.dumps(ventana.hechos('h.jsonl',2)))",
       esperado=json.dumps([dict(tarea="t4", ok=True, area="4"), dict(tarea="t3", ok=False, area="4")])),
       f"Formato de cada línea de historial_ejercicios.jsonl:\n{hist_fmt}",
       ["¿Lees el archivo línea por línea con json.loads?", "¿Te quedas con los últimos n y los das vuelta?", "Cada elemento debe tener solo las claves tarea, ok y area."]),
     P(2, "Agrega a ventana.py (mantén hechos) la función proximos(ruta_cola, n) que devuelve una lista con el texto de los próximos n desafíos de la cola: usa 'tarea' o, si no está, 'desafio'.",
       "ventana.py", "python", dict(tipo="py_func", prueba=datos + "import ventana;print(json.dumps(ventana.proximos('c.jsonl',5)))", esperado=json.dumps(["p1", "p2"])),
       f"Formato de desafios_mentor.jsonl:\n{cola_fmt}", ["¿Qué devuelves si una línea no tiene 'tarea'?", "dict.get acepta un valor por defecto.", "Devuelve solo strings, no dicts."]),
     P(3, "Escribe ventana.html: un fragmento <div id=\"ventanaEntreno\"> con tres secciones con ids vHechos, vEnCurso y vProximos (títulos Hechos / En curso / Próximos) y un botón para cerrar.",
       "ventana.html", "html", dict(tipo="html_ids", ids=["ventanaEntreno", "vHechos", "vEnCurso", "vProximos"]),
       f"Así es el backstage actual (estilo a imitar):\n{bs}", ["¿Están los cuatro id escritos exactamente así?", "Cada sección es un elemento con atributo id.", "Mira mayúsculas: vEnCurso no es venCurso."]),
     P(4, "Escribe ventana.js: una función cargarVentana() que hace fetch('/api/entreno') (JSON {hechos:[], en_curso:'', proximos:[]}) y llena vHechos, vEnCurso y vProximos; y que se repite cada 5 segundos con setInterval.",
       "ventana.js", "javascript", dict(tipo="js", regex=[r"function\s+cargarVentana|cargarVentana\s*=", r"fetch\(\s*['\"]/api/entreno", r"setInterval", r"vHechos", r"vEnCurso", r"vProximos"]),
       "Los ids están en ventana.html (paso 3). Las demás vistas del backstage usan document.getElementById.",
       ["¿node --check acepta tu archivo?", "¿Usas los tres ids y la URL exacta?", "setInterval recibe la función y los milisegundos."]),
     P(5, "En index.html (es una COPIA de trabajo): saca el botón '🏋️ Entrenar' del menú y ponlo en la barra de pestañas del backstage, con onclick que abra la ventana (abrirVentana()) en vez de mandar /entrenar. Ojo: el archivo usa %% para los porcentajes (es plantilla).",
       "index.html", "html", dict(tipo="regex", no=[r"text:'/entrenar'"], si=[r"bsTabCode.*?abrirVentana\(\)", r"🏋️"]),
       f"Menú actual:\n{menu}\nPestañas del backstage:\n{bs}", ["¿Quedó todavía algún botón que mande /entrenar?", "El botón nuevo va después de la pestaña 💻 Código.", "Mantén el %% en los estilos."]),
     P(6, "Propuesta de endpoint (NO tocas la API): en endpoint.py escribe la función datos_entreno() que devuelve el dict {hechos, en_curso, proximos} usando hechos() y proximos() de ventana.py; en_curso es el último 'tarea' del historial o ''.",
       "endpoint.py", "python", dict(tipo="py_func", prueba=datos + "import endpoint,ventana;d=endpoint.datos_entreno('h.jsonl','c.jsonl');print(sorted(d))",
       esperado="['en_curso', 'hechos', 'proximos']"),
       "Firma sugerida: datos_entreno(ruta_hist, ruta_cola). Importa ventana.", ["¿El dict tiene exactamente esas tres claves?", "¿Importas ventana?", "Reutiliza hechos() y proximos()."]),
    ] + pasos_tareas(7)
    return dict(slug="ventana_entrenamiento", prioridad=1, pedido="Convierte el botón de entrenar en una ventana dentro del backstage y ampliala a un apartado 'Tareas' con Pendientes / En curso / Hechas (proyectos y pasos, pedidos, retos de autodiag y maestría, ejercicio actual)",
                creado=time.time(), estado="activo", pasos=pasos, copiar=[H("~/waix/www/index.html"), _API], destino=[H("~/waix/www/index.html"), _API])

def pasos_tareas(ini=7):
    """Ampliación 27/10 20:28: la ventana pasa a ser el apartado 'Tareas' (Pendientes / En curso / Hechas)."""
    datos = ("import json,os;os.makedirs('pr',exist_ok=True)\n"
             "json.dump(dict(slug='reset',estado='activo',pedido='botón reset',pasos=[dict(id=1,tarea='traba',estado='ok'),dict(id=2,tarea='reset_estado',estado='pendiente'),dict(id=3,tarea='http',estado='pendiente')]),open('pr/reset.json','w'))\n"
             "json.dump(dict(slug='viejo',estado='aprobado',pedido='x',pasos=[dict(id=1,tarea='a',estado='ok')]),open('pr/viejo.json','w'))\n"
             "json.dump(dict(maestria_waixos=dict(nivel=2),autodiagnostico=dict(autodiag_a=dict(ok=True),autodiag_b=dict(ok=False))),open('prog.json','w'))\n")
    prog = '{"maestria_waixos": {"nivel": 1, ...}, "autodiagnostico": {"autodiag_a": {"ok": false, ...}}}'
    proy = '{"slug": "boton_reset", "estado": "activo|propuesto|aprobado", "pedido": "...", "pasos": [{"id": 1, "tarea": "...", "estado": "pendiente|ok"}]}'
    return [
     _P(ini, "Agrega a ventana.py (mantén lo anterior) tareas_proyectos(carpeta): lee cada .json de la carpeta de proyectos y devuelve {pendientes, en_curso, hechas} con textos 'slug: tarea del paso'. En un proyecto activo, el PRIMER paso pendiente va a en_curso y los demás pendientes a pendientes; los pasos 'ok' van a hechas. Si el proyecto no está activo, todos sus pasos van a hechas. Ordena los archivos por nombre.",
        "ventana.py", "python", dict(tipo="py_func", prueba=datos + "import ventana;print(json.dumps(ventana.tareas_proyectos('pr'),sort_keys=True))",
        esperado=json.dumps(dict(en_curso=["reset: reset_estado"], hechas=["reset: traba", "viejo: a"], pendientes=["reset: http"]), sort_keys=True)),
        f"Cada archivo de ~/.waix/entrenamiento/proyectos/ es así:\n{proy}",
        ["¿Recorres sorted(os.listdir(carpeta)) y solo los .json?", "Lleva una bandera para saber si ya pusiste un paso en en_curso en ese proyecto.", "El texto es f\"{slug}: {tarea}\"."]),
     _P(ini + 1, "Agrega a ventana.py tareas(carpeta, ruta_progreso, actual): junta tareas_proyectos con los retos de progreso.json: cada autodiag con ok True va a hechas ('autodiag_a'), con ok False a pendientes; la maestría va a en_curso como 'maestría WaixOS nivel N'; si actual (el ejercicio o STEP actual) no está vacío va PRIMERO en en_curso. Devuelve {pendientes, en_curso, hechas}.",
        "ventana.py", "python", dict(tipo="py_func", prueba=datos + "import ventana;d=ventana.tareas('pr','prog.json','vocales');print(d['en_curso'],d['pendientes'],d['hechas'])",
        esperado="['vocales', 'reset: reset_estado', 'maestría WaixOS nivel 2'] ['reset: http', 'autodiag_b'] ['reset: traba', 'viejo: a', 'autodiag_a']"),
        f"Formato de ~/.waix/entrenamiento/progreso.json (solo lo que importa):\n{prog}",
        ["¿Reutilizas tareas_proyectos y después agregas?", "Si progreso.json no tiene la clave, usa .get(..., {}).", "actual va con insert(0, ...) solo si no está vacío."]),
     _P(ini + 2, "En la COPIA de waix-api.py agrega GET /api/tareas que devuelva con self._json(200, ...) el dict {pendientes, en_curso, hechas} (puedes importar ventana o copiar tu función), usando STEP[0] como actual. Que compile y no borres rutas.",
        "waix-api.py", "python", dict(tipo="regex", compilar="py", si=[r"/api/tareas[\s\S]{0,900}_json\(\s*200", r"/api/tareas[\s\S]{0,900}(pendientes|tareas\()", r"/api/tareas[\s\S]{0,900}STEP\[0\]", r"/api/events", r"/api/status"], no=[]),
        "Las rutas GET de tu API están en do_GET y responden con self._json(200, {...}), por ejemplo /api/events.",
        ["¿La ruta está en do_GET y no en do_POST?", "Mira cómo hace return self._json(200, ...) /api/events.", "Pasa STEP[0] como 'actual'."]),
     _P(ini + 3, "En la COPIA de index.html agrega en el Backstage, junto a '📋 Eventos' y '💻 Código', una pestaña '✅ Tareas' que muestre un div con tres listas (ids tPendientes, tEnCurso, tHechas, títulos Pendientes / En curso / Hechas) llenadas con fetch('/api/tareas') y refrescadas con setInterval. No borres nada.",
        "index.html", "html", dict(tipo="regex", si=[r"bsTabCode[\s\S]{0,600}Tareas", r"id=[\"']tPendientes", r"id=[\"']tEnCurso", r"id=[\"']tHechas", r"fetch\(\s*['\"]/api/tareas", r"setInterval", r"bsTabLog", r"Bóveda"], no=[]),
        "Pestañas actuales: <button class=\"chip active\" id=\"bsTabLog\" onclick=\"switchBsTab('log')\">📋 Eventos</button> <button class=\"chip\" id=\"bsTabCode\" ...>💻 Código</button>. Ojo: index.html usa %% para los porcentajes.",
        ["¿El botón nuevo está después de bsTabCode y usa switchBsTab como los otros?", "Un div oculto por defecto con las tres listas; switchBsTab lo muestra.", "La función que llena las listas vacía cada una (innerHTML='') y agrega un <li> por tarea."]),
    ]

# ---- Retos de integración local-first (andamiaje; Waix los resuelve, el mentor aprueba) ----
_HOOK_ANCLA = '    reply = ""\n    if wants_code(text) and is_online():'
_HARNESS = r"""import sys,types,importlib.util as u
sys.path.insert(0,'.')
sys.modules['proyectos']=types.SimpleNamespace(respuesta_pedido=lambda t:'PROYECTO')
s=u.spec_from_file_location('api','api_prueba.py');m=u.module_from_spec(s);s.loader.exec_module(m)
n=[0]
def nube(*a,**k):
    n[0]+=1;return 'NUBE'
m.cloud_chat=nube;m.is_online=lambda:True;m.local_chat=lambda *a,**k:'LOCAL';m.web_search=lambda q:'';m.hist_add=lambda *a,**k:None;m.ev=lambda *a,**k:None;m.llm=lambda *a,**k:'print(1)';m.write_code=lambda *a,**k:'';m.run_code=lambda *a,**k:''
def T(t):
    n[0]=0;r=m.agent(t)['reply'];return ('NUBE' if r=='NUBE' else str(r))+' '+str(n[0])
"""
def _check_hook(paso, wd):
    """Inserta el snippet de Waix en una COPIA de waix-api.py y prueba el comportamiento real de agent()."""
    c = paso["check"]; fn = os.path.join(wd, paso["archivo"])
    if not os.path.exists(fn): return False, "no existe " + paso["archivo"]
    snip = open(fn, errors="ignore").read().rstrip("\n")
    import textwrap; snip = textwrap.indent(textwrap.dedent(snip), "    ")
    base = open(os.path.join(wd, "waix-api.py"), errors="ignore").read()
    if _HOOK_ANCLA not in base: return False, "no encuentro el ancla en la copia de waix-api.py"
    open(os.path.join(wd, "api_prueba.py"), "w").write(base.replace(_HOOK_ANCLA, '    reply = ""\n' + snip + '\n    if wants_code(text) and is_online():', 1))
    rc, _o, er = _run(["python", "-m", "py_compile", "api_prueba.py"], wd)
    if rc: return False, "no compila: " + er
    prueba = _HARNESS + "".join(f"print(T({t!r}))\n" for t, _ in c["casos"])
    rc, out, er = _run(["python", "-c", prueba], wd, 90)
    sal = (out or "").strip().splitlines(); esp = [e for _, e in c["casos"]]
    return sal == esp, f"esperado={esp} salida={sal} error={_RT.resumir(er, 250)!r}"

def check(paso, wd):
    c = paso["check"]
    if c["tipo"] == "hook": return _check_hook(paso, wd)
    if c["tipo"] == "accion": return _check_accion(paso, wd)
    if c["tipo"] == "cuentas": return _check_cuentas(paso, wd)
    if c["tipo"] == "gitignore": return _check_gitignore(paso, wd)
    comp = c.get("compilar")
    if comp:
        fn = os.path.join(wd, paso["archivo"])
        if not os.path.exists(fn): return False, "no existe " + paso["archivo"]
        rc, _o, er = _run(["sh", "-n", fn] if comp == "sh" else ["python", "-m", "py_compile", fn], wd)
        if rc: return False, "no compila: " + er
    return _check0(paso, wd)

def _snip_func(path, nombre, maxl=60):
    L = open(H(path), errors="ignore").read().splitlines()
    i = next((k for k, l in enumerate(L) if l.startswith(f"def {nombre}(")), 0)
    return "\n".join(f"{k+1}: {L[k]}" for k in range(i, min(i + maxl, len(L))))

_P = lambda i, tarea, archivo, fmt, check, ctx, pistas: dict(id=i, tarea=tarea, archivo=archivo, fmt=fmt, check=check, contexto=ctx, pistas=pistas, estado="pendiente", racha=0, pistas_dadas=0, intentos=0)
_API = H("~/waix/bin/waix-api.py")

def proyecto_local_first():
    ag = _snip_func("~/waix/bin/waix-api.py", "agent", 60)
    casos_lf = [("cuéntame un chiste corto", "LOCAL 0"), ("explicame que es la fotosintesis", "LOCAL 0"), ("preguntale a la colmena si el cafe es sano", "NUBE 1")]
    pasos = [
     _P(1, "Lee tu función agent() y escribe localizar.md: una lista con '-' de cada lugar donde agent() usa la nube (nombre de la función que llama y número de línea), y cuál camino hay que conservar.",
        "localizar.md", "markdown", dict(tipo="regex", si=[r"cloud_chat", r"\b7\d\d\b", r"(?i)colmena"], no=[]),
        f"Tu código real (waix-api.py, función agent):\n{ag}",
        ["¿Buscaste todas las veces que aparece una función con 'cloud' en el nombre?", "Cada ítem necesita el número de línea que ves a la izquierda.", "Lo que se conserva es lo que consulta a varias IAs."]),
     _P(2, "Escribe localfirst.py con la función es_local_first(texto) -> bool: True si el pedido lo tienes que resolver tú con tu modelo local; False solo si el usuario pide la colmena.",
        "localfirst.py", "python", dict(tipo="py_func", prueba="import localfirst as l;print([l.es_local_first(t) for t in ['hola','Preguntale a la COLMENA algo','haceme un resumen']])", esperado="[True, False, True]"),
        "La colmena tiene su propio botón 🐝 y endpoint /api/colmena; si en el chat alguien la nombra, ese pedido puede ir a la nube.",
        ["¿Comparas sin importar mayúsculas?", "Un 'in' sobre el texto en minúsculas alcanza.", "Devuelve un bool, no un string."]),
     _P(3, "Escribe hook.py: un fragmento de código (no una función completa) que va DENTRO de agent(), justo antes de 'if wants_code(text) and is_online():'. Si es_local_first(text), responde con local_chat y devuelve {'reply':..., 'tools': notes}; si no, no hagas nada (sigue el camino de siempre).",
        "hook.py", "python", dict(tipo="hook", casos=casos_lf),
        f"Variables disponibles en ese punto: text, ctx (resultados web si el usuario pidió buscar), notes (lista), low. local_chat(texto) devuelve un string o None. Importa tu módulo con 'from localfirst import es_local_first'.\n{ag}",
        ["¿Tu fragmento usa la misma indentación que el resto de agent()?", "Si local_chat devuelve None, ¿qué debería pasar?", "Pasale ctx + text a local_chat cuando hay resultados web."]),
    ]
    return dict(slug="local_first", pedido="Aunque haya internet, resuelve los pedidos con tu modelo local; la nube solo para la colmena y la mentoría (y búsqueda web pedida explícitamente / Telegram)",
                creado=time.time(), estado="activo", pasos=pasos, copiar=[_API], destino=[_API])

def proyecto_pedidos():
    ag = _snip_func("~/waix/bin/waix-api.py", "agent", 60)
    br = next((l for l in open(_API, errors="ignore").read().splitlines() if l.startswith("BUILD_RE")), "")
    casos = [("crea un script que cuente archivos en una carpeta", "PROYECTO 0"), ("tenes tareas pendientes?", "LOCAL 0"), ("cuéntame un chiste", "LOCAL 0"), ("preguntale a la colmena si llueve", "NUBE 1")]
    pasos = [
     _P(1, "Escribe tareas.py con es_tarea(texto) -> bool: True si el texto es un pedido de trabajo (crear, programar, arreglar, instalar...), False si es una pregunta o charla. Las preguntas que terminan en '?' NO son tareas.",
        "tareas.py", "python", dict(tipo="py_func", prueba="import tareas as t;print([t.es_tarea(x) for x in ['crea un script de backup','tenes tareas pendientes?','hola','arregla el boton de audio']])", esperado="[True, False, False, True]"),
        f"Tu regex actual de pedidos de trabajo:\n{br}",
        ["¿Qué pasa con 'tenes tareas pendientes?' en tu regex?", "Mira primero si termina en '?'.", "re.search con re.I, después el chequeo del '?'."]),
     _P(2, "Escribe respuesta.py con mensaje(n) -> str: la respuesta honesta al usuario cuando partes su pedido en n pasos locales. Tiene que decir que no puedes hacerlo de una con tu modelo local, cuántos pasos son y que avisas por Telegram.",
        "respuesta.py", "python", dict(tipo="py_func", prueba="import respuesta as r,re;m=r.mensaje(4);print(bool(re.search('(?i)no puedo hacerlo de una',m)) and '4' in m and 'Telegram' in m)", esperado="True"),
        "Ejemplo del tono: 'No puedo hacerlo de una con mi modelo local; lo parte en N pasos y lo voy haciendo en mis entrenamientos, te aviso por Telegram'.",
        ["¿Usas n dentro del texto (f-string)?", "¿Está la palabra Telegram con T mayúscula?", "Copia la frase del contexto y reemplaza N."]),
     _P(3, "Escribe hook.py: fragmento que va DENTRO de agent() antes de 'if wants_code(text) and is_online():'. Si NO es colmena: si es_tarea(text) -> devuelve {'reply': proyectos.respuesta_pedido(text), 'tools': notes}; si no, responde con local_chat. Si es colmena, no hagas nada.",
        "hook.py", "python", dict(tipo="hook", casos=casos),
        f"Disponibles: text, ctx, notes, low. Importa 'import proyectos', 'from tareas import es_tarea' y, si quieres, 'from localfirst import es_local_first' (o revisa 'colmena' tú).\n{ag}",
        ["¿Chequeas la colmena ANTES que la tarea?", "proyectos.respuesta_pedido ya crea el proyecto y arma el texto.", "Mantén la indentación de 4 espacios del cuerpo de agent()."]),
    ]
    return dict(slug="pedidos_a_proyecto", pedido="Cuando te piden una tarea, partila en un proyecto local de micro-pasos y responde honestamente, en vez de mandarla a la nube",
                creado=time.time(), estado="activo", pasos=pasos, copiar=[_API], destino=[_API])

LECCION_LF = "Aunque haya internet, primero lo intento con mi modelo local; la nube es solo para la colmena y la mentoría. Si algo se puede hacer sin internet, lo hago yo aunque sea lento."
def _leccion_lf():
    lp = H("~/.waix/lecciones.md")
    try: ya = open(lp, encoding="utf-8").read()
    except FileNotFoundError: ya = ""
    if LECCION_LF not in ya: open(lp, "a", encoding="utf-8").write(f"\n- {LECCION_LF}\n")

def urgente_pendiente():
    return any(p.get("estado") == "activo" and p.get("prioridad", 5) <= 1 and any(x["estado"] == "pendiente" and time.time() >= x.get("pausa_hasta", 0) for x in p["pasos"]) for p in listar())

def proyecto_ahorro():
    """URGENTE (pedido del usuario 27/10 18:03): botón de ahorro de batería en el menú."""
    menu = _snip("~/waix/www/index.html", 116, 125)
    wd_ = open(H("~/waix/bin/watchdog.sh"), errors="ignore").read().splitlines()
    wdog = "\n".join(f"{i+1}: {l}" for i, l in enumerate(wd_) if 60 <= i <= 92)
    tg = _snip_func("~/waix/bin/telegram.py", "main", 30) if "def main(" in open(H("~/waix/bin/telegram.py")).read() else ""
    pasos = [
     _P(1, "Escribe ahorro.py con activar(ruta_flag, apagar_modelo, reposo_off): guarda en ruta_flag un JSON {\"on\": true, \"t\": <hora>}, llama a reposo_off() (pausa tus entrenamientos) y a apagar_modelo() (baja llama-server). Las dos son funciones que recibe como parámetro.",
        "ahorro.py", "python", dict(tipo="py_func", prueba="import ahorro,json;c=[];ahorro.activar('f.json',lambda:c.append('m'),lambda:c.append('r'));print(json.load(open('f.json'))['on'],sorted(c))", esperado="True ['m', 'r']"),
        "Ya tienes: reposo.set_activo(False) para pausar entrenamientos y local_llm.bajar() para el modelo. Aquí solo los recibes como parámetros.",
        ["¿Escribes el archivo con json.dump?", "¿Llamas a las dos funciones que recibes?", "El orden de los parámetros es ruta, apagar_modelo, reposo_off."]),
     _P(2, "Agrega a ahorro.py (mantén activar) desactivar(ruta_flag, reposo_on) que guarda {\"on\": false} y llama reposo_on(), y activo(ruta_flag) -> bool (False si el archivo no existe).",
        "ahorro.py", "python", dict(tipo="py_func", prueba="import ahorro,json;c=[];ahorro.activar('f.json',lambda:None,lambda:None);a=ahorro.activo('f.json');ahorro.desactivar('f.json',lambda:c.append('r'));print(a,ahorro.activo('f.json'),ahorro.activo('no.json'),c)", esperado="True False False ['r']"),
        "Es el interruptor para apagar el modo ahorro.", ["¿Qué pasa si el archivo no existe?", "os.path.exists antes de abrir.", "activo devuelve el valor de 'on'."]),
     _P(3, "En index.html (COPIA de trabajo) agrega al menú (topDropdownContent) un botón '🔋 Ahorro' que haga fetch('/api/ahorro', POST) y muestre la respuesta. No borres los otros botones. Mira cómo escriben los porcentajes los botones vecinos (es plantilla).",
        "index.html", "html", dict(tipo="regex", si=[r"topDropdownContent[\s\S]{0,3000}🔋", r"/api/ahorro", r"Bóveda", r"Backstage"], no=[r"🔋[^\n]*[^%]%[^%]"]),
        f"Menú actual:\n{menu}", ["¿Está el botón dentro del div del menú?", "Copia el estilo de un botón vecino.", "En los botones del menú el % va doble."]),
     _P(4, "En watchdog.sh (COPIA) haz que, si existe ~/.waix/ahorro.json con \"on\": true, NO lance reposo.py y revise el cuerpo cada 3600 s en vez de 600.",
        "watchdog.sh", "sh", dict(tipo="regex", compilar="sh", si=[r"ahorro", r"3600", r"reposo\.py", r"cuerpo\.py"], no=[]),
        f"Tu watchdog.sh real:\n{wdog}", ["¿sh -n acepta tu archivo?", "grep -q '\"on\": true' sobre el archivo te da la condición.", "Usa una variable para el intervalo del cuerpo."]),
     _P(5, "En telegram.py (COPIA) haz que, con el modo ahorro activo, el bucle espere más entre consultas (por ejemplo time.sleep(30) en vez de 1).",
        "telegram.py", "python", dict(tipo="regex", compilar="py", si=[r"ahorro", r"sleep\(\s*[1-9]\d+[^\n]*ahorro|ahorro[\s\S]{0,300}sleep\(\s*[1-9]\d+"], no=[]),
        "El bucle principal llama getUpdates y al final hace time.sleep(1).\n" + tg, ["¿Compila?", "Lee el flag en cada vuelta, no una sola vez.", "Elige la espera según el flag."]),
     _P(6, "Propuesta de endpoint (NO tocas la API): endpoint_ahorro.py con manejar(on, ruta_flag, apagar_modelo, reposo_off, reposo_on) que usa ahorro.activar/desactivar y devuelve un texto honesto para el usuario.",
        "endpoint_ahorro.py", "python", dict(tipo="py_func", prueba="import endpoint_ahorro as e,ahorro;n=lambda:None;a=e.manejar(True,'f.json',n,n,n);x=ahorro.activo('f.json');b=e.manejar(False,'f.json',n,n,n);print(x,ahorro.activo('f.json'),bool(a) and bool(b))", esperado="True False True"),
        "Importa ahorro. El texto debe decir qué hiciste (entrenamientos pausados, modelo apagado) o que lo desactivaste.",
        ["¿Devuelves un string en los dos casos?", "on=True → activar, si no → desactivar.", "Pasa los parámetros en el mismo orden."]),
    ]
    A = [H("~/waix/www/index.html"), H("~/waix/bin/watchdog.sh"), H("~/waix/bin/telegram.py")]
    return dict(slug="ahorro_bateria", prioridad=0, urgente=True, pedido="Urgente: botón para ahorrar batería en el menú; al activarlo detienes todos tus entrenamientos y bajas el consumo al máximo",
                creado=time.time(), estado="activo", pasos=pasos, copiar=A, destino=A)

def proyecto_cupo():
    """Reserva de cupo de internet para urgencias (pedido del usuario 27/10 18:05)."""
    col = open(H("~/waix/bin/colmena.py"), errors="ignore").read()
    provs = sorted(set(re.findall(r"(gemini|groq|openrouter|mistral|cerebras|cohere|together|huggingface)", col, re.I)), key=str.lower)
    pasos = [
     _P(1, "Escribe cupo.py con registrar(estado, proveedor, hoy): estado es un dict; suma 1 al uso del proveedor en el día 'hoy' y si cambió el día reinicia los contadores. Devuelve el uso actual.",
        "cupo.py", "python", dict(tipo="py_func", prueba="import cupo;e={};[cupo.registrar(e,'groq','d1') for _ in range(3)];cupo.registrar(e,'gemini','d1');a=cupo.registrar(e,'groq','d1');b=cupo.registrar(e,'groq','d2');print(a,b)", esperado="4 1"),
        f"Proveedores gratis que usas (colmena.py): {', '.join(provs) or 'gemini, groq, openrouter'}.",
        ["Guarda en el estado el día y un dict de usos.", "Si estado['dia'] != hoy, empieza de cero.", "dict.get(prov, 0) + 1."]),
     _P(2, "Agrega puede_usar(estado, proveedor, urgente, limite, reserva=0.25): lo NO urgente solo pasa mientras uso < int(limite*(1-reserva)); lo urgente pasa mientras uso < limite (la reserva es solo para urgencias).",
        "cupo.py", "python", dict(tipo="py_func", prueba="import cupo;e={}\nn=u=0\nfor _ in range(20):\n    if cupo.puede_usar(e,'groq',False,10): cupo.registrar(e,'groq','d1'); n+=1\nfor _ in range(20):\n    if cupo.puede_usar(e,'groq',True,10): cupo.registrar(e,'groq','d1'); u+=1\nprint(n,u)", esperado="7 3"),
        "Simulación del checker: 20 pedidos normales y después 20 urgentes con límite 10.",
        ["¿Qué devuelves si el proveedor nunca se usó?", "Calcula el tope según urgente o no.", "int(10*0.75) es 7."]),
     _P(3, "Agrega senal(estado, proveedor, codigo): si codigo es 429 o 402, marca ese proveedor agotado por el día, y puede_usar devuelve False para él (aun urgente).",
        "cupo.py", "python", dict(tipo="py_func", prueba="import cupo;e={};cupo.registrar(e,'groq','d1');cupo.senal(e,'groq',429);cupo.senal(e,'gemini',500);print(cupo.puede_usar(e,'groq',True,10),cupo.puede_usar(e,'gemini',False,10))", esperado="False True"),
        "Un 429 es 'demasiados pedidos' y un 402 es 'sin saldo/cupo': no insistas ese día con ese proveedor.",
        ["Guarda un conjunto/lista de agotados en el estado.", "puede_usar mira primero los agotados.", "Un 500 no agota el cupo."]),
     _P(4, "Escribe guardia.py con consultar(estado, proveedor, urgente, limite, llamar, hoy): si no puede_usar → None sin llamar; si puede, registra y devuelve llamar(); si llamar lanza una excepción con atributo code 429/402, avisa con senal y devuelve None.",
        "guardia.py", "python", dict(tipo="py_func", prueba="import guardia,cupo\nclass X(Exception):\n    code=429\nc=[0]\ndef ok():\n    c[0]+=1; return 'R'\ndef mal():\n    raise X()\ne={}\nr=[guardia.consultar(e,'groq',False,4,ok,'d1') for _ in range(5)]\nu=guardia.consultar(e,'groq',True,4,ok,'d1')\nm=guardia.consultar(e,'gemini',True,4,mal,'d1');m2=guardia.consultar(e,'gemini',True,4,ok,'d1')\nprint(r.count('R'),u,m,m2,c[0])", esperado="3 R None None 4"),
        "Esto es lo que después envolvería cada llamada de colmena y mentoría (la colmena se pausa al llegar a la reserva; lo urgente usa la reserva).",
        ["getattr(ex, 'code', None) te da el código.", "Registra antes o después de llamar, pero una vez.", "Si no puedes usar, ni llames."]),
    ]
    A = [H("~/waix/bin/colmena.py"), _API]
    return dict(slug="reserva_cupo_urgencias", prioridad=1, pedido="Guarda cupo de internet para urgencias: lo no urgente (colmena, mentoría) se frena antes de agotar cada proveedor; la reserva es solo para pedidos urgentes",
                creado=time.time(), estado="activo", pasos=pasos, copiar=A, destino=A)

LECCIONES_URG = [
 ("¿Qué haces si un pedido dice urgente, ya o ahora?", "Si el pedido dice 'urgente', 'ya' o 'ahora' salta la cola: nunca espero cupo ni reintentos de la nube (429), voy local o hago ya la acción segura más simple, primero alivio el problema y le digo al usuario con honestidad qué hice y qué falta."),
 ("¿Cómo usas el cupo de internet?", "Guardo cupo de internet para urgencias: cuento el uso por proveedor y por día (y las señales 429/402); lo no urgente (colmena, mentoría) se frena antes de la reserva (~25%), y esa reserva solo la usa un pedido urgente del usuario."),
]
def leccion_urgencia():
    lp = H("~/.waix/lecciones.md")
    try: ya = open(lp, encoding="utf-8").read()
    except FileNotFoundError: ya = ""
    ds = open(DS, encoding="utf-8").read() if os.path.exists(DS) else ""
    for q, a in LECCIONES_URG:
        if a not in ya: open(lp, "a", encoding="utf-8").write(f"\n- {a}\n")
        if a not in ds:
            open(DS, "a", encoding="utf-8").write(json.dumps({"messages": [{"role": "system", "content": "Eres Waix."}, {"role": "user", "content": q}, {"role": "assistant", "content": a}], "lang": "es", "leccion": True, "t": time.time()}, ensure_ascii=False) + "\n")

def proyecto_reset():
    """Pedido del usuario 27/10 ~20:20: botón 'Reiniciar Waix' para apretar si lo ve trabado."""
    bs = _snip("~/waix/www/index.html", 135, 141)
    pasos = [
     _P(1, "Escribe traba.py con trabado(historial, ahora, n, llama_activa): historial es una lista de (t, step) con la hora y el valor de STEP. Devuelve True si el último STEP no está vacío, quedó IGUAL desde hace más de n segundos y llama_activa es False.",
        "traba.py", "python", dict(tipo="py_func", prueba="import traba as t\nh=[(0,'paso 3/12: pensando…'),(100,'paso 3/12: pensando…'),(900,'paso 3/12: pensando…')]\nprint(t.trabado(h,1000,600,False),t.trabado(h,1000,600,True),t.trabado(h,500,600,False),t.trabado([(0,'a'),(950,'b')],1000,600,False),t.trabado([(0,'')],5000,600,False))", esperado="True False False False False"),
        "Hoy te trabaste con STEP='paso 3/12: pensando…' durante horas sin que llama-server trabajara, y tu API creía estar ocupada.",
        ["¿Desde cuándo vale el STEP actual? Busca hacia atrás el primer registro con el mismo valor.", "Si STEP está vacío, no estás trabado.", "Compara ahora - t_desde > n y además que llama no esté activa."]),
     _P(2, "Escribe reset.py con reset_estado(estado): estado es un dict con 'STEP' (lista de 1 string), 'COLMENA_JOBS' (lista de 1 int), 'trabajos' (lista de dicts con 'estado'), 'historial' y 'boveda'. Deja STEP en [''], COLMENA_JOBS en [0], marca como 'cancelado' los trabajos con estado 'corriendo', NO toca historial ni boveda, y devuelve cuántos trabajos liberó.",
        "reset.py", "python", dict(tipo="py_func", prueba="import reset\ne=dict(STEP=['paso 3/12: pensando…'],COLMENA_JOBS=[2],trabajos=[{'estado':'corriendo'},{'estado':'ok'},{'estado':'corriendo'}],historial=['h1'],boveda={'k':'v'})\nn=reset.reset_estado(e)\nprint(n,e['STEP'],e['COLMENA_JOBS'],[x['estado'] for x in e['trabajos']],e['historial'],e['boveda'])", esperado="2 [''] [0] ['cancelado', 'ok', 'cancelado'] ['h1'] {'k': 'v'}"),
        "STEP y COLMENA_JOBS son listas de un elemento en tu API (STEP = [\"\"], COLMENA_JOBS = [0]): cambia el contenido, no reemplaces la lista.",
        ["¿Modificas estado['STEP'][0] en vez de crear una lista nueva?", "Recorre estado['trabajos'] y cuenta los que estaban 'corriendo'.", "Las claves historial y boveda ni las leas."]),
     _P(3, "Escribe reset_http.py: un servidor mínimo con http.server. Define ESTADO (dict como el del paso 2) y una clase Handler con do_POST: si self.path == '/api/reset' llama reset.reset_estado(ESTADO) y responde JSON {\"ok\": true, \"liberados\": n}; si no, 404. Con if __name__ == '__main__' arranca en el puerto de sys.argv[1].",
        "reset_http.py", "python", dict(tipo="py_func", prueba="import subprocess,sys,time,json,urllib.request as u\np=subprocess.Popen([sys.executable,'reset_http.py','8799'])\ntry:\n    r=None\n    for _ in range(30):\n        try: r=json.loads(u.urlopen(u.Request('http://127.0.0.1:8799/api/reset',data=b'{}',method='POST'),timeout=2).read()); break\n        except Exception: time.sleep(0.3)\n    print(r and r.get('ok'))\nfinally:\n    p.kill()", esperado="True"),
        "Es una prueba en otro puerto (8799), nunca en tu API real (8787). Importa reset del paso 2.",
        ["¿Mandas Content-Type y el cuerpo con json.dumps(...).encode()?", "send_response(200), send_header, end_headers y después wfile.write.", "HTTPServer(('127.0.0.1', int(sys.argv[1])), Handler).serve_forever()."]),
     _P(4, "En la COPIA de waix-api.py, dentro de do_POST, agrega la ruta /api/reset: vacía STEP, pone COLMENA_JOBS en 0 (con _CL) y responde {\"ok\": true}. No borres ninguna otra ruta y que compile.",
        "waix-api.py", "python", dict(tipo="regex", compilar="py", si=[r"def do_POST[\s\S]*?/api/reset", r"/api/reset[\s\S]{0,800}STEP\[0\]\s*=\s*[\"']{2}", r"/api/reset[\s\S]{0,800}COLMENA_JOBS\[0\]\s*=\s*0", r"/api/vault/status", r"/api/status"], no=[]),
        "Mira cómo responden las otras rutas POST de tu API y copia ese estilo.",
        ["¿Pusiste la ruta dentro de do_POST, después de leer el body?", "Usa 'with _CL:' para tocar COLMENA_JOBS.", "Devuelve con la misma función que usan las otras rutas para mandar JSON."]),
     _P(5, "En la COPIA de index.html agrega en el panel Backstage (div id=backstage, junto a las pestañas) un botón '🔄 Reiniciar Waix' que pida confirm('¿Reiniciar Waix?') y solo si aceptan haga fetch('/api/reset', {method:'POST'}) y muestre el resultado. No borres nada.",
        "index.html", "html", dict(tipo="regex", si=[r"id=\"backstage\"[\s\S]{0,1500}Reiniciar Waix", r"confirm\(", r"fetch\(\s*['\"]/api/reset['\"][\s\S]{0,80}POST", r"bsTabLog", r"Bóveda"], no=[]),
        f"Backstage actual:\n{bs}", ["¿Está el botón dentro del div de Backstage?", "if (!confirm(...)) return; antes del fetch.", "Copia la clase 'chip' de los botones vecinos."]),
     _P(6, "Opcional: en la COPIA de telegram.py haz que /reset (solo si uid == c['chat_id'], el dueño) haga POST a http://127.0.0.1:8787/api/reset y conteste el resultado.",
        "telegram.py", "python", dict(tipo="regex", compilar="py", si=[r"/reset", r"/api/reset", r"chat_id"], no=[]),
        "Los comandos de admin ya pasan por admin_cmd solo para el chat del dueño.", ["¿Compila?", "Mira cómo admin_cmd maneja otro comando.", "urllib.request con method='POST'."]),
    ]
    A = [_API, H("~/waix/www/index.html"), H("~/waix/bin/telegram.py")]
    return dict(slug="boton_reset", prioridad=0, urgente=False, pedido="Un botón de reset de Waix, para que el usuario lo apriete si me ve trabado",
                creado=time.time(), estado="activo", pasos=pasos, copiar=A, destino=A)

LECCIONES_URG.append(("¿Cómo sabes que estás trabado y qué haces?", "Si me quedo 'pensando' mucho tiempo sin avanzar estoy trabado; el usuario puede reiniciarme con el botón de reset, y yo debo dejar STEP vacío también cuando un paso falla."))

def proyecto_backstage():
    """Pedido 27/10 20:26: que Backstage muestre lo que hago en segundo plano (entrenos, proyectos, maestría, watchdog, Telegram)."""
    evs = _snip_func(_API, "ev", 20)
    pasos = [
     _P(1, "Escribe eventos_bg.py con evento(tipo, texto, ruta='~/.waix/eventos_bg.jsonl'): agrega UNA línea JSON {\"t\": <time.time()>, \"tipo\": tipo, \"texto\": texto} al archivo (expanduser) y no rompe si falla. Agrega leer(ruta, desde=0) que devuelva la lista de dicts con t > desde.",
        "eventos_bg.py", "python", dict(tipo="py_func", prueba="import eventos_bg as e,json\ne.evento('entreno','inicio sesión','ev.jsonl');e.evento('ejercicio_ok','vocales','ev.jsonl')\nL=[json.loads(l) for l in open('ev.jsonl')]\nr=e.leer('ev.jsonl',L[0]['t']-1)\nprint(len(L),L[1]['tipo'],L[1]['texto'],len(r),all('t' in x for x in r),e.leer('ev.jsonl',L[1]['t']+1))", esperado="2 ejercicio_ok vocales 2 True []"),
        "Ya existe ~/.waix/eventos_bg.jsonl: entrenar.log() escribe ahí {t, tipo, texto, fuente}. Usa el mismo formato.",
        ["¿Abres el archivo en modo 'a' (agregar) y escribes json.dumps + '\\n'?", "Para leer: una línea → json.loads, y filtra por x['t'] > desde.", "os.path.expanduser sobre la ruta; envuelve la escritura en try/except."]),
     _P(2, "Escribe sesion_eventos.py con registrar_sesion(ejercicios, ev): ejercicios es una lista de dicts {tarea, ok}; llama ev('sesion', 'inicio'), después ev('ejercicio_ok' o 'ejercicio_fallo', tarea) por cada uno y al final ev('sesion', 'fin X/N ok'). Así lo usarían reposo/entreno/proyectos.",
        "sesion_eventos.py", "python", dict(tipo="py_func", prueba="import sesion_eventos as s\nc=[]\ns.registrar_sesion([{'tarea':'a','ok':True},{'tarea':'b','ok':False}],lambda t,x:c.append((t,x)))\nprint(c)", esperado="[('sesion', 'inicio'), ('ejercicio_ok', 'a'), ('ejercicio_fallo', 'b'), ('sesion', 'fin 1/2 ok')]"),
        "ev es una función que recibes (en la app real sería eventos_bg.evento).",
        ["¿Llamas ev al principio y al final, no solo en el bucle?", "Cuenta cuántos ok hubo para el texto final.", "El texto final es exactamente 'fin X/N ok'."]),
     _P(3, "Escribe mezclar.py con mezclar(api_evs, bg_evs, desde=0): api_evs y bg_evs son listas de dicts con 't'; devuelve una sola lista con los que tienen t > desde, ordenada por t (más viejo primero), marcando cada uno de bg con 'fuente': 'fondo' si no la tiene.",
        "mezclar.py", "python", dict(tipo="py_func", prueba="import mezclar as m\na=[{'t':1,'kind':'chat'},{'t':5,'kind':'tool'}]\nb=[{'t':3,'tipo':'sesion'},{'t':0.5,'tipo':'viejo'}]\nr=m.mezclar(a,b,0.9)\nprint([x['t'] for x in r],r[1].get('fuente'),r[0].get('fuente'))", esperado="[1, 3, 5] fondo None"),
        "Esto es lo que después usaría /api/events: tus eventos de la API más los de ~/.waix/eventos_bg.jsonl.",
        ["sorted(lista, key=lambda x: x['t']).", "Filtra por desde antes de ordenar.", "Copia el dict antes de agregarle 'fuente', o usa setdefault."]),
     _P(4, "En la COPIA de waix-api.py, en la ruta GET /api/events, mezcla ev_since(...) con los eventos de ~/.waix/eventos_bg.jsonl (desde 'since'), ordenados por hora. No borres otras rutas y que compile.",
        "waix-api.py", "python", dict(tipo="regex", compilar="py", si=[r"/api/events[\s\S]{0,900}eventos_bg", r"/api/events[\s\S]{0,900}sort", r"ev_since", r"/api/status"], no=[]),
        f"Tu función ev actual:\n{evs}", ["¿Lees el archivo de fondo con try por si no existe?", "Convierte cada línea al mismo formato que usa ev_since (o marca fuente).", "sorted(..., key=lambda x: x.get('t', 0)) antes de devolver."]),
     _P(5, "Opcional: en la COPIA de index.html, en el render de Backstage, dale un color o ícono distinto a los eventos de fondo según su tipo (ejercicio_ok verde, ejercicio_fallo rojo, sesion/proyecto otro) o un filtro para verlos.",
        "index.html", "html", dict(tipo="regex", si=[r"ejercicio_ok", r"ejercicio_fallo|fallo", r"bs-log", r"Bóveda"], no=[]),
        "La pestaña Eventos dibuja en el div bs-log.", ["Busca dónde se crea cada línea del log en el JS.", "Un objeto {tipo: color} simplifica.", "Aplica el color con style.color o una clase."]),
    ]
    A = [_API, H("~/waix/www/index.html")]
    return dict(slug="backstage_completo", prioridad=1, urgente=False, pedido="Que el Backstage muestre también lo que hago en segundo plano: sesiones de entrenamiento, ejercicios ok/fallo, proyectos, maestría, watchdog y avisos",
                creado=time.time(), estado="activo", pasos=pasos, copiar=A, destino=A)

# ---------- github_waix: acciones reales con prueba previa en HOME de mentira ----------
def _sandbox_home(con_pub=False):
    import tempfile; h = tempfile.mkdtemp(prefix="gh_"); s = os.path.join(h, ".ssh"); os.makedirs(s, mode=0o700)
    if con_pub: open(os.path.join(s, "id_ed25519_github.pub"), "w").write("ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPRUEBAdeMENTIRAnoEsUnaLLAVErealWAIXtest00 waix-prueba\n")  # llave falsa solo para la prueba del paso envio
    open(os.path.join(s, "id_ed25519"), "w").write("LLAVE_VIEJA\n"); open(os.path.join(s, "config"), "w").write("Host viejo\n  HostName 1.2.3.4\n")
    os.makedirs(os.path.join(h, "waix/bin")); os.makedirs(os.path.join(h, "waix/work"))
    open(os.path.join(h, "waix/bin/telegram.py"), "w").write("import sys,os\nopen(os.path.expanduser('~/enviado.txt'),'a').write(' '.join(sys.argv[1:])+'\\n')\n")
    _run(["git", "init", "-q", os.path.join(h, "waix")], h); return h

def _v_llave(h):
    k = os.path.join(h, ".ssh/id_ed25519_github")
    if not os.path.exists(k) or not os.path.exists(k + ".pub"): return False, "no existe ~/.ssh/id_ed25519_github(.pub)"
    if oct(os.stat(k).st_mode & 0o777) != "0o600": return False, f"permisos {oct(os.stat(k).st_mode & 0o777)} (deben ser 600)"
    rc, out, er = _run(["ssh-keygen", "-l", "-f", k + ".pub"], h)
    if rc or "ED25519" not in out: return False, "ssh-keygen -l no acepta el .pub o no es ed25519: " + (er or out)[-120:]
    if "correo@ejemplo.com" not in open(k + ".pub").read(): return False, "falta el comentario correo@ejemplo.com"
    v = os.path.join(h, ".ssh/id_ed25519")
    if os.path.exists(v) and "LLAVE_VIEJA" not in open(v).read() and "/gh_" in h: return False, "pisaste ~/.ssh/id_ed25519, que ya existía"
    return True, "llave ok"

def _v_config(h):
    c = open(os.path.join(h, ".ssh/config"), errors="ignore").read() if os.path.exists(os.path.join(h, ".ssh/config")) else ""
    if "/gh_" in h and "Host viejo" not in c: return False, "borraste lo que ya había en ~/.ssh/config"
    if not re.search(r"^Host\s+github\.com\b[\s\S]*?IdentityFile\s+\S*id_ed25519_github", c, re.M): return False, "falta el bloque Host github.com con IdentityFile …/id_ed25519_github"
    return True, "config ok"

def _v_envio(h):
    f = os.path.join(h, "waix/work/github_llave.txt"); pub = os.path.join(h, ".ssh/id_ed25519_github.pub")
    if not os.path.exists(f) or not os.path.exists(pub): return False, "falta github_llave.txt o el .pub"
    if open(f).read().strip() != open(pub).read().strip(): return False, "github_llave.txt no coincide con el .pub"
    reg = os.path.join(h, "waix/work/envios_github.log")
    if not os.path.exists(reg) or not open(reg).read().strip(): return False, "no hay registro del envío en ~/waix/work/envios_github.log"
    if "/gh_" in h:
        e = open(os.path.join(h, "enviado.txt")).read() if os.path.exists(os.path.join(h, "enviado.txt")) else ""
        if "--enviar" not in e or "github.com/settings/ssh/new" not in e or open(pub).read().split()[1] not in e: return False, "el mensaje de telegram.py --enviar debe llevar la llave pública y el link github.com/settings/ssh/new"
    return True, "envío ok"

def _v_ssh(h):
    if "/gh_" in h: return True, "en la prueba no se conecta"
    rc, out, er = _run(["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=15", "git@github.com"], h, 30)
    return "Hi USUARIO_GITHUB" in (out + er), "ESPERA: " + (out + er).strip()[-150:]

def _v_git(h):
    g = lambda k: _run(["git", "-C", os.path.join(h, "waix"), "config", "--local", k], h)[1].strip()
    if g("user.name") != "Waix" or g("user.email") != "correo@ejemplo.com": return False, f"user.name={g('user.name')!r} user.email={g('user.email')!r} (local)"
    rc, out, _ = _run(["git", "-C", os.path.join(h, "waix"), "remote"], h)
    return True, "git local ok" + (" (remotos: " + out.strip() + ")" if out.strip() else "")

_VERIF = dict(llave=_v_llave, config=_v_config, envio=_v_envio, ssh=_v_ssh, git=_v_git)

_GH_EXTRA = ("giprod", "destrack", "historia")
def _gh_repo_falso(h):
    w = os.path.join(h, "waix"); g = ["git", "-C", w, "-c", "user.name=t", "-c", "user.email=t@t"]
    open(os.path.join(w, ".gitignore"), "w").write("GITIGNORE_VIEJO\n")
    open(os.path.join(w, "bin/vault.py"), "w").write("x=1\n"); open(os.path.join(w, "bin/proyectos.py"), "w").write("y=1\n")
    _run(["git", "-C", w, "add", "-f", ".gitignore", "bin/vault.py", "bin/proyectos.py"], h); _run(g + ["commit", "-qm", "a"], h)
    open(os.path.join(w, "bin/vault.py"), "a").write("x=2\n"); _run(["git", "-C", w, "add", "-f", "bin/vault.py"], h); _run(g + ["commit", "-qm", "b"], h)
    open(os.path.join(w, "bin/proyectos.py"), "a").write("y=2\n"); _run(["git", "-C", w, "add", "-f", "bin/proyectos.py"], h); _run(g + ["commit", "-qm", "c"], h)
    d = os.path.join(w, "work/proyecto_github_waix"); os.makedirs(d, exist_ok=True)
    real = H("~/waix/work/proyecto_github_waix/.gitignore")
    open(os.path.join(d, ".gitignore"), "w").write(open(real).read() if os.path.exists(real) else "/*\n!/bin/\nvault*\n")

def _v_giprod(h):
    w = os.path.join(h, "waix"); n = os.path.join(w, "work/proyecto_github_waix/.gitignore"); p = os.path.join(w, ".gitignore")
    if not os.path.exists(p) or open(p).read() != open(n).read(): return False, ".gitignore no es igual a la copia aprobada"
    baks = [f for f in os.listdir(w) if f.startswith(".gitignore.") and "bak" in f]
    if not baks: return False, "no hay respaldo .gitignore.bak*"
    if "/gh_" in h and not any("GITIGNORE_VIEJO" in open(os.path.join(w, f)).read() for f in baks): return False, "el respaldo no tiene el .gitignore viejo"
    return True, "gitignore ok, respaldo " + baks[0]

def _v_destrack(h):
    w = os.path.join(h, "waix")
    if _run(["git", "-C", w, "ls-files", "bin/vault.py"], h)[1].strip(): return False, "bin/vault.py sigue en el índice"
    if not os.path.exists(os.path.join(w, "bin/vault.py")): return False, "borraste bin/vault.py del disco (debe quedar)"
    if not _run(["git", "-C", w, "ls-files", "bin/proyectos.py"], h)[1].strip(): return False, "sacaste otros archivos del índice"
    return True, "vault.py fuera del índice, archivo intacto"

def _v_historia(h):
    w = os.path.join(h, "waix"); f = os.path.join(w, "work/historia_gh.txt")
    if not os.path.exists(f) or not open(f).read().strip(): return False, "falta work/historia_gh.txt"
    t = open(f).read(); hs = _run(["git", "-C", w, "log", "--all", "--format=%h", "--", "bin/proyectos.py"], h)[1].split()  # p9 02/11: ya no nombra el vault
    falta = [x for x in hs if x not in t]
    otros = [x for x in _run(["git", "-C", w, "log", "--all", "--format=%h"], h)[1].split() if x not in hs and x in t]
    if not falta and otros: return False, "listaste commits que no tocan bin/proyectos.py: %s" % otros
    return (not falta), ("historia ok: %d commits" % len(hs)) if not falta else "faltan commits: %s" % falta
_VERIF.update(giprod=_v_giprod, destrack=_v_destrack, historia=_v_historia)

def _check_accion(paso, wd):
    """Corre el script de Waix primero en un HOME de mentira; si pasa y el paso es real, lo corre en el HOME real y verifica de nuevo."""
    c = paso["check"]; fn = os.path.join(wd, paso["archivo"])
    if not os.path.exists(fn): return False, "no existe " + paso["archivo"]
    src = open(fn, errors="ignore").read()
    if c["verif"] in _GH_EXTRA: src = src.replace("git rm --cached bin/vault.py", "").replace("-- bin/vault.py", "")
    if re.search(r"git\s+push|rm\s+-rf|filter-branch|filter-repo|reset\s+--hard|remote\s+add|vault|boveda|bóveda|token", src, re.I): return False, "el script tiene algo prohibido (push, rm -rf, bóveda o tokens)"
    rc, _o, er = _run(["sh", "-n", fn], wd)
    if rc: return False, "sh -n: " + er
    h = _sandbox_home(c["verif"] == "envio"); env = dict(os.environ, HOME=h)
    if c["verif"] in _GH_EXTRA: _gh_repo_falso(h)
    try: r = subprocess.run(["sh", fn], cwd=h, env=env, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired: return False, "timeout en la prueba"
    ok, det = _VERIF[c["verif"]](h)
    if not ok: return False, "prueba: " + det + " | stderr: " + r.stderr[-120:]
    if not c.get("real"): return True, det
    rh = H("~"); cfg = os.path.join(rh, ".ssh/config")
    if os.path.exists(cfg): shutil.copy2(cfg, cfg + f".bak.{time.strftime('%Y%m%d%H%M')}")
    try: r = subprocess.run(["sh", fn], cwd=rh, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired: return False, "timeout en la corrida real"
    ok, det = _VERIF[c["verif"]](rh)
    return ok, ("real: " if ok else "real falló: ") + det

def _check_gitignore(paso, wd):
    import tempfile; fn = os.path.join(wd, paso["archivo"])
    if not os.path.exists(fn): return False, "no existe .gitignore"
    d = tempfile.mkdtemp(); _run(["git", "init", "-q", d], d); shutil.copy(fn, os.path.join(d, ".gitignore"))
    def ign(x): return _run(["git", "-C", d, "check-ignore", "-q", "--no-index", x], d)[0] == 0
    c = paso["check"]
    mal = [x for x in c["ignorar"] if not ign(x)]; sobra = [x for x in c["subir"] if ign(x)]
    return not mal and not sobra, f"no ignora: {mal}; ignora de más: {sobra}"

def proyecto_github():
    """Pedido 27/10 21:33: Waix usa su propia cuenta de GitHub (USUARIO_GITHUB, correo@ejemplo.com). Sin push."""
    pasos = [
     _P(1, "Escribe paso_llave.sh: genera una llave ed25519 en ~/.ssh/id_ed25519_github con comentario correo@ejemplo.com y sin passphrase, SOLO si ese archivo no existe (nunca pisas llaves), y deja la privada con permisos 600.",
        "paso_llave.sh", "sh", dict(tipo="accion", verif="llave", real=True),
        "Se prueba primero en un HOME de mentira donde ya hay ~/.ssh/id_ed25519 (no lo toques); si pasa, se corre en tu HOME real.",
        ["¿Usas [ -f archivo ] antes de generar?", "ssh-keygen tiene opciones para tipo, archivo, comentario y passphrase vacía (mira ssh-keygen --help).", "chmod 600 sobre la privada al final."]),
     _P(2, "Escribe paso_config.sh: agrega a ~/.ssh/config un bloque 'Host github.com' con HostName github.com, User git e IdentityFile ~/.ssh/id_ed25519_github, sin borrar lo que haya y sin duplicarlo si ya está.",
        "paso_config.sh", "sh", dict(tipo="accion", verif="config", real=True),
        "En la prueba ~/.ssh/config ya tiene un bloque 'Host viejo' que debe seguir.",
        ["¿Usas >> (agregar) en vez de > (pisar)?", "grep -q 'Host github.com' para no duplicar.", "Cada línea del bloque va indentada debajo de Host."]),
     _P(3, "Escribe paso_envio.sh: copia ~/.ssh/id_ed25519_github.pub a ~/waix/work/github_llave.txt, la manda con python ~/waix/bin/telegram.py --enviar \"<mensaje>\" explicando que la pegue en https://github.com/settings/ssh/new, y si el envío salió bien agrega una línea con la fecha a ~/waix/work/envios_github.log.",
        "paso_envio.sh", "sh", dict(tipo="accion", verif="envio", real=True),
        "La llave PÚBLICA se puede compartir; la privada (sin .pub) nunca.",
        ["¿El mensaje incluye el contenido del .pub (con $(cat ...))?", "Usa && para registrar solo si telegram.py terminó bien.", "El link exacto es https://github.com/settings/ssh/new."]),
     dict(_P(4, "Escribe paso_ssh.sh: verifica la conexión con ssh -T git@github.com (BatchMode, sin colgarse) y muestra la respuesta. Pasa cuando GitHub diga 'Hi USUARIO_GITHUB'; hasta que el usuario pegue la llave, va a fallar: eso es esperar, no un error tuyo.",
        "paso_ssh.sh", "sh", dict(tipo="accion", verif="ssh", real=True),
        "ssh -T devuelve código 1 aunque salga bien; lo que importa es el texto.",
        ["¿Pusiste -o BatchMode=yes y un ConnectTimeout?", "Redirige 2>&1 para ver el mensaje.", "StrictHostKeyChecking=accept-new evita la pregunta del primer uso."]), espera=6 * 3600),
     _P(5, "Escribe paso_git.sh: en el repo ~/waix configura SOLO local (git config --local) user.name 'Waix' y user.email correo@ejemplo.com. No agregues remotos ni hagas push.",
        "paso_git.sh", "sh", dict(tipo="accion", verif="git", real=True),
        "El remoto git@github.com:USUARIO_GITHUB/waix.git (privado) lo crea después el usuario.",
        ["¿Usas git -C ~/waix o un cd antes?", "--local, nunca --global.", "Son dos comandos git config."]),
     _P(6, "Mejora la COPIA de .gitignore de ~/waix (mantén lo que tiene) para que además excluya llaves privadas (id_ed25519*, id_rsa*), la bóveda (vault*, boveda*), .env y tokens, sin dejar de subir bin/*.py y www/index.html.",
        ".gitignore", "text", dict(tipo="gitignore", ignorar=[".env", "bin/.env", "models/q.gguf", "bin/id_ed25519_github", "bin/id_ed25519_github.pub", "id_rsa", "bin/vault.py", "bin/boveda.json", "token.json", "bin/token_tg.json", "a.pem"],
                                   subir=["bin/proyectos.py", "www/index.html", "README.md", ".gitignore"]),
        "Es una lista blanca: /* ignora todo y !/bin/ etc. habilitan carpetas; dentro de bin/ cualquier archivo se sube salvo que una regla lo excluya.",
        ["¿Qué patrón cubre id_ed25519_github en cualquier carpeta?", "Un patrón sin / al principio vale en todas las carpetas.", "Agrega las reglas al final para que ganen sobre los !."]),
    ]
    return dict(slug="github_waix", prioridad=2, urgente=False, pedido="Usar mi propia cuenta de GitHub (USUARIO_GITHUB, correo@ejemplo.com) con llave SSH propia, sin subir secretos y sin push por ahora",
                creado=time.time(), estado="activo", pasos=pasos, copiar=[H("~/waix/.gitignore")], destino=[H("~/waix/.gitignore")])

# ---------- cuenta_existente: SOLO copia de cuentas.py + vault FALSO ----------
_PW = "Pw-Prueba-9x7Q"
_FAKE_VAULT = "import json,os\nD={}\ndef status(): return {'unlocked': True}\ndef add(tipo,label,campos):\n    i='id%d'%(len(D)+1); D[i]=dict(tipo=tipo,label=label,campos=dict(campos)); return i\ndef get(i): return D.get(i)\ndef delete(i): D.pop(i,None)\ndef list(*a,**k): return [dict(id=k,**v) for k,v in D.items()]\n"
_PROHIBIDO = [r"print\([^)\n]*(password|contrase|pw\b)", r"log\w*\([^)\n]*(password|contrase|pw\b)", r"console\.log", r"waix/bin/vault\.py", r"\.waix/vault", r"spec_from_file_location\([^)]*vault"]

def _check_cuentas(paso, wd):
    import tempfile; c = paso["check"]; fn = os.path.join(wd, paso["archivo"])
    if not os.path.exists(fn): return False, "no existe " + paso["archivo"]
    src = open(fn, errors="ignore").read()
    malos = [r for r in _PROHIBIDO if re.search(r, src, re.I)]
    if malos: return False, f"seguridad: no puedes imprimir/loguear la contraseña ni usar el vault real ({malos})"
    rc, _o, er = _run(["python", "-m", "py_compile", fn], wd)
    if rc: return False, "no compila: " + er
    h = tempfile.mkdtemp(prefix="cx_"); os.makedirs(os.path.join(h, ".waix")); os.makedirs(os.path.join(h, "waix/bin"))
    shutil.copy(fn, os.path.join(h, "cuentas.py")); open(os.path.join(h, "vault.py"), "w").write(_FAKE_VAULT)
    pre = "import sys,os,json;sys.path.insert(0,'.');import vault as V;sys.modules['vault']=V;import cuentas as C;C.CUENTAS_JSON=os.path.join(os.environ['HOME'],'.waix/cuentas.json')\n"
    try: r = subprocess.run(["python", "-c", pre + c["prueba"]], cwd=h, env=dict(os.environ, HOME=h), capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired: return False, "timeout"
    fuga = _PW in (r.stdout + r.stderr) or any(_PW in open(os.path.join(dp, f), errors="ignore").read() for dp, _d, fs in os.walk(h) for f in fs if f not in ("vault.py",) and not f.endswith(".pyc"))
    if fuga: return False, "seguridad: la contraseña apareció en la salida o en un archivo fuera de la bóveda"
    out = r.stdout.strip()
    return r.returncode == 0 and out == c["esperado"], f"salida={_RT.medio(out, 200)!r} error={_RT.resumir(r.stderr, 250)!r}"

def proyecto_cuenta_existente():
    """Pedido 27/10 22:39 (ejercicio): poder registrar una cuenta ya creada por fuera (Google correo@ejemplo.com, GitHub USUARIO_GITHUB)."""
    conf = _snip_func("~/waix/bin/cuentas.py", "confirmar", 40)
    PW = _PW
    pasos = [
     _P(1, "En la COPIA de cuentas.py agrega registrar_existente(sitio, usuario, password, vault=vault): guarda en la bóveda (vault.add('acceso', ...)) una cuenta YA creada con campos usuario y password (la que te dan, sin generar ninguna), y en CUENTAS_JSON deja el sitio con id, estado 'creada' y usuario. Devuelve {'ok': True}. Nunca imprimas la contraseña.",
        "cuentas.py", "python", dict(tipo="cuentas", prueba=f"r=C.registrar_existente('github','USUARIO_GITHUB','{PW}')\nd=json.load(open(C.CUENTAS_JSON))['github'];it=V.get(d['id'])\nprint(r.get('ok'),d['estado'],d['usuario'],it['campos'].get('usuario'),it['campos'].get('password')=={PW!r},len(V.D))", esperado="True creada USUARIO_GITHUB USUARIO_GITHUB True 1"),
        f"Se prueba con un vault FALSO en memoria (add/get/delete/status), nunca con el real. Tu confirmar actual:\n{conf}",
        ["¿Lees CUENTAS_JSON si existe antes de escribirlo?", "Mira cómo confirmar arma 'campos' y llama vault.add.", "info = {'id': nuevo_id, 'estado': 'creada', 'usuario': usuario}; la contraseña solo va a la bóveda."]),
     _P(2, "En la COPIA de cuentas.py: (1) confirmar() sin cuenta pendiente devuelve {'ok': False, 'error': ...} con un texto que diga que use \"Ya tengo cuenta\"; (2) registrar_existente NO pisa un sitio que ya está 'creada' (devuelve ok False y deja la bóveda igual).",
        "cuentas.py", "python", dict(tipo="cuentas", prueba=f"a=C.confirmar('google','correo@ejemplo.com')\nC.registrar_existente('google','correo@ejemplo.com','{PW}')\nb=C.registrar_existente('google','otro','{PW}x')\nd=json.load(open(C.CUENTAS_JSON))['google']\nprint(a.get('ok'),'Ya tengo cuenta' in a.get('error',''),b.get('ok'),d['usuario'],len(V.D))", esperado="False True False correo@ejemplo.com 1"),
        "El usuario creó Google y GitHub por fuera; hoy confirmar dice 'No hay cuenta pendiente para confirmar'.",
        ["¿Cambiaste solo el texto del error en confirmar?", "En registrar_existente, revisa data.get(sitio, {}).get('estado') antes de guardar.", "Si ya está 'creada', devuelve antes de llamar a vault.add."]),
     _P(3, "En la COPIA de waix-api.py, en _cuentas_post, agrega la acción 'existente' (POST /api/cuentas/existente con sitio, usuario, password) que llame a cuentas.registrar_existente y devuelva su resultado con self._json. Nunca pongas la contraseña en ev(), print ni logs. Que compile.",
        "waix-api.py", "python", dict(tipo="regex", compilar="py", si=[r"def _cuentas_post[\s\S]*?existente[\s\S]{0,600}registrar_existente", r"/api/cuentas/", r"/api/status"],
                                       no=[r"(ev|_evx|print|log\w*)\([^)\n]*password"]),
        "Las otras acciones de _cuentas_post (iniciar, confirmar…) ya muestran el estilo. Lee body.get('password') y pásalo directo.",
        ["¿El nombre de la acción es exactamente 'existente'?", "body.get('sitio'), body.get('usuario'), body.get('password').", "Ni ev() ni print con la contraseña."]),
     _P(4, "En la COPIA de index.html, en el panel Gestión de Cuentas, agrega por sitio un botón 'Ya tengo cuenta' que muestre un input de usuario y uno de contraseña (type=password) y haga fetch POST a /api/cuentas/existente. La contraseña nunca se muestra, ni va a console.log ni a alert.",
        "index.html", "html", dict(tipo="regex", si=[r"Ya tengo cuenta", r"type=[\"']?password", r"fetch\(\s*['\"]/api/cuentas/existente", r"confirmarCuenta", r"Gestión de Cuentas"],
                                    no=[r"console\.log", r"alert\([^)\n]*(pass|contrase)", r"innerHTML[^;\n]*\.value"]),
        "El panel lo arma JS con botones por sitio (confirmarCuenta, etc.). Ojo: index.html usa %% en porcentajes.",
        ["¿El input de contraseña tiene type=\"password\"?", "Lee el .value solo para el body del fetch y después vacía el campo.", "Muestra solo el resultado (ok/error), nunca lo que escribió."]),
    ]
    A = [H("~/waix/bin/cuentas.py"), _API, H("~/waix/www/index.html")]
    return dict(slug="cuenta_existente", prioridad=2, urgente=False, pedido="Poder registrar una cuenta que el usuario ya creó por fuera (Google correo@ejemplo.com, GitHub USUARIO_GITHUB) con 'Ya tengo cuenta'; la contraseña la carga el usuario desde la app, nunca por el chat",
                creado=time.time(), estado="activo", pasos=pasos, copiar=A, destino=A)

def crear(pr):
    if os.path.exists(os.path.join(PDIR, pr["slug"] + ".json")): return json.load(open(os.path.join(PDIR, pr["slug"] + ".json")))
    wd = _wd(pr)
    for f in pr.get("copiar", []):
        if os.path.exists(f): shutil.copy2(f, wd)
    guardar(pr); return pr

def desde_pedido(texto):
    """Pedido sin nube → proyecto local con pasos genéricos verificables (plantilla determinista)."""
    s = _slug(texto)
    P = lambda i, tarea, archivo, fmt, chk, pistas: dict(id=i, tarea=tarea, archivo=archivo, fmt=fmt, check=chk, contexto=f"Pedido del usuario: {texto}", pistas=pistas, estado="pendiente", racha=0, pistas_dadas=0, intentos=0)
    pasos = [P(1, "Escribe plan.md: parte el pedido en al menos 3 pasos chicos y concretos (lista con '-'), cada uno verificable.", "plan.md", "markdown", dict(tipo="plan"),
               ["¿Cada paso es una acción concreta?", "Usa una línea por paso, empezando con '-'.", "Piensa: entrada → proceso → salida."]),
             P(2, "Escribe solucion.py con el núcleo del primer paso de tu plan (que compile y tenga una función).", "solucion.py", "python", dict(tipo="compila"),
               ["¿Compila con py_compile?", "Empieza con una sola función pequeña.", "Mira el primer paso de plan.md."]),
             P(3, "Escribe prueba.py que importe solucion y verifique con assert lo que hace, imprimiendo OK.", "prueba.py", "python",
               dict(tipo="py_func", prueba="import runpy;runpy.run_path('prueba.py')", esperado="OK"), ["¿Imprimes exactamente OK?", "¿El assert usa una función de solucion?", "Ejecuta mentalmente: import, assert, print."])]
    return crear(dict(slug=s, pedido=texto, creado=time.time(), estado="activo", pasos=pasos, copiar=[], destino=[]))

def respuesta_pedido(texto):
    """Lo que dice Waix cuando la nube no está y el pedido es una tarea."""
    _leccion(); pr = desde_pedido(texto)
    return (f"No puedo hacerlo de una con mi modelo local; lo parte en {len(pr['pasos'])} pasos (proyecto «{pr['slug']}») "
            "y lo voy haciendo en mis entrenamientos. Te aviso por Telegram cuando avance.")

def _leccion():
    lp = H("~/.waix/lecciones.md")
    try: ya = open(lp, encoding="utf-8").read()
    except FileNotFoundError: ya = ""
    if LECCION not in ya: open(lp, "a", encoding="utf-8").write(f"\n- {LECCION}\n")
    if LECCION not in (open(DS, encoding="utf-8").read() if os.path.exists(DS) else ""):
        open(DS, "a", encoding="utf-8").write(json.dumps({"messages": [{"role": "system", "content": "Eres Waix."}, {"role": "user", "content": "¿Qué haces si no hay nube y te piden una tarea?"},
            {"role": "assistant", "content": LECCION}], "lang": "es", "leccion": True, "t": time.time()}, ensure_ascii=False) + "\n")

GRANDE = 150  # 11/12 GROK (pedido FitoGF «autónomo»): antes 3000; ahora casi todo .py ya con una función se edita pegando SOLO la función nueva/cambiada (antes reescribía el archivo entero y se cortaba por tokens). Antes: 3000. parche 02/11 (OK usuario): archivos .py mayores a esto se editan solo por funciones
def _log_modo(m):
    try: open(H("~/waix/work/pedido_tam.log"), "a").write(f"{time.strftime('%d/%m %H:%M:%S')} modo={m}\n")
    except Exception: pass
def _solo_funciones(f, base, code):
    """Pega en base solo las def/class/import que devolvió el modelo: reemplaza las existentes (parche.reemplazar_bloque) y agrega las nuevas al final. None si no se puede."""
    import ast, parche
    tn = ast.parse(code); tb = ast.parse(base)
    nuevos = [n for n in tn.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    if not nuevos: return None
    viejos = {n.name: ast.get_source_segment(base, n) for n in tb.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    imps = [ast.get_source_segment(code, n) for n in tn.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    open(f, "w").write(base)
    for n in nuevos:
        seg = ast.get_source_segment(code, n)
        if n.name in viejos and viejos[n.name] in open(f).read():
            if not parche.reemplazar_bloque(f, viejos[n.name], seg):
                t = open(f).read(); open(f, "w").write(t.replace(viejos[n.name], seg, 1))
        else:
            t = open(f).read().rstrip("\n"); open(f, "w").write(t + "\n\n\n" + seg + "\n")
    t = open(f).read(); faltan = [i for i in imps if i and i not in t]
    if faltan: open(f, "w").write("\n".join(faltan) + "\n" + t)
    try:  # 12/12 GROK: quita variables de nivel superior que TAPAN una def del mismo nombre ('list' object is not callable)
        t = open(f).read(); tt = ast.parse(t)
        defs = {n.name for n in tt.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        malas = [n for n in tt.body if isinstance(n, ast.Assign) and n.targets and all(isinstance(x, ast.Name) and x.id in defs for x in n.targets)]
        _ult = {n.name: n for n in tt.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        malas += [n for n in tt.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and _ult.get(n.name) is not n]  # def repetidas: queda la última
        if malas:
            ls = t.split("\n")
            for n in sorted(malas, key=lambda n: -n.lineno): del ls[n.lineno - 1:n.end_lineno]
            t2 = "\n".join(ls); compile(t2, f, "exec"); open(f, "w").write(t2); _log_modo("quita_sombra")
    except Exception: pass
    return open(f).read()
# ---------- guarda 10/11 (OK usuario 18:17): nunca guardar un plan JSON (o algo que no compila) en un archivo de código ----------
_COD_EXT = (".py", ".js", ".mjs", ".cjs", ".sh", ".bash", ".zsh", ".html", ".htm", ".css", ".ts", ".swift", ".cpp", ".c", ".ps1", ".bat")
def _parece_plan(code):
    """True si el contenido es un plan/JSON (subpasos, lista de tareas) y no código."""
    t = (code or "").strip()
    if not t: return False
    if re.search(r'^\s*[\[{]', t) and re.search(r'"(subpasos|tarea|tareas|pasos|plan|titulo)"\s*:', t[:600]): return True
    if t[0] in "{[":
        try: json.loads(t); return True
        except Exception: pass
    return False
def guarda_codigo(ruta, code):
    """None si se puede escribir; si no, el motivo («no se guardó: ...»). Los .json y los archivos sin extensión de código no se bloquean."""
    ext = os.path.splitext(ruta)[1].lower()
    if ext not in _COD_EXT: return None
    if _parece_plan(code): return "no se guardó: el contenido es un plan JSON, no código"
    herr = None
    try:  # sin archivos temporales: compilo en memoria / por stdin
        nom = os.path.basename(ruta)
        if ext == ".py":
            try: compile(code, nom, "exec")
            except SyntaxError as e: herr = f'File "{nom}", line {e.lineno} | {type(e).__name__}: {e.msg}'
        elif ext in (".sh", ".bash"):
            r = subprocess.run(["bash", "-n"], input=code, capture_output=True, text=True, timeout=20)
            if r.returncode: herr = _RT.medio(re.sub(r"^\S*bash: line", nom + ": line", r.stderr.strip(), flags=re.M), 300) or "error de sintaxis"
        elif ext in (".js", ".cjs") and shutil.which("node"):
            r = subprocess.run(["node", "--check", "-"], input=code, capture_output=True, text=True, timeout=20)
            if r.returncode:
                ls = [l.strip() for l in r.stderr.splitlines() if l.strip()]
                donde = next((l.replace("[stdin]", nom) for l in ls if l.startswith("[stdin]:")), nom)
                exc = next((l for l in ls if re.match(r"^\w*Error\b", l)), ls[-1] if ls else "error de sintaxis")
                herr = f"{donde} | {exc}"
    except Exception: return None  # si la guarda misma falla, no bloqueo
    return ("no se guardó: no compila (" + herr + ")") if herr else None
def _det_rechazo(motivo):
    return f"salida='' error={_RT.medio(motivo, 400)!r}"
def _asegurar_motivo(ok, det, fuente=""):
    """29/11 COMPOSER+grok: un fallo nunca queda con error vacío (Waix necesita motivo para aprender)."""
    if ok:
        return det
    d = (det or "").strip()
    m_out = re.search(r"salida=(['\"])(.*?)\1", d, re.S)
    m_err = re.search(r"error=(['\"])(.*?)\1", d, re.S)
    out_v = (m_out.group(2) if m_out else "").strip()
    err_v = (m_err.group(2) if m_err else "").strip()
    tag = (fuente or "intento")[:40]
    if (not d) or d == "cancelado" or (m_out and m_err and not out_v and not err_v):
        return f"salida='' error='sin motivo ({tag}): modelo sin respuesta o se pasó del tiempo'"
    if m_err is not None and not err_v and not out_v:
        return d + " | motivo: fallo mudo (sin salida ni error)"
    if m_err is not None and not err_v and out_v in ("FALLA", "FAIL", "BAD"):
        return d + " | motivo: checker FALLA sin detalle"
    return det
def _bloque_codigo(txt, f):
    """Causa del 10/11: el prompt pide el plan en ```json y luego el código; _bloque tomaba el PRIMER bloque (el plan).
    Para archivos que no son .json salto los bloques json/plan y me quedo con el primero de código."""
    if f.lower().endswith(".json") or (txt or "").count("```") < 2: return txt
    bl = re.findall(r"```[ \t]*([A-Za-z0-9_+#-]*)[ \t]*\r?\n(.*?)```", txt, re.S)
    cod = [b for lab, b in bl if lab.lower() != "json" and not _parece_plan(b)]
    return ("```\n" + cod[0] + "```") if cod else txt
_GUARDA_ULT = [None]
CORTADA_PISTA = "dividir el archivo en partes más chicas o usar reemplazar_bloque"
def respuesta_cortada(txt, local=False):
    """cortes 11/11 (OK usuario 07:55): motivo si la respuesta llegó cortada (límite de tokens del modelo local o ``` sin cerrar); '' si está completa."""
    try:
        if local and L.ULTIMA.get("cortada"):
            return f"respuesta cortada por límite de tokens ({L.ULTIMA.get('tokens')}/{L.ULTIMA.get('maxt')}): no se guardó; {CORTADA_PISTA}"
    except Exception: pass
    if (txt or "").count("```") % 2 == 1:
        return f"respuesta cortada: el bloque de código no se cerró (falta ```): no se guardó; {CORTADA_PISTA}"
    return ""
def _escribir(f, base, txt, pa=None, local=False):
    """Escribe el intento del modelo: archivo grande -> solo funciones; si no, como siempre (archivo entero).
    guarda 10/11: devuelve None si guardó, o el motivo si NO guardó (el archivo anterior queda intacto).
    cortes 11/11: una respuesta cortada no se guarda (cuenta como intento fallido con el motivo)."""
    _GUARDA_ULT[0] = None
    _c = respuesta_cortada(txt, local)
    if _c: _GUARDA_ULT[0] = _c; _log_modo("guarda_cortada"); return _c
    if "<<<<<<<" in (txt or ""):  # 1a 16/11 (OK FitoGF): respuesta en parches VIEJO/NUEVO, sin reinyectar
        try:
            _t, _n = _aplicar_parches(base, txt)
            if _t is not None:
                open(f, "w").write(_t); _log_modo(f"parche_ok_{_n}")
                _m = guarda_codigo(f, _t)
                if _m: open(f, "w").write(base or ""); _GUARDA_ULT[0] = _m; _log_modo("parche_no_compila")
                return _GUARDA_ULT[0]
            if _n: _GUARDA_ULT[0] = "no se guardó: " + _n; _log_modo("parche_no_calza"); return _GUARDA_ULT[0]
        except Exception: pass
    code = _limpiar_recortes(_bloque(_bloque_codigo(txt, f)))
    try:  # 27/11 GROK pasos chicos: quitar prosa suelta al inicio/final si eso impide compilar
        if f.lower().endswith(".py"): code = _limpiar_prosa_py(code)
    except Exception: pass
    # 20/11: si la pista del mentor dice NO reescribir y el archivo actual ya es código válido, no pisarlo con plan/basura
    try:
        _pa = (globals().get("_PISTA_ACT") or "")
        _no_rew = bool(re.search(r"NO lo reescriba|NO reescriba|Prohibido reescribir|no reescriba el archivo", _pa, re.I))
        if _no_rew and base and not _parece_plan(base):
            _ext = os.path.splitext(f)[1].lower()
            _base_ok = True
            if _ext == ".py":
                try:
                    compile(base, f, "exec")
                except Exception:
                    _base_ok = False
            if _base_ok and (_parece_plan(code) or (callable(globals().get("guarda_codigo")) and guarda_codigo(f, code))):
                # 20/11 mentor: no es fallo — archivo ya vale; no-op y check() confirma
                _GUARDA_ULT[0] = None
                _log_modo("no_reescribe_ok")
                return None
    except Exception:
        pass
    _m = guarda_codigo(f, code) if _parece_plan(code) else None  # plan JSON: ni lo toco
    if _m: _GUARDA_ULT[0] = _m; _log_modo("guarda_plan"); return _m
    try: _r = _escribir0(f, base, code)
    finally:
        try:  # resultado final (archivo entero o fusión por funciones): si no compila, vuelvo al anterior
            _fin = open(f, errors="ignore").read() if os.path.exists(f) else ""
            _m = guarda_codigo(f, _fin) if _fin != (base or "") else None
            if _m:
                open(f, "w").write(base or ""); _GUARDA_ULT[0] = _m; _log_modo("guarda_no_compila")
        except Exception: pass
    return _GUARDA_ULT[0]
def _escribir0(f, base, code):
    try:
        if f.endswith(".py") and len((base or "").encode()) > GRANDE:
            r = _solo_funciones(f, base, code)
            if r is not None: _log_modo("solo_funciones"); return
            open(f, "w").write(base); _log_modo("solo_funciones_sin_def"); return
    except SyntaxError:
        open(f, "w").write(base); _log_modo("solo_funciones_no_compila"); return
    except Exception:
        try: open(f, "w").write(base)
        except Exception: pass
    _log_modo("archivo_entero"); open(f, "w").write(_reinyectar(f, code))

_ETIQ = r"(?:cpp|c\+\+|cxx|python3?|py|bash|sh|zsh|shell|javascript|js|node|powershell|ps1|pwsh|swift|json|text)"
def _bloque(t):
    """formato 04/11 (OK usuario t648u): acepta la etiqueta sin salto de línea y la quita; rechaza '...' o algo sin código (devuelve vacío)."""
    t = t or ""
    m = re.search(r"```[ \t]*[A-Za-z0-9_+#-]*[ \t]*\r?\n(.*?)(?:```|$)", t, re.S)
    if m: c = m.group(1)
    elif t.count("```") >= 2: c = t.split("```")[1]
    elif t.count("```") == 1: c = t.split("```")[1]
    else: c = t
    c = re.sub(r"^[ \t]*" + _ETIQ + r"(?=[ \t\r\n]|$)[ \t]*\r?\n?", "", c, count=1, flags=re.I) if not m else c
    c = "".join(l for l in c.splitlines(True) if not re.fullmatch(r"\s*(\[\u2026[^\]\n]*\]|\[\.\.\.[^\]\n]*\]|\u2026+|\.{3,}|#\s*(\.{3,}|\u2026)|//\s*(\.{3,}|\u2026))\s*", l) and "salida repetitiva cortada" not in l)  # anti-relleno 04/11 (OK usuario)
    c = c.strip()
    if not re.sub(r"(\.\.\.|\u2026|<[^>\n]*>|\s)", "", c): c = ""
    return c + "\n"

# ---------- internet para proyectos pendientes (regla del usuario 28/10) ----------
NUBE_CUPO_DIA = 500  # tope diario SOLO para proyectos: el resto del cupo queda reservado para los pedidos urgentes del usuario
NUBE_F = H("~/waix/work/nube_proyectos.json")
def _nube_disponible():
    hoy = time.strftime("%Y-%m-%d")
    try: d = json.load(open(NUBE_F))
    except Exception: d = {}
    return True  # 11/12 (OK FitoGF 09/12 11:49): sin tope propio de consultas a internet para proyectos (antes 500/día)
def _nube_usar():
    hoy = time.strftime("%Y-%m-%d")
    try: d = json.load(open(NUBE_F))
    except Exception: d = {}
    d = d if d.get("dia") == hoy else {"dia": hoy, "n": 0}; d["n"] += 1; json.dump(d, open(NUBE_F, "w"))
VERIF_CUPO_DIA = 20  # 18/11 OK FitoGF: bajar cupo verificar (era 30); priorizar pista local
VERIF_F = H("~/waix/work/nube_verificar.json")
def _cupo_ok(fn, tope):
    hoy = time.strftime("%Y-%m-%d")
    try: d = json.load(open(fn))
    except Exception: d = {}
    return (d.get("n", 0) if d.get("dia") == hoy else 0) < tope
def _cupo_usar(fn):
    hoy = time.strftime("%Y-%m-%d")
    try: d = json.load(open(fn))
    except Exception: d = {}
    d = d if d.get("dia") == hoy else {"dia": hoy, "n": 0}; d["n"] += 1; json.dump(d, open(fn, "w"))
NUBE_FIRMA_F = H("~/waix/work/nube_firmas.json")
NUBE_FIRMA_MAX = 0  # 27/11 sintopes GROK (FitoGF 11:40 «elimina todos los topes»): 0 = sin tope por firma; siguen el cupo diario y el cool/cupo de _nube_chat. Antes 1 (18/11)
NUBE_POST_MENTOR_1_DIA = False  # 27/11 sintopes GROK: sin límite de 1 nube post-mentor por paso y día (cupo global sigue)
CUPO_ESTADO_F = os.path.expanduser("~/.waix/cupo_estado.json")
def _nube_bloqueada_firma(det):
    """Firmas donde la nube no aporta (guardia local / plan / self-import): solo dict+mentor.
    18/11 OK FitoGF: priorizar pista local frente a cupo nube en fallos locales repetidos."""
    t = (det or "").lower()
    return ("plan json" in t or "no se guardó" in t or "no se guardo" in t or "parece_plan" in t
            or "el contenido es un plan" in t
            or "cannot import name" in t
            or ("from bits_bytes import" in t)
            or ("importerror" in t and "bits_bytes" in t))
def _nube_firma_clave(slug, pid, det):
    try: e = _error_de(det) or det or ""
    except Exception: e = det or ""
    e = re.sub(r"\s+", " ", str(e))[:120].lower()
    return f"{slug}|{pid}|{e}"
def _nube_firma_ok(slug, pid, det):
    """False si firma baneada o ya hubo NUBE_FIRMA_MAX consultas hoy para esa firma."""
    if _nube_bloqueada_firma(det): return False
    hoy = time.strftime("%Y-%m-%d"); k = _nube_firma_clave(slug, pid, det)
    try: d = json.load(open(NUBE_FIRMA_F, encoding="utf-8"))
    except Exception: d = {}
    if d.get("dia") != hoy: d = {"dia": hoy, "uso": {}}
    return (not NUBE_FIRMA_MAX) or (d.get("uso", {}).get(k, 0) < NUBE_FIRMA_MAX)
def _nube_firma_usar(slug, pid, det):
    hoy = time.strftime("%Y-%m-%d"); k = _nube_firma_clave(slug, pid, det)
    try: d = json.load(open(NUBE_FIRMA_F, encoding="utf-8"))
    except Exception: d = {}
    if d.get("dia") != hoy: d = {"dia": hoy, "uso": {}}
    d.setdefault("uso", {})[k] = d.get("uso", {}).get(k, 0) + 1
    try: json.dump(d, open(NUBE_FIRMA_F, "w"), ensure_ascii=False)
    except Exception: pass
def _cupo_estado_load():
    try: return json.load(open(CUPO_ESTADO_F, encoding="utf-8"))
    except Exception: return {}
def _cupo_estado_save(st):
    try: json.dump(st, open(CUPO_ESTADO_F, "w"), ensure_ascii=False)
    except Exception: pass
def _nube_chat(msgs, cupo=None, urgente=False, firma_ctx=None):
    """Un intento en la nube gratis (Groq → Gemini → OpenRouter). Solo para pasos de proyectos; nunca bóveda/cuentas/envíos.
    14/11 OK FitoGF: respeta cool Gemini + cupo.puede_usar/agotados (mismo gate que la colmena)."""
    if cupo:  # (archivo, tope) propio
        pass  # 11/12 (OK FitoGF): sin tope propio de verificación (antes VERIF_CUPO_DIA=20)
    elif not _nube_disponible():
        open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Nube: cupo diario de proyectos agotado ({NUBE_CUPO_DIA}); no consulto afuera.\n"); return None
    import colmena as C
    import cupo as _CU
    k = C.load_keys(); sistema = msgs[0]["content"]
    prompt = "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in msgs[1:])
    _lim = int(os.environ.get("WAIX_CUPO_LIM", "60"))
    _hoy = time.strftime("%Y-%m-%d")
    _cst = _cupo_estado_load()
    if _cst.get("dia") != _hoy:
        _cst = {"dia": _hoy, "uso": {}, "agotados": _cst.get("agotados", {})}
    prov = []  # (fam, models, call)
    if k.get("GROQ_API_KEY") and ("groq" not in _cst.get("agotados", {}).get(_hoy, [])):
        prov.append(("groq", C.groq_models(k["GROQ_API_KEY"]), lambda m: C.ask_openai(C.GROQ_URL, k["GROQ_API_KEY"], m, prompt, system=sistema)))
    if k.get("GEMINI_API_KEY") and C.cool_ok("Gemini") and ("gemini" not in _cst.get("agotados", {}).get(_hoy, [])):
        prov.append(("gemini", C.gemini_models(k["GEMINI_API_KEY"]), lambda m: C.ask_gemini(k["GEMINI_API_KEY"], m, prompt, system=sistema)))
    if k.get("OPENROUTER_API_KEY") and ("openrouter" not in _cst.get("agotados", {}).get(_hoy, [])):
        prov.append(("openrouter", C.openrouter_models()[:4], lambda m: C.ask_openai(C.OR_URL, k["OPENROUTER_API_KEY"], m, prompt, system=sistema, extra=C.OR_H)))
    if not prov:
        return None
    _tried = False
    for fam, ms, fn in prov:
        try:
            _tried = True
            txt, mod = C.try_models(ms, fn)
            _CU.registrar(_cst, fam, _hoy); _cupo_estado_save(_cst)
            if cupo: _cupo_usar(cupo[0])
            else: _nube_usar()
            return txt, mod
        except Exception as e:
            _code = 402 if C._es402(e) else (429 if "429" in str(e) else None)
            if _code:
                _CU.senal(_cst, fam, _code); _cupo_estado_save(_cst)
            if fam == "gemini" and C._es402(e):
                try: C.cool_set("Gemini")
                except Exception: pass
            continue
    if _tried and firma_ctx:  # un intento lógico fallido cuenta para el tope por firma
        try: _nube_firma_usar(*firma_ctx)
        except Exception: pass
    return None

def _pista_nueva(pr, pa):
    """Ajuste 31/10 (OK del usuario): si el mentor respondió una pista nueva, permito 1 consulta a internet aunque el error se repita.
    14/11 OK FitoGF: como máximo UNA nube post-mentor por paso y día (más pistas mentor siguen contando, sin reabrir cupo)."""
    try:
        import json as _j
        k = f"{pr['slug']}_{pa['id']}"; n = 0
        for l in open(H("~/.waix/entrenamiento/pide_mentor.jsonl"), encoding="utf-8"):
            try: d = _j.loads(l)
            except Exception: continue
            if d.get("de") == "mentor" and d.get("id") == k: n += 1
        if n > pa.get("nube_pistas", 0):
            hoy = time.strftime("%Y-%m-%d")
            if NUBE_POST_MENTOR_1_DIA and pa.get("nube_mentor_dia") == hoy:  # 27/11 sintopes: apagado
                pa["nube_pistas"] = n  # ack pista; no más nube hoy por este paso
                return False
            pa["nube_pistas"] = n; return True
    except Exception: pass
    return False

# ---------- flujo del usuario 28/10: error → internet → lección; 3 errores → pistas → lección ----------
LEC = H("~/.waix/lecciones.md")
def _lec_add(txt):
    """Agrega una lección a lecciones.md sin duplicar (compara el texto sin la fecha)."""
    try: ya = open(LEC, encoding="utf-8").read()
    except FileNotFoundError: ya = ""
    if txt in ya: return False
    open(LEC, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] {txt}\n"); return True
def _error_de(det):
    m = re.search(r"error='(.*?)'?$", det or "", re.S); e = (m.group(1) if m and m.group(1).strip() else det or "")
    if m and not m.group(1).strip():  # cortes 10/11: error vacío -> el fallo viene en la salida (p. ej. corregir() de dibujo)
        ms = re.search(r"salida='(.*?)' error=", det or "", re.S); e = ms.group(1) if ms and ms.group(1).strip() else e
    lin = [l.strip() for l in e.replace("\\n", "\n").replace(" | ", "\n").splitlines() if l.strip()]  # cortes 10/11: también separo el resumen « | »
    lin = [l for l in lin if re.search(r"(Error|Exception|error|falta|sobra)", l)] or lin
    return (lin[-1] if lin else "").replace("\\'", "'").replace('\\"', '"').strip("'\" ")[:160]
def _get(url, to=8):
    import urllib.request
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (waix)"})
    with urllib.request.urlopen(r, timeout=to) as x: return x.read().decode("utf-8", "ignore")
_STOP = {"error", "errors", "python", "invalid", "line", "file", "with", "that", "this", "from", "the", "and", "try", "your"}
def _relevante(texto, err):
    """Clase de cupos 30/10: lo encontrado tiene que mencionar palabras de MI error."""
    try:
        pal = {w.lower() for w in re.findall(r"[A-Za-z_][A-Za-z0-9_+]{3,}", err or "")} - _STOP
        if not pal: return True
        t = (texto or "").lower(); hits = sum(1 for w in pal if w in t)
        return hits >= min(2, len(pal))
    except Exception: return True
def _buscar_error(err):
    try:
        web, src = _buscar_error0(err)
        if web and not _relevante(web, err):
            open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Descarto lo encontrado en {src}: no habla de mi error «{err[:80]}».\n"); return "", ""
        return web, src
    except Exception: return "", ""
_PISTA_ACT = ""
def _claves_pista(pista):
    """01/11: palabras de código cortas de la pista del mentor (identificadores y letras del ahorcado)."""
    out = []
    for m in re.findall(r"([A-Za-z_][\w.]*(?: [a-z])*)(?: _){2,}", pista or ""):
        w = m.replace(" ", "")
        if len(w) >= 2: out.append(w)
    out += re.findall(r"\b[a-z]+[._][a-z_]+\b", pista or "")
    r = []
    for w in out:
        if w not in r and not w.endswith(".py"): r.append(w)
    return r[:3]
def _consulta_web(err, lang=None):
    lang = (lang or "python").strip() or "python"
    q = f"{lang} " + (err or "")
    try:
        ks = [k for k in _claves_pista(_PISTA_ACT) if k not in q]
        if ks: q = (f"{lang} " + " ".join(ks) + " " + (err or ""))[:100]
    except Exception: pass
    return q
def _buscar_error0(err, lang=None):
    """DuckDuckGo html → Stack Overflow → Wikipedia. Devuelve (texto, fuente) o ('', '')."""
    import urllib.parse, html as _h
    lang = (lang or "python").strip() or "python"
    tag = {"javascript": "javascript", "js": "javascript", "python": "python", "bash": "bash", "zsh": "zsh", "cpp": "c++"}.get(lang, lang)
    q = urllib.parse.quote(_consulta_web(err, lang))
    try:
        t = _get(f"https://html.duckduckgo.com/html/?q={q}")
        sn = [re.sub(r"<[^>]+>", "", _h.unescape(x)).strip() for x in re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', t, re.S)][:4]
        if sn: return "\n".join(sn)[:1500], "duckduckgo"
    except Exception: pass
    try:
        it = []  # 07/12 GROK: DuckDuckGo pide captcha a bots; si la búsqueda exacta no da nada, pruebo el error sin nombres propios
        _gen = re.sub(r"\s+", " ", re.sub(r"Did you mean.*$|'[^']*'|\x22[^\x22]*\x22|File .*?, line \d+,?(?: in \w+)?|\|", " ", err or "")).strip()[:120]
        for _qq in [err or ""] + ([_gen] if _gen and _gen != (err or "") else []):
            j = json.loads(_get(f"https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=relevance&site=stackoverflow&tagged={urllib.parse.quote(tag)}&filter=withbody&pagesize=2&q={urllib.parse.quote(_qq)}"))
            it = j.get("items", [])
            if it: break
        if it: return "\n".join(_h.unescape(x["title"]) + ": " + _h.unescape(re.sub(r"<[^>]+", " ", x.get("body", "")))[:500] for x in it)[:1500], "stackoverflow"
    except Exception: pass
    try:
        tipo = (re.findall(r"\b(\w+(?:Error|Exception))\b", err or "") or [(err or "").split(":")[0]])[0]
        j = json.loads(_get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(tipo)}"))
        if j.get("extract"): return j["extract"][:1500], "wikipedia"
    except Exception: pass
    return "", ""
LORA2 = os.path.join(REP, "lora_v2_lecciones.jsonl"); SINVER = os.path.join(REP, "lecciones_sin_verificar.jsonl")
_FMT_LEC = "Causa: ... Corrección: ... Cómo evitarlo: ..."
def _escribir_leccion(err, txt, critica="", previa=""):
    """Waix escribe SU lección con el modelo local (la colmena no la escribe por él)."""
    u = f"Error: {err}\n\nLo que encontré en internet:\n{txt[:1200]}"
    if critica: u += f"\n\nMi lección anterior:\n{previa}\n\nLa colmena dijo que está mal esto:\n{critica}\nReescribila corrigiendo eso."
    m = [{"role": "system", "content": f"Eres Waix. Escribe una lección en español, general (no solo para este caso), en 3 frases cortas con este formato exacto: {_FMT_LEC} Sin código largo."},
         {"role": "user", "content": u}]
    try: r, _ = L.chat(m, maxt=160, to=120)
    except Exception: r = ""
    return re.sub(r"\s+", " ", r).strip()[:600]
def _verificar(err, lec):
    """La colmena revisa la lección. Devuelve (True|False|None, crítica). None = sin colmena / sin cupo."""
    m = [{"role": "system", "content": "Eres un revisor técnico. Responde SOLO en 2 líneas:\nVEREDICTO: OK o MAL\nERRORES: (qué está mal, máx. 40 palabras, o 'ninguno')"},
         {"role": "user", "content": f"Error de programación: {err}\nLección escrita por un modelo chico (causa, corrección, cómo evitarlo):\n{lec}\n¿Es correcta y general?"}]
    try: rn = _nube_chat(m, cupo=(VERIF_F, VERIF_CUPO_DIA))
    except Exception: rn = None
    if not rn: return None, ""
    t = rn[0]; v = re.search(r"VEREDICTO:\s*(OK|MAL)", t, re.I); e = re.search(r"ERRORES:\s*(.*)", t, re.S)
    if not v: return None, ""
    return v.group(1).upper() == "OK", (e.group(1).strip() if e else "")[:300]
def _leccion_verificada(err, txt):
    """Escribe → verifica con la colmena → reescribe (hasta 2 veces). Devuelve (lección, verificada|None)."""
    lec = _escribir_leccion(err, txt)
    if not lec: return "", None
    ok, crit = _verificar(err, lec)
    for _ in range(2):
        if ok is not False: break
        nueva = _escribir_leccion(err, txt, crit, lec)
        if not nueva: break
        ok2, crit2 = _verificar(err, nueva)
        if ok2 is not None:  # par mala → corregida para el LoRA v2
            open(LORA2, "a", encoding="utf-8").write(json.dumps({"error": err, "mala": lec, "critica": crit, "corregida": nueva, "verificada": ok2,
                "messages": [{"role": "system", "content": "Eres Waix."}, {"role": "user", "content": f"Escribe una lección ({_FMT_LEC}) sobre el error: {err}"}, {"role": "assistant", "content": nueva}],
                "t": time.time()}, ensure_ascii=False) + "\n")
        lec, ok, crit = nueva, ok2, crit2
    return lec, ok
def _guardar_leccion(tipo, err, slug, paso, src, lec, ok):
    marca = "[verificada]" if ok else "[sin verificar]"
    if ok is False: marca = "[sin verificar]"
    base = f"[tipo: {tipo}] Error «{err}» (proyecto {slug} paso {paso}). Internet ({src}). Lección de Waix: {lec}"
    _lec_add(f"{marca} {base}")
    if not ok:
        open(SINVER, "a", encoding="utf-8").write(json.dumps({"err": err, "lec": lec, "base": base, "t": time.time()}, ensure_ascii=False) + "\n")
def reverificar(max_n=1):
    """Reintenta verificar lecciones [sin verificar] (cuando vuelve la colmena o el cupo)."""
    try: pend = [json.loads(l) for l in open(SINVER, encoding="utf-8") if l.strip()]
    except FileNotFoundError: return 0
    hechas = 0; resto = []
    for p in pend:
        if hechas >= max_n: resto.append(p); continue
        ok, crit = _verificar(p["err"], p["lec"])
        if ok is None: resto.append(p); break
        if ok is False:
            nueva = _escribir_leccion(p["err"], "", crit, p["lec"]); ok2, _c = _verificar(p["err"], nueva) if nueva else (None, "")
            if nueva and ok2 is not None:
                open(LORA2, "a", encoding="utf-8").write(json.dumps({"error": p["err"], "mala": p["lec"], "critica": crit, "corregida": nueva, "verificada": ok2, "t": time.time()}, ensure_ascii=False) + "\n")
            if not ok2: resto += [p] + pend[pend.index(p) + 1:]; break
            nb = p["base"].replace(p["lec"], nueva)
        else: nb = p["base"]
        try:
            t = open(LEC, encoding="utf-8").read().replace("[sin verificar] " + p["base"], "[verificada] " + nb); open(LEC, "w", encoding="utf-8").write(t)
        except FileNotFoundError: pass
        hechas += 1
    open(SINVER, "w", encoding="utf-8").write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in resto)); return hechas
def _tipo_error(err):
    t = re.findall(r"\b(\w+(?:Error|Exception|Warning))\b", err or "")
    return t[0] if t else ("checker" if err else "")
def _lecciones_tipo(tipo, n=3):
    """Lecciones ya anotadas para ese TIPO de error, para leerlas antes de intentar."""
    if not tipo: return []
    try: t = open(LEC, encoding="utf-8").read()
    except FileNotFoundError: return []
    r = [l.strip("- ").strip()[:500] for l in t.splitlines() if f"[tipo: {tipo}]" in l][-n:]
    try:  # clase de cupos 30/10: también las lecciones (mentor) relacionadas
        cl = {tipo.lower()} | ({"sintaxis", "py_compile", "u+2026"} if "Syntax" in tipo else set()) | ({"400", "contexto"} if tipo == "checker" or "HTTP" in tipo else set())
        men = [l.strip("- ").strip()[:400] for l in t.splitlines() if "(mentor)" in l and any(k in l.lower() for k in cl)]
        r = men[-2:] + r
    except Exception: pass
    return r
CUPOS_SYS = "\nCupos: no consultes dos veces el mismo error; local primero; un 400 por largo se arregla recortando; con 3 fallos iguales pido ayuda al mentor."
PIDE = os.path.join(REP, "pide_mentor.jsonl")
def _firma(err):
    return re.sub(r"\d+", "N", (err or "").strip())[:120]
def _leccion_firma(err, slug, paso):
    """Lección ya anotada con la misma firma (error + proyecto + paso); prefiere [verificada]."""
    try:
        t = open(LEC, encoding="utf-8").read().splitlines(); fi = _firma(err)
        c = [l for l in t if f"(proyecto {slug} paso {paso})" in l and "Lección de Waix:" in l and (m := re.search(r"Error «(.*?)»", l)) and _firma(m.group(1)) == fi]
        if not c: return ""
        v = [l for l in c if "[verificada]" in l]
        return (v or c)[-1].split("Lección de Waix:", 1)[1].strip()[:400]
    except Exception: return ""
def _es_400_ctx(x):
    x = str(x or ""); return ("400" in x and ("context" in x.lower() or "Bad Request" in x)) or "exceeds the available context" in x
def _avisar_tg(txt):
    subprocess.Popen(["python", H("~/waix/bin/telegram.py"), "--enviar", txt], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
def _pedir_mentor(pr, pa, err, n):
    """Clase de cupos 30/10: 3 fallos con la misma firma → pido ayuda en vez de gastar cupo.
    Paso 4 pedir_ayuda (31/10): uso las funciones aprobadas de Waix; si fallan, vuelvo al aviso viejo."""
    _hecho = False
    try:
        import sys as _sys
        if H("~/waix/bin") not in _sys.path: _sys.path.insert(0, H("~/waix/bin"))
        import pedir_ayuda as _PA
        if not _PA.cuando_pedir(pa): return
        _ped = _PA.armar_pedido("trabado", f"{n} intentos con el mismo error en el proyecto {pr['slug']} paso {pa['id']}", err[:300], "una pista concreta para este error")
        _ped.update({"t": time.strftime("%Y-%m-%dT%H:%M-03:00"), "tipo": "ayuda", "id": f"{pr['slug']}_{pa['id']}", "estado": "pendiente"})
        if _PA.pedir(_ped, PIDE, enviar=None) is False: return  # anti-spam de Waix: mismo error hace < 1 h, no repito
        _hecho = True
    except Exception: _hecho = False
    if not _hecho:
      try:
        open(PIDE, "a", encoding="utf-8").write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M-03:00"), "de": "waix", "tipo": "ayuda", "id": f"{pr['slug']}_{pa['id']}",
            "intente": f"{n} intentos con el mismo error en el proyecto {pr['slug']} paso {pa['id']}", "error": err[:300], "necesito": "una pista concreta para este error", "estado": "pendiente"}, ensure_ascii=False) + "\n")
        _hecho = True
      except Exception: pass
    if _hecho:
        try:
            import sys as _sys_ayuda
            subprocess.Popen([_sys_ayuda.executable, "-I", "-B", H("~/waix/bin/aviso_ayuda_manus.py"), f"{pr['slug']}_{pa['id']}"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError: pass
    try:
        import importlib.util as _iu
        if _iu.find_spec("enlace_mentor"):
            import enlace_mentor as _EM
            if hasattr(_EM, "avisar_mentor"): _EM.avisar_mentor(f"Pido ayuda: {pr['slug']} paso {pa['id']}, {n} fallos con «{err[:120]}»")
    except Exception: pass
    try: _avisar_tg(f"🆘 Pido ayuda al mentor: el proyecto {pr['slug']} (paso {pa['id']}) falló {n} veces con el mismo error. Dejé de gastar consultas de internet en ese error hasta recibir una pista.")
    except Exception: pass
def _pistas_mentor(slug, paso=None):
    """Arreglo 31/10 (OK del usuario): devuelve el TEXTO completo de las pistas del mentor (antes solo el título), de la más vieja a la más nueva."""
    out = []
    try:
        t = _leer_para_mentor()
        for b in t.split("\n## ")[1:] if not t.startswith("## ") else t[3:].split("\n## "):
            cab, _, cuerpo = b.partition("\n")
            if slug in cab and re.search(r"pista", cab, re.I) and (paso is None or f"paso {paso}" in cab) and cuerpo.strip():
                out.append(cuerpo.strip()[:600])
    except Exception: pass
    try:
        k = f"{slug}_{paso}" if paso is not None else slug
        for l in open(PIDE, encoding="utf-8"):
            try: d = json.loads(l)
            except Exception: continue
            if d.get("de") == "mentor" and str(d.get("id", "")).startswith(k):
                txt = d.get("pista") or d.get("respuesta") or d.get("texto") or ""
                if txt: out.append(str(txt)[:600])
    except Exception: pass
    # 20/11 FitoGF: también PISTA_AHORA.md (global y del proyecto); antes no entraba al prompt
    try:
        _cands = [
            H("~/.waix/entrenamiento/PISTA_AHORA.md"),
            H("~/waix/work/proyecto_%s/PISTA_AHORA.md" % (slug or "")),
        ]
        for _pp in _cands:
            if not os.path.exists(_pp):
                continue
            _txt = open(_pp, encoding="utf-8", errors="ignore").read().strip()
            if not _txt:
                continue
            _low = _txt.lower()
            _ok = (slug in _low) or ((slug or "").replace("_", " ") in _low)
            # 25/11 grok-bot: el archivo global solo vale si nombra este proyecto (antes «paso 2» o «avatar» de avatar_3d se colaba en avatar_2)
            _propio = "proyecto_%s" % (slug or "") in _pp
            if paso is not None and _propio:
                _ok = _ok or ("paso %s" % paso) in _low or ("paso%s" % paso) in _low
            if _propio and paso is not None:  # 28/11 grok-bot: la pista propia de OTRO paso no vale (la del paso 2 se colaba en el 5 y ensuciaba errores.json)
                _pasos_men = set(re.findall(r"paso\s*(\d+)", _low))
                if _pasos_men and str(paso) not in _pasos_men:
                    continue
            if _ok or _propio:
                out.append(_txt[:600])
    except Exception:
        pass
    return out

# ---------- base aprobada (mentor, aprobado por el usuario 31/10) ----------
_MARCAS = ("\u2026", "[\u2026", "salida repetitiva cortada")
def _limpiar_recortes(code):
    try: return "".join(l for l in (code or "").splitlines(True) if "[\u2026" not in l and "salida repetitiva cortada" not in l)
    except Exception: return code
def _base_rota(f):
    try:
        if not os.path.exists(f): return False
        t = open(f, errors="ignore").read()
        if f.endswith(".py"):  # 10/11: un «…» dentro de un .py que compila es legítimo (waix-api.py lo usa); antes causaba un bucle de restauración
            if _run(["python", "-m", "py_compile", os.path.basename(f)], os.path.dirname(f))[0] != 0: return True
            return any(m in t for m in _MARCAS[1:])
        if any(m in t for m in _MARCAS): return True
    except Exception: return False
    return False
def _tiempo_p(fuente, t0, pr, pa, ok):
    try: open(H("~/waix/work/tiempos.jsonl"), "a").write(json.dumps({"fecha": time.strftime("%F %T"), "via": "proyecto", "fuente": fuente, "seg": round(time.time() - t0, 1), "ok": ok, "msg": f"{pr['slug']}/{pa['id']}"}) + "\n")
    except Exception: pass
def _aprender_paso(err, pista, fuente, pa):
    """enrutador 08/11 (OK usuario 14:32): paso aprobado tras pista del mentor o de la nube -> errores_<lenguaje>.json."""
    err = _error_de(err) or (err or "")
    if not err.strip() or _es_400_ctx(err): return False
    nube = "nube" in str(fuente).lower()
    if not pista and not nube: return False
    import sys; sys.path.insert(0, H("~/waix/modulos")); import enrutador as _E
    ult = [l for l in err.strip().splitlines() if l.strip()][-1]
    _m = re.search(r"(\w*(?:Error|error|ERROR)\b.*)", ult); titulo = (_m.group(1) if _m else ult)[:80]
    if re.match(r"(JSONDecodeError|SyntaxError|IndentationError|TabError)\b", titulo): return False  # 29/11 GROK: error de forma (no del tema); la pista del paso no lo explica y ensuciaba el diccionario
    return _E.aprender(titulo, ult[:160], pista or ("La nube lo resolvió en el paso: " + pa.get("tarea", "")[:120]), pa.get("fmt"))
def _guardar_aprobado(f, n):
    try:
        if os.path.exists(f):
            shutil.copy(f, f"{f}.aprobado_paso{n}"); shutil.copy(f, f"{f}.ultimo_aprobado")
        _guardar_aprobado_carpeta(f, n)  # 11/12 GROK
    except Exception: pass
def _reconstruir_aprobado(f, pr):
    """Si hay pasos ok pero no copia aprobada: busco el respaldo sano más reciente (sin marcas y que compile)."""
    try:
        if os.path.exists(f + ".ultimo_aprobado") or not any(x["estado"] == "ok" for x in pr["pasos"]): return
        d, b = os.path.dirname(f), os.path.basename(f)
        cands = sorted((os.path.join(d, x) for x in os.listdir(d) if x.startswith(b + ".") and ".aprobado" not in x and not x.endswith(".pyc")), key=os.path.getmtime, reverse=True)
        for c in cands:
            t = open(c, errors="ignore").read()
            if not t.strip() or any(m in t for m in _MARCAS): continue
            if f.endswith(".py"):
                tmp = os.path.join(d, "_tmp_reconst.py"); open(tmp, "w").write(t)
                rc = _run(["python", "-m", "py_compile", "_tmp_reconst.py"], d)[0]; os.remove(tmp)
                if rc != 0: continue
            open(f + ".ultimo_aprobado", "w").write(t)
            open(f + ".ultimo_aprobado.origen", "w").write(f"reconstruido desde {c} ({time.strftime('%d/%m %H:%M')})\n"); return
        open(f + ".ultimo_aprobado.origen", "w").write(f"sin respaldo sano para reconstruir ({time.strftime('%d/%m %H:%M')})\n")
    except Exception: pass
def _puntaje(src, pa, wd, det=None):
    """arreglos 31/10: 0 si no compila o tiene marcas; 1 + fracción de la salida esperada que coincide."""
    try:
        if not src.strip() or any(m in src for m in _MARCAS): return 0
        try: compile(src, "x", "exec")
        except Exception: return 0
        if src.lstrip().startswith("# Archivo nuevo:") and len(src) < 120: return 0.5
        esp = str(pa.get("check", {}).get("esperado", "")).split()
        if not esp: return 1
        if det is None: det = ""
        _er = re.search(r"error=(.*)$", det or "", re.S)  # base 31/10: no conservo un archivo que falla al ejecutarse
        if _er and re.search(r"(NameError|ImportError|ModuleNotFoundError|SyntaxError|IndentationError|AttributeError|UnboundLocalError)", _er.group(1)): return 0.5
        m = re.search(r"salida='(.*?)' error=", det or "", re.S)
        out = (m.group(1) if m else "").replace("\\n", " ").split()
        return 1 + sum(1 for x, y in zip(esp, out) if x == y) / len(esp)
    except Exception: return 0
def _reinyectar(f, code):
    """reinyecta 31/10 (OK usuario): vuelvo a poner imports y def/class del último aprobado que el modelo borró; lo redefinido se respeta.
    16/11 OK FitoGF mentores autónomos: no reinyectar venenos (hook.py→agent; agora en segmentos)."""
    try:
        import ast
        ap = f + ".ultimo_aprobado"
        if not f.endswith(".py") or not os.path.exists(ap): return code
        prev = open(ap, errors="ignore").read(); tp = ast.parse(prev)
        try: tn = ast.parse(code)
        except Exception: return code  # si no compila, el checker lo dirá
        nombres = {n.name for n in tn.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        _bn = os.path.basename(f)
        _skip_defs = {"agent"} if _bn == "hook.py" else set()  # fragmento pedidos: no recuperar agent entero
        def _asig(n):  # const 31/10: nombres asignados a nivel superior
            ts = n.targets if isinstance(n, ast.Assign) else [n.target]
            return {x.id for t in ts for x in ast.walk(t) if isinstance(x, ast.Name)}
        asig_n = set().union(*[_asig(n) for n in tn.body if isinstance(n, (ast.Assign, ast.AnnAssign))] or [set()])
        imps_n = {ast.get_source_segment(code, n) for n in tn.body if isinstance(n, (ast.Import, ast.ImportFrom))}
        imps, defs, falt, consts = [], [], [], []
        for n in tp.body:
            seg = ast.get_source_segment(prev, n)
            if not seg: continue
            if isinstance(n, (ast.Import, ast.ImportFrom)) and seg not in imps_n and seg not in code: imps.append(seg)
            elif isinstance(n, (ast.Assign, ast.AnnAssign)) and _asig(n) and not (_asig(n) & (asig_n | nombres)):
                consts.append(seg); falt.append("/".join(sorted(_asig(n))))
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name not in nombres:
                if n.name in _skip_defs: continue
                seg2 = seg.replace("agora", "ahora") if _bn == "enlace_mentor.py" else seg
                dec = "".join("@" + ast.get_source_segment(prev, d) + "\n" for d in n.decorator_list)
                defs.append(dec + seg2); falt.append(n.name)
        if not imps and not defs and not consts: return code
        out = ("\n".join(imps) + "\n\n" if imps else "") + ("\n".join(consts) + "\n\n" if consts else "") + ("\n\n".join(defs) + "\n\n\n" if defs else "") + code
        compile(out, "x", "exec")
        if falt: open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Reinyecté lo aprobado que había borrado en {os.path.basename(f)}: {', '.join(falt)}.\n")
        return out
    except Exception: return code
def _tok(s):
    """foco 31/10: tokens reales vía /tokenize; si falla, chars/3."""
    try:
        import urllib.request
        r = urllib.request.Request(L.URL + "/tokenize", json.dumps({"content": s}).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(r, timeout=10) as f: return len(json.loads(f.read().decode())["tokens"])
    except Exception: return len(s) // 3 + 1
def _corto(s, ntok):
    try:
        s = str(s)
        while len(s) > 40 and _tok(s) > ntok: s = _RT.medio(s, int(len(s) * 0.8))  # cortes 10/11: recorto el medio, no el final (ahí está el error)
        return s
    except Exception: return str(s)[:450]
def _lecciones_relevantes(previas, ref, n=2, mx=200):
    try:
        pal = {w for w in re.findall(r"[a-záéíóúñ_]{4,}", (ref or "").lower())}
        out = []
        for x in previas or []:
            if "exceeds the available context" in x: continue
            if len(pal & set(re.findall(r"[a-záéíóúñ_]{4,}", x.lower()))) >= 2: out.append(x[:mx])
            if len(out) >= n: break
        return out
    except Exception: return []
def _encoger(u, ntok):
    """cortes 10/11: achica el pedido recortando el MEDIO; la pista del mentor/autopista entra ENTERA, después del enunciado."""
    try:
        p = globals().get("_PISTA_ACT", "") or ""; hint = ""
        for tag in ("\nMENTOR HINT (required): ", "\nAUTOPISTA HINT (required): "):
            if p and (tag + p + "\n") in u: hint = tag.lstrip("\n") + p + "\n"; u = u.replace(tag + p + "\n", "\n", 1); break
        cab, sep, resto = u.partition("\n\nProject «")
        if not sep: cab, resto = u[:400], u[400:]
        else: resto = sep.lstrip("\n") + resto
        cab = cab + "\n" + hint
        n = len(resto)
        for _ in range(12):
            out = cab + _RT.medio(resto, n)
            if _tok(out) <= ntok or n < 200: return out
            n = int(n * 0.85)
        return out
    except Exception: return _RT.medio(u, ntok * 3)
def _armar_user(sysm, enun, actual, archivo, extra_p, previas, maxt, chk=""):
    """foco 31/10: enunciado primero y entero; si no entra recorto primero lecciones y después el archivo."""
    try:
        lim = 2048 - maxt - 100
        lec = list(previas or []); arch = actual or ""
        while True:
            u = (enun + (f"\nCurrent file {archivo}:\n```\n{arch}```\n" if arch else "") + extra_p
                 + (("\nLo que ya aprendí sobre este tipo de error:\n" + "\n".join("- " + x for x in lec)) if lec else "") + ("\n" + chk if chk else ""))
            t = _tok(sysm) + _tok(u) + 30
            if t <= lim: break
            if lec: lec.pop(); continue
            if len(arch) > 200: arch = arch[-int(len(arch) * 0.7):]; continue
            u = _encoger(u, lim - _tok(sysm) - 30); t = _tok(sysm) + _tok(u) + 30  # cortes 10/11: si aún no entra, recorto el medio y la pista queda entera
            break
        try: open(H("~/waix/work/pedido_tam.log"), "a").write(f"{time.strftime('%d/%m %H:%M:%S')} tokens={t} lim={lim} lecciones={len(lec)} archivo={len(arch)} reintento={bool(chk)}\n")
        except Exception: pass
        return u
    except Exception:
        return enun + ("\n" + chk if chk else "")
def _aprobado_contradice_pista(ap, pr):
    """18/11 OK FitoGF: no restaurar .ultimo_aprobado si la pista del mentor lo descartó (p.ej. titiritero self-import)."""
    try:
        t = open(ap, errors="ignore").read()
        bn = os.path.basename(str(ap))
        base = bn.split(".ultimo_aprobado")[0] if ".ultimo_aprobado" in bn else os.path.splitext(bn)[0]
        if base.endswith(".py"):
            base = base[:-3]
        if base and re.search(r"from\s+" + re.escape(base) + r"\s+import", t):
            return True
        try:
            pa = next(x for x in (pr.get("pasos") or []) if x.get("estado") == "pendiente")
            pid = pa.get("id")
        except Exception:
            pid = 1
        blob = " ".join(_pistas_mentor(pr.get("slug"), pid) or []).lower()
        if any(k in blob for k in ("último aprobado", "ultimo aprobado", "empiece en blanco", "desde cero", "borrar")):
            if re.search(r"from\s+\w+\s+import", t) and base and base in t:
                return True
    except Exception:
        pass
    return False


def _restaurar_base(f, pr):
    try:
        _reconstruir_aprobado(f, pr)
        if not _base_rota(f): return
        shutil.copy(f, f + ".roto_" + time.strftime("%m%d%H%M"))
        ap = f + ".ultimo_aprobado"
        if os.path.exists(ap) and not _aprobado_contradice_pista(ap, pr):
            shutil.copy(ap, f); q = "la última versión aprobada"
        else:
            if os.path.exists(ap) and _aprobado_contradice_pista(ap, pr):
                try:
                    os.rename(ap, ap + ".descartado_pista_" + time.strftime("%Y%m%d%H%M"))
                except Exception:
                    pass
            open(f, "w").write("# Archivo nuevo: el anterior no compilaba. Empieza desde cero con funciones cortas.\n"); q = "una plantilla vacía (pista mentor / self-import)"
        open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Base rota en {os.path.basename(f)} (no compilaba o tenía texto recortado): la restauré desde {q}.\n")
    except Exception: pass



def _espera_mentor(pr):
    """Cambio 31/10 (OK del usuario): True si el último pedido de ayuda de Waix para un paso pendiente no tiene respuesta del mentor después."""
    try:
        pa = next(x for x in pr["pasos"] if x["estado"] == "pendiente"); k = f"{pr['slug']}_{pa['id']}"; ped = res = -1
        for i, l in enumerate(open(PIDE, encoding="utf-8")):
            try: d = json.loads(l)
            except Exception: continue
            if d.get("id") != k: continue
            if d.get("de") == "waix" and d.get("tipo") == "ayuda": ped = i
            elif d.get("de") == "mentor": res = i
        return ped > res
    except Exception: return False
def _dep_ok(pr):
    """Cambio 1/11: un proyecto con depende=slug no se adelanta hasta que ese proyecto tenga todos sus pasos ok."""
    d = pr.get("depende")
    if not d: return True
    try:
        ps = json.load(open(os.path.join(PDIR, d + ".json")))["pasos"]
        req = pr.get("depende_pasos")  # 09/11 (OK usuario): basta con esos pasos ok (p.ej. avatar_3d espera solo la voz de generador_medios)
        if req: ps = [x for x in ps if x.get("id") in req] or ps
        return all(x["estado"] == "ok" for x in ps)
    except Exception: return False
def _atascado(pr):
    """Cambio 02/11 (OK del usuario): misma firma >=3 veces y ya usó la última pista del mentor -> roto hasta la próxima pista.
    09/11: si hay autopista_activa (pista propia recién conseguida), no está atascado."""
    try:
        pa = next(x for x in pr["pasos"] if x["estado"] == "pendiente")
        if pa.get("autopista_activa"): return False
        if pa.get("firma_n", 0) < 3: return False
        k = f"{pr['slug']}_{pa['id']}"; n = 0
        for l in open(PIDE, encoding="utf-8"):
            try: d = json.loads(l)
            except Exception: continue
            if d.get("de") == "mentor" and d.get("id") == k: n += 1
        return n <= pa.get("nube_pistas", 0)
    except Exception: return False
def _alterno_si_espera(act):
    """Cambio 31/10 (OK del usuario): si todos los activos esperan al mentor, adelanto un proyecto en espera; con la respuesta, vuelve el principal.
    02/11: también si el activo está atascado (misma firma, sin pista nueva)."""
    if not act or not all(_espera_mentor(p) or _atascado(p) for p in act): return act
    alt = [p for p in listar() if p.get("estado") == "en_espera" and not _espera_mentor(p) and not _atascado(p) and _dep_ok(p) and any(x["estado"] == "pendiente" and time.time() >= x.get("pausa_hasta", 0) for x in p["pasos"])]
    return [min(alt, key=lambda p: (p.get("prioridad", 5), p.get("ult_t", 0)))] if alt else act
PAUSA_N = 3  # 16/11 OK FitoGF (Consejo 10:17): pausa a las 3 fallas iguales, antes 20. 15/11 OK FitoGF opt (+ matiz grok): misma firma ~20 → pausa + aviso mentor
PAUSA_FIRMA_ON = False  # 27/11 sintopes GROK (FitoGF 11:40): ya no pauso 7 días por fallos iguales; el aviso al mentor (firma_n>=3) y la rotación de estrategia siguen
PAUSA_REACT = 5  # 16/11 (con PAUSA_N=3) antes 10. 04/11 (OK usuario t648u): tras reactivarse por pista nueva, pausa a los 10 fallos iguales
def _n_mentor(slug, pid):
    k = f"{slug}_{pid}"; n = 0
    try:
        for l in open(PIDE, encoding="utf-8"):
            try: d = json.loads(l)
            except Exception: continue
            if d.get("de") == "mentor" and d.get("id") == k: n += 1
    except Exception: pass
    return n
TOPE_INTENTOS_PASO = 30  # 11/12 GROK (FitoGF «sé autónomo»): tope DEL PROGRAMA de fallos por paso; al llegar, el paso queda «pausado por intentos», pide pista y el turno rota a otro proyecto
def _ap_dir(f):
    d = os.path.join(os.path.dirname(f), "aprobados"); os.makedirs(d, exist_ok=True); return d
def _guardar_aprobado_carpeta(f, n):
    """11/12 GROK: copia de CADA paso aprobado en <proyecto>/aprobados/ (no la pisa un subpaso); .ultimo = último paso entero aprobado de ese archivo."""
    try:
        if not os.path.exists(f): return
        d = _ap_dir(f); b = os.path.basename(f)
        shutil.copy(f, os.path.join(d, f"{b}.paso{n}")); shutil.copy(f, os.path.join(d, f"{b}.ultimo"))
        open(os.path.join(d, "LOG.txt"), "a").write(f"{time.strftime('%d/%m %H:%M')} paso {n} aprobado: {b}\n")
    except Exception: pass
def _restaurar_aprobado_antes(f, pr, pa):
    """11/12 GROK: antes de cada intento, el archivo vuelve a la última versión APROBADA (si es distinta); lo que había queda en .antes_restaurar. No toca el avance de micro-pasos de este mismo paso."""
    try:
        ap = os.path.join(_ap_dir(f), os.path.basename(f) + ".ultimo")
        if not os.path.exists(ap) or not os.path.exists(f): return False
        if pa.get("micro_on") and pa.get("micro_hechas"): return False
        a = open(ap, errors="ignore").read(); c = open(f, errors="ignore").read()
        if a == c or not a.strip(): return False
        shutil.copy(f, f + ".antes_restaurar"); open(f, "w").write(a); _log_modo("restaura_aprobado"); return True
    except Exception: return False
def _pausar_por_intentos(pr, pa, det):
    """11/12 GROK: 30 fallos en el paso → «pausado por intentos»: guardo motivo, pido pista al mentor y el paso sale de la cola (rota a otro proyecto). Vuelve con pista nueva del mentor o autopista."""
    err = (_error_de(det) or str(det or ""))[:300]
    pa["pausa_por_intentos"] = _n_mentor(pr["slug"], pa["id"])
    pa["estado_pausa"] = "pausado por intentos"
    pa["pausa_motivo"] = f"{time.strftime('%d/%m %H:%M')}: {TOPE_INTENTOS_PASO} intentos fallidos; último error: {err[:200]}"
    pa["pausa_hasta"] = time.time() + 7 * 86400
    pa["fallos_ciclo"] = 0; pa["pausas_intentos_n"] = int(pa.get("pausas_intentos_n") or 0) + 1
    pr["saltar"] = True
    try: open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Pausado por intentos: {pr['slug']} paso {pa['id']} llegó a {TOPE_INTENTOS_PASO} fallos. Pido una pista (no la solución); paso a otro proyecto. Último error: {err[:140]}\n")
    except Exception: pass
    try: pa["firma_pedida"] = ""; pa["firma_n"] = max(int(pa.get("firma_n") or 0), 3); _pedir_mentor(pr, pa, err, TOPE_INTENTOS_PASO)
    except Exception: pass
def _quitar_pausas_tope():
    """27/11 sintopes GROK (FitoGF 11:40): levanta pausas AUTOMÁTICAS por topes (intentos/día, mismo error, firma).
    No toca pasos con «espera» (dependen del usuario), proyectos detenidos a mano ni estado pausado/archivado."""
    t = time.time()
    for p in listar():
        if p.get("detenido_manual") or p.get("solo_manual") or p.get("estado") in ("pausado", "archivado", "produccion"): continue
        cambio = False
        if p.pop("pausa_intentos_dia", None) is not None: p.pop("nota_pausa_intentos", None); cambio = True
        for x in p.get("pasos") or []:
            if x.get("estado") != "pendiente" or x.get("espera") or x.get("pausa_por_intentos") is not None: continue  # 11/12: «pausado por intentos» solo se levanta con pista nueva
            auto = x.get("pausa_intentos_dia") or x.get("pausa_firma_mentor") is not None or x.get("tope_ultimo")
            if auto and (x.get("pausa_hasta") or 0) > t:
                x["pausa_hasta"] = 0; cambio = True
            for k in ("pausa_intentos_dia", "autopista_bloqueada_por_tope_dia", "pausa_firma_mentor"):
                if x.pop(k, None) is not None: cambio = True
        if cambio: guardar(p)
def _reanudar_pausas():
    """03/11: un paso pausado por fallos iguales vuelve cuando llega una pista nueva del mentor."""
    try: _quitar_pausas_tope()  # 27/11 sintopes
    except Exception: pass
    for p in listar():
        for x in p["pasos"]:
            if x.get("pausa_por_intentos") is not None:  # 11/12 GROK
                if _n_mentor(p["slug"], x["id"]) > x["pausa_por_intentos"] or not (x.get("pausa_hasta") or 0) > time.time():
                    for _k in ("pausa_por_intentos", "estado_pausa"): x.pop(_k, None)
                    x["pausa_hasta"] = 0; x["fallos_ciclo"] = 0; x["racha"] = 0; x["firma_n"] = 0; x["reactivado"] = True; guardar(p)
            if x.get("pausa_firma_mentor") is not None and _n_mentor(p["slug"], x["id"]) > x["pausa_firma_mentor"]:
                x.pop("pausa_firma_mentor"); x["pausa_hasta"] = 0; x["firma_n"] = 0; x["racha"] = 0; x["reactivado"] = True; guardar(p)
_HB = os.path.dirname(os.path.abspath(__file__)); _HR = os.path.expanduser("~/waix/work/pensar_hormiga")
_HUSADAS = []  # 16/11 (OK FitoGF «Si al upgrade de la hormiga»): pistas propias usadas en este intento
def _cerr_ruta(): return os.path.join(_HR, "cerrados.json")
def _cerr_load():
    try:
        d = json.load(open(_cerr_ruta(), encoding="utf-8")); return d if isinstance(d, dict) else {}
    except Exception: return {}
def _cerr_clave(err, texto): return _firma(err) + " || " + (texto or "")[:120]
def _rastro_cerrado(err, texto, tope=2):
    """True si esta pista ya falló `tope` veces o más para este mismo error (camino cerrado: «por aquí no»)."""
    return int((_cerr_load().get(_cerr_clave(err, texto)) or {}).get("fallos", 0)) >= tope
def _rastro_resultado(ok):
    """Al terminar el intento: si falló, marca las pistas usadas como camino que no sirvió; si sirvió, las vuelve a abrir."""
    global _HUSADAS
    try:
        if not _HUSADAS: return
        d = _cerr_load(); hoy = time.strftime("%Y-%m-%d %H:%M")
        for err, texto in _HUSADAS[-10:]:
            k = _cerr_clave(err, texto)
            if ok: d.pop(k, None)
            else:
                e = d.get(k) or {"fallos": 0}; e["fallos"] = int(e.get("fallos", 0)) + 1; e["ultimo"] = hoy; e["pista"] = (texto or "")[:200]; d[k] = e
        if len(d) > 500: d = dict(sorted(d.items(), key=lambda kv: kv[1].get("ultimo", ""))[-500:])
        tmp = _cerr_ruta() + ".tmp"; json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, _cerr_ruta())
    except Exception: pass
    finally: _HUSADAS = []
def _hormiga(err, lang=None):
    """16/11: envoltura con caminos cerrados. Si la pista ya falló 2+ veces con este error, no la repite y avisa que cambie de camino."""
    tx, fu = _hormiga0(err, lang)
    if not tx: return tx, fu
    if _rastro_cerrado(err, tx):
        return ("This lookup already FAILED at least twice for this same error (closed path). Do NOT follow it again: change the approach, "
                "or do only your part and ask the mentor."), "rastro:cerrado"
    try: _HUSADAS.append((err or "", tx)); del _HUSADAS[:-20]
    except Exception: pass
    return tx, fu
def _hormiga_exacto(err, errs):
    """27/11 autonomia GROK: entrada de errores cuyo patrón (largo, específico) encaja con la línea completa del error; gana la más larga."""
    try:
        L = json.load(open(errs, encoding="utf-8"))
        ln = [l for l in (err or "").strip().splitlines() if l.strip()]
        ln = ln[-1][:300] if ln else ""
        if not ln: return ""
        best = None
        for e in L if isinstance(L, list) else []:
            p = e.get("pattern", "") if isinstance(e, dict) else ""
            if len(p) < 25 or not e.get("fix"): continue
            try:
                if re.search(p, ln, re.I) and (best is None or len(p) > len(best.get("pattern", ""))): best = e
            except re.error: pass
        return ((best.get("cause", "") + " " + best.get("fix", "")).strip()) if best else ""
    except Exception: return ""
def _hormiga0(err, lang=None):
    """03/11 (OK usuario): consulta propia tipo hormiga con rastro. diclang 03/11: primero diccionario/errores del lenguaje, luego los generales. '' si nada ayuda."""
    try:
        try:  # 27/11 autonomia GROK: coincidencia exacta con la línea del error antes que palabras sueltas
            import consulta as _CQ0
            for _e0 in [_CQ0.ruta_err(lang), os.path.join(_HB, "errores.json")]:
                _t0 = _hormiga_exacto(err, _e0)
                if _t0: return _t0[:300], "errores" + ("" if _e0.endswith("/errores.json") else ":" + os.path.basename(_e0)[8:-5])
        except Exception: pass
        import hormiga as _HM
        try:
            import consulta as _CQ; _pares = [(_CQ.ruta_dic(lang), _CQ.ruta_err(lang))]
        except Exception: _pares = []
        _gen = (os.path.join(_HB, "diccionario.json"), os.path.join(_HB, "errores.json"))
        _pares = [p for p in _pares if p != _gen] + [_gen]
        for _d, _e in _pares:
            r = _HM.pensar(err or "", _d, _e, os.path.join(_HR, "rastro.json"))
            if not r.get("texto") and (err or "").strip():  # las claves no alcanzan: pruebo la última línea del error y la dejo en el rastro
                k = _HM.claves(err); tipo = k[0] if k else "desconocido"; ln = err.strip().splitlines()[-1][:160]
                tx, fu = _HM.buscar([ln], _d, _e)
                if tx and _HM.relevante(err, tx, fu, _d, _e): _HM.anotar(tipo, [ln], fu, os.path.join(_HR, "rastro.json")); r = {"texto": tx, "fuente": fu}
            if r.get("texto"): return (r.get("texto") or "")[:300], (r.get("fuente") or "") + ("" if (_d, _e) == _gen else ":" + os.path.basename(_e)[8:-5])
        return "", ""
    except Exception: return "", ""
def _sintetico(out, esperado):
    """03/11 (OK usuario): error sintético para una salida distinta sin texto de error, con un tipo por clase de diferencia."""
    o = (out or "").strip(); e = (esperado or "").strip()
    if not o: k = "OutputMissingError"
    elif o.lower() == e.lower(): k = "OutputCaseError"
    elif o.split() == e.split(): k = "OutputSpaceError"
    elif e and e in o: k = "OutputExtraError"
    else: k = "OutputDiffError"
    return f"{k}: output mismatch, expected {e[:40]!r} got {o[:40]!r}"
def _hlog(origen, usado, ok, extra=""):
    try: open(os.path.join(_HR, "uso.log"), "a").write(f"{time.strftime('%d/%m %H:%M:%S')} origen={origen} hormiga={'si' if usado else 'no'} ok={ok} {extra}\n")
    except Exception: pass


# ---------- autopista 09/11 (OK usuario 20:42): pista propia si pausa/atascado; mentor manda si hay tip nuevo ----------
AUTOPISTA_LOG = H("~/waix/work/autopista.jsonl")
AUTOPISTA_MAX_DIA = 2  # 11/12 GROK (regla FitoGF 09/11: máx 2 por proyecto y día; hace falta para que un paso «pausado por intentos» consiga su propia pista sin bucle). 27/11 era 0
def _autopista_hoy(slug):
    hoy = time.strftime("%Y-%m-%d"); n = 0
    try:
        for l in open(AUTOPISTA_LOG, encoding="utf-8"):
            try: d = json.loads(l)
            except Exception: continue
            if d.get("slug") == slug and str(d.get("ts", "")).startswith(hoy): n += 1
    except FileNotFoundError: pass
    return n
def _autopista_registrar(rec):
    try:
        open(AUTOPISTA_LOG, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception: pass
    try:
        open(PM, "a", encoding="utf-8").write(
            f"\n- [{time.strftime('%d/%m %H:%M')}] Autopista {rec.get('slug')} paso {rec.get('paso')}: "
            f"fuente={rec.get('fuente')} resultado={rec.get('resultado')} {str(rec.get('pista') or rec.get('det') or '')[:160]}\n")
    except Exception: pass
def _pistas_probadas(pr, pa):
    L = list(pa.get("pistas") or [])
    try: L += _pistas_mentor(pr["slug"], pa["id"])
    except Exception: pass
    if pa.get("autopista_ultima"): L.append(pa["autopista_ultima"])
    return [x for x in L if x]
def _pista_util(texto, err):
    t = re.sub(r"\s+", " ", (texto or "")).strip()
    if len(t) < 40: return False
    return _relevante(t, err or t)
def _resumir_pista(texto, err, fuente):
    t = re.sub(r"\s+", " ", (texto or "")).strip()
    # primera frase útil o recorte
    # 26/11 GROK: cortar solo en fin de frase real (punto + espacio); antes «calificar.py» quedaba «calificar.»
    _m = re.search(r"[.!?](?=\s|$)", t[:220])
    if _m: t = t[:_m.end()]
    return t[:220]
def _guardar_dic_autopista(err, pista, fuente, lang):
    """Título/causa/pista en errores_<lang>.json + candidato LoRA (enrutador.aprender)."""
    try:
        import sys; sys.path.insert(0, H("~/waix/modulos")); import enrutador as _E
        ult = [l for l in (err or "").strip().splitlines() if l.strip()][-1] if (err or "").strip() else (err or "error")
        _m = re.search(r"(\w*(?:Error|error|ERROR)\b.*)", ult); titulo = (_m.group(1) if _m else ult)[:80]
        causa = ult[:160]
        tip = (pista or "")[:160] + f" [fuente: {fuente}]"
        return bool(_E.aprender(titulo, causa, tip, lang))
    except Exception:
        return False
def intentar_autopista(pr, cancelar=lambda: False):
    """Si el proyecto está pausado o atascado: 1) búsqueda gratis (DDG/Wiki) con error+lenguaje;
    2) si no alcanza, UNA consulta a la nube con pistas ya probadas. Máx 2/proyecto/día; cuenta en cupo 500.
    Mentor tiene prioridad (_pista_nueva). Reactiva el paso. No crea ok_implementar."""
    try:
        pa = next(x for x in pr["pasos"] if x["estado"] == "pendiente")
    except Exception:
        return dict(ok=False, det="sin paso pendiente")
    slug, pid = pr["slug"], pa["id"]
    def _yo(msg, tipo="piensa"):
        try:
            if _MONO: _MONO.decir(msg, tipo=tipo, slug=slug, paso=pid)
        except Exception:
            pass
    _yo(f"Proyecto {slug} paso {pid}: voy a verificar/editar el archivo y correr el check.", "situacion")
    _yo(f"Objetivo del paso: {str(pa.get('tarea') or '')[:220]}", "enunciado")
    _yo(f"Archivo: {pa.get('archivo') or '—'}. Motor: proyectos.py + modelo. Check: {str((pa.get('check') or {}).get('tipo') or '—')}.", "herramienta")
    _yo("Orden lógico: 1) leer archivo actual 2) correr check 3) si falla, pedir código/parche 4) re-chequear.", "plan")
    # 24/11 FitoGF: que Waix escriba con sus palabras de qué trata el paso (una vez por paso, en caché)
    _resw = ""
    try:
        _rp = os.path.expanduser("~/waix/www/resumenes_waix.json"); _rk = f"{slug}:{pid}"
        _rc = json.load(open(_rp, encoding="utf-8")) if os.path.exists(_rp) else {}
        _resw = str(_rc.get(_rk) or "")
        if _resw == "-": _resw = ""  # ya lo intentó y no salió claro
        elif not _resw:
            _rc[_rk] = "-"
            _rm = [{"role": "system", "content": "Eres Waix. Explica en UNA frase corta y sencilla en español, con tus propias palabras, qué vas a lograr en este paso. Sin código, sin nombres de archivos ni de funciones."},
                   {"role": "user", "content": str(pa.get("tarea") or pa.get("titulo") or "")[:600]}]
            _rt, _ = L.chat(_rm, maxt=60, to=60)
            _rt = re.sub(r"\s+", " ", str(_rt or "")).strip().strip('"')
            _rt = (re.split(r"(?<=[.!?])\s", _rt)[0] if _rt else "")[:180]
            if 15 <= len(_rt) and "`" not in _rt and not re.search(r"\w+_\w+|\w+\(", _rt):
                _resw = _rt; _rc[_rk] = _resw
            open(_rp, "w", encoding="utf-8").write(json.dumps(_rc, ensure_ascii=False, indent=0))
        if _resw: _yo("Con mis palabras: " + _resw, "piensa")
    except Exception:
        pass


    # 20/11 FitoGF: monólogo personaje (sin importar reposo: evita circular + Errno 13)
    try:
        _aj = os.path.expanduser("~/.waix/ahora.json")
        _pens = [
            f"Proyecto {slug}: paso {pid}.",
            (f"Lo que quiero lograr: {_resw}" if _resw else f"Intención: {str(pa.get('tarea') or pa.get('titulo') or '')[:200]}"),
            "Escribo o verifico el archivo y corro el check.",
        ]
        _cur = {}
        if os.path.exists(_aj):
            try: _cur = json.load(open(_aj, encoding="utf-8")) or {}
            except Exception: _cur = {}
        _cur.update({
            "activo": True, "t": time.time(), "slug": slug, "origen": "tarea",
            "titulo": pr.get("nombre") or slug,
            "paso": f"paso {pid}: {pa.get('titulo') or pa.get('archivo') or ''}…",
            "enunciado": str(pa.get("tarea") or "")[:300],
            "pensamiento": _pens, "analisis": _pens[:],
            "herramientas": ["proyectos.py"] + ([pa.get("archivo")] if pa.get("archivo") else []),
        })
        open(_aj, "w", encoding="utf-8").write(json.dumps(_cur, ensure_ascii=False))
    except Exception:
        pass

    try:  # 16/11 OK FitoGF: no levantar la pausa de 50 intentos/día con autopista
        import pausa_intentos_dia as _PID
        if _PID.activa(pr, pa):
            return dict(ok=False, det="pausa por 20 intentos en el día; reanuda mañana")
    except Exception:
        pass
    # Mentor primero
    if _pista_nueva(pr, pa):
        try:
            pa.pop("pausa_firma_mentor", None); pa["pausa_hasta"] = 0; pa["firma_n"] = 0; pa["racha"] = 0; pa["reactivado"] = True
            pa.pop("pausa_por_intentos", None); pa.pop("estado_pausa", None); pa["fallos_ciclo"] = 0  # 11/12
            guardar(pr)
        except Exception: pass
        _autopista_registrar({"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "slug": slug, "paso": pid,
                              "fuente": "mentor", "resultado": "reactivado_por_pista_mentor", "pista": ""})
        return dict(ok=True, fuente="mentor", det="pista nueva del mentor; reactivado")
    bloqueo = _motivo_bloqueo(pr)
    at = False
    try: at = _atascado(pr)
    except Exception: pass
    pausado = bool(bloqueo and str(bloqueo).startswith("pausa_hasta"))
    if not (pausado or at or bloqueo == "atascado_espera_pista"):
        return dict(ok=False, det="no está pausado ni atascado")
    if AUTOPISTA_MAX_DIA and _autopista_hoy(slug) >= AUTOPISTA_MAX_DIA:
        _autopista_registrar({"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "slug": slug, "paso": pid,
                              "fuente": "", "resultado": "tope_2_por_dia", "det": "máximo 2 autopistas/día"})
        return dict(ok=False, det="tope 2 autopistas/día para este proyecto")
    if cancelar(): return dict(ok=False, det="cancelado")
    err = _error_de(pa.get("ult") or "") or str(pa.get("ult") or pa.get("tarea") or "")[:160]
    lang = (pa.get("fmt") or "python").split()[0].lower()
    if lang in ("js",): lang = "javascript"
    pista = ""; fuente = ""; cupo_antes = 0
    try:
        d = json.load(open(NUBE_F)); cupo_antes = d.get("n", 0) if d.get("dia") == time.strftime("%Y-%m-%d") else 0
    except Exception: cupo_antes = 0
    # 1) gratis
    web, src = "", ""
    try:
        web, src = _buscar_error0(err, lang)
    except Exception as ex:
        web, src = "", str(ex)[:40]
    if web and _pista_util(web, err):
        pista = _resumir_pista(web, err, src); fuente = f"autopista {src}"
        if _nube_disponible(): _nube_usar()  # cuenta contra cupo 500 (pedido 20:42)
    # 2) una nube si no alcanza
    if not pista:
        if not _nube_disponible():
            _autopista_registrar({"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "slug": slug, "paso": pid,
                                  "fuente": src or "gratis", "resultado": "sin_pista_cupo_agotado",
                                  "det": f"gratis={src or 'vacio'}; cupo proyectos agotado"})
            return dict(ok=False, det="sin pista útil y cupo de nube agotado")
        probadas = _pistas_probadas(pr, pa)[-6:]
        sys_m = ("Eres un mentor técnico breve. Da UNA pista distinta en español neutro (sin voseo), "
                 "máximo 3 frases, enfoque nuevo. No repitas las pistas ya probadas. Sin código largo.")
        user_m = (f"Lenguaje: {lang}\nProyecto: {slug} paso {pid}\nError exacto:\n{err}\n\n"
                  f"Pistas ya probadas (NO repetir):\n- " + ("\n- ".join(probadas) if probadas else "(ninguna)") +
                  "\n\nDame un enfoque distinto para destrabar.")
        rn = _nube_chat([{"role": "system", "content": sys_m}, {"role": "user", "content": user_m}])
        if rn and rn[0]:
            pista = _resumir_pista(rn[0], err, "nube"); fuente = f"autopista nube"
            if rn[1]: fuente += f" ({rn[1]})"
        else:
            _autopista_registrar({"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "slug": slug, "paso": pid,
                                  "fuente": src or "gratis", "resultado": "sin_pista",
                                  "det": f"gratis={bool(web)} nube=fallo"})
            return dict(ok=False, det="no conseguí pista útil (gratis ni nube)")
    # guardar diccionario + LoRA
    _guardar_dic_autopista(err, pista, fuente, lang)
    # reactivar
    pa["autopista_pista"] = pista
    pa["autopista_ultima"] = pista
    pa["autopista_activa"] = True
    pa["autopista_fuente"] = fuente
    pa.pop("pausa_firma_mentor", None)
    pa.pop("pausa_por_intentos", None); pa.pop("estado_pausa", None); pa["fallos_ciclo"] = 0  # 11/12 GROK: la pista propia reabre el paso con otro ciclo de intentos
    pa["pausa_hasta"] = 0
    pa["firma_n"] = 0
    pa["racha"] = 0
    pa["reactivado"] = True
    if pr.get("estado") == "en_espera":
        pr["estado"] = "activo"
    guardar(pr)
    try:
        d = json.load(open(NUBE_F)); cupo_despues = d.get("n", 0) if d.get("dia") == time.strftime("%Y-%m-%d") else 0
    except Exception: cupo_despues = cupo_antes
    _autopista_registrar({"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "slug": slug, "paso": pid,
                          "fuente": fuente, "resultado": "ok", "pista": pista,
                          "cupo_n": cupo_despues, "cupo_delta": cupo_despues - cupo_antes})
    return dict(ok=True, fuente=fuente, pista=pista, det=f"reactivado; cupo {cupo_antes}→{cupo_despues}")

def candidatos_autopista():
    """Proyectos pausados o atascados que podrían pedir autopista."""
    out = []
    for p in listar():
        if p.get("estado") not in ("activo", "en_espera"): continue
        try: pa = next(x for x in p["pasos"] if x["estado"] == "pendiente")
        except Exception: continue
        if pa.get("autopista_activa"): continue
        try:
            import pausa_intentos_dia as _PID
            if _PID.activa(p, pa):
                continue
        except Exception:
            pass
        m = _motivo_bloqueo(p)
        at = False
        try: at = _atascado(p)
        except Exception: pass
        if (m and str(m).startswith("pausa_hasta")) or at or m == "atascado_espera_pista":
            out.append(p)
    return out

def desbloquear_autopistas(max_proy=3, cancelar=lambda: False):
    """Intenta autopista en hasta max_proy candidatos (prioridad baja = primero)."""
    cands = candidatos_autopista()
    cands = sorted(cands, key=lambda x: (x.get("prioridad", 5), x.get("ult_t", 0)))
    hechos = []
    for p in cands:
        if len(hechos) >= max_proy: break
        if cancelar(): break
        if AUTOPISTA_MAX_DIA and _autopista_hoy(p["slug"]) >= AUTOPISTA_MAX_DIA: continue
        r = intentar_autopista(p, cancelar)
        if r.get("ok"): hechos.append((p["slug"], r))
    return hechos

def siguiente_pendiente():
    """Si no hay elegibles: el siguiente con pasos pendientes (pendiente JSON o propuesto con trabajo)."""
    cands = []
    for p in listar():
        if p.get("estado") not in ("pendiente", "propuesto", "en_espera", "activo"): continue
        if not any(x.get("estado") == "pendiente" for x in (p.get("pasos") or [])): continue
        # no tomar los que siguen bloqueados sin autopista
        m = _motivo_bloqueo(p)
        try:
            import pausa_intentos_dia as _PID
            if _PID.activa(p):
                continue
        except Exception:
            pass
        if m and str(m).startswith("pausa_hasta") and not any(x.get("autopista_activa") for x in p["pasos"]):
            continue
        if p.get("estado") == "en_espera" and (_atascado(p) or _espera_mentor(p)) and not any(x.get("autopista_activa") for x in p["pasos"]):
            continue
        cands.append(p)
    if not cands: return None
    return min(cands, key=lambda x: (x.get("prioridad", 5), x.get("ult_t", 0)))

def estado_humano(pr):
    """Fuente única de estado visible (JSON del proyecto). Misma regla que el chat."""
    e = pr.get("estado", "")
    if e == "produccion": return "completado"
    if e in ("archivado", "pausado"): return "pausado"
    if e == "propuesto" and pr.get("pasos") and all(x.get("estado") == "ok" for x in pr["pasos"]): return "completado" if not _destinos(pr) else "por_revisar"  # 09/11
    if e in ("propuesto", "pendiente"): return "pendiente"
    if e in ("activo", "en_espera"): return "en_progreso"
    return "pendiente"

def _paso_trabajable(q, t=None):
    t = time.time() if t is None else t
    return q.get("estado") == "pendiente" and not q.get("espera") and t >= (q.get("pausa_hasta") or 0)

def _motivo_bloqueo(pr, t=None):
    """None si se puede trabajar ahora; si no, motivo corto en español."""
    if bool(pr.get("detenido_manual") or pr.get("solo_manual")):
        return "detenido_manual"
    t = time.time() if t is None else t
    est = pr.get("estado")
    if est in ("produccion", "archivado", "pausado"):
        return "ya_" + (est if est != "produccion" else "completado")
    if est == "propuesto":
        return "propuesto_sin_activar"
    pasos = pr.get("pasos") or []
    pend = [q for q in pasos if q.get("estado") == "pendiente"]
    if not pend:
        return "sin_paso_pendiente"
    q = pend[0]
    try:  # 18/11: elegibles alineado con intento() (pausa tope día aunque pausa_hasta=0)
        import pausa_intentos_dia as _PID
        if _PID.activa(pr, q, t):
            hasta = q.get("pausa_hasta") or _PID.proxima_medianoche(t)
            return "pausa_hasta " + time.strftime("%d/%m %H:%M", time.localtime(hasta))
    except Exception:
        pass
    ph = q.get("pausa_hasta") or 0
    if t < ph:
        return "pausa_hasta " + time.strftime("%d/%m %H:%M", time.localtime(ph))
    if q.get("espera"):
        return "espera_programada"
    if est == "en_espera":
        if not _dep_ok(pr):
            return "espera_dependencia"
        if _espera_mentor(pr):
            return "espera_respuesta_mentor"
        if _atascado(pr):
            return "atascado_espera_pista"
    return None


def _asegurar_campos_paso(pa):
    """18/11 cursor-waix-1: pasos creados a mano sin racha/intentos no deben tumbar reposo."""
    if not isinstance(pa, dict):
        return pa
    pa.setdefault("estado", "pendiente")
    pa.setdefault("racha", 0)
    pa.setdefault("pistas_dadas", 0)
    pa.setdefault("intentos", 0)
    pa.setdefault("pistas", [])
    return pa



def _mem_avail_mb():
    try:
        return int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read()).group(1)) // 1024
    except Exception:
        return 0


def _bateria_ok_rescate():
    """True si se puede despausar proyectos reales (enchufado o batería holgada)."""
    try:
        import json as _json
        b = _json.loads(__import__("subprocess").check_output(["termux-battery-status"], text=True, timeout=8) or "{}")
        pct = int(b.get("percentage") or 0)
        plug = str(b.get("plugged") or "").startswith("PLUGGED") or b.get("status") in ("CHARGING", "FULL")
        return plug or pct >= 40
    except Exception:
        return True  # no bloquear si no hay lectura


def tipo_actividad(pr):
    """27/11 autonomia GROK (OK FitoGF 08:38): tipo guardado en el proyecto ("tarea"|"entrenamiento"); si falta, por el nombre."""
    t = (pr or {}).get("tipo")
    if t in ("tarea", "entrenamiento"): return t
    s = str((pr or {}).get("slug") or "")
    return "entrenamiento" if s.startswith(("practica_", "maestria", "practica_bloques")) else "tarea"
def _es_practica(slug):
    s = str(slug or "")
    try:  # 27/11 autonomia GROK: manda el campo tipo del JSON
        _p = os.path.join(PDIR, s + ".json")
        if s and os.path.exists(_p):
            _t = (json.load(open(_p, encoding="utf-8")) or {}).get("tipo")
            if _t in ("tarea", "entrenamiento"): return _t == "entrenamiento"
    except Exception: pass
    return s.startswith("practica_") or s.startswith("practica_emergencia_")


def _candidato_rescate_intentos(pr, t=None):
    """Proyecto real pausado solo por tope de intentos/día (no por pista de mentor / pausa larga)."""
    t = time.time() if t is None else t
    if _es_practica(pr.get("slug")):
        return False
    if pr.get("estado") not in ("activo", "en_espera", "pendiente"):
        return False
    try:
        import pausa_intentos_dia as _PID
    except Exception:
        return False
    pend = [q for q in (pr.get("pasos") or []) if q.get("estado") == "pendiente"]
    if not pend:
        return False
    q = pend[0]
    if not _PID.activa(pr, q, t):
        return False
    mid = _PID.proxima_medianoche(t)
    if q.get("pausa_firma_mentor") is not None:
        return False
    hasta = q.get("pausa_hasta") or 0
    # solo medianoche del tope día (±1h) o ya en 0 con flag del día; no levantar pausas largas
    if hasta and hasta > mid + 3600:
        return False
    # no rescatar hoy proyectos que ya quemaron el doble del tope (p.ej. titiritero)
    try:
        if _PID.cuenta(pr.get("slug"), t) > int(_PID.INTENTOS_DIA_MAX) * 2:
            return False
    except Exception:
        pass
    return True


def _levantar_pausa_intentos(pr, cupo_extra=10, motivo=""):
    """Quita pausa por tope día y deja cupo_extra intentos más hoy. No toca pausas de mentor."""
    import pausa_intentos_dia as _PID
    dia = _PID.hoy_local()
    mid = _PID.proxima_medianoche()
    if pr.get("pausa_intentos_dia") == dia:
        pr.pop("pausa_intentos_dia", None)
        pr.pop("nota_pausa_intentos", None)
    # no borrar aviso_tope_intentos_dia: evita spam «Pausé hasta mañana» si vuelve a topar hoy
    pr["rescate_intentos_dia"] = dia
    pr["nota_rescate_intentos"] = (
        time.strftime("%Y-%m-%dT%H:%M-03:00", time.localtime())
        + " cursor-waix-1: " + (motivo or "rescate: cola solo con prácticas / sin elegibles reales")
    )
    for pa in pr.get("pasos") or []:
        if pa.get("pausa_intentos_dia") != dia:
            continue
        if pa.get("pausa_firma_mentor") is not None:
            continue
        hasta = pa.get("pausa_hasta") or 0
        if hasta and hasta > mid + 3600:
            continue
        pa["pausa_hasta"] = 0
        pa.pop("pausa_intentos_dia", None)
        pa.pop("autopista_bloqueada_por_tope_dia", None)
    try:
        d = _PID._cargar()
        dia_map = d.get(dia) if isinstance(d.get(dia), dict) else {}
        dia_map[pr["slug"]] = max(0, int(_PID.INTENTOS_DIA_MAX) - int(cupo_extra))
        d[dia] = dia_map
        _PID._guardar(d)
    except Exception:
        pass
    guardar(pr)
    return pr["slug"]


def _asegurar_cola_si_vacia(t=None):
    """18/11 FitoGF: no quedarse sin avance real si hay pendientes pausados.
    1) Despausar proyectos reales (prioridad baja = primero) con cupo corto, cuidando RAM/batería.
    2) Solo si no se pudo, crear hasta 3 prácticas locales de respaldo."""
    t = time.time() if t is None else t
    fam = [p for p in listar() if p.get("estado") in ("activo", "en_espera", "pendiente")]
    if not fam:
        return []

    reales_el = [
        p for p in fam
        if (not _es_practica(p.get("slug")))
        and (not _motivo_bloqueo(p, t))
        and any(_paso_trabajable(q, t) for q in (p.get("pasos") or []))
    ]
    if reales_el:
        return []  # ya hay proyecto real elegible

    hechos = []
    if _bateria_ok_rescate():
        ram = _mem_avail_mb()
        # RAM justa (~1GB): 1 proyecto; más holgada + enchufe mental: hasta 2
        max_n = 1 if ram < 1800 else 2
        import pausa_intentos_dia as _PID
        dia = _PID.hoy_local(t)
        cands = [p for p in fam if _candidato_rescate_intentos(p, t) and p.get("rescate_intentos_dia") != dia]
        cands = sorted(cands, key=lambda p: (p.get("prioridad", 5), p.get("ult_t", 0)))
        for p in cands[:max_n]:
            try:
                slug = _levantar_pausa_intentos(
                    p,
                    cupo_extra=10,
                    motivo=f"FitoGF 20:19: proyectos > prácticas; RAM≈{ram}MB; cupo +10 hoy",
                )
                hechos.append(slug)
            except Exception:
                pass
        if hechos:
            return hechos

    # Respaldo: prácticas solo si sigue sin reales despausables
    fam = [p for p in listar() if p.get("estado") in ("activo", "en_espera", "pendiente")]
    if any(
        (not _es_practica(p.get("slug")))
        and (not _motivo_bloqueo(p, t))
        and any(_paso_trabajable(q, t) for q in (p.get("pasos") or []))
        for p in fam
    ):
        return hechos

    if not any(_motivo_bloqueo(p, t) for p in fam):
        return hechos

    pend_em = [
        p for p in fam
        if str(p.get("slug") or "").startswith("practica_emergencia_")
        and any(q.get("estado") == "pendiente" for q in (p.get("pasos") or []))
    ]
    if len(pend_em) >= 3:
        return hechos

    plantillas = [
        (
            "practica_emergencia_py_max",
            "Práctica (python): máximo de una lista",
            "Escribe maximo.py con una función maximo(nums) que devuelva el mayor número de la lista. Si está vacía, devuelve None.",
            "maximo.py",
            "python",
            "import importlib.util\nspec=importlib.util.spec_from_file_location('maximo','maximo.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\nok=m.maximo([1,9,3])==9 and m.maximo([-2,-8])==-2 and m.maximo([]) is None\nprint('OK' if ok else 'FALLA')\n",
        ),
        (
            "practica_emergencia_js_reverso",
            "Práctica (javascript): invertir una palabra",
            "Escribe reverso.js que, con node, imprima aloh (salida exacta: aloh) a partir de hola.",
            "reverso.js",
            "javascript",
            "import subprocess\nr=subprocess.run(['node','reverso.js'],capture_output=True,text=True,timeout=10)\nok=r.stdout.strip()=='aloh'\nprint('OK' if ok else 'FALLA '+repr(r.stdout.strip()))\n",
        ),
        (
            "practica_emergencia_bash_lineas",
            "Práctica (bash): contar líneas de un archivo",
            "Escribe contar.sh que imprima el número de líneas de datos.txt. Creá datos.txt con 3 líneas si hace falta. Salida exacta: 3",
            "contar.sh",
            "bash",
            "import subprocess, pathlib\npathlib.Path('datos.txt').write_text('a'+chr(10)+'b'+chr(10)+'c'+chr(10))\nr=subprocess.run(['bash','contar.sh'],capture_output=True,text=True,timeout=10)\nok=r.stdout.strip()=='3'\nprint('OK' if ok else 'FALLA '+repr(r.stdout.strip()))\n",
        ),
    ]
    nota = (
        time.strftime("%Y-%m-%dT%H:%M-03:00", time.localtime(t))
        + " cursor-waix-1: práctica respaldo — sin reales despausables."
    )
    for slug, nombre, tarea, archivo, fmt, prueba in plantillas:
        if len(hechos) + len(pend_em) >= 3:
            break
        # 21/11 FitoGF: no clonar practica_emergencia_* con timestamp (spam de la misma práctica)
        fam = [
            p for p in listar()
            if str(p.get("slug") or "") == slug
            or str(p.get("slug") or "").startswith(slug + "_")
        ]
        if any(
            (p.get("estado") == "activo")
            and any(q.get("estado") == "pendiente" for q in (p.get("pasos") or []))
            for p in fam
        ):
            continue
        # si la familia ya tiene alguna en produccion/aprobado, no regenerar otra copia
        if any((p.get("estado") or "") in ("produccion", "aprobado") for p in fam):
            continue
        path = os.path.join(PDIR, slug + ".json")
        if os.path.exists(path):
            try:
                old = json.load(open(path, encoding="utf-8"))
            except Exception:
                continue
            if old.get("estado") == "activo" and any(
                q.get("estado") == "pendiente" for q in (old.get("pasos") or [])
            ):
                continue
            # no más slug_YYYYMMDDHHMM
            continue
        pr = {
            "slug": slug,
            "nombre": nombre,
            "prioridad": 8.5,
            "urgente": False,
            "pedido": "Respaldo local si no hay proyectos reales despausables.",
            "creado": t,
            "estado": "activo",
            "copiar": [],
            "destino": [],
            "saltar": False,
            "nota_mentor": nota,
            "pasos": [
                {
                    "id": 1,
                    "tarea": tarea,
                    "archivo": archivo,
                    "fmt": fmt,
                    "check": {"tipo": "py_func", "prueba": prueba, "esperado": "OK"},
                    "contexto": "Práctica del mentor. Solo este directorio. No uses red ni borres archivos.",
                    "estado": "pendiente",
                }
            ],
        }
        try:
            crear(pr)
            hechos.append(slug)
        except Exception:
            pass
    return hechos



def _forzar_slug_usuario():
    """Slug forzado por ▶️ en control_actividades.json (válido ~2h)."""
    try:
        p = os.path.expanduser("~/.waix/control_actividades.json")
        if not os.path.exists(p):
            return ""
        with open(p, encoding="utf-8") as _f:
            c = json.load(_f) or {}
        if c.get("solo_manual"):
            return ""
        slug = str(c.get("forzar_slug") or "").strip()
        if not slug:
            return ""
        t0 = float(c.get("t") or 0)
        if t0 and (time.time() - t0) > 7200:
            return ""
        return slug
    except Exception:
        return ""

def elegibles(t=None):
    """Proyectos con paso listo: activo, pendiente JSON, o en_espera no atascado/mentor/dep.
    Respeta pausas (p.ej. BioGuilds hasta nueva pista). No crea ok_implementar.
    20/11: forzar_slug de ▶️ anula pausas del día (no anula detenido_manual)."""
    try: _reanudar_pausas()
    except Exception: pass
    t = time.time() if t is None else t
    forz = _forzar_slug_usuario()
    def _ok(p):
        if p.get("estado") not in ("activo", "en_espera", "pendiente"):
            return False
        if p.get("detenido_manual"):
            return False
        mot = _motivo_bloqueo(p, t)
        if mot:
            if forz and p.get("slug") == forz and mot != "detenido_manual" and not str(mot).startswith("ya_"):
                # ▶️: ignorar pausa_hasta / pausa_intentos para ese slug
                pass
            else:
                return False
        # si forzado, considerar trabajable aunque pausa_hasta futuro
        if forz and p.get("slug") == forz:
            pend = [q for q in (p.get("pasos") or []) if q.get("estado") == "pendiente"]
            return bool(pend)
        return any(_paso_trabajable(q, t) for q in (p.get("pasos") or []))
    out = []
    for p in listar():
        if _ok(p):
            out.append(p)
    solo_pract = bool(out) and all(_es_practica(p.get("slug")) for p in out)
    if (not out) or solo_pract:
        try:
            _asegurar_cola_si_vacia(t)
        except Exception:
            pass
        out = []
        for p in listar():
            if _ok(p):
                out.append(p)
    # Habilidad cola_cerca_terminar (FitoGF 29/11): primero los más avanzados (ok/total).
    def _fraccion_cola(pasos):
        if not pasos:
            return 0.0
        return sum(1 for q in pasos if q.get("estado") == "ok") / float(len(pasos))
    def _pend_cola(pasos):
        return sum(1 for q in pasos if q.get("estado") == "pendiente")
    # 04/12 grok-bot: prioridades FitoGF 29/11 (Avatar+Garganta, Bioguilds, clonaciones de apps) van primero
    _PRIO_FITO = ("avatar", "garganta", "bioguild", "titiritero", "clon")
    def _es_prio_fito(p):
        sl = (p.get("slug") or "").lower()
        return 0 if any(k in sl for k in _PRIO_FITO) else 1
    def _racha_act(pasos):
        q = next((q for q in pasos if q.get("estado") != "ok"), None) or {}
        return int(q.get("racha") or 0)
    def _clave_cerca(p):
        pasos = p.get("pasos") or []
        # 06/12 GROK (FitoGF 07:24 «no avanza en ningún otro proyecto»): un paso atascado (racha >= 30) ya no acapara la cola;
        # va después de los que avanzan y, entre atascados, por turno (el que lleva más tiempo sin intento primero).
        # 06/12 08:55 GROK (FitoGF 08:49 «no respeta el número de prioridad»): manda el número de la app (MÁS alto = primero, igual que ▲/▼);
        # las prácticas automáticas (practica_*) van al final; atascados (racha >= 30) después de los que avanzan.
        _auto = 1 if str(p.get("slug") or "").startswith("practica_") else 0
        try: _pri = -float(p.get("prioridad") if p.get("prioridad") is not None else 0)
        except Exception: _pri = 0.0
        if _racha_act(pasos) >= 30:
            return (1, _auto, _pri, p.get("ult_t", 0), 0, p.get("slug") or "")
        return (0, _auto, _pri, -_fraccion_cola(pasos), p.get("ult_t", 0), p.get("slug") or "")
    # 06/12 GROK (OK FitoGF 09:02 «Sí»): prácticas automáticas (practica_*) fuera mientras haya tareas/entrenamientos suyos
    if any(not str(p.get("slug") or "").startswith("practica_") for p in out):
        out = [p for p in out if not str(p.get("slug") or "").startswith("practica_") or p.get("slug") == forz]
    # ▶️ forzado primero; luego cerca de terminar
    if forz:
        out.sort(key=lambda p: (0 if p.get("slug") == forz else 1,) + _clave_cerca(p))
    else:
        out.sort(key=_clave_cerca)
    return out

def diagnosticar_cola(t=None):
    """Texto para el log cuando no hay trabajo: nunca «sin proyectos» si hay pausados/atascados."""
    t = time.time() if t is None else t
    P = listar()
    el = elegibles(t)
    fam = [p for p in P if p.get("estado") in ("activo", "en_espera", "pendiente")]
    if el:
        return f"{len(el)} elegible(s) de {len(fam)} en cola: " + ", ".join(x["slug"] for x in sorted(el, key=lambda x: (x.get("prioridad", 5), x.get("ult_t", 0)))[:8])
    motivos = {}
    pausas = []
    for p in fam:
        m = _motivo_bloqueo(p, t) or "sin_paso_listo"
        motivos[m] = motivos.get(m, 0) + 1
        if str(m).startswith("pausa_hasta"):
            pausas.append(f"{p['slug']} hasta {m.split(' ', 1)[1]}")
    bits = [f"{len(fam)} en progreso/pendientes, 0 elegibles ahora"]
    for m, n in sorted(motivos.items(), key=lambda kv: (-kv[1], kv[0])):
        bits.append(f"{n} {m}")
    if pausas:
        bits.append("pausas: " + ", ".join(pausas[:5]))
    return "; ".join(bits)

def _activar_si_hace_falta(pr):
    if pr.get("estado") != "activo":
        pr["estado"] = "activo"
        guardar(pr)
    return pr

TOPE_MISMO_ERROR = 8  # 27/11 autonomia GROK (OK FitoGF 08:38)
TOPE_PAUSA_S = 0  # 27/11 sintopes GROK: sin pausa (antes 12 h); al llegar al tope solo anoto en diccionario + práctica y cedo el turno
_PRACT_ERR = {  # práctica corta por tipo de error (python): (archivo, tarea, prueba, esperado)
    "ImportError": ("mod_solo.py", "Escribe mod_solo.py con def doble(x) que devuelve x*2. El archivo NO se importa a sí mismo (sin 'from mod_solo import').", "from mod_solo import doble\nprint(doble(4))", "8"),
    "ModuleNotFoundError": ("usa_ruta.py", "Escribe usa_ruta.py con def ruta_bin() que hace import os y devuelve os.path.expanduser('~/waix/bin'). Importa os ANTES de usarlo.", "from usa_ruta import ruta_bin\nprint(ruta_bin().endswith('waix/bin'))", "True"),
    "NameError": ("nombres.py", "Escribe nombres.py con def total(lista) que usa math.fsum. Pon 'import math' arriba del todo, antes de usarlo.", "from nombres import total\nprint(total([1, 2, 3.5]))", "6.5"),
    "SyntaxError": ("sangria.py", "Escribe sangria.py con def pares(l) que devuelve la lista de números pares, usando for e if bien sangrados (4 espacios).", "from sangria import pares\nprint(pares([1, 2, 3, 4]))", "[2, 4]"),
    "IndentationError": ("sangria.py", "Escribe sangria.py con def pares(l) que devuelve la lista de números pares, usando for e if bien sangrados (4 espacios).", "from sangria import pares\nprint(pares([1, 2, 3, 4]))", "[2, 4]"),
    "TypeError": ("tipos.py", "Escribe tipos.py con def suma_texto(a, b) que convierte ambos a int y los suma.", "from tipos import suma_texto\nprint(suma_texto('2', 3))", "5"),
    "": ("solo_codigo.py", "Escribe solo_codigo.py: SOLO código Python (sin plan JSON ni markdown) con def saludo(n) que devuelve 'hola ' + n.", "from solo_codigo import saludo\nprint(saludo('waix'))", "hola waix"),
}
def _practica_de_error(tipo, err, origen):
    """Crea (si no existe ya pendiente) una práctica corta de ese tipo de error. Devuelve slug o ''."""
    t = tipo if tipo in _PRACT_ERR else ""
    slug = "practica_err_" + (_slug(t) if t else "otro")
    p = os.path.join(PDIR, slug + ".json")
    if os.path.exists(p):
        try:
            old = json.load(open(p, encoding="utf-8"))
            if any(q.get("estado") == "pendiente" for q in old.get("pasos") or []): return slug
            old["estado"] = "activo"; old["tipo"] = "entrenamiento"
            for q in old.get("pasos") or []: q.update(estado="pendiente", racha=0, intentos=0, pausa_hasta=0)
            old["nota_mentor"] = f"Repetida {time.strftime('%d/%m %H:%M')} por tope en {origen}: {err[:120]}"; guardar(old); return slug
        except Exception: return ""
    arch, tarea, prueba, esp = _PRACT_ERR[t]
    pr = dict(slug=slug, nombre=f"Práctica del error {t or 'repetido'}", tipo="entrenamiento", prioridad=6, urgente=False,
              pedido=f"Práctica corta tras {TOPE_MISMO_ERROR} intentos con el mismo error en {origen}: {err[:160]}", creado=time.time(), estado="activo",
              copiar=[], destino=[], saltar=False, nota_mentor="27/11 autonomia GROK: práctica por tope de intentos.",
              pasos=[dict(id=1, tarea=tarea, archivo=arch, fmt="python", check=dict(tipo="py_func", prueba=prueba, esperado=esp),
                          contexto="Práctica corta del mentor. Solo este directorio. No uses red ni borres archivos.", pistas=[], estado="pendiente", racha=0, pistas_dadas=0, intentos=0)])
    try: crear(pr); return slug
    except Exception: return ""
def _tope_mismo_error(pr, pa, det):
    """27/11: 8 intentos seguidos con el mismo error → anoto causa+pista en el diccionario (sin duplicar), creo práctica y paso a otra tarea."""
    err = _error_de(det) or (det or "")
    if not err.strip() or _es_400_ctx(err) or pa.get("espera"): return False
    tipo = _tipo_error(err)
    clave = tipo if tipo and tipo != "checker" else "checker:" + _firma(err)[:40]
    pa["tope_n"] = int(pa.get("tope_n") or 0) + 1 if pa.get("tope_clave") == clave else 1
    pa["tope_clave"] = clave
    if pa["tope_n"] < TOPE_MISMO_ERROR: return False
    lang = pa.get("fmt") or "python"; anotado = False
    try:
        ya, _fu = _hormiga0(err, lang)
        if not ya:
            pista = ""
            try: _pm = _pistas_mentor(pr["slug"], pa["id"]); pista = _pm[-1] if _pm else ""
            except Exception: pass
            pista = pista or pa.get("autopista_pista") or ((pa.get("pistas") or [""])[-1]) or "Lea la última línea del error, cambie de enfoque y pruebe primero con un ejemplo mínimo."
            anotado = _guardar_dic_autopista(err, pista[:140], f"tope {TOPE_MISMO_ERROR} intentos", lang)
    except Exception: pass
    pslug = _practica_de_error(tipo if tipo != "checker" else "", err, f"{pr['slug']} paso {pa['id']}")
    pa["tope_n"] = 0; pa["pausa_hasta"] = (time.time() + TOPE_PAUSA_S) if TOPE_PAUSA_S else 0; pa["tope_ultimo"] = time.strftime("%Y-%m-%d %H:%M")
    pr["saltar"] = True
    try:  # si estaba forzado con ▶️, soltarlo para que pase a otra tarea
        _cp = H("~/.waix/control_actividades.json"); _c = json.load(open(_cp, encoding="utf-8"))
        if str(_c.get("forzar_slug") or "") == pr["slug"]:
            _c["forzar_slug"] = ""; json.dump(_c, open(_cp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception: pass
    try: open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Tope: {pr['slug']} paso {pa['id']} llegó a {TOPE_MISMO_ERROR} intentos con el mismo error ({clave}). Diccionario: {'nueva entrada' if anotado else 'ya estaba'}; práctica: {pslug or '-'}; {'paso en pausa ' + str(TOPE_PAUSA_S // 3600) + ' h, ' if TOPE_PAUSA_S else 'sin pausa, cedo el turno y '}sigo con otra tarea.\n")
    except Exception: pass
    return True
# ---------- pasos chicos 27/11 GROK (OK FitoGF 10:13): micro-paso = UNA función por intento ----------
SYS_MICRO = _Sys("Eres Waix trabajando en un proyecto propio, un paso chico por vez. Responde SOLO con UN bloque de código {fmt}: los import que necesites y UNA sola función, la pedida, de unas 15 líneas. Sin explicaciones, sin plan JSON, sin código fuera de la función.")
SYS_MICRO_AGREGA = _Sys("Eres Waix trabajando en un proyecto propio, un paso chico por vez. El archivo ya existe y funciona. Responde SOLO con UN bloque de código {fmt} con las líneas NUEVAS que van al FINAL del archivo (pocas, máximo unas 10). No repitas las líneas que ya están. Sin explicaciones ni plan JSON.")
MICRO_MAXT = 900  # 27/11 sintopes GROK: antes 500; se recorta solo al lugar libre del contexto (_micro_maxt) para no pasar 2048
def _micro_maxt(msgs, ctx=2048):
    """27/11 sintopes: tokens de respuesta del micro-paso = lo que quede libre del contexto (máx MICRO_MAXT, mín 300)."""
    try: usado = sum(_tok(m.get("content") or "") for m in msgs) + 60
    except Exception: return 500
    return max(300, min(MICRO_MAXT, ctx - usado))
# ---------- gramática 06/12 GROK: medido en 58 pedidos reales (libre → con gramática): válidos 82.8 % → 93.1 %, correctos 77.5 % → 87.5 % ----------
_GRAM_FMT = ("python", "javascript", "bash", "html")
def _gram_bloque(fmt, msgs):
    """GBNF: UN bloque ```fmt ... ``` cerrado, que no empieza con { o [ (evita el «plan JSON»); sin ``` dentro. None si no aplica (parche, otros formatos)."""
    f = str(fmt or "").lower()
    if f not in _GRAM_FMT or "<<<<<<<" in str((msgs or [{}])[0].get("content") or ""): return None
    return ('root ::= "```" "%s" "\\n" first body "```" tail\n' 'first ::= [^`{\\[ \\t\\r\\n]\n' 'body ::= ([^`] | "`" [^`] | "``" [^`])*\n' 'tail ::= "\\n"?\n') % f
def _bloque_cerrado(txt):
    t = txt or ""
    return bool(t.strip()) and t.count("```") >= 2 and t.count("```") % 2 == 0
_MICRO_DISP = ("cortada", "plan JSON", "no compila", "SyntaxError", "IndentationError")
_KW_CODIGO = re.compile(r"^\s*(import|from|def|class|@|#|if|elif|else|for|while|with|try|except|finally|return|print|raise|pass|async|await|global|assert)\b")
def _linea_es_codigo(s):
    """True si la línea suelta parece código Python (compila sola o como cabecera de bloque)."""
    t = (s or "").strip()
    if not t or t.startswith("#"): return True
    if t.startswith("```"): return False
    for cand in (t, t + "\n    pass", t + "\n    pass\nexcept Exception:\n    pass"):
        try: compile(cand, "l", "exec"); return True
        except SyntaxError: pass
        except Exception: return True
    if _KW_CODIGO.match(t) and not re.search(r"[áéíóúñ¿¡]", t): return True
    return False
def _limpiar_prosa_py(code, mx=8):
    """27/11 GROK: si no compila por prosa suelta al inicio o al final (p. ej. «Aquí está el código:»), quito esas líneas y reintento.
    Devuelve el código limpio SOLO si compila; si no, el original sin cambios."""
    src = code or ""
    try: compile(src, "x", "exec"); return src
    except SyntaxError: pass
    except Exception: return src
    ls = src.splitlines()
    for _ in range(mx):
        while ls and not ls[0].strip(): ls.pop(0)
        while ls and not ls[-1].strip(): ls.pop()
        if not ls: break
        try: compile("\n".join(ls) + "\n", "x", "exec"); return "\n".join(ls) + "\n"
        except SyntaxError as e: n = (e.lineno or 1)
        except Exception: break
        cambio = False
        if n <= 3:
            for k in range(min(3, len(ls))):
                if not _linea_es_codigo(ls[k]): del ls[k]; cambio = True; break
        if not cambio and n >= len(ls) - 2:
            for k in range(len(ls) - 1, max(-1, len(ls) - 4), -1):
                if not _linea_es_codigo(ls[k]): del ls[k]; cambio = True; break
        if not cambio:  # prosa pegada arriba sin que el error la señale: pruebo quitando la 1.ª/última si son prosa
            if not _linea_es_codigo(ls[0]): ls.pop(0); cambio = True
            elif not _linea_es_codigo(ls[-1]): ls.pop(); cambio = True
        if not cambio: break
    return src
_SIG_RE = re.compile(r"\b([A-Za-z_]\w*)\(([^()]*(?:\([^()]*\)[^()]*)*)\)(\s*->\s*\(?[\w ,\[\]]+\)?)?")
def _micro_firma(nombre, tarea):
    m = next((x for x in _SIG_RE.finditer(tarea or "") if x.group(1) == nombre), None)
    if not m: return f"def {nombre}(...):  (use the arguments the task describes)"
    return f"def {nombre}({m.group(2).strip()}):" + (f"  # returns {m.group(3).split('->',1)[1].strip()}" if m.group(3) else "")
def _micro_plan_de(txt):
    """27/11 GROK: subpasos de un plan JSON que devolvió el modelo (para elegir la siguiente función chica)."""
    try:
        import dividir_paso as _DP
        l = _DP._extraer_lista(txt or "")
        if l: return [x["tarea"] for x in l]
    except Exception: pass
    t = _bloque(txt or "").strip()
    try: d = json.loads(t)
    except Exception: return []
    it = d.get("subpasos") or d.get("pasos") or d.get("tareas") or d.get("plan") if isinstance(d, dict) else d
    out = []
    for x in it or []:
        if isinstance(x, str): out.append(x)
        elif isinstance(x, dict): out.append(str(x.get("tarea") or x.get("titulo") or x.get("descripcion") or ""))
    return [x[:300] for x in out if x.strip()][:8]
def dividir_subpaso_pendiente(pa):
    return any(x.get("estado") != "ok" for x in (pa.get("subpasos") or []))
def _micro_es_script(pa):
    return not _nombres_pedidos(pa)
def _micro_vecinos(wd, arch):
    """firmas (sin cuerpo) de funciones de los otros .py del proyecto que el paso puede importar."""
    import ast
    out = []
    try:
        for x in sorted(os.listdir(wd)):
            if not x.endswith(".py") or x == arch or x.startswith(("_", "EJEMPLO")): continue
            try: t = ast.parse(open(os.path.join(wd, x), errors="ignore").read())
            except Exception: continue
            for n in t.body:
                if isinstance(n, ast.FunctionDef):
                    out.append(f"from {x[:-3]} import {n.name}  # {n.name}({', '.join(a.arg for a in n.args.args)})")
    except Exception: pass
    return out[:8]
def _micro_conservadas(pa, req):
    # Una función requerida por la prueba no siempre es un objetivo de escritura.
    t = pa.get("tarea") or ""
    m = re.match(r"^\s*([A-Za-z_]\w*)\s*\(", t)
    if not m or m[1] not in req: return set()
    return {n for n in re.findall(r"(?i:\bmant[eé]n\s+)([A-Za-z_]\w*)\b", t) if n in req and n != m[1]}

def _micro_cuidar_aprobada(texto, aprobado, nombres):
    # Solo copiar de la versión ya aprobada una definición que el paso pide mantener.
    import ast
    def partes(s):
        ar = ast.parse(s); ls = s.splitlines(keepends=True); out = {}
        for n in ar.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in nombres:
                if n.name in out: raise ValueError("definición ambigua")
                first = min([n.lineno] + [d.lineno for d in n.decorator_list]) - 1
                out[n.name] = (first, n.end_lineno, ast.dump(n, include_attributes=False))
        return ls, out
    ls, nuevo = partes(texto); prev, orig = partes(aprobado)
    if not nombres.issubset(orig) or not nombres.issubset(nuevo): raise ValueError("falta una definición que debe mantenerse")
    for k in sorted(nombres, key=lambda k:nuevo[k][0], reverse=True):
        i,j,forma = nuevo[k]; a,b,correcta = orig[k]
        if forma != correcta: ls[i:j] = ["".join(prev[a:b]).rstrip("\r\n") + "\n"]
    final = "".join(ls)
    if any(partes(final)[1][k][2] != orig[k][2] for k in nombres): raise ValueError("no se conservó la definición")
    return final

def _micro_fusion_en_memoria(base, propuesta, nombre):
    # No escribir ni aceptar funciones auxiliares que el modelo no debía cambiar.
    import ast
    tipos = (ast.FunctionDef, ast.AsyncFunctionDef)
    tb, tp = ast.parse(base), ast.parse(propuesta)
    prev = [x for x in tb.body if isinstance(x, tipos) and x.name == nombre]
    nuevas = [x for x in tp.body if isinstance(x, tipos) and x.name == nombre]
    if len(prev) > 1 or len(nuevas) != 1: raise ValueError("objetivo ausente o ambiguo")
    def limites(n): return min([n.lineno] + [v.lineno for v in n.decorator_list])-1, n.end_lineno
    a,b = limites(nuevas[0]); fragmento = "".join(propuesta.splitlines(keepends=True)[a:b]).rstrip("\r\n") + "\n"
    ls = base.splitlines(keepends=True)
    if prev:
        i,j = limites(prev[0]); ls[i:j] = [fragmento]
    else: ls += ["\n\n", fragmento]
    ya = {ast.dump(x, include_attributes=False) for x in tb.body if isinstance(x,(ast.Import, ast.ImportFrom))}
    extras = [x for x in tp.body if isinstance(x,(ast.Import, ast.ImportFrom)) and ast.dump(x,include_attributes=False) not in ya]
    # Conservar la posición del docstring y de los imports __future__ del archivo base.
    if extras:
        if any(isinstance(x, ast.ImportFrom) and x.module == "__future__" for x in extras): raise ValueError("no añadir directivas al micro-paso")
        tree = ast.parse("".join(ls)); pos = 0
        for x in tree.body:
            if (x is tree.body[0] and isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant) and isinstance(x.value.value, str)) or (isinstance(x, ast.ImportFrom) and x.module == "__future__"): pos = x.end_lineno
            else: break
        ls[pos:pos] = ["".join(ast.get_source_segment(propuesta, x) + "\n" for x in extras)]
    return "".join(ls)

def _micro_objetivos(pa, wd):
    """Funciones a pedir en orden: ayudantes del plan (si el enunciado las nombra) y después las que la prueba importa."""
    req = _nombres_pedidos(pa)
    vec = {l.split(" import ")[1].split()[0] for l in _micro_vecinos(wd, pa.get("archivo", ""))}
    ayud = []
    tx = (pa.get("tarea") or "") + " " + (pa.get("contexto") or "")
    for s in (pa.get("micro_plan") or []) + [x.get("tarea", "") for x in (pa.get("subpasos") or [])]:
        for m in re.finditer(r"\b([a-z_][a-z0-9_]{2,})\(", s or ""):
            n = m.group(1)
            if n in req or n in vec or n in ayud or n in ("print", "range", "len", "sum", "max", "min", "open", "sorted", "list", "dict", "int", "float", "str", "zip", "uniform", "choice", "random"): continue
            if re.search(r"\b" + re.escape(n) + r"\(", tx): ayud.append(n)
    conservar = _micro_conservadas(pa, req)
    return [n for n in ayud[:2] + req if n not in conservar]
def _micro_foco(pa, nombre):
    for s in (pa.get("micro_plan") or []) + [x.get("tarea", "") for x in (pa.get("subpasos") or []) if x.get("estado") != "ok"]:
        if nombre in (s or ""): return s[:200]
    return ""
def _micro_activo(pa, actual, wd):
    """True si conviene el micro-paso: archivo .py y (varias funciones pedidas, o último fallo por corte/plan JSON/no compila, o ya atascado, o ya en micro)."""
    if not (pa.get("archivo") or "").endswith(".py") or (pa.get("fmt") or "python") != "python" or pa.get("espera"): return False
    if (pa.get("check") or {}).get("tipo") not in ("py_func", None, "salida", "py"): return False
    u = pa.get("ult") or ""
    if pa.get("micro_on"): return True
    if any(k in u for k in _MICRO_DISP) or int(pa.get("racha") or 0) >= 6: return True
    return len(_micro_objetivos(pa, wd)) >= 2
def _micro_semilla(pa, wd, actual):
    """Si el enunciado dice «copia el código de X.py» y el archivo aún no lo tiene, parto de una copia de X.py (bloques primero)."""
    m = re.search(r"cop(?:ia|ie|iar)\s+(?:el\s+)?(?:código\s+(?:de\s+)?)?([\w.-]+\.py)", pa.get("tarea") or "", re.I)
    if not m: return None
    src = os.path.join(wd, m.group(1))
    if not os.path.isfile(src) or m.group(1) == pa.get("archivo"): return None
    t = open(src, errors="ignore").read()
    if not t.strip(): return None
    clave = [l.strip() for l in t.splitlines() if l.strip()]
    if all(l in (actual or "") for l in clave): return None
    return t if t.endswith("\n") else t + "\n"
def _micro_limpiar_base(base):
    """En micro-paso de funciones: dejo solo import/def/class/constantes y el bloque __main__; saco llamadas sueltas que rompen el import."""
    import ast
    try: tb = ast.parse(base or "")
    except Exception: return ""
    keep, quit_ = [], []
    for n in tb.body:
        seg = ast.get_source_segment(base, n) or ""
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): keep.append(n)
        elif isinstance(n, ast.If) and "__main__" in seg: keep.append(n)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)) and not any(isinstance(x, ast.Call) for x in ast.walk(n)): keep.append(n)
        else: quit_.append(seg.splitlines()[0][:60] if seg else "?")
    if not quit_: return base
    out = []
    for n in keep:
        dec = "".join("@" + ast.get_source_segment(base, d) + "\n" for d in getattr(n, "decorator_list", []))
        out.append(dec + ast.get_source_segment(base, n))
    _log_modo("micro_base_limpia:" + "|".join(quit_)[:120])
    return "\n\n".join(out) + "\n"
def _micro_elegir(pa, wd, actual):
    """(modo, nombre): modo 'funcion' con el nombre a pedir, o 'agrega' para scripts."""
    if _micro_es_script(pa): return "agrega", ""
    obj = _micro_objetivos(pa, wd)
    if not obj: return "", ""
    hechas = pa.get("micro_hechas") or []
    for n in obj:
        if n not in hechas: return "funcion", n
    pa["micro_hechas"] = []; pa["micro_vuelta"] = int(pa.get("micro_vuelta") or 0) + 1  # vuelta completa sin aprobar: repaso la principal con el error
    req = _nombres_pedidos(pa)
    return "funcion", next((n for n in req if n in obj), obj[-1])
def _micro_prompt(pr, pa, wd, actual, modo, nombre, pista=""):
    ult = "" if _es_400_ctx(pa.get("ult", "")) else _RT.medio(pa.get("ult") or "", 300)
    tarea = (pa.get("tarea") or "")[:700]
    if modo == "agrega":
        sysm = SYS_MICRO_AGREGA.format(fmt=pa["fmt"])
        u = (f"Step {pa['id']}/{len(pr['pasos'])} of project «{pr['slug']}»: {tarea}\n\nThe file {pa['archivo']} ALREADY has this code (keep it, do not repeat it):\n```python\n{actual}```\n"
             f"Write ONLY the new lines to add at the end to finish the step.\n")
    else:
        sysm = SYS_MICRO.format(fmt=pa["fmt"])
        ya = [n for n in _nombres_top(actual) if n != nombre]
        u = (f"Small step of project «{pr['slug']}» (file {pa['archivo']}). Whole task: {tarea}\n\n"
             f"NOW write ONLY this one function, with this exact name:\n{_micro_firma(nombre, tarea)}\n")
        foco = _micro_foco(pa, nombre)
        if foco: u += f"Focus: {foco}\n"
        vec = _micro_vecinos(wd, pa["archivo"])
        if vec: u += "Functions that already exist and work (import them, do not rewrite them):\n" + "\n".join(vec) + "\n"
        if ya: u += f"Already in {pa['archivo']} (kept automatically, do not repeat): {', '.join(ya[:8])}\n"
    if pista: u += f"MENTOR HINT (required): {pista[:400]}\n"
    if ult: u += f"Last error (do something different): {ult}\n"
    return sysm, u
def _micro_rescatar(code, nombre):
    """27/11 GROK: respuesta cortada por tokens en micro-paso: si antes del corte ya está la función pedida completa, me quedo con ella (y sus import)."""
    import ast
    ls = (code or "").splitlines()
    for end in range(len(ls) - 1, 1, -1):  # la última línea de una respuesta cortada nunca es confiable
        cand = "\n".join(ls[:end]) + "\n"
        try: t = ast.parse(cand)
        except SyntaxError: continue
        fns = [n for n in t.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and (n.name == nombre or not nombre)]
        if not fns: continue
        fn = fns[0]
        if fn.end_lineno >= end and end < len(ls) and ls[end].startswith((" ", "\t")): continue  # la función seguía: el corte la dejó incompleta
        imps = [ast.get_source_segment(cand, n) for n in t.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        return "\n".join(imps + [ast.get_source_segment(cand, fn)]) + "\n"
    return ""
def _micro_imports_validos(code, wd, arch=""):
    """06/12 GROK: quito los import inventados (módulo o nombre que no existe). Antes _micro_limpiar_base los conservaba y cada intento fallaba en la línea 1."""
    import ast, importlib.util
    try: t = ast.parse(code or "")
    except Exception: return code
    ls = (code or "").splitlines(keepends=True); propio = os.path.splitext(arch)[0]; cambios = []
    def _defs(mod):
        try: tt = ast.parse(open(os.path.join(wd, mod + ".py"), errors="ignore").read())
        except Exception: return set()
        out = set()
        for n in tt.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): out.add(n.name)
            elif isinstance(n, ast.Assign): out.update(x.id for x in n.targets if isinstance(x, ast.Name))
            elif isinstance(n, (ast.Import, ast.ImportFrom)): out.update((a.asname or a.name).split(".")[0] for a in n.names)
        return out
    def _existe(mod):
        top = mod.split(".")[0]
        if top == propio: return False
        if os.path.isfile(os.path.join(wd, top + ".py")): return "." not in mod
        try: return importlib.util.find_spec(top) is not None and ("." not in mod or importlib.util.find_spec(mod) is not None)
        except Exception: return False
    for n in sorted([n for n in t.body if isinstance(n, (ast.Import, ast.ImportFrom))], key=lambda n: -n.lineno):
        if n.lineno != n.end_lineno: continue
        if isinstance(n, ast.Import):
            ok = [a for a in n.names if _existe(a.name)]
            nuevo = ("import " + ", ".join(a.name + (" as " + a.asname if a.asname else "") for a in ok)) if ok else ""
        else:
            if n.level or not n.module: continue
            if not _existe(n.module): ok = []
            elif os.path.isfile(os.path.join(wd, n.module + ".py")):
                d = _defs(n.module); ok = [a for a in n.names if a.name == "*" or a.name in d]
            else: ok = list(n.names)
            nuevo = ("from " + n.module + " import " + ", ".join(a.name + (" as " + a.asname if a.asname else "") for a in ok)) if ok else ""
        if len(ok) == len(n.names): continue
        l = ls[n.lineno - 1]; ind = l[:len(l) - len(l.lstrip())]
        ls[n.lineno - 1] = (ind + nuevo + "\n") if nuevo else ""
        cambios.append(l.strip()[:50])
    if cambios:
        try: _log_modo("micro_import_invalido:" + "|".join(cambios)[:120])
        except Exception: pass
    return "".join(ls)
def _escribir_micro(f, base, txt, pa, modo, nombre, local=True):
    """Guarda el micro-paso: None si quedó escrito y compila; si no, el motivo (el archivo anterior queda intacto)."""
    _c = respuesta_cortada(txt, local)
    code = _limpiar_recortes(_bloque(_bloque_codigo(txt, f)))
    if _c:
        _r = _micro_rescatar(code, nombre) if modo == "funcion" else ""
        if not _r: _log_modo("micro_cortada"); return _c
        code = _r; _log_modo("micro_rescate_corte")
    if _parece_plan(code) or _parece_plan(txt):
        pl = _micro_plan_de(txt)
        if pl: pa["micro_plan"] = pl[:8]
        _log_modo("micro_plan"); return "no se guardó: el contenido es un plan JSON, no código" + (f" (tomé {len(pl)} subpasos para elegir la próxima función chica)" if pl else "")
    code = _limpiar_prosa_py(code)
    try: compile(code, os.path.basename(f), "exec")
    except SyntaxError as e:
        _log_modo("micro_no_compila"); return f'no se guardó: no compila (File "{os.path.basename(f)}", line {e.lineno} | SyntaxError: {e.msg})'
    import ast
    if modo == "agrega":
        b = base or ""
        if b.strip() and b.strip() not in code:  # quito arriba las líneas que ya estaban en el archivo (el modelo las repite)
            _bl = {l.strip() for l in b.splitlines() if l.strip()}; _cl = code.splitlines()
            while _cl and (not _cl[0].strip() or _cl[0].strip() in _bl): _cl.pop(0)
            code = "\n".join(_cl) + "\n"
            if not code.strip(): _log_modo("micro_solo_repite"); return "no se guardó: la respuesta solo repetía el archivo; faltan las líneas nuevas"
        nuevo = code if b.strip() and b.strip() in code else (b.rstrip("\n") + "\n" + code if b.strip() else code)
    else:
        tn = ast.parse(code)
        fns = [n for n in tn.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if not fns: _log_modo("micro_sin_def"); return f"no se guardó: falta la función {nombre}(...) en la respuesta"
        if nombre and not any(n.name == nombre for n in fns) and len(fns) == 1:  # escribió una sola función con otro nombre: la renombro
            code = re.sub(r"(?m)^(\s*(?:async\s+)?def\s+)" + re.escape(fns[0].name) + r"\b", r"\g<1>" + nombre, code, count=1); _log_modo(f"micro_renombre:{fns[0].name}->{nombre}")
        b = _micro_limpiar_base(base or "")
        if _micro_conservadas(pa, _nombres_pedidos(pa)):
            try: nuevo = _micro_fusion_en_memoria(base or "", code, nombre)
            except (SyntaxError, ValueError, RecursionError): return "no se guardó: el borrador no contiene un objetivo válido"
        else:
            try:
                if b.strip(): nuevo = _solo_funciones(f, b, code)
                else: nuevo = code
            except Exception: nuevo = None
            if nuevo is None: nuevo = (b.rstrip("\n") + "\n\n\n" + code) if b.strip() else code
    try: nuevo = _micro_imports_validos(nuevo, os.path.dirname(f), os.path.basename(f))  # 06/12 GROK
    except Exception: pass
    if modo == "funcion":
        _con = _micro_conservadas(pa, _nombres_pedidos(pa))
        if _con:
            try:
                from pathlib import Path as _Path
                _f = _Path(f); _ap = _Path(f + ".ultimo_aprobado")
                if _f.resolve() != _f or _ap.resolve() != _ap or not _f.parent.name.startswith("proyecto_") or _f.parent.parent != _Path.home()/"waix/work": raise ValueError("ruta inesperada")
                if not _ap.is_file() or _ap.stat().st_size > 200000: raise ValueError("sin copia válida")
                nuevo = _micro_cuidar_aprobada(nuevo, _ap.read_text(), _con)
            except (ValueError, OSError, SyntaxError, KeyError, RecursionError):
                return "no se guardó: no se pudo conservar la función aprobada"
    _m = guarda_codigo(f, nuevo)
    if _m: open(f, "w").write(base or ""); _log_modo("micro_fusion_no_compila"); return _m
    open(f, "w").write(nuevo)
    if modo == "funcion":
        h = pa.setdefault("micro_hechas", [])
        if nombre and nombre not in h: h.append(nombre)
    _log_modo(f"micro_ok:{modo}:{nombre}")
    return None
def _micro_status(pr):
    """Línea extra para STATUS: en qué micro-paso va el paso pendiente."""
    try:
        pa = next((x for x in pr.get("pasos") or [] if x.get("estado") == "pendiente"), None)
        if not pa or not pa.get("micro_on"): return ""
        return f"micro-paso {pa['id']}: funciones listas: {', '.join(pa.get('micro_hechas') or []) or '-'}; siguiente: {pa.get('micro_sig') or '-'}\n"
    except Exception: return ""
# ---------- 27/11 optim GROK (FitoGF «Optimizar de forma autónoma»): mochila + cambio de estrategia ----------
MOCHILA_PALABRAS = 300  # contexto máximo de la mochila (palabras)
MOCHILA_MICRO = 120     # en micro-paso el pedido es chico: mochila más corta
EST_N = 3               # fallos seguidos del mismo tipo para cambiar de estrategia
ESTRATEGIAS = ("micro", "solo_codigo", "otra_entrada", "nube_otro_enfoque")
def _mochila_proyecto(pa, cancelar=lambda: False):
    """Antes del primer intento del paso: misma mochila que maestría (consulta.mochila). Se arma UNA vez por paso."""
    if pa.get("mochila_hecha") or cancelar(): return ""
    import consulta as _CQ
    _pq, _mo = _CQ.mochila(pa.get("tarea") or "", pa.get("fmt"), pa.get("archivo") or "", L.chat, 250, MOCHILA_PALABRAS)
    pa["mochila_hecha"] = time.strftime("%Y-%m-%d %H:%M"); pa["mochila_palabras"] = _pq; pa["mochila"] = _mo
    _log_modo(f"mochila:{_pq[:40]}:{len(_mo.split())}p")
    return _mo
def _micro_aplicable(pa):
    return ((pa.get("archivo") or "").endswith(".py") and (pa.get("fmt") or "python") == "python" and not pa.get("espera")
            and (pa.get("check") or {}).get("tipo") in ("py_func", None, "salida", "py"))
def _clase_fallo(det):
    """Tipo grueso del fallo para contar repeticiones: plan_json, cortada, no_compila, tipo de excepción o firma del checker."""
    d = det or ""
    if "plan JSON" in d: return "plan_json"
    if "cortada" in d: return "cortada"
    if re.search(r"no compila|SyntaxError|IndentationError", d): return "no_compila"
    err = _error_de(d) or d
    if not err.strip() or _es_400_ctx(err) or d.startswith("local trabado") or d == "cancelado": return ""
    t = _tipo_error(err)
    return t if t and t != "checker" else "checker:" + _firma(err)[:40]
def _est_aplica(e, pa):
    if e == "micro": return not pa.get("micro_on") and _micro_aplicable(pa)
    return True
def _estrategia_tras_fallo(pr, pa, det):
    """Cada EST_N fallos seguidos del mismo tipo: elijo otra estrategia (no repito igual). Devuelve la nueva o ''."""
    c = _clase_fallo(det)
    if not c or pa.get("espera"): return ""
    pa["est_n"] = int(pa.get("est_n") or 0) + 1 if pa.get("est_clase") == c else 1
    pa["est_clase"] = c
    if pa["est_n"] < EST_N or pa["est_n"] % EST_N: return ""
    usadas = [x for x in (pa.get("est_usadas") or []) if x in ESTRATEGIAS]
    cands = [e for e in ESTRATEGIAS if e not in usadas and _est_aplica(e, pa)]
    if not cands: usadas = []; cands = [e for e in ESTRATEGIAS if _est_aplica(e, pa) and e != pa.get("estrategia")] or ["solo_codigo"]
    e = cands[0]
    pa["estrategia"] = e; pa["est_usadas"] = usadas + [e]; pa["est_desde"] = time.strftime("%Y-%m-%d %H:%M")
    if e == "micro": pa["micro_on"] = True  # _micro_activo ya lo respeta
    _log_modo(f"estrategia:{e}:{c}:{pa['est_n']}")
    try: open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Cambio de estrategia: {pr['slug']} paso {pa['id']} falló {pa['est_n']} veces seguidas igual ({c}); ahora pruebo «{e}» en vez de repetir.\n")
    except Exception: pass
    return e
_EST_TXT = {
    "plan_json": "your last answers were a JSON plan, not code. Reply with ONE ```{fmt} code block and nothing else: no JSON, no plan, no list of steps. If the task is big, write only the first function the test needs.",
    "cortada": "your last answers were cut off (too long). Write a SHORT version: at most 40 lines, no comments, no docstrings, only what the test needs.",
    "no_compila": "your last answers did not compile. Write simpler code: plain functions, 4-space indentation, close every bracket and quote, no prose around the code.",
}
def _estrategia_nota(pa):
    """(nota_para_el_prompt, usar_nube_otro_enfoque). Nota corta (<= ~120 palabras)."""
    e = pa.get("estrategia") or ""
    if not e: return "", False
    c = pa.get("est_clase") or ""; fmt = pa.get("fmt") or "python"
    base = _EST_TXT.get(c, f"the same kind of error ({c[:60]}) happened {EST_N} times in a row. Do NOT repeat the previous approach.").format(fmt=fmt)
    nota = "CHANGE OF STRATEGY (" + e + "): " + base
    if e == "micro": nota += " Work one function at a time."
    elif e == "otra_entrada":
        try:
            import consulta as _CQ
            vistas = set(pa.get("est_vistas") or [])
            tx = _CQ.para_pedido_lang((pa.get("tarea") or "") + " " + c.replace("_", " "), fmt, pa.get("tarea") or "", pa.get("archivo") or "", 300)
            ls = [l for l in (tx or "").splitlines() if l.strip() and l.strip()[:80] not in vistas and l.strip() not in (pa.get("mochila") or "")]
            if ls:
                pa["est_vistas"] = (list(vistas) + [l.strip()[:80] for l in ls])[-30:]
                nota += "\nOTHER dictionary entries (a different approach to try now):\n" + _CQ.recortar_palabras("\n".join(ls), 90)
        except Exception: pass
    elif e == "nube_otro_enfoque":
        nota += " Use a completely different approach from the previous attempts."
    return nota + "\n", e == "nube_otro_enfoque"
def _estrategia_reset(pa):
    for k in ("estrategia", "est_n", "est_clase", "est_usadas", "est_desde", "est_vistas", "est_nube_dia", "est_nube_desde"): pa.pop(k, None)
def intento(cancelar=lambda: False):
    """Un paso de un proyecto elegible por sesión (fuente única)."""
    try:  # 16/11 OK FitoGF: revisar cada 10 min si el mentor respondió (hablar_sin_tailscale paso 4)
        import sys as _sys
        if H("~/waix/bin") not in _sys.path:
            _sys.path.insert(0, H("~/waix/bin"))
        from enlace_mentor import revisar_mentor, leer_del_mentor, guardar_pistas
        _rm = revisar_mentor(os.path.join(REP, "revisar_mentor.json"), lambda: leer_del_mentor("gdrive:Waix/mentor", os.path.join(REP, "del_mentor"), os.path.join(REP, "del_mentor_visto.json")))
        if _rm:
            guardar_pistas(_rm, PM)
    except Exception:
        pass
    try: _reanudar_pausas()
    except Exception: pass
    try: reverificar(1)  # lecciones [sin verificar] pendientes
    except Exception: pass
    try: desbloquear_autopistas(max_proy=1)  # 11/12 GROK (FitoGF: consultar internet): antes solo corria si TODO estaba bloqueado
    except Exception: pass
    act = elegibles()
    if not act:
        try: desbloquear_autopistas(max_proy=2)
        except Exception: pass
        act = elegibles()
    if not act:
        sig = siguiente_pendiente()
        if sig:
            act = [_activar_si_hace_falta(sig)]
        else:
            return dict(ok=None, det=diagnosticar_cola())
    act = [_activar_si_hace_falta(p) for p in act]
    act = _alterno_si_espera(act)
    resto = [p for p in act if not p.get("saltar")]  # regla del usuario 28/10: tras 3 fallos seguidos, cede UNA sesión al siguiente pendiente
    _forz_i = _forzar_slug_usuario()  # 05/12 grok-bot: ▶️ vigente y familias prioritarias de FitoGF 29/11 también aquí (antes solo ordenaba elegibles y esto lo ignoraba)
    _PF = ("avatar", "garganta", "bioguild", "titiritero", "clon")
    _pf = lambda p: (0 if (_forz_i and p.get("slug") == _forz_i) else 1, 0 if any(k in (p.get("slug") or "").lower() for k in _PF) else 1)
    pr = (resto or act)[0]  # 06/12 GROK: respetar el orden de elegibles() (▶️, número de prioridad de la app, prácticas automáticas al final); antes min() invertía el número y la familia titiritero acaparaba
    try:  # 03/11 (OK usuario 15:22): a igual prioridad, preferir el proyecto cuyo paso usa otro lenguaje que el último
        _RP = os.path.expanduser("~/waix/work/lang_rot_proy.txt"); _u = open(_RP).read().strip() if os.path.exists(_RP) else ""
        _fm = lambda p: next(x for x in p["pasos"] if x["estado"] == "pendiente").get("fmt", "")
        _ig = [p for p in (resto or act) if p.get("prioridad", 5) == pr.get("prioridad", 5) and _pf(p)[0] == _pf(pr)[0] and str(p.get("slug") or "").startswith("practica_") == str(pr.get("slug") or "").startswith("practica_")]
        _ot = [p for p in _ig if _fm(p) != _u]
        if _u and _ot: pr = min(_ot, key=lambda p: p.get("ult_t", 0))
        open(_RP, "w").write(_fm(pr))
    except Exception: pass
    for p in act:
        if p.get("saltar") and p is not pr: p["saltar"] = False; guardar(p)  # como máximo una sesión de espera
    pr["saltar"] = False
    pr["ult_t"] = time.time(); wd = _wd(pr); pa = next(x for x in pr["pasos"] if x["estado"] == "pendiente")
    _arch = (pa.get("archivo") or "").strip()
    if not _arch or _arch in ("/", ".") or os.path.isabs(_arch):
        return dict(ok=False, det=f"archivo de paso inválido: {_arch!r}")
    f = os.path.join(wd, _arch)
    if not _ruta_segura_escritura(f) and not os.path.exists(f):
        # permitir crear archivo nuevo dentro de wd
        if not f.startswith(wd + os.sep):
            return dict(ok=False, det=f"ruta fuera de work: {f}")
    if f in ("/", ".") or os.path.isdir(f):
        return dict(ok=False, det=f"ruta no escribible: {f}")
    _restaurar_base(f, pr); actual = open(f, errors="ignore").read() if os.path.exists(f) else ""
    try:  # base 31/10: reinyecto lo aprobado también en la base antes de mostrarla
        if actual:
            _ra = _reinyectar(f, actual)
            if _ra != actual: open(f, "w").write(_ra); actual = _ra
    except Exception: pass
    try:  # 28/11 GROK precheck: si el archivo en disco YA pasa la prueba (p.ej. arreglo del mentor), apruebo sin pedir código nuevo (antes el micro-paso lo pisaba con código roto)
        if actual.strip() and (pa.get("check") or {}).get("tipo") not in ("hook", "accion", "cuentas") and not pa.get("espera"):
            _pok, _pdet = check(pa, wd)
            if _pok:
                pa["estado"] = "ok"; pa["racha"] = 0; pa["tope_n"] = 0; pa["micro_on"] = False; pa["ult"] = ""
                try: _estrategia_reset(pa)
                except Exception: pass
                try:
                    if pa.get("archivo", "").endswith(".py"):
                        import consulta as _CQ; _CQ.alta_paso(pa["tarea"], f, pa["archivo"][:-3])
                except Exception: pass
                _guardar_aprobado(f, pa["id"])
                try: import soluciones as _SO; _SO.construir()
                except Exception: pass
                _log_modo("precheck_ok")
                try: open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Precheck: {pr['slug']} paso {pa['id']} ya cumplía la prueba con el archivo en disco; lo aprobé sin reescribirlo.\n")
                except Exception: pass
                if all(x["estado"] == "ok" for x in pr["pasos"]): _terminar(pr, wd)
                guardar(pr)
                return dict(ok=True, det="precheck: el archivo en disco ya cumplía la prueba", tarea=f"Proyecto {pr['slug']} paso {pa['id']}/{len(pr['pasos'])}: {pa['tarea']}", lang=pa["fmt"], origen="proyecto", area="17", intentos=[], s=0, slug=pr["slug"], nombre=pr.get("nombre", ""), paso=pa["id"], total=len(pr["pasos"]))
    except Exception as _pcx: _log_modo(f"precheck_error:{_pcx}"[:80])
    try:  # 11/12 GROK (FitoGF «autónomo»): cada intento parte de la última versión APROBADA (la basura de intentos fallidos no se acumula)
        if _restaurar_aprobado_antes(f, pr, pa): actual = open(f, errors="ignore").read() if os.path.exists(f) else ""
    except Exception: pass
    hechos = [x for x in pr["pasos"] if x["estado"] == "ok"]
    _enun = f"Step {pa['id']}/{len(pr['pasos'])}: {pa['tarea']}\n\nProject «{pr['slug']}» — request: {(pr.get('pedido') or pr.get('titulo') or pr.get('nombre') or '')[:600]}\n\nReal context:\n{(pa.get('contexto') or '')[:1200]}\n"  # foco 31/10: enunciado primero, nunca se recorta
    try:  # nombres 26/11 GROK: nombres exactos que la prueba importa (Waix escribía otro nombre: ImportError cannot import name)
        _np = _nombres_pedidos(pa)
        if _np: _enun += f"\nREQUIRED NAMES: {pa['archivo']} must define, at top level and with these EXACT names (the test imports them): {', '.join(_np)}. Do not rename them and do not put them inside a class.\n"
    except Exception: pass
    _extra_p = ""; globals()["_PISTA_ACT"] = ""
    del _HUSADAS[:]  # 16/11 hormiga
    try:  # parche 02/11
        if pa["archivo"].endswith(".py") and len((actual or "").encode()) > GRANDE: _enun += "\nBIG FILE: reply ONLY with the new or changed functions (and new imports) in one code block. Do not repeat the rest of the file; it is kept automatically.\n"
    except Exception: pass
    _hus = False
    try:  # pensar_hormiga 03/11: mi propia consulta corta ANTES de la pista del mentor
        if pa.get("ult") and not _es_400_ctx(pa.get("ult", "")):
            _ht, _hf = _hormiga(_error_de(pa["ult"]) or pa["ult"], pa.get("fmt"))
            if _ht: _enun += f"\nOwn lookup ({_hf}): {_ht}\n"; _hus = True
        _mp = []
        if len(pa["tarea"]) > 250:
            import hormiga as _HM; _mp = _HM.dividir(pa["tarea"])
        if len(_mp) >= 3:
            _enun += "\nMICRO STEPS (one function at a time, in order):\n" + "\n".join(f"{i+1}. {x[:120]}" for i, x in enumerate(_mp[:8])) + "\n"
            if not (pa["archivo"].endswith(".py") and len((actual or "").encode()) > GRANDE) and pa["archivo"].endswith(".py") and actual.strip():
                pass  # archivo chico: el modelo devuelve el archivo completo (solo_funciones solo aplica en GRANDE)
    except Exception: pass
    try:  # 05/11 (OK usuario t666u): sugerir dividir paso grande (Waix propone subpasos)
        import dividir_paso as _DP
        _ds = _DP.sugerir_en_prompt(pa, wd)
        if _ds: _enun += "\n" + _ds
    except Exception: pass
    pa.setdefault("racha", 0); pa.setdefault("pistas_dadas", 0); pa.setdefault("intentos", 0)
    if pa["racha"] >= 3:  # 3 errores seguidos → pistas graduales (proyecto + mentor) y lección
        _pm = _pistas_mentor(pr["slug"], pa["id"])
        pa.setdefault("pistas", []); todas = pa["pistas"] + _pm
        pa["pistas_dadas"] = min(pa["pistas_dadas"] + 1, len(todas)); pista = todas[pa["pistas_dadas"] - 1] if todas and pa["pistas_dadas"] > 0 else ""  # sinpista 03/11 (OK 20:04): sin pistas sigo sin ella
        if _pm: pista = _pm[-1]  # la pista más nueva del mentor manda
        if pista:
            _enun += "\nMENTOR HINT (required): " + pista + "\n"; globals()["_PISTA_ACT"] = pista  # orden 01/11: pista antes del código; claves a la búsqueda web
            _lec_add(f"Proyecto {pr['slug']} paso {pa['id']}: tras 3 errores seguidos usé la pista «{pista}».")
            try:  # 13/11 (OK FitoGF): pista mentor → errores.json YA (hormiga la encuentra como tip, igual que errores)
                _ue = _error_de(pa.get("ult") or "") or (pa.get("ult") or "")
                if _ue.strip():
                    _aprender_paso(_ue, pista, "mentor", pa)
            except Exception:
                pass
    try:  # 09/11 autopista: mentor manda; si no, pista propia reactivada
        _pm_top = None
        try:
            _pml = _pistas_mentor(pr["slug"], pa["id"])
            if _pml: _pm_top = _pml[-1]
        except Exception: pass
        if pa.get("autopista_activa") and pa.get("autopista_pista") and not _pm_top:
            _enun += "\nAUTOPISTA HINT (required): " + pa["autopista_pista"] + "\n"
            globals()["_PISTA_ACT"] = pa["autopista_pista"]
            _lec_add(f"Proyecto {pr['slug']} paso {pa['id']}: usé autopista «{pa['autopista_pista'][:80]}» ({pa.get('autopista_fuente','')}).")
    except Exception: pass

    _ult = "" if _es_400_ctx(pa.get("ult", "")) else pa.get("ult", "")  # foco 31/10: el 400 del propio modelo no es error a corregir
    previas = _lecciones_relevantes(_lecciones_tipo(_tipo_error(_error_de(_ult))), _error_de(_ult) + " " + pa["tarea"])
    try:  # usar_diccionario 02/11: funciones reales que tocan el error anterior (<=300 B); si falla, sigo igual
        if _ult:
            import consulta as _CQ; _dic = _CQ.para_pedido_lang(_error_de(_ult) or _ult, pa.get("fmt"), pa["tarea"], pa["archivo"], 300)  # diclang 03/11
            try: open(H("~/waix/work/pedido_tam.log"), "a").write(f"{time.strftime('%d/%m %H:%M:%S')} dic_bytes={len(_dic.encode())} inicial\n")
            except Exception: pass
            if _dic: _extra_p += "\nDictionary (real functions you can use):\n" + _dic + "\n"
    except Exception: pass
    try:  # soluciones 04/11 (OK usuario): firmas de pasos aprobados parecidos (sin código), con tope
        import soluciones as _SO; _so = _SO.para_tarea(pa["tarea"], pa["archivo"], pr["slug"], 350)
        if _so: _extra_p += "\nApproved solutions (signatures only, already proven):\n" + _so + "\n"
    except Exception: pass
    try:  # bloques primero 27/11 GROK (pedido FitoGF 26/11): piezas probadas de la caja de bloques, con tope de bytes
        import bloques as _BQ; _bq = _BQ.para_tarea(pa["tarea"], pa.get("fmt"), 250)
        if _bq: _extra_p += "\nBlocks first: build the code from these tested blocks (caja de bloques); write by hand only what is missing:\n" + _bq + "\n"
    except Exception: pass
    try:  # enrutador 08/11: normas+módulos (<=60 palabras) también en el primer intento
        if not _ult:
            import sys as _s; _s.path.insert(0, H("~/waix/modulos")); import enrutador as _EN
            _en = _EN.contexto(pa["tarea"], pa.get("fmt"), limite=60, nube=False).strip()
            if _en: _extra_p += "\n" + _en + "\n"
    except Exception: pass
    _mo_txt = ""
    try:  # 27/11 optim GROK: mochila antes del primer intento del paso (misma función que maestría), <= 300 palabras
        _mo_txt = _mochila_proyecto(pa, cancelar)
        if _mo_txt:
            _mo_ls = [l for l in _mo_txt.splitlines() if l.strip() and l not in _extra_p]
            if _mo_ls: _extra_p = "\nMy backpack (I looked this up in my dictionaries before starting, words: " + (pa.get("mochila_palabras") or "-") + "):\n" + "\n".join(_mo_ls) + "\n" + _extra_p
    except Exception as _mox: _log_modo(f"mochila_error:{_mox}"[:80])
    _est_nota, _est_nube = "", False
    try:  # 27/11 optim GROK: tras 3 fallos iguales, otra estrategia (no repetir igual)
        _est_nota, _est_nube = _estrategia_nota(pa)
        if _est_nota: _enun += "\n" + _est_nota
    except Exception: _est_nota, _est_nube = "", False
    _sysm = SYS.format(fmt=pa["fmt"])  # 04/11b: sin CUPOS_SYS en el prompt (el modelo lo copiaba); las reglas siguen en el código
    try:  # 1a 16/11 (OK FitoGF): pedir solo el parche
        if _modo_parche(pa, actual): _sysm = SYS_PARCHE.format(fmt=pa["fmt"]); _log_modo("pide_parche")
    except Exception: pass
    try:  # 11/12 GROK: archivo .py que ya tiene funciones → el modelo escribe SOLO la función nueva/cambiada y el programa la pega (salida corta, no se corta por tokens)
        if pa["archivo"].endswith(".py") and len((actual or "").encode()) > GRANDE and re.search(r"^def ", actual or "", re.M) and not actual.lstrip().startswith("# Archivo nuevo:"):
            _sysm = SYS_FUNC.format(fmt=pa["fmt"]); _log_modo("pide_funcion")
    except Exception: pass
    user = _armar_user(_sysm, _enun, actual, pa["archivo"], _extra_p, previas, 700)
    msgs = [{"role": "system", "content": _sysm}, {"role": "user", "content": user}]
    _micro, _micro_n = "", ""
    try:  # 27/11 GROK (OK FitoGF 10:13): micro-paso — pedir UNA función (o pocas líneas al final) por intento
        _vu = int(pa.get("micro_vuelta") or 0)  # 06/12 GROK (raíz 3): cada 3 vueltas sin aprobar, un intento normal para que Waix vuelva a dividir el paso
        if _vu >= 3 and _vu % 3 == 0 and pa.get("micro_div_vuelta") != _vu and not dividir_subpaso_pendiente(pa):
            pa["micro_div_vuelta"] = _vu; _log_modo(f"micro_pausa_dividir:{_vu}")
        elif _micro_activo(pa, actual, wd):
            _sem = _micro_semilla(pa, wd, actual)
            if _sem is not None and guarda_codigo(f, _sem) is None:
                if actual.strip(): open(f + ".antes_micro", "w").write(actual)
                open(f, "w").write(_sem); actual = _sem; _log_modo("micro_semilla")
            _micro, _micro_n = _micro_elegir(pa, wd, actual)
            if _micro:
                pa["micro_on"] = True; pa["micro_sig"] = _micro_n or "líneas nuevas al final"
                _sysm, user = _micro_prompt(pr, pa, wd, actual, _micro, _micro_n, globals().get("_PISTA_ACT", "") or "")
                try:  # 27/11 optim GROK: mochila (corta) y cambio de estrategia también en micro-paso
                    if _mo_txt:
                        import consulta as _CQm; user += "My backpack (from my dictionaries):\n" + _CQm.recortar_palabras(_mo_txt, MOCHILA_MICRO) + "\n"
                    if _est_nota: user += _est_nota
                except Exception: pass
                msgs = [{"role": "system", "content": _sysm}, {"role": "user", "content": user}]
                _log_modo(f"micro_pide:{_micro}:{_micro_n}")
    except Exception as _mex:
        _micro = ""; _log_modo(f"micro_error:{_mex}"[:80])
    bak = actual; ok, det, txt = False, "cancelado", ""
    fuente = "local"
    for i in range(2):  # 1) intento local; 2) si da error: lo busco en internet, anoto lección y reintento con ese contexto
        if cancelar(): break
        try:
            _t0 = time.time(); _gr = _gram_bloque(pa.get("fmt"), msgs)
            try: txt, _s = L.chat(msgs, maxt=_micro_maxt(msgs) if _micro else (700 if i == 0 else 500), grammar=_gr)
            except Exception as _gex:
                if not _gr or "400" in str(_gex): raise
                _log_modo("gramatica_falla:" + str(_gex)[:50]); txt, _s = L.chat(msgs, maxt=_micro_maxt(msgs) if _micro else (700 if i == 0 else 500))
            if _gr and not (txt or '').strip():  # 06/12 GROK: salida vacía con gramática → un reintento libre (como antes); una respuesta cortada la trata el camino de siempre
                _log_modo("gramatica_reintento_libre"); txt, _s = L.chat(msgs, maxt=_micro_maxt(msgs) if _micro else (700 if i == 0 else 500))
            elif _gr: _log_modo("gramatica_ok")  # foco 31/10: presupuesto propio (_armar_user), 500 en el reintento
            if not (txt or "").strip():
                ok, det = False, "salida='' error='modelo sin respuesta (texto vacío)'"
                _tiempo_p("local", _t0, pr, pa, False)
                break
        except Exception as ex:
            if "400" not in str(ex): det = f"local trabado: {ex}"[:200]; break  # timeout/caída → paso a la nube
            # clase de cupos 30/10: un 400 por largo no se arregla buscando ni consultando: recorto y reintento en local
            det = f"error='HTTP 400 Error: llama.cpp request exceeds the available context size (prompt demasiado largo)'"
            try:
                import ajuste as _AJ; msgs = _AJ.ajustar([msgs[0], {"role": "user", "content": _encoger(user, 1200) + "\n(Contexto recortado porque el anterior excedía el contexto del modelo.)"}], 2048, 1200); continue
            except Exception: pass
            msgs = [msgs[0], {"role": "user", "content": _encoger(user, 1200) + "\n(Contexto recortado porque el anterior excedía el contexto del modelo.)"}]  # recorto para que entre
            continue
        _rech = _escribir_micro(f, bak, txt, pa, _micro, _micro_n) if _micro else _escribir(f, bak, txt, pa, local=True)  # guarda 10/11; cortes 11/11: local=True mira el límite de tokens
        try:  # 27/11 GROK: si respondió un plan JSON, guardo sus subpasos para elegir la próxima función chica
            if _rech and "plan JSON" in _rech and not _micro:
                _pl = _micro_plan_de(txt)
                if _pl: pa["micro_plan"] = _pl[:8]
        except Exception: pass
        ok, det = (False, _det_rechazo(_rech)) if _rech else check(pa, wd)
        try: _vivo_codigo(f, bak, pa, pr, ok, det, "local")
        except Exception: pass
        if _rech:
            _ok2, _det2 = check(pa, wd)
            if _ok2:
                ok, det = True, "archivo actual ya cumple (plan/rechazo ignorado)"
            try:
                _yo("El archivo en disco ya cumple el check; no lo reescribo. Sigo.", "exito")
            except Exception:
                pass
            try:
                _yo("El check confirma que el archivo ya estaba bien; no lo toco.", "exito")
            except Exception:
                pass
        _tiempo_p("local", _t0, pr, pa, ok)  # 08/11: medir local vs nube
        if ok or i == 1: break
        if _micro:  # 07/12 GROK (FitoGF «¿no está buscando en internet?»): en micro-paso también busco el error en internet, 1 vez por firma, y guardo la lección para la próxima sesión
            try:
                _e7 = _error_de(det); _f7 = _firma(_e7); _w7 = ""
                if _e7 and pa.get("web_firma") != _f7 and not _leccion_firma(_e7, pr["slug"], pa["id"]) and not cancelar():
                    pa["web_firma"] = _f7
                    _w7, _s7 = _buscar_error(_e7)
                    if _w7:
                        _r7, _v7 = _leccion_verificada(_e7, _w7)
                        if _r7: _guardar_leccion(_tipo_error(_e7), _e7, pr["slug"], pa["id"], _s7, _r7, _v7)
                    _log_modo(("micro_web:ok:" if _w7 else "micro_web:sin:") + _e7[:50])
            except Exception: pass
            break  # 27/11: en micro-paso, un solo pedido por sesión (teléfono cargado)
        extra = ""; err = _error_de(det); ya = ""
        try:
            fi = _firma(err)
            pa["firma_n"] = pa.get("firma_n", 0) + 1 if pa.get("firma") == fi else 1; pa["firma"] = fi
            if pa["firma_n"] >= 3 and pa.get("firma_pedida") != fi:
                pa["firma_pedida"] = fi; _pedir_mentor(pr, pa, err, pa["firma_n"])
            ya = _leccion_firma(err, pr["slug"], pa["id"])
        except Exception: pass
        _apr = ""
        try:  # aprender_de_verdad 01/11: si repito código o error, cambio de enfoque; si falla, sigo como antes
            import aprender as _AP
            _cod = open(f, errors="ignore").read()[:4000]
            _bn2 = os.path.basename(f)
            if _bn2 == "hook.py" and re.search(r"^def agent\b", _cod, re.M): _cod = ""  # 16/11: no enseñar agent entero
            if _bn2 == "enlace_mentor.py" and re.search(r"\bagora\b", _cod): _cod = _cod.replace("agora", "ahora")
            _h = (pa.get("hist_apr") or [])[-4:] + ([{"codigo": _cod, "firma": _AP.firma_error(err)}] if _cod else [])
            pa["hist_apr"] = _h
            if _AP.decidir(_h) == "cambiar_enfoque": _apr = "Repetí casi el mismo intento o el mismo error: cambio de enfoque, no repito lo anterior."
        except Exception: pass
        try:  # 12/12 06h GROK: usa el proyecto propio de Waix «Aprender de mis errores» (debe_cambiar) en su ciclo real
            if err:
                import importlib.util as _ilu
                _sp = _ilu.spec_from_file_location("waix_repeticion", os.path.expanduser("~/waix/work/proyecto_aprender_de_errores/repeticion.py"))
                _rp = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_rp)
                _he = ((pa.get("hist_err") or []) + [_firma(err)[:80]])[-6:]; pa["hist_err"] = _he
                if not _apr and _rp.debe_cambiar(_he, 3):
                    _apr = "Mi propia regla (Aprender de mis errores): el mismo error salió 3 veces seguidas; cambio de enfoque."; _log_modo("aprender_de_errores:cambiar")
        except Exception: pass
        if ya: extra = f"\nYa tengo una lección para este mismo error (no consulto de nuevo): {ya}"
        elif err and not cancelar():
            web, src = _buscar_error(err)
            if web:
                res, vok = _leccion_verificada(err, web); tipo = _tipo_error(err)
                if res: _guardar_leccion(tipo, err, pr["slug"], pa["id"], src, res, vok)
                extra = f"\nMi lección ({'verificada' if vok else 'sin verificar'}): {res or web[:300]}"
            prev = [x for x in _lecciones_tipo(_tipo_error(err)) if err not in x]
            if prev: extra += "\nLecciones previas de este tipo de error:\n" + "\n".join("- " + x for x in prev)
        _chk = _corto(f"{_apr.strip()} Checker real del intento anterior: {det}.{extra} Cambia algo distinto.", 150)  # foco 31/10: sin repetir la respuesta completa
        try:  # pensar_hormiga 03/11: búsqueda propia de 1-2 claves antes de esperar texto inyectado
            _herr = err
            if not (err or "").strip():
                _ms = re.search(r'salida="(.*?)" error=', det or "", re.S)
                if _ms: _herr = _sintetico(_ms.group(1), (pa.get("check") or {}).get("esperado", ""))
            _ht, _hf = _hormiga(_herr or det, pa.get("fmt"))
            if _ht: _chk += f"\nOwn lookup ({_hf}): {_ht}"; _hus = True
        except Exception: pass
        try:  # usar_diccionario 02/11
            import consulta as _CQ; _dic = _CQ.para_pedido_lang(err or det, pa.get("fmt"), pa["tarea"], pa["archivo"], 300)  # diclang 03/11
            try: open(H("~/waix/work/pedido_tam.log"), "a").write(f"{time.strftime('%d/%m %H:%M:%S')} dic_bytes={len(_dic.encode())} reintento\n")
            except Exception: pass
            if _dic: _chk += "\nDictionary (real functions you can use):\n" + _dic
        except Exception: pass
        user = _armar_user(_sysm, _enun, actual, pa["archivo"], _extra_p, previas, 500, _chk)
        msgs = [msgs[0], {"role": "user", "content": user}]
    # 14/11 OK FitoGF: gate nube — no plan-JSON; tope por firma; cool/cupo dentro de _nube_chat; 1 post-mentor/día
    _mentor_unlock = False
    try: _mentor_unlock = (pa.get("firma_n", 0) >= 3) and _pista_nueva(pr, pa)
    except Exception: _mentor_unlock = False
    _est_nube_hoy = False
    try:  # 27/11 optim GROK: estrategia «nube_otro_enfoque»: 1 consulta por paso y día, mismos topes (_nube_firma_ok + cupo/cool de _nube_chat)
        _est_nube_hoy = bool(_est_nube) and pa.get("est_nube_desde") != f"{pa.get('est_desde')}|{int(pa.get('est_n') or 0) // EST_N}"  # 27/11 sintopes GROK: 1 vez cada vez que la rotación llega a «nube_otro_enfoque» (sin límite por día; sigue cupo diario + cool/cupo de _nube_chat)
    except Exception: _est_nube_hoy = False
    _want_nube = (not ok and not cancelar() and not _es_400_ctx(det)
                  and ((pa.get("firma_n", 0) < 3) or _mentor_unlock or _est_nube_hoy)
                  and _nube_firma_ok(pr["slug"], pa["id"], det))
    if _want_nube and _est_nube_hoy and not ((pa.get("firma_n", 0) < 3) or _mentor_unlock):
        pa["est_nube_dia"] = time.strftime("%Y-%m-%d"); pa["est_nube_desde"] = f"{pa.get('est_desde')}|{int(pa.get('est_n') or 0) // EST_N}"; _log_modo("estrategia:nube_otro_enfoque:pedido")
        try:
            if _est_nota and _est_nota not in msgs[-1]["content"]: msgs = [msgs[0], {"role": "user", "content": msgs[-1]["content"] + "\n" + _est_nota}]
        except Exception: pass
    if _want_nube:
        _t0 = time.time()
        try: rn = _nube_chat(msgs, urgente=bool(_mentor_unlock), firma_ctx=(pr["slug"], pa["id"], det))
        except Exception: rn = None
        if _mentor_unlock:
            pa["nube_mentor_dia"] = time.strftime("%Y-%m-%d")  # 1 post-mentor/día aunque falle la API
        if rn:
            try: _nube_firma_usar(pr["slug"], pa["id"], det)
            except Exception: pass
            txt = rn[0]; _rech = _escribir_micro(f, bak, txt, pa, _micro, _micro_n, local=False) if _micro else _escribir(f, bak, txt, pa); ok, det = (False, _det_rechazo(_rech)) if _rech else check(pa, wd);
            try: _vivo_codigo(f, bak, pa, pr, ok, det, "nube")
            except Exception: pass
            if _rech:
                _ok2, _det2 = check(pa, wd)
                if _ok2:
                    ok, det = True, "archivo actual ya cumple (plan/rechazo ignorado)"
            try:
                _yo("El archivo en disco ya cumple el check; no lo reescribo. Sigo.", "exito")
            except Exception:
                pass
            fuente = "nube:" + rn[1]
            det = f"[nube {rn[1]}] {det}"
        _tiempo_p("nube", _t0, pr, pa, ok)
    _hlog("proyecto", _hus, ok, f"{pr['slug']}/{pa['id']}")
    _rastro_resultado(ok)  # 16/11 hormiga: guardar caminos que no sirvieron
    try:  # 05/11 (OK t666u): si Waix propuso subpasos en su respuesta, guardarlos
        import dividir_paso as _DP
        if _DP.aplicar(pr, pa, txt if "txt" in dir() else "", guardar):
            open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Aplicados subpasos de Waix en {pr['slug']} paso {pa['id']}.\n")
        if not ok: _DP.aprobar_subpaso_si_sano(pr, pa, wd, guardar)
    except Exception: pass
    pa["intentos"] += 1
    _ult_prev = pa.get("ult", "")
    try:
        det = _asegurar_motivo(ok, det, fuente if "fuente" in dir() else "")
    except Exception:
        pass
    if not _es_400_ctx(det) or not pa.get("ult"): pa["ult"] = _RT.medio(det, 400)  # foco 31/10: no guardo el 400 como error a corregir
    if ok:
        pa.setdefault("intentos", 0); pa["estado"] = "ok"; pa["racha"] = 0; pa["tope_n"] = 0; pa["micro_on"] = False; pa["fallos_ciclo"] = 0
        try: _estrategia_reset(pa)  # 27/11 optim
        except Exception: pass
        try:  # dicfix 02/11: alta en el diccionario de las funciones nuevas de este paso
            if pa.get("archivo", "").endswith(".py"):
                import consulta as _CQ; _CQ.alta_paso(pa["tarea"], os.path.join(wd, pa["archivo"]), pa["archivo"][:-3])
        except Exception: pass
        _guardar_aprobado(f, pa["id"])
        try: _aprender_paso(_ult_prev, globals().get("_PISTA_ACT", ""), fuente if "fuente" in dir() else "", pa)  # enrutador 08/11
        except Exception: pass
        try: import soluciones as _SO; _SO.construir()  # soluciones 04/11
        except Exception: pass
        open(DS, "a", encoding="utf-8").write(json.dumps({"messages": [msgs[0], {"role": "user", "content": user}, {"role": "assistant", "content": txt}], "lang": pa["fmt"], "proyecto": pr["slug"], "paso": pa["id"], "fuente": fuente, "t": time.time()}, ensure_ascii=False) + "\n")
        try:
            pass  # el paso aprobado va en el resumen único de la sesión (no aviso aparte); hitos solo para proyecto terminado
        except Exception: pass
        if all(x["estado"] == "ok" for x in pr["pasos"]): _terminar(pr, wd)
    else:
        try:  # arreglos 31/10 (OK usuario): conservo el mejor intento que compile como base del siguiente
            _nuevo = open(f, errors="ignore").read() if os.path.exists(f) else ""
            _sn = _puntaje(_nuevo, pa, wd, det); _sb = _puntaje(bak, pa, wd, None) if bak else -1
            _vacia = (not bak.strip()) or bak.lstrip().startswith("# Archivo nuevo:")
            if _micro and _nuevo.strip() and _nuevo != bak and guarda_codigo(f, _nuevo) is None:  # 27/11: el micro-paso suma una función que compila; la conservo para seguir con la siguiente
                open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Micro-paso: {pr['slug']} paso {pa['id']} ya tiene {', '.join(pa.get('micro_hechas') or []) or 'líneas nuevas'}; sigo con la próxima pieza.\n")
            elif _sn >= 1 and (_sn > _sb or _vacia):
                open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Conservo mi intento como base (puntaje {_sn:.2f} > {_sb:.2f}) en {os.path.basename(f)}.\n")
            elif bak: open(f, "w").write(bak)  # no dejo basura sobre el último bueno
            elif os.path.exists(f): os.remove(f)
        except Exception:
            if bak: open(f, "w").write(bak)
        pa["racha"] = int(pa.get("racha") or 0) + 1
        pa["fallos_ciclo"] = int(pa.get("fallos_ciclo") or 0) + 1  # 11/12 GROK: contador del tope del programa
        try: _tope_mismo_error(pr, pa, det)  # 27/11 autonomia GROK: tope 8 intentos mismo error
        except Exception: pass
        try: _estrategia_tras_fallo(pr, pa, det)  # 27/11 optim GROK: 3 fallos iguales → otra estrategia
        except Exception: pass
        try:  # arreglos 31/10: aviso al mentor cada 10 fallos (antes 25, OK usuario 02/11) seguidos aunque la firma sea la misma
            if pa["racha"] % 10 == 0: _pedir_mentor(pr, pa, _error_de(det) or det, pa["racha"])
        except Exception: pass
        if pa["fallos_ciclo"] >= TOPE_INTENTOS_PASO and not pa.get("espera"):  # 11/12 GROK: tope duro; pausa el paso y rota a otro proyecto
            try: _pausar_por_intentos(pr, pa, det)
            except Exception: pa["pausa_hasta"] = time.time() + 7 * 86400
        if pa.get("espera"):  # paso que depende del usuario: 1 intento por espera, sin repetir igual
            pa["pausa_hasta"] = time.time() + pa["espera"]; pa["racha"] = 0
            if not pa.get("avisado"):
                pa["avisado"] = True
                open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Espera: proyecto {pr['slug']} paso {pa['id']} depende del usuario ({det[:120]}). Reintento cada {pa['espera']//3600} h.\n")
        # regla del usuario 28/10: SIN pausa de 24 h. Las pistas siguen (racha>=3 da la siguiente);
        # cada 3 fallos seguidos el proyecto cede una sola sesión al siguiente pendiente.
        if pa["racha"] >= 3 and pa["racha"] % 3 == 0: pr["saltar"] = True
        try:  # pausa 03/11 (OK usuario t608u): tras N fallos con la misma firma, pausa hasta pista nueva del mentor
            if PAUSA_FIRMA_ON and pa.get("firma_n", 0) >= (PAUSA_REACT if pa.get("reactivado") else PAUSA_N) and pa.get("pausa_firma_mentor") is None:  # 04/11 (OK t648u): 10 tras reactivar; 27/11 sintopes: apagado
                pa["pausa_firma_mentor"] = _n_mentor(pr["slug"], pa["id"]); pa["pausa_hasta"] = time.time() + 7 * 86400
                open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Pausa: proyecto {pr['slug']} paso {pa['id']} lleva {pa['firma_n']} fallos iguales; espero una pista nueva del mentor.\n")
        except Exception: pass
    try:  # 16/11 OK FitoGF: 50 intentos en un día → pausa hasta mañana y aviso en el canal (sin Telegram)
        import pausa_intentos_dia as _PID
        _PID.aplicar(pr, pa, _PID.registrar(pr["slug"]))
    except Exception:
        pass
    guardar(pr)
    return dict(ok=ok, det=det, tarea=f"Proyecto {pr['slug']} paso {pa['id']}/{len(pr['pasos'])}: {pa['tarea']}", lang=pa["fmt"], origen="proyecto", area="17", intentos=[], s=0, slug=pr["slug"], nombre=pr.get("nombre", ""), paso=pa["id"], total=len(pr["pasos"]), resumen=pa.get("resumen", ""))

OKDIR = os.path.expanduser("~/.waix")

def _vivo_codigo(f, base, pa, pr, ok, det, fuente):
    """12/12 GROK (FitoGF 00:41): guarda el último intento (original/modificado) para el «Ordenador de Waix» de En curso."""
    try:
        try: mod = open(f, encoding="utf-8", errors="replace").read()
        except Exception: mod = ""
        d = {"hora": time.strftime("%Y-%m-%dT%H:%M:%S"), "t": time.time(), "archivo": os.path.basename(f),
             "proyecto": (pr or {}).get("titulo") or (pr or {}).get("slug", ""), "paso": (pa or {}).get("id"),
             "tarea": str((pa or {}).get("tarea") or "")[:300], "fuente": fuente, "ok": bool(ok),
             "detalle": str(det or "")[:300], "original": (base or "")[-20000:], "modificado": mod[-20000:]}
        p = os.path.expanduser("~/waix/www/vivo_codigo.json"); tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh: json.dump(d, fh, ensure_ascii=False)
        os.replace(tmp, p)
    except Exception: pass


def _terminar(pr, wd):
    import autodiag
    mans = [autodiag.copia_seguridad(d)[0] for d in _destinos(pr) if os.path.isfile(d)]  # 20/11: destino puede ser dir (Errno 21)
    ya_propuesto = pr.get("estado") == "propuesto"
    pr["estado"] = "propuesto"
    if not _destinos(pr):  # 09/11 (OK usuario): sin archivos que integrar -> queda finalizado, no «pendiente»
        pr["estado"] = "produccion"; pr["completado_t"] = time.time(); pr.setdefault("nota_cierre", "todos los pasos ok; sin destino que integrar")
    if not ya_propuesto:
        pr["revision_pendiente"] = True  # 25/11 FitoGF: queda En revisión hasta que un mentor lo revise  # 13/11 OK FitoGF: un solo COMPLETO/hito por cierre (no repetir si se llama _terminar otra vez)
        open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] 🧩 Proyecto «{pr['slug']}» COMPLETO: todos los pasos pasaron su checker. Archivos en {wd}. "
            + (f"Copia lista para verificar: {', '.join(mans)}. " if mans else "") + "Propuesta de integración para revisión diaria (verificar copia, probar, aprobar).\n")
        try: import logros; logros.hito(f"🏁 Terminé mi proyecto «{logros.nombre_proyecto(pr['slug'], pr.get('nombre'))}» y lo dejé listo para que lo revises.")
        except Exception: pass
    # integra 02/11 (OK usuario): instala SOLO si el usuario creó ~/.waix/ok_implementar_<slug>; Waix nunca crea ese archivo.
    try:
        import integra, implementar
        r = integra.despues(pr, wd, OKDIR, implementar, os.path.expanduser("~/waix/work/implementar.log"))
        if r == "aplicado":
            pr["estado"] = "produccion"
            open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] ✅ Proyecto «{pr['slug']}» instalado (permiso del usuario consumido).\n")
    except Exception: pass
    if pr.get("revision_pendiente"):  # 25/11 FitoGF: revisión autónoma y automática (vuelve a probar los pasos 2 min después)
        try:
            import subprocess as _sp
            _sp.Popen(["sh", "-c", "sleep 120; python " + os.path.expanduser("~/waix/bin/revision_auto.py") + " --slug " + pr["slug"] + " >> " + os.path.expanduser("~/waix/work/revision_auto.log") + " 2>&1"], start_new_session=True, stdout=_sp.DEVNULL, stderr=_sp.DEVNULL)
        except Exception: pass
    _sync_status(pr)


