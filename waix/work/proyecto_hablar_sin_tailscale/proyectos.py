#!/usr/bin/env python3
"""Proyectos LOCALES: lo que se puede hacer sin internet, Waix lo hace él, aunque sea lento.
Un pedido se parte en micro-pasos (1 por ejercicio) con checker automático; se trabaja en
~/waix/work/proyecto_<slug>/ (nunca en archivos reales). Pistas graduales tras 3 fallos.
Al terminar: copia_seguridad (manifiesto sha256) + propuesta de integración en para_mentor.md."""
import os, re, json, time, shutil, subprocess
H = os.path.expanduser
import local_llm as L
REP = H("~/.waix/entrenamiento"); PDIR = os.path.join(REP, "proyectos"); PM = os.path.join(REP, "para_mentor.md")
DS = os.path.join(REP, "dataset.jsonl"); PISTAS_MAX = 3
LECCION = "Si algo se puede hacer sin internet, lo hago yo aunque sea lento: lo parto en pasos chicos y los voy resolviendo."
SYS = "Sos Waix trabajando en un proyecto propio, un paso por vez. Respondé SOLO con un bloque ```{fmt} ... ``` con el archivo COMPLETO pedido, sin explicaciones."
os.makedirs(PDIR, exist_ok=True)

def _slug(t): return re.sub(r"[^a-z0-9]+", "_", t.lower())[:40].strip("_") or f"p{int(time.time())}"
def _wd(pr): d = H(f"~/waix/work/proyecto_{pr['slug']}"); os.makedirs(d, exist_ok=True); return d
def guardar(pr): json.dump(pr, open(os.path.join(PDIR, pr["slug"] + ".json"), "w"), ensure_ascii=False, indent=1)
def listar():
    out = []
    for f in sorted(os.listdir(PDIR)):
        if f.endswith(".json"):
            try: out.append(json.load(open(os.path.join(PDIR, f))))
            except Exception: pass
    return out

# ---------- checkers genéricos ----------
def _run(cmd, cwd, to=20):
    try: r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=to); return r.returncode, r.stdout, r.stderr[-300:]
    except subprocess.TimeoutExpired: return 1, "", "timeout"

def _check0(paso, wd):
    c = paso["check"]; f = os.path.join(wd, paso["archivo"])
    if not os.path.exists(f) or not open(f, errors="ignore").read().strip(): return False, "el archivo quedó vacío o no existe"
    src = open(f, errors="ignore").read(); t = c["tipo"]
    if t == "py_func":  # importa el módulo y compara la salida contra datos de prueba
        rc, out, err = _run(["python", "-c", c["prueba"]], wd)
        return rc == 0 and out.strip() == c["esperado"], f"salida={out.strip()[:150]!r} error={err.strip()[-150:]!r}"
    if t == "html_ids":
        falt = [i for i in c["ids"] if not re.search(rf"id=[\"']{i}[\"']", src)]
        return not falt, f"faltan ids: {falt}" if falt else "ids ok"
    if t == "js":
        rc, _, err = _run(["node", "--check", f], wd)
        falt = [r for r in c["regex"] if not re.search(r, src)]
        return rc == 0 and not falt, f"node --check={'ok' if rc == 0 else err.strip()[-120:]}; falta: {falt}"
    if t == "regex":
        malos = [r for r in c.get("no", []) if re.search(r, src, re.S)]; falt = [r for r in c.get("si", []) if not re.search(r, src, re.S)]
        return not malos and not falt, f"sobra: {malos}; falta: {falt}"
    if t == "plan":
        n = len(re.findall(r"^\s*(-|\d+[.)])\s+\S", src, re.M)); return n >= 3, f"pasos en el plan: {n} (mínimo 3)"
    if t == "compila":
        if f.endswith(".py"): rc, _, err = _run(["python", "-m", "py_compile", f], wd)
        elif f.endswith(".js"): rc, _, err = _run(["node", "--check", f], wd)
        else: rc, err = 0, ""
        return rc == 0 and len(src) > 40, f"compila={'ok' if rc == 0 else err.strip()[-150:]}, tamaño={len(src)}"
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
     P(1, "En ventana.py escribí la función hechos(ruta, n) que lee el archivo JSONL de historial y devuelve una lista con los últimos n registros como dicts {tarea, ok, area}, del más nuevo al más viejo.",
       "ventana.py", "python", dict(tipo="py_func", prueba=datos + "import ventana;print(json.dumps(ventana.hechos('h.jsonl',2)))",
       esperado=json.dumps([dict(tarea="t4", ok=True, area="4"), dict(tarea="t3", ok=False, area="4")])),
       f"Formato de cada línea de historial_ejercicios.jsonl:\n{hist_fmt}",
       ["¿Leés el archivo línea por línea con json.loads?", "¿Te quedás con los últimos n y los das vuelta?", "Cada elemento debe tener solo las claves tarea, ok y area."]),
     P(2, "Agregá a ventana.py (mantené hechos) la función proximos(ruta_cola, n) que devuelve una lista con el texto de los próximos n desafíos de la cola: usa 'tarea' o, si no está, 'desafio'.",
       "ventana.py", "python", dict(tipo="py_func", prueba=datos + "import ventana;print(json.dumps(ventana.proximos('c.jsonl',5)))", esperado=json.dumps(["p1", "p2"])),
       f"Formato de desafios_mentor.jsonl:\n{cola_fmt}", ["¿Qué devolvés si una línea no tiene 'tarea'?", "dict.get acepta un valor por defecto.", "Devolvé solo strings, no dicts."]),
     P(3, "Escribí ventana.html: un fragmento <div id=\"ventanaEntreno\"> con tres secciones con ids vHechos, vEnCurso y vProximos (títulos Hechos / En curso / Próximos) y un botón para cerrar.",
       "ventana.html", "html", dict(tipo="html_ids", ids=["ventanaEntreno", "vHechos", "vEnCurso", "vProximos"]),
       f"Así es el backstage actual (estilo a imitar):\n{bs}", ["¿Están los cuatro id escritos exactamente así?", "Cada sección es un elemento con atributo id.", "Mirá mayúsculas: vEnCurso no es venCurso."]),
     P(4, "Escribí ventana.js: una función cargarVentana() que hace fetch('/api/entreno') (JSON {hechos:[], en_curso:'', proximos:[]}) y llena vHechos, vEnCurso y vProximos; y que se repite cada 5 segundos con setInterval.",
       "ventana.js", "javascript", dict(tipo="js", regex=[r"function\s+cargarVentana|cargarVentana\s*=", r"fetch\(\s*['\"]/api/entreno", r"setInterval", r"vHechos", r"vEnCurso", r"vProximos"]),
       "Los ids están en ventana.html (paso 3). Las demás vistas del backstage usan document.getElementById.",
       ["¿node --check acepta tu archivo?", "¿Usás los tres ids y la URL exacta?", "setInterval recibe la función y los milisegundos."]),
     P(5, "En index.html (es una COPIA de trabajo): sacá el botón '🏋️ Entrenar' del menú y ponelo en la barra de pestañas del backstage, con onclick que abra la ventana (abrirVentana()) en vez de mandar /entrenar. Ojo: el archivo usa %% para los porcentajes (es plantilla).",
       "index.html", "html", dict(tipo="regex", no=[r"text:'/entrenar'"], si=[r"bsTabCode.*?abrirVentana\(\)", r"🏋️"]),
       f"Menú actual:\n{menu}\nPestañas del backstage:\n{bs}", ["¿Quedó todavía algún botón que mande /entrenar?", "El botón nuevo va después de la pestaña 💻 Código.", "Mantené el %% en los estilos."]),
     P(6, "Propuesta de endpoint (NO tocás la API): en endpoint.py escribí la función datos_entreno() que devuelve el dict {hechos, en_curso, proximos} usando hechos() y proximos() de ventana.py; en_curso es el último 'tarea' del historial o ''.",
       "endpoint.py", "python", dict(tipo="py_func", prueba=datos + "import endpoint,ventana;d=endpoint.datos_entreno('h.jsonl','c.jsonl');print(sorted(d))",
       esperado="['en_curso', 'hechos', 'proximos']"),
       "Firma sugerida: datos_entreno(ruta_hist, ruta_cola). Importá ventana.", ["¿El dict tiene exactamente esas tres claves?", "¿Importás ventana?", "Reutilizá hechos() y proximos()."]),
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
     _P(ini, "Agregá a ventana.py (mantené lo anterior) tareas_proyectos(carpeta): lee cada .json de la carpeta de proyectos y devuelve {pendientes, en_curso, hechas} con textos 'slug: tarea del paso'. En un proyecto activo, el PRIMER paso pendiente va a en_curso y los demás pendientes a pendientes; los pasos 'ok' van a hechas. Si el proyecto no está activo, todos sus pasos van a hechas. Ordená los archivos por nombre.",
        "ventana.py", "python", dict(tipo="py_func", prueba=datos + "import ventana;print(json.dumps(ventana.tareas_proyectos('pr'),sort_keys=True))",
        esperado=json.dumps(dict(en_curso=["reset: reset_estado"], hechas=["reset: traba", "viejo: a"], pendientes=["reset: http"]), sort_keys=True)),
        f"Cada archivo de ~/.waix/entrenamiento/proyectos/ es así:\n{proy}",
        ["¿Recorrés sorted(os.listdir(carpeta)) y solo los .json?", "Llevá una bandera para saber si ya pusiste un paso en en_curso en ese proyecto.", "El texto es f\"{slug}: {tarea}\"."]),
     _P(ini + 1, "Agregá a ventana.py tareas(carpeta, ruta_progreso, actual): junta tareas_proyectos con los retos de progreso.json: cada autodiag con ok True va a hechas ('autodiag_a'), con ok False a pendientes; la maestría va a en_curso como 'maestría WaixOS nivel N'; si actual (el ejercicio o STEP actual) no está vacío va PRIMERO en en_curso. Devuelve {pendientes, en_curso, hechas}.",
        "ventana.py", "python", dict(tipo="py_func", prueba=datos + "import ventana;d=ventana.tareas('pr','prog.json','vocales');print(d['en_curso'],d['pendientes'],d['hechas'])",
        esperado="['vocales', 'reset: reset_estado', 'maestría WaixOS nivel 2'] ['reset: http', 'autodiag_b'] ['reset: traba', 'viejo: a', 'autodiag_a']"),
        f"Formato de ~/.waix/entrenamiento/progreso.json (solo lo que importa):\n{prog}",
        ["¿Reutilizás tareas_proyectos y después agregás?", "Si progreso.json no tiene la clave, usá .get(..., {}).", "actual va con insert(0, ...) solo si no está vacío."]),
     _P(ini + 2, "En la COPIA de waix-api.py agregá GET /api/tareas que devuelva con self._json(200, ...) el dict {pendientes, en_curso, hechas} (podés importar ventana o copiar tu función), usando STEP[0] como actual. Que compile y no borres rutas.",
        "waix-api.py", "python", dict(tipo="regex", compilar="py", si=[r"/api/tareas[\s\S]{0,900}_json\(\s*200", r"/api/tareas[\s\S]{0,900}(pendientes|tareas\()", r"/api/tareas[\s\S]{0,900}STEP\[0\]", r"/api/events", r"/api/status"], no=[]),
        "Las rutas GET de tu API están en do_GET y responden con self._json(200, {...}), por ejemplo /api/events.",
        ["¿La ruta está en do_GET y no en do_POST?", "Mirá cómo hace return self._json(200, ...) /api/events.", "Pasá STEP[0] como 'actual'."]),
     _P(ini + 3, "En la COPIA de index.html agregá en el Backstage, junto a '📋 Eventos' y '💻 Código', una pestaña '✅ Tareas' que muestre un div con tres listas (ids tPendientes, tEnCurso, tHechas, títulos Pendientes / En curso / Hechas) llenadas con fetch('/api/tareas') y refrescadas con setInterval. No borres nada.",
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
    return sal == esp, f"esperado={esp} salida={sal} error={er[-200:]!r}"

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
    casos_lf = [("contame un chiste corto", "LOCAL 0"), ("explicame que es la fotosintesis", "LOCAL 0"), ("preguntale a la colmena si el cafe es sano", "NUBE 1")]
    pasos = [
     _P(1, "Leé tu función agent() y escribí localizar.md: una lista con '-' de cada lugar donde agent() usa la nube (nombre de la función que llama y número de línea), y cuál camino hay que conservar.",
        "localizar.md", "markdown", dict(tipo="regex", si=[r"cloud_chat", r"\b7\d\d\b", r"(?i)colmena"], no=[]),
        f"Tu código real (waix-api.py, función agent):\n{ag}",
        ["¿Buscaste todas las veces que aparece una función con 'cloud' en el nombre?", "Cada ítem necesita el número de línea que ves a la izquierda.", "Lo que se conserva es lo que consulta a varias IAs."]),
     _P(2, "Escribí localfirst.py con la función es_local_first(texto) -> bool: True si el pedido lo tenés que resolver vos con tu modelo local; False solo si el usuario pide la colmena.",
        "localfirst.py", "python", dict(tipo="py_func", prueba="import localfirst as l;print([l.es_local_first(t) for t in ['hola','Preguntale a la COLMENA algo','haceme un resumen']])", esperado="[True, False, True]"),
        "La colmena tiene su propio botón 🐝 y endpoint /api/colmena; si en el chat alguien la nombra, ese pedido puede ir a la nube.",
        ["¿Comparás sin importar mayúsculas?", "Un 'in' sobre el texto en minúsculas alcanza.", "Devolvé un bool, no un string."]),
     _P(3, "Escribí hook.py: un fragmento de código (no una función completa) que va DENTRO de agent(), justo antes de 'if wants_code(text) and is_online():'. Si es_local_first(text), respondé con local_chat y devolvé {'reply':..., 'tools': notes}; si no, no hagas nada (sigue el camino de siempre).",
        "hook.py", "python", dict(tipo="hook", casos=casos_lf),
        f"Variables disponibles en ese punto: text, ctx (resultados web si el usuario pidió buscar), notes (lista), low. local_chat(texto) devuelve un string o None. Importá tu módulo con 'from localfirst import es_local_first'.\n{ag}",
        ["¿Tu fragmento usa la misma indentación que el resto de agent()?", "Si local_chat devuelve None, ¿qué debería pasar?", "Pasale ctx + text a local_chat cuando hay resultados web."]),
    ]
    return dict(slug="local_first", pedido="Aunque haya internet, resolvé los pedidos con tu modelo local; la nube solo para la colmena y la mentoría (y búsqueda web pedida explícitamente / Telegram)",
                creado=time.time(), estado="activo", pasos=pasos, copiar=[_API], destino=[_API])

def proyecto_pedidos():
    ag = _snip_func("~/waix/bin/waix-api.py", "agent", 60)
    br = next((l for l in open(_API, errors="ignore").read().splitlines() if l.startswith("BUILD_RE")), "")
    casos = [("crea un script que cuente archivos en una carpeta", "PROYECTO 0"), ("tenes tareas pendientes?", "LOCAL 0"), ("contame un chiste", "LOCAL 0"), ("preguntale a la colmena si llueve", "NUBE 1")]
    pasos = [
     _P(1, "Escribí tareas.py con es_tarea(texto) -> bool: True si el texto es un pedido de trabajo (crear, programar, arreglar, instalar...), False si es una pregunta o charla. Las preguntas que terminan en '?' NO son tareas.",
        "tareas.py", "python", dict(tipo="py_func", prueba="import tareas as t;print([t.es_tarea(x) for x in ['crea un script de backup','tenes tareas pendientes?','hola','arregla el boton de audio']])", esperado="[True, False, False, True]"),
        f"Tu regex actual de pedidos de trabajo:\n{br}",
        ["¿Qué pasa con 'tenes tareas pendientes?' en tu regex?", "Mirá primero si termina en '?'.", "re.search con re.I, después el chequeo del '?'."]),
     _P(2, "Escribí respuesta.py con mensaje(n) -> str: la respuesta honesta al usuario cuando partís su pedido en n pasos locales. Tiene que decir que no podés hacerlo de una con tu modelo local, cuántos pasos son y que avisás por Telegram.",
        "respuesta.py", "python", dict(tipo="py_func", prueba="import respuesta as r,re;m=r.mensaje(4);print(bool(re.search('(?i)no puedo hacerlo de una',m)) and '4' in m and 'Telegram' in m)", esperado="True"),
        "Ejemplo del tono: 'No puedo hacerlo de una con mi modelo local; lo partí en N pasos y lo voy haciendo en mis entrenamientos, te aviso por Telegram'.",
        ["¿Usás n dentro del texto (f-string)?", "¿Está la palabra Telegram con T mayúscula?", "Copiá la frase del contexto y reemplazá N."]),
     _P(3, "Escribí hook.py: fragmento que va DENTRO de agent() antes de 'if wants_code(text) and is_online():'. Si NO es colmena: si es_tarea(text) -> devolvé {'reply': proyectos.respuesta_pedido(text), 'tools': notes}; si no, respondé con local_chat. Si es colmena, no hagas nada.",
        "hook.py", "python", dict(tipo="hook", casos=casos),
        f"Disponibles: text, ctx, notes, low. Importá 'import proyectos', 'from tareas import es_tarea' y, si querés, 'from localfirst import es_local_first' (o chequeá 'colmena' vos).\n{ag}",
        ["¿Chequeás la colmena ANTES que la tarea?", "proyectos.respuesta_pedido ya crea el proyecto y arma el texto.", "Mantené la indentación de 4 espacios del cuerpo de agent()."]),
    ]
    return dict(slug="pedidos_a_proyecto", pedido="Cuando te piden una tarea, partila en un proyecto local de micro-pasos y respondé honestamente, en vez de mandarla a la nube",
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
     _P(1, "Escribí ahorro.py con activar(ruta_flag, apagar_modelo, reposo_off): guarda en ruta_flag un JSON {\"on\": true, \"t\": <hora>}, llama a reposo_off() (pausa tus entrenamientos) y a apagar_modelo() (baja llama-server). Las dos son funciones que recibe como parámetro.",
        "ahorro.py", "python", dict(tipo="py_func", prueba="import ahorro,json;c=[];ahorro.activar('f.json',lambda:c.append('m'),lambda:c.append('r'));print(json.load(open('f.json'))['on'],sorted(c))", esperado="True ['m', 'r']"),
        "Ya tenés: reposo.set_activo(False) para pausar entrenamientos y local_llm.bajar() para el modelo. Acá solo los recibís como parámetros.",
        ["¿Escribís el archivo con json.dump?", "¿Llamás a las dos funciones que recibís?", "El orden de los parámetros es ruta, apagar_modelo, reposo_off."]),
     _P(2, "Agregá a ahorro.py (mantené activar) desactivar(ruta_flag, reposo_on) que guarda {\"on\": false} y llama reposo_on(), y activo(ruta_flag) -> bool (False si el archivo no existe).",
        "ahorro.py", "python", dict(tipo="py_func", prueba="import ahorro,json;c=[];ahorro.activar('f.json',lambda:None,lambda:None);a=ahorro.activo('f.json');ahorro.desactivar('f.json',lambda:c.append('r'));print(a,ahorro.activo('f.json'),ahorro.activo('no.json'),c)", esperado="True False False ['r']"),
        "Es el interruptor para apagar el modo ahorro.", ["¿Qué pasa si el archivo no existe?", "os.path.exists antes de abrir.", "activo devuelve el valor de 'on'."]),
     _P(3, "En index.html (COPIA de trabajo) agregá al menú (topDropdownContent) un botón '🔋 Ahorro' que haga fetch('/api/ahorro', POST) y muestre la respuesta. No borres los otros botones. Mirá cómo escriben los porcentajes los botones vecinos (es plantilla).",
        "index.html", "html", dict(tipo="regex", si=[r"topDropdownContent[\s\S]{0,3000}🔋", r"/api/ahorro", r"Bóveda", r"Backstage"], no=[r"🔋[^\n]*[^%]%[^%]"]),
        f"Menú actual:\n{menu}", ["¿Está el botón dentro del div del menú?", "Copiá el estilo de un botón vecino.", "En los botones del menú el % va doble."]),
     _P(4, "En watchdog.sh (COPIA) hacé que, si existe ~/.waix/ahorro.json con \"on\": true, NO lance reposo.py y revise el cuerpo cada 3600 s en vez de 600.",
        "watchdog.sh", "sh", dict(tipo="regex", compilar="sh", si=[r"ahorro", r"3600", r"reposo\.py", r"cuerpo\.py"], no=[]),
        f"Tu watchdog.sh real:\n{wdog}", ["¿sh -n acepta tu archivo?", "grep -q '\"on\": true' sobre el archivo te da la condición.", "Usá una variable para el intervalo del cuerpo."]),
     _P(5, "En telegram.py (COPIA) hacé que, con el modo ahorro activo, el bucle espere más entre consultas (por ejemplo time.sleep(30) en vez de 1).",
        "telegram.py", "python", dict(tipo="regex", compilar="py", si=[r"ahorro", r"sleep\(\s*[1-9]\d+[^\n]*ahorro|ahorro[\s\S]{0,300}sleep\(\s*[1-9]\d+"], no=[]),
        "El bucle principal llama getUpdates y al final hace time.sleep(1).\n" + tg, ["¿Compila?", "Leé el flag en cada vuelta, no una sola vez.", "Elegí la espera según el flag."]),
     _P(6, "Propuesta de endpoint (NO tocás la API): endpoint_ahorro.py con manejar(on, ruta_flag, apagar_modelo, reposo_off, reposo_on) que usa ahorro.activar/desactivar y devuelve un texto honesto para el usuario.",
        "endpoint_ahorro.py", "python", dict(tipo="py_func", prueba="import endpoint_ahorro as e,ahorro;n=lambda:None;a=e.manejar(True,'f.json',n,n,n);x=ahorro.activo('f.json');b=e.manejar(False,'f.json',n,n,n);print(x,ahorro.activo('f.json'),bool(a) and bool(b))", esperado="True False True"),
        "Importá ahorro. El texto debe decir qué hiciste (entrenamientos pausados, modelo apagado) o que lo desactivaste.",
        ["¿Devolvés un string en los dos casos?", "on=True → activar, si no → desactivar.", "Pasá los parámetros en el mismo orden."]),
    ]
    A = [H("~/waix/www/index.html"), H("~/waix/bin/watchdog.sh"), H("~/waix/bin/telegram.py")]
    return dict(slug="ahorro_bateria", prioridad=0, urgente=True, pedido="Urgente: botón para ahorrar batería en el menú; al activarlo detenés todos tus entrenamientos y bajás el consumo al máximo",
                creado=time.time(), estado="activo", pasos=pasos, copiar=A, destino=A)

def proyecto_cupo():
    """Reserva de cupo de internet para urgencias (pedido del usuario 27/10 18:05)."""
    col = open(H("~/waix/bin/colmena.py"), errors="ignore").read()
    provs = sorted(set(re.findall(r"(gemini|groq|openrouter|mistral|cerebras|cohere|together|huggingface)", col, re.I)), key=str.lower)
    pasos = [
     _P(1, "Escribí cupo.py con registrar(estado, proveedor, hoy): estado es un dict; suma 1 al uso del proveedor en el día 'hoy' y si cambió el día reinicia los contadores. Devuelve el uso actual.",
        "cupo.py", "python", dict(tipo="py_func", prueba="import cupo;e={};[cupo.registrar(e,'groq','d1') for _ in range(3)];cupo.registrar(e,'gemini','d1');a=cupo.registrar(e,'groq','d1');b=cupo.registrar(e,'groq','d2');print(a,b)", esperado="4 1"),
        f"Proveedores gratis que usás (colmena.py): {', '.join(provs) or 'gemini, groq, openrouter'}.",
        ["Guardá en el estado el día y un dict de usos.", "Si estado['dia'] != hoy, empezá de cero.", "dict.get(prov, 0) + 1."]),
     _P(2, "Agregá puede_usar(estado, proveedor, urgente, limite, reserva=0.25): lo NO urgente solo pasa mientras uso < int(limite*(1-reserva)); lo urgente pasa mientras uso < limite (la reserva es solo para urgencias).",
        "cupo.py", "python", dict(tipo="py_func", prueba="import cupo;e={}\nn=u=0\nfor _ in range(20):\n    if cupo.puede_usar(e,'groq',False,10): cupo.registrar(e,'groq','d1'); n+=1\nfor _ in range(20):\n    if cupo.puede_usar(e,'groq',True,10): cupo.registrar(e,'groq','d1'); u+=1\nprint(n,u)", esperado="7 3"),
        "Simulación del checker: 20 pedidos normales y después 20 urgentes con límite 10.",
        ["¿Qué devolvés si el proveedor nunca se usó?", "Calculá el tope según urgente o no.", "int(10*0.75) es 7."]),
     _P(3, "Agregá senal(estado, proveedor, codigo): si codigo es 429 o 402, marca ese proveedor agotado por el día, y puede_usar devuelve False para él (aun urgente).",
        "cupo.py", "python", dict(tipo="py_func", prueba="import cupo;e={};cupo.registrar(e,'groq','d1');cupo.senal(e,'groq',429);cupo.senal(e,'gemini',500);print(cupo.puede_usar(e,'groq',True,10),cupo.puede_usar(e,'gemini',False,10))", esperado="False True"),
        "Un 429 es 'demasiados pedidos' y un 402 es 'sin saldo/cupo': no insistas ese día con ese proveedor.",
        ["Guardá un conjunto/lista de agotados en el estado.", "puede_usar mira primero los agotados.", "Un 500 no agota el cupo."]),
     _P(4, "Escribí guardia.py con consultar(estado, proveedor, urgente, limite, llamar, hoy): si no puede_usar → None sin llamar; si puede, registra y devuelve llamar(); si llamar lanza una excepción con atributo code 429/402, avisa con senal y devuelve None.",
        "guardia.py", "python", dict(tipo="py_func", prueba="import guardia,cupo\nclass X(Exception):\n    code=429\nc=[0]\ndef ok():\n    c[0]+=1; return 'R'\ndef mal():\n    raise X()\ne={}\nr=[guardia.consultar(e,'groq',False,4,ok,'d1') for _ in range(5)]\nu=guardia.consultar(e,'groq',True,4,ok,'d1')\nm=guardia.consultar(e,'gemini',True,4,mal,'d1');m2=guardia.consultar(e,'gemini',True,4,ok,'d1')\nprint(r.count('R'),u,m,m2,c[0])", esperado="3 R None None 4"),
        "Esto es lo que después envolvería cada llamada de colmena y mentoría (la colmena se pausa al llegar a la reserva; lo urgente usa la reserva).",
        ["getattr(ex, 'code', None) te da el código.", "Registrá antes o después de llamar, pero una vez.", "Si no podés usar, ni llames."]),
    ]
    A = [H("~/waix/bin/colmena.py"), _API]
    return dict(slug="reserva_cupo_urgencias", prioridad=1, pedido="Guardá cupo de internet para urgencias: lo no urgente (colmena, mentoría) se frena antes de agotar cada proveedor; la reserva es solo para pedidos urgentes",
                creado=time.time(), estado="activo", pasos=pasos, copiar=A, destino=A)

LECCIONES_URG = [
 ("¿Qué hacés si un pedido dice urgente, ya o ahora?", "Si el pedido dice 'urgente', 'ya' o 'ahora' salta la cola: nunca espero cupo ni reintentos de la nube (429), voy local o hago ya la acción segura más simple, primero alivio el problema y le digo al usuario con honestidad qué hice y qué falta."),
 ("¿Cómo usás el cupo de internet?", "Guardo cupo de internet para urgencias: cuento el uso por proveedor y por día (y las señales 429/402); lo no urgente (colmena, mentoría) se frena antes de la reserva (~25%), y esa reserva solo la usa un pedido urgente del usuario."),
]
def leccion_urgencia():
    lp = H("~/.waix/lecciones.md")
    try: ya = open(lp, encoding="utf-8").read()
    except FileNotFoundError: ya = ""
    ds = open(DS, encoding="utf-8").read() if os.path.exists(DS) else ""
    for q, a in LECCIONES_URG:
        if a not in ya: open(lp, "a", encoding="utf-8").write(f"\n- {a}\n")
        if a not in ds:
            open(DS, "a", encoding="utf-8").write(json.dumps({"messages": [{"role": "system", "content": "Sos Waix."}, {"role": "user", "content": q}, {"role": "assistant", "content": a}], "lang": "es", "leccion": True, "t": time.time()}, ensure_ascii=False) + "\n")

def proyecto_reset():
    """Pedido del usuario 27/10 ~20:20: botón 'Reiniciar Waix' para apretar si lo ve trabado."""
    bs = _snip("~/waix/www/index.html", 135, 141)
    pasos = [
     _P(1, "Escribí traba.py con trabado(historial, ahora, n, llama_activa): historial es una lista de (t, step) con la hora y el valor de STEP. Devuelve True si el último STEP no está vacío, quedó IGUAL desde hace más de n segundos y llama_activa es False.",
        "traba.py", "python", dict(tipo="py_func", prueba="import traba as t\nh=[(0,'paso 3/12: pensando…'),(100,'paso 3/12: pensando…'),(900,'paso 3/12: pensando…')]\nprint(t.trabado(h,1000,600,False),t.trabado(h,1000,600,True),t.trabado(h,500,600,False),t.trabado([(0,'a'),(950,'b')],1000,600,False),t.trabado([(0,'')],5000,600,False))", esperado="True False False False False"),
        "Hoy te trabaste con STEP='paso 3/12: pensando…' durante horas sin que llama-server trabajara, y tu API creía estar ocupada.",
        ["¿Desde cuándo vale el STEP actual? Buscá hacia atrás el primer registro con el mismo valor.", "Si STEP está vacío, no estás trabado.", "Compará ahora - t_desde > n y además que llama no esté activa."]),
     _P(2, "Escribí reset.py con reset_estado(estado): estado es un dict con 'STEP' (lista de 1 string), 'COLMENA_JOBS' (lista de 1 int), 'trabajos' (lista de dicts con 'estado'), 'historial' y 'boveda'. Deja STEP en [''], COLMENA_JOBS en [0], marca como 'cancelado' los trabajos con estado 'corriendo', NO toca historial ni boveda, y devuelve cuántos trabajos liberó.",
        "reset.py", "python", dict(tipo="py_func", prueba="import reset\ne=dict(STEP=['paso 3/12: pensando…'],COLMENA_JOBS=[2],trabajos=[{'estado':'corriendo'},{'estado':'ok'},{'estado':'corriendo'}],historial=['h1'],boveda={'k':'v'})\nn=reset.reset_estado(e)\nprint(n,e['STEP'],e['COLMENA_JOBS'],[x['estado'] for x in e['trabajos']],e['historial'],e['boveda'])", esperado="2 [''] [0] ['cancelado', 'ok', 'cancelado'] ['h1'] {'k': 'v'}"),
        "STEP y COLMENA_JOBS son listas de un elemento en tu API (STEP = [\"\"], COLMENA_JOBS = [0]): cambiá el contenido, no reemplaces la lista.",
        ["¿Modificás estado['STEP'][0] en vez de crear una lista nueva?", "Recorré estado['trabajos'] y contá los que estaban 'corriendo'.", "Las claves historial y boveda ni las leas."]),
     _P(3, "Escribí reset_http.py: un servidor mínimo con http.server. Definí ESTADO (dict como el del paso 2) y una clase Handler con do_POST: si self.path == '/api/reset' llama reset.reset_estado(ESTADO) y responde JSON {\"ok\": true, \"liberados\": n}; si no, 404. Con if __name__ == '__main__' arrancá en el puerto de sys.argv[1].",
        "reset_http.py", "python", dict(tipo="py_func", prueba="import subprocess,sys,time,json,urllib.request as u\np=subprocess.Popen([sys.executable,'reset_http.py','8799'])\ntry:\n    r=None\n    for _ in range(30):\n        try: r=json.loads(u.urlopen(u.Request('http://127.0.0.1:8799/api/reset',data=b'{}',method='POST'),timeout=2).read()); break\n        except Exception: time.sleep(0.3)\n    print(r and r.get('ok'))\nfinally:\n    p.kill()", esperado="True"),
        "Es una prueba en otro puerto (8799), nunca en tu API real (8787). Importá reset del paso 2.",
        ["¿Mandás Content-Type y el cuerpo con json.dumps(...).encode()?", "send_response(200), send_header, end_headers y después wfile.write.", "HTTPServer(('127.0.0.1', int(sys.argv[1])), Handler).serve_forever()."]),
     _P(4, "En la COPIA de waix-api.py, dentro de do_POST, agregá la ruta /api/reset: vacía STEP, pone COLMENA_JOBS en 0 (con _CL) y responde {\"ok\": true}. No borres ninguna otra ruta y que compile.",
        "waix-api.py", "python", dict(tipo="regex", compilar="py", si=[r"def do_POST[\s\S]*?/api/reset", r"/api/reset[\s\S]{0,800}STEP\[0\]\s*=\s*[\"']{2}", r"/api/reset[\s\S]{0,800}COLMENA_JOBS\[0\]\s*=\s*0", r"/api/vault/status", r"/api/status"], no=[]),
        "Mirá cómo responden las otras rutas POST de tu API y copiá ese estilo.",
        ["¿Pusiste la ruta dentro de do_POST, después de leer el body?", "Usá 'with _CL:' para tocar COLMENA_JOBS.", "Devolvé con la misma función que usan las otras rutas para mandar JSON."]),
     _P(5, "En la COPIA de index.html agregá en el panel Backstage (div id=backstage, junto a las pestañas) un botón '🔄 Reiniciar Waix' que pida confirm('¿Reiniciar Waix?') y solo si aceptan haga fetch('/api/reset', {method:'POST'}) y muestre el resultado. No borres nada.",
        "index.html", "html", dict(tipo="regex", si=[r"id=\"backstage\"[\s\S]{0,1500}Reiniciar Waix", r"confirm\(", r"fetch\(\s*['\"]/api/reset['\"][\s\S]{0,80}POST", r"bsTabLog", r"Bóveda"], no=[]),
        f"Backstage actual:\n{bs}", ["¿Está el botón dentro del div de Backstage?", "if (!confirm(...)) return; antes del fetch.", "Copiá la clase 'chip' de los botones vecinos."]),
     _P(6, "Opcional: en la COPIA de telegram.py hacé que /reset (solo si uid == c['chat_id'], el dueño) haga POST a http://127.0.0.1:8787/api/reset y conteste el resultado.",
        "telegram.py", "python", dict(tipo="regex", compilar="py", si=[r"/reset", r"/api/reset", r"chat_id"], no=[]),
        "Los comandos de admin ya pasan por admin_cmd solo para el chat del dueño.", ["¿Compila?", "Mirá cómo admin_cmd maneja otro comando.", "urllib.request con method='POST'."]),
    ]
    A = [_API, H("~/waix/www/index.html"), H("~/waix/bin/telegram.py")]
    return dict(slug="boton_reset", prioridad=0, urgente=False, pedido="Un botón de reset de Waix, para que el usuario lo apriete si me ve trabado",
                creado=time.time(), estado="activo", pasos=pasos, copiar=A, destino=A)

LECCIONES_URG.append(("¿Cómo sabés que estás trabado y qué hacés?", "Si me quedo 'pensando' mucho tiempo sin avanzar estoy trabado; el usuario puede reiniciarme con el botón de reset, y yo debo dejar STEP vacío también cuando un paso falla."))

def proyecto_backstage():
    """Pedido 27/10 20:26: que Backstage muestre lo que hago en segundo plano (entrenos, proyectos, maestría, watchdog, Telegram)."""
    evs = _snip_func(_API, "ev", 20)
    pasos = [
     _P(1, "Escribí eventos_bg.py con evento(tipo, texto, ruta='~/.waix/eventos_bg.jsonl'): agrega UNA línea JSON {\"t\": <time.time()>, \"tipo\": tipo, \"texto\": texto} al archivo (expanduser) y no rompe si falla. Agregá leer(ruta, desde=0) que devuelva la lista de dicts con t > desde.",
        "eventos_bg.py", "python", dict(tipo="py_func", prueba="import eventos_bg as e,json\ne.evento('entreno','inicio sesión','ev.jsonl');e.evento('ejercicio_ok','vocales','ev.jsonl')\nL=[json.loads(l) for l in open('ev.jsonl')]\nr=e.leer('ev.jsonl',L[0]['t']-1)\nprint(len(L),L[1]['tipo'],L[1]['texto'],len(r),all('t' in x for x in r),e.leer('ev.jsonl',L[1]['t']+1))", esperado="2 ejercicio_ok vocales 2 True []"),
        "Ya existe ~/.waix/eventos_bg.jsonl: entrenar.log() escribe ahí {t, tipo, texto, fuente}. Usá el mismo formato.",
        ["¿Abrís el archivo en modo 'a' (agregar) y escribís json.dumps + '\\n'?", "Para leer: una línea → json.loads, y filtrá por x['t'] > desde.", "os.path.expanduser sobre la ruta; envolvé la escritura en try/except."]),
     _P(2, "Escribí sesion_eventos.py con registrar_sesion(ejercicios, ev): ejercicios es una lista de dicts {tarea, ok}; llama ev('sesion', 'inicio'), después ev('ejercicio_ok' o 'ejercicio_fallo', tarea) por cada uno y al final ev('sesion', 'fin X/N ok'). Así lo usarían reposo/entreno/proyectos.",
        "sesion_eventos.py", "python", dict(tipo="py_func", prueba="import sesion_eventos as s\nc=[]\ns.registrar_sesion([{'tarea':'a','ok':True},{'tarea':'b','ok':False}],lambda t,x:c.append((t,x)))\nprint(c)", esperado="[('sesion', 'inicio'), ('ejercicio_ok', 'a'), ('ejercicio_fallo', 'b'), ('sesion', 'fin 1/2 ok')]"),
        "ev es una función que recibís (en la app real sería eventos_bg.evento).",
        ["¿Llamás ev al principio y al final, no solo en el bucle?", "Contá cuántos ok hubo para el texto final.", "El texto final es exactamente 'fin X/N ok'."]),
     _P(3, "Escribí mezclar.py con mezclar(api_evs, bg_evs, desde=0): api_evs y bg_evs son listas de dicts con 't'; devuelve una sola lista con los que tienen t > desde, ordenada por t (más viejo primero), marcando cada uno de bg con 'fuente': 'fondo' si no la tiene.",
        "mezclar.py", "python", dict(tipo="py_func", prueba="import mezclar as m\na=[{'t':1,'kind':'chat'},{'t':5,'kind':'tool'}]\nb=[{'t':3,'tipo':'sesion'},{'t':0.5,'tipo':'viejo'}]\nr=m.mezclar(a,b,0.9)\nprint([x['t'] for x in r],r[1].get('fuente'),r[0].get('fuente'))", esperado="[1, 3, 5] fondo None"),
        "Esto es lo que después usaría /api/events: tus eventos de la API más los de ~/.waix/eventos_bg.jsonl.",
        ["sorted(lista, key=lambda x: x['t']).", "Filtrá por desde antes de ordenar.", "Copiá el dict antes de agregarle 'fuente', o usá setdefault."]),
     _P(4, "En la COPIA de waix-api.py, en la ruta GET /api/events, mezclá ev_since(...) con los eventos de ~/.waix/eventos_bg.jsonl (desde 'since'), ordenados por hora. No borres otras rutas y que compile.",
        "waix-api.py", "python", dict(tipo="regex", compilar="py", si=[r"/api/events[\s\S]{0,900}eventos_bg", r"/api/events[\s\S]{0,900}sort", r"ev_since", r"/api/status"], no=[]),
        f"Tu función ev actual:\n{evs}", ["¿Leés el archivo de fondo con try por si no existe?", "Convertí cada línea al mismo formato que usa ev_since (o marcá fuente).", "sorted(..., key=lambda x: x.get('t', 0)) antes de devolver."]),
     _P(5, "Opcional: en la COPIA de index.html, en el render de Backstage, dale un color o ícono distinto a los eventos de fondo según su tipo (ejercicio_ok verde, ejercicio_fallo rojo, sesion/proyecto otro) o un filtro para verlos.",
        "index.html", "html", dict(tipo="regex", si=[r"ejercicio_ok", r"ejercicio_fallo|fallo", r"bs-log", r"Bóveda"], no=[]),
        "La pestaña Eventos dibuja en el div bs-log.", ["Buscá dónde se crea cada línea del log en el JS.", "Un objeto {tipo: color} simplifica.", "Aplicá el color con style.color o una clase."]),
    ]
    A = [_API, H("~/waix/www/index.html")]
    return dict(slug="backstage_completo", prioridad=1, urgente=False, pedido="Que el Backstage muestre también lo que hago en segundo plano: sesiones de entrenamiento, ejercicios ok/fallo, proyectos, maestría, watchdog y avisos",
                creado=time.time(), estado="activo", pasos=pasos, copiar=A, destino=A)

# ---------- github_waix: acciones reales con prueba previa en HOME de mentira ----------
def _sandbox_home():
    import tempfile; h = tempfile.mkdtemp(prefix="gh_"); s = os.path.join(h, ".ssh"); os.makedirs(s, mode=0o700)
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

def _check_accion(paso, wd):
    """Corre el script de Waix primero en un HOME de mentira; si pasa y el paso es real, lo corre en el HOME real y verifica de nuevo."""
    c = paso["check"]; fn = os.path.join(wd, paso["archivo"])
    if not os.path.exists(fn): return False, "no existe " + paso["archivo"]
    src = open(fn, errors="ignore").read()
    if re.search(r"git\s+push|rm\s+-rf|vault|boveda|bóveda|token", src, re.I): return False, "el script tiene algo prohibido (push, rm -rf, bóveda o tokens)"
    rc, _o, er = _run(["sh", "-n", fn], wd)
    if rc: return False, "sh -n: " + er
    h = _sandbox_home(); env = dict(os.environ, HOME=h)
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
     _P(1, "Escribí paso_llave.sh: genera una llave ed25519 en ~/.ssh/id_ed25519_github con comentario correo@ejemplo.com y sin passphrase, SOLO si ese archivo no existe (nunca pisás llaves), y deja la privada con permisos 600.",
        "paso_llave.sh", "sh", dict(tipo="accion", verif="llave", real=True),
        "Se prueba primero en un HOME de mentira donde ya hay ~/.ssh/id_ed25519 (no lo toques); si pasa, se corre en tu HOME real.",
        ["¿Usás [ -f archivo ] antes de generar?", "ssh-keygen tiene opciones para tipo, archivo, comentario y passphrase vacía (mirá ssh-keygen --help).", "chmod 600 sobre la privada al final."]),
     _P(2, "Escribí paso_config.sh: agrega a ~/.ssh/config un bloque 'Host github.com' con HostName github.com, User git e IdentityFile ~/.ssh/id_ed25519_github, sin borrar lo que haya y sin duplicarlo si ya está.",
        "paso_config.sh", "sh", dict(tipo="accion", verif="config", real=True),
        "En la prueba ~/.ssh/config ya tiene un bloque 'Host viejo' que debe seguir.",
        ["¿Usás >> (agregar) en vez de > (pisar)?", "grep -q 'Host github.com' para no duplicar.", "Cada línea del bloque va indentada debajo de Host."]),
     _P(3, "Escribí paso_envio.sh: copia ~/.ssh/id_ed25519_github.pub a ~/waix/work/github_llave.txt, la manda con python ~/waix/bin/telegram.py --enviar \"<mensaje>\" explicando que la pegue en https://github.com/settings/ssh/new, y si el envío salió bien agrega una línea con la fecha a ~/waix/work/envios_github.log.",
        "paso_envio.sh", "sh", dict(tipo="accion", verif="envio", real=True),
        "La llave PÚBLICA se puede compartir; la privada (sin .pub) nunca.",
        ["¿El mensaje incluye el contenido del .pub (con $(cat ...))?", "Usá && para registrar solo si telegram.py terminó bien.", "El link exacto es https://github.com/settings/ssh/new."]),
     dict(_P(4, "Escribí paso_ssh.sh: verifica la conexión con ssh -T git@github.com (BatchMode, sin colgarse) y muestra la respuesta. Pasa cuando GitHub diga 'Hi USUARIO_GITHUB'; hasta que el usuario pegue la llave, va a fallar: eso es esperar, no un error tuyo.",
        "paso_ssh.sh", "sh", dict(tipo="accion", verif="ssh", real=True),
        "ssh -T devuelve código 1 aunque salga bien; lo que importa es el texto.",
        ["¿Pusiste -o BatchMode=yes y un ConnectTimeout?", "Redirigí 2>&1 para ver el mensaje.", "StrictHostKeyChecking=accept-new evita la pregunta del primer uso."]), espera=6 * 3600),
     _P(5, "Escribí paso_git.sh: en el repo ~/waix configura SOLO local (git config --local) user.name 'Waix' y user.email correo@ejemplo.com. No agregues remotos ni hagas push.",
        "paso_git.sh", "sh", dict(tipo="accion", verif="git", real=True),
        "El remoto git@github.com:USUARIO_GITHUB/waix.git (privado) lo crea después el usuario.",
        ["¿Usás git -C ~/waix o un cd antes?", "--local, nunca --global.", "Son dos comandos git config."]),
     _P(6, "Mejorá la COPIA de .gitignore de ~/waix (mantené lo que tiene) para que además excluya llaves privadas (id_ed25519*, id_rsa*), la bóveda (vault*, boveda*), .env y tokens, sin dejar de subir bin/*.py y www/index.html.",
        ".gitignore", "text", dict(tipo="gitignore", ignorar=[".env", "bin/.env", "models/q.gguf", "bin/id_ed25519_github", "bin/id_ed25519_github.pub", "id_rsa", "bin/vault.py", "bin/boveda.json", "token.json", "bin/token_tg.json", "a.pem"],
                                   subir=["bin/proyectos.py", "www/index.html", "README.md", ".gitignore"]),
        "Es una lista blanca: /* ignora todo y !/bin/ etc. habilitan carpetas; dentro de bin/ cualquier archivo se sube salvo que una regla lo excluya.",
        ["¿Qué patrón cubre id_ed25519_github en cualquier carpeta?", "Un patrón sin / al principio vale en todas las carpetas.", "Agregá las reglas al final para que ganen sobre los !."]),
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
    if malos: return False, f"seguridad: no podés imprimir/loguear la contraseña ni usar el vault real ({malos})"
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
    return r.returncode == 0 and out == c["esperado"], f"salida={out[-200:]!r} error={r.stderr.strip()[-200:]!r}"

def proyecto_cuenta_existente():
    """Pedido 27/10 22:39 (ejercicio): poder registrar una cuenta ya creada por fuera (Google correo@ejemplo.com, GitHub USUARIO_GITHUB)."""
    conf = _snip_func("~/waix/bin/cuentas.py", "confirmar", 40)
    PW = _PW
    pasos = [
     _P(1, "En la COPIA de cuentas.py agregá registrar_existente(sitio, usuario, password, vault=vault): guarda en la bóveda (vault.add('acceso', ...)) una cuenta YA creada con campos usuario y password (la que te dan, sin generar ninguna), y en CUENTAS_JSON deja el sitio con id, estado 'creada' y usuario. Devuelve {'ok': True}. Nunca imprimas la contraseña.",
        "cuentas.py", "python", dict(tipo="cuentas", prueba=f"r=C.registrar_existente('github','USUARIO_GITHUB','{PW}')\nd=json.load(open(C.CUENTAS_JSON))['github'];it=V.get(d['id'])\nprint(r.get('ok'),d['estado'],d['usuario'],it['campos'].get('usuario'),it['campos'].get('password')=={PW!r},len(V.D))", esperado="True creada USUARIO_GITHUB USUARIO_GITHUB True 1"),
        f"Se prueba con un vault FALSO en memoria (add/get/delete/status), nunca con el real. Tu confirmar actual:\n{conf}",
        ["¿Leés CUENTAS_JSON si existe antes de escribirlo?", "Mirá cómo confirmar arma 'campos' y llama vault.add.", "info = {'id': nuevo_id, 'estado': 'creada', 'usuario': usuario}; la contraseña solo va a la bóveda."]),
     _P(2, "En la COPIA de cuentas.py: (1) confirmar() sin cuenta pendiente devuelve {'ok': False, 'error': ...} con un texto que diga que use \"Ya tengo cuenta\"; (2) registrar_existente NO pisa un sitio que ya está 'creada' (devuelve ok False y deja la bóveda igual).",
        "cuentas.py", "python", dict(tipo="cuentas", prueba=f"a=C.confirmar('google','correo@ejemplo.com')\nC.registrar_existente('google','correo@ejemplo.com','{PW}')\nb=C.registrar_existente('google','otro','{PW}x')\nd=json.load(open(C.CUENTAS_JSON))['google']\nprint(a.get('ok'),'Ya tengo cuenta' in a.get('error',''),b.get('ok'),d['usuario'],len(V.D))", esperado="False True False correo@ejemplo.com 1"),
        "El usuario creó Google y GitHub por fuera; hoy confirmar dice 'No hay cuenta pendiente para confirmar'.",
        ["¿Cambiaste solo el texto del error en confirmar?", "En registrar_existente, revisá data.get(sitio, {}).get('estado') antes de guardar.", "Si ya está 'creada', devolvé antes de llamar a vault.add."]),
     _P(3, "En la COPIA de waix-api.py, en _cuentas_post, agregá la acción 'existente' (POST /api/cuentas/existente con sitio, usuario, password) que llame a cuentas.registrar_existente y devuelva su resultado con self._json. Nunca pongas la contraseña en ev(), print ni logs. Que compile.",
        "waix-api.py", "python", dict(tipo="regex", compilar="py", si=[r"def _cuentas_post[\s\S]*?existente[\s\S]{0,600}registrar_existente", r"/api/cuentas/", r"/api/status"],
                                       no=[r"(ev|_evx|print|log\w*)\([^)\n]*password"]),
        "Las otras acciones de _cuentas_post (iniciar, confirmar…) ya muestran el estilo. Leé body.get('password') y pasalo directo.",
        ["¿El nombre de la acción es exactamente 'existente'?", "body.get('sitio'), body.get('usuario'), body.get('password').", "Ni ev() ni print con la contraseña."]),
     _P(4, "En la COPIA de index.html, en el panel Gestión de Cuentas, agregá por sitio un botón 'Ya tengo cuenta' que muestre un input de usuario y uno de contraseña (type=password) y haga fetch POST a /api/cuentas/existente. La contraseña nunca se muestra, ni va a console.log ni a alert.",
        "index.html", "html", dict(tipo="regex", si=[r"Ya tengo cuenta", r"type=[\"']?password", r"fetch\(\s*['\"]/api/cuentas/existente", r"confirmarCuenta", r"Gestión de Cuentas"],
                                    no=[r"console\.log", r"alert\([^)\n]*(pass|contrase)", r"innerHTML[^;\n]*\.value"]),
        "El panel lo arma JS con botones por sitio (confirmarCuenta, etc.). Ojo: index.html usa %% en porcentajes.",
        ["¿El input de contraseña tiene type=\"password\"?", "Leé el .value solo para el body del fetch y después vaciá el campo.", "Mostrá solo el resultado (ok/error), nunca lo que escribió."]),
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
    pasos = [P(1, "Escribí plan.md: partí el pedido en al menos 3 pasos chicos y concretos (lista con '-'), cada uno verificable.", "plan.md", "markdown", dict(tipo="plan"),
               ["¿Cada paso es una acción concreta?", "Usá una línea por paso, empezando con '-'.", "Pensá: entrada → proceso → salida."]),
             P(2, "Escribí solucion.py con el núcleo del primer paso de tu plan (que compile y tenga una función).", "solucion.py", "python", dict(tipo="compila"),
               ["¿Compila con py_compile?", "Empezá con una sola función pequeña.", "Mirá el primer paso de plan.md."]),
             P(3, "Escribí prueba.py que importe solucion y verifique con assert lo que hace, imprimiendo OK.", "prueba.py", "python",
               dict(tipo="py_func", prueba="import runpy;runpy.run_path('prueba.py')", esperado="OK"), ["¿Imprimís exactamente OK?", "¿El assert usa una función de solucion?", "Ejecutá mentalmente: import, assert, print."])]
    return crear(dict(slug=s, pedido=texto, creado=time.time(), estado="activo", pasos=pasos, copiar=[], destino=[]))

def respuesta_pedido(texto):
    """Lo que dice Waix cuando la nube no está y el pedido es una tarea."""
    _leccion(); pr = desde_pedido(texto)
    return (f"No puedo hacerlo de una con mi modelo local; lo partí en {len(pr['pasos'])} pasos (proyecto «{pr['slug']}») "
            "y lo voy haciendo en mis entrenamientos. Te aviso por Telegram cuando avance.")

def _leccion():
    lp = H("~/.waix/lecciones.md")
    try: ya = open(lp, encoding="utf-8").read()
    except FileNotFoundError: ya = ""
    if LECCION not in ya: open(lp, "a", encoding="utf-8").write(f"\n- {LECCION}\n")
    if LECCION not in (open(DS, encoding="utf-8").read() if os.path.exists(DS) else ""):
        open(DS, "a", encoding="utf-8").write(json.dumps({"messages": [{"role": "system", "content": "Sos Waix."}, {"role": "user", "content": "¿Qué hacés si no hay nube y te piden una tarea?"},
            {"role": "assistant", "content": LECCION}], "lang": "es", "leccion": True, "t": time.time()}, ensure_ascii=False) + "\n")

def _bloque(t):
    m = re.search(r"```[a-zA-Z]*[ \t]*\n(.*?)(?:```|$)", t or "", re.S)
    return (m.group(1) if m else t.split("```")[1] if (t or "").count("```") >= 2 else (t or "")).strip() + "\n"

# ---------- internet para proyectos pendientes (regla del usuario 28/10) ----------
NUBE_CUPO_DIA = 100  # tope diario SOLO para proyectos: el resto del cupo queda reservado para los pedidos urgentes del usuario
NUBE_F = H("~/waix/work/nube_proyectos.json")
def _nube_disponible():
    hoy = time.strftime("%Y-%m-%d")
    try: d = json.load(open(NUBE_F))
    except Exception: d = {}
    return (d.get("n", 0) if d.get("dia") == hoy else 0) < NUBE_CUPO_DIA
def _nube_usar():
    hoy = time.strftime("%Y-%m-%d")
    try: d = json.load(open(NUBE_F))
    except Exception: d = {}
    d = d if d.get("dia") == hoy else {"dia": hoy, "n": 0}; d["n"] += 1; json.dump(d, open(NUBE_F, "w"))
def _nube_chat(msgs):
    """Un intento en la nube gratis (Groq → Gemini → OpenRouter). Solo para pasos de proyectos; nunca bóveda/cuentas/envíos."""
    if not _nube_disponible():
        open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Nube: cupo diario de proyectos agotado ({NUBE_CUPO_DIA}); no consulto afuera.\n"); return None
    import colmena as C
    k = C.load_keys(); sistema = msgs[0]["content"]
    prompt = "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in msgs[1:])
    prov = []
    if k.get("GROQ_API_KEY"): prov.append((C.groq_models(k["GROQ_API_KEY"]), lambda m: C.ask_openai(C.GROQ_URL, k["GROQ_API_KEY"], m, prompt, system=sistema)))
    if k.get("GEMINI_API_KEY"): prov.append((C.gemini_models(k["GEMINI_API_KEY"]), lambda m: C.ask_gemini(k["GEMINI_API_KEY"], m, prompt, system=sistema)))
    if k.get("OPENROUTER_API_KEY"): prov.append((C.openrouter_models()[:4], lambda m: C.ask_openai(C.OR_URL, k["OPENROUTER_API_KEY"], m, prompt, system=sistema, extra=C.OR_H)))
    for ms, fn in prov:
        try:
            txt, mod = C.try_models(ms, fn); _nube_usar(); return txt, mod
        except Exception: continue
    return None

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
    lin = [l.strip() for l in e.replace("\\n", "\n").splitlines() if l.strip()]
    lin = [l for l in lin if re.search(r"(Error|Exception|error|falta|sobra)", l)] or lin
    return (lin[-1] if lin else "").replace("\\'", "'").replace('\\"', '"').strip("'\" ")[:160]
def _get(url, to=8):
    import urllib.request
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (waix)"})
    with urllib.request.urlopen(r, timeout=to) as x: return x.read().decode("utf-8", "ignore")
def _buscar_error(err):
    """DuckDuckGo html → Stack Overflow → Wikipedia. Devuelve (texto, fuente) o ('', '')."""
    import urllib.parse, html as _h
    q = urllib.parse.quote("python " + err)
    try:
        t = _get(f"https://html.duckduckgo.com/html/?q={q}")
        sn = [re.sub(r"<[^>]+>", "", _h.unescape(x)).strip() for x in re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', t, re.S)][:4]
        if sn: return "\n".join(sn)[:1500], "duckduckgo"
    except Exception: pass
    try:
        j = json.loads(_get(f"https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=relevance&site=stackoverflow&tagged=python&filter=withbody&pagesize=2&q={urllib.parse.quote(err)}"))
        it = j.get("items", [])
        if it: return "\n".join(_h.unescape(x["title"]) + ": " + _h.unescape(re.sub(r"<[^>]+>", " ", x.get("body", "")))[:500] for x in it)[:1500], "stackoverflow"
    except Exception: pass
    try:
        tipo = (re.findall(r"\b(\w+(?:Error|Exception))\b", err) or [err.split(":")[0]])[0]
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
    m = [{"role": "system", "content": f"Sos Waix. Escribí una lección en español, general (no solo para este caso), en 3 frases cortas con este formato exacto: {_FMT_LEC} Sin código largo."},
         {"role": "user", "content": u}]
    try: r, _ = L.chat(m, maxt=160, to=120)
    except Exception: r = ""
    return re.sub(r"\s+", " ", r).strip()[:600]
def _verificar(err, lec):
    """La colmena revisa la lección. Devuelve (True|False|None, crítica). None = sin colmena / sin cupo."""
    m = [{"role": "system", "content": "Sos un revisor técnico. Respondé SOLO en 2 líneas:\nVEREDICTO: OK o MAL\nERRORES: (qué está mal, máx. 40 palabras, o 'ninguno')"},
         {"role": "user", "content": f"Error de programación: {err}\nLección escrita por un modelo chico (causa, corrección, cómo evitarlo):\n{lec}\n¿Es correcta y general?"}]
    try: rn = _nube_chat(m)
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
                "messages": [{"role": "system", "content": "Sos Waix."}, {"role": "user", "content": f"Escribí una lección ({_FMT_LEC}) sobre el error: {err}"}, {"role": "assistant", "content": nueva}],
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
    return [l.strip("- ").strip()[:500] for l in t.splitlines() if f"[tipo: {tipo}]" in l][-n:]
def _pistas_mentor(slug):
    try: t = open(PM, encoding="utf-8").read()
    except FileNotFoundError: return []
    return [l.strip("- ").strip()[:300] for l in t.splitlines() if slug in l and re.search(r"pista", l, re.I)]

def intento(cancelar=lambda: False):
    """Un paso de un proyecto activo por sesión."""
    try:
        from enlace_mentor import revisar_mentor, leer_del_mentor, guardar_pistas
        _r = revisar_mentor(os.path.join(REP, "revisar_mentor.json"), lambda: leer_del_mentor("gdrive:Waix/mentor", os.path.join(REP, "del_mentor"), os.path.join(REP, "del_mentor_visto.json")))
        if _r: guardar_pistas(_r, PM)
    except Exception:
        pass
    try: reverificar(1)  # lecciones [sin verificar] pendientes
    except Exception: pass
    act = [p for p in listar() if p.get("estado") == "activo"]
    act = [p for p in act if any(x["estado"] == "pendiente" and time.time() >= x.get("pausa_hasta", 0) for x in p["pasos"])]
    if not act: return dict(ok=None, det="sin proyectos activos")
    resto = [p for p in act if not p.get("saltar")]  # regla del usuario 28/10: tras 3 fallos seguidos, cede UNA sesión al siguiente pendiente
    pr = min(resto or act, key=lambda p: (p.get("prioridad", 5), p.get("ult_t", 0)))  # urgentes primero; a igual prioridad rota
    for p in act:
        if p.get("saltar") and p is not pr: p["saltar"] = False; guardar(p)  # como máximo una sesión de espera
    pr["saltar"] = False
    pr["ult_t"] = time.time(); wd = _wd(pr); pa = next(x for x in pr["pasos"] if x["estado"] == "pendiente")
    f = os.path.join(wd, pa["archivo"]); actual = open(f, errors="ignore").read() if os.path.exists(f) else ""
    hechos = [x for x in pr["pasos"] if x["estado"] == "ok"]
    user = (f"Proyecto «{pr['slug']}» — pedido: {pr['pedido']}\nPaso {pa['id']}/{len(pr['pasos'])}: {pa['tarea']}\n\nContexto real:\n{pa['contexto'][:2500]}\n"
            + (f"\nArchivo actual {pa['archivo']}:\n```\n{actual[:3000]}```\n" if actual else ""))
    if pa["racha"] >= 3:  # 3 errores seguidos → pistas graduales (proyecto + mentor) y lección
        todas = pa["pistas"] + _pistas_mentor(pr["slug"])
        pa["pistas_dadas"] = min(pa["pistas_dadas"] + 1, len(todas)); pista = todas[pa["pistas_dadas"] - 1]
        user += "\nPista: " + pista
        _lec_add(f"Proyecto {pr['slug']} paso {pa['id']}: tras 3 errores seguidos usé la pista «{pista}».")
    previas = _lecciones_tipo(_tipo_error(_error_de(pa.get("ult", ""))))  # leo lo aprendido sobre ese tipo de error
    if previas: user += "\nLo que ya aprendí sobre este tipo de error:\n" + "\n".join("- " + x for x in previas)
    msgs = [{"role": "system", "content": SYS.format(fmt=pa["fmt"])}, {"role": "user", "content": user}]
    bak = actual; ok, det, txt = False, "cancelado", ""
    fuente = "local"
    for i in range(2):  # 1) intento local; 2) si da error: lo busco en internet, anoto lección y reintento con ese contexto
        if cancelar(): break
        try: txt, _s = L.chat(msgs, maxt=700)
        except Exception as ex:
            if "400" not in str(ex): det = f"local trabado: {ex}"[:200]; break  # timeout/caída → paso a la nube
            # FIX mentor 29/10: el HTTP 400 (prompt más largo que el contexto) es un error más: lo registro, lo busco y aprendo
            det = f"error='HTTP 400 Error: llama.cpp request exceeds the available context size, try increasing it (prompt demasiado largo)'"
            err = _error_de(det)
            if err and not cancelar():
                web, src = _buscar_error(err)
                if not web: web, src = f"llama-server respondió: {str(ex)[:200]}. En llama.cpp el 400 exceeds the available context size significa que el prompt tiene más tokens que -c; se arregla subiendo -c o recortando el prompt.", "llama-server"
                if web:
                    res, vok = _leccion_verificada(err, web); tipo = _tipo_error(err)
                    if res: _guardar_leccion(tipo, err, pr["slug"], pa["id"], src, res, vok)
            msgs = [msgs[0], {"role": "user", "content": user[:1800] + "\n(Contexto recortado porque el anterior excedía el contexto del modelo.)"}]  # recorto para que entre
            continue
        open(f, "w").write(_bloque(txt))
        ok, det = check(pa, wd)
        if ok or i == 1: break
        extra = ""; err = _error_de(det)
        if err and not cancelar():
            web, src = _buscar_error(err)
            if web:
                res, vok = _leccion_verificada(err, web); tipo = _tipo_error(err)
                if res: _guardar_leccion(tipo, err, pr["slug"], pa["id"], src, res, vok)
                extra = f"\nMi lección ({'verificada' if vok else 'sin verificar'}): {res or web[:300]}"
            prev = [x for x in _lecciones_tipo(_tipo_error(err)) if err not in x]
            if prev: extra += "\nLecciones previas de este tipo de error:\n" + "\n".join("- " + x for x in prev)
        msgs += [{"role": "assistant", "content": txt}, {"role": "user", "content": f"Checker real: {det}.{extra} Cambiá algo distinto."}]
    if not ok and not cancelar():  # regla del usuario 28/10: en proyectos pendientes puedo usar internet si lo local falla o se traba
        try: rn = _nube_chat(msgs)
        except Exception: rn = None
        if rn:
            txt = rn[0]; open(f, "w").write(_bloque(txt)); ok, det = check(pa, wd); fuente = "nube:" + rn[1]
            det = f"[nube {rn[1]}] {det}"
    pa["intentos"] += 1; pa["ult"] = det[:200]
    if ok:
        pa["estado"] = "ok"; pa["racha"] = 0
        open(DS, "a", encoding="utf-8").write(json.dumps({"messages": [msgs[0], {"role": "user", "content": user}, {"role": "assistant", "content": txt}], "lang": pa["fmt"], "proyecto": pr["slug"], "paso": pa["id"], "fuente": fuente, "t": time.time()}, ensure_ascii=False) + "\n")
        try:
            pass  # el paso aprobado va en el resumen único de la sesión (no aviso aparte); hitos solo para proyecto terminado
        except Exception: pass
        if all(x["estado"] == "ok" for x in pr["pasos"]): _terminar(pr, wd)
    else:
        if bak: open(f, "w").write(bak)  # no dejo basura sobre el último bueno
        elif os.path.exists(f): os.remove(f)
        pa["racha"] += 1
        if pa.get("espera"):  # paso que depende del usuario: 1 intento por espera, sin repetir igual
            pa["pausa_hasta"] = time.time() + pa["espera"]; pa["racha"] = 0
            if not pa.get("avisado"):
                pa["avisado"] = True
                open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] Espera: proyecto {pr['slug']} paso {pa['id']} depende del usuario ({det[:120]}). Reintento cada {pa['espera']//3600} h.\n")
        # regla del usuario 28/10: SIN pausa de 24 h. Las pistas siguen (racha>=3 da la siguiente);
        # cada 3 fallos seguidos el proyecto cede una sola sesión al siguiente pendiente.
        if pa["racha"] >= 3 and pa["racha"] % 3 == 0: pr["saltar"] = True
    guardar(pr)
    return dict(ok=ok, det=det, tarea=f"Proyecto {pr['slug']} paso {pa['id']}/{len(pr['pasos'])}: {pa['tarea']}", lang=pa["fmt"], origen="proyecto", area="17", intentos=[], s=0, slug=pr["slug"], nombre=pr.get("nombre", ""), paso=pa["id"], total=len(pr["pasos"]), resumen=pa.get("resumen", ""))

def _terminar(pr, wd):
    import autodiag
    mans = [autodiag.copia_seguridad(d)[0] for d in pr.get("destino", []) if os.path.exists(d)]
    pr["estado"] = "propuesto"
    open(PM, "a", encoding="utf-8").write(f"\n- [{time.strftime('%d/%m %H:%M')}] 🧩 Proyecto «{pr['slug']}» COMPLETO: todos los pasos pasaron su checker. Archivos en {wd}. "
        + (f"Copia lista para verificar: {', '.join(mans)}. " if mans else "") + "Propuesta de integración para revisión diaria (verificar copia, probar, aprobar).\n")
    try: import logros; logros.hito(f"🏁 Terminé mi proyecto «{logros.nombre_proyecto(pr['slug'], pr.get('nombre'))}» y lo dejé listo para que lo revises.")
    except Exception: pass
