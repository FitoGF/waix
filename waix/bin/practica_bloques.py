#!/usr/bin/env python3
"""Práctica «bloques al azar» + «diccionarios de prevención» + «clonar para estudiar» (pedido FitoGF 26/11; GROK 27/11).
En ratos libres (lo lanza reposo.py, máx. 1 vez por hora; el tope diario lo pone este script):
 1) Bloques al azar: elige una tarea chica frecuente (contar, ordenar, validar...), arma el bloque, lo prueba y lo guarda
    en la caja (caja_bloques.json) solo si pasa y no está repetido. Máx. 3 por día.
 2) Prevención: provoca a propósito un error común (Python o Bash); si el diccionario de errores del lenguaje no tiene
    una entrada que lo reconozca, la agrega con causa y pista corta de prevención. Máx. 3 entradas por día (junto con 3).
 3) Clonar para estudiar: ~/waix/modelos_codigo/ guarda copias de código propio que YA pasó su prueba. A veces toma una copia,
    le hace un cambio chico, corre la prueba y, si se rompe con un error que el diccionario no conoce, anota la causa.
Nunca toca los originales; todo corre en carpetas temporales que se borran. Registro: ~/waix/work/practica_bloques.log
Uso: practica_bloques.py --auto | --simular (no guarda nada) | --estado | --forzar (siempre estudia un clon; respeta los topes diarios)"""
import json, os, re, sys, time, random, shutil, tempfile, subprocess
H = os.path.expanduser
BIN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BIN)
import bloques as B

WORK = H("~/waix/work"); LOG = os.path.join(WORK, "practica_bloques.log"); EST = os.path.join(WORK, "practica_bloques_estado.json")
LOCK = os.path.join(WORK, "practica_bloques.lock"); MODELOS = H("~/waix/modelos_codigo")
ERR = {"python": os.path.join(BIN, "errores.json"), "bash": os.path.join(BIN, "errores_bash.json")}
MAX_BLOQUES, MAX_ENTRADAS, MAX_CLONES, MAX_MODELOS = 3, 3, 2, 40
RAM_MIN_MB = 250
SIMULAR = "--simular" in sys.argv


def log(**k):
    k = dict(t=time.strftime("%Y-%m-%d %H:%M:%S"), **k)
    if SIMULAR: k["simulado"] = True
    try: open(LOG, "a", encoding="utf-8").write(json.dumps(k, ensure_ascii=False) + "\n")
    except Exception: pass
    print(json.dumps(k, ensure_ascii=False))


def estado():
    hoy = time.strftime("%Y-%m-%d")
    try: e = json.load(open(EST))
    except Exception: e = {}
    if e.get("fecha") != hoy: e = {"fecha": hoy, "bloques": 0, "entradas": 0, "clones": 0}
    return e


def guardar_estado(e):
    if SIMULAR: return
    json.dump(e, open(EST + ".tmp", "w")); os.replace(EST + ".tmp", EST)


def ram_libre_mb():
    try:
        for l in open("/proc/meminfo"):
            if l.startswith("MemAvailable:"): return int(l.split()[1]) // 1024
    except Exception: pass
    return 0


# ---------------- 1) bloques al azar ----------------
C, T = "codigo", "texto"
def _p(tipo, defecto, ayuda): return {"tipo": tipo, "defecto": defecto, "ayuda": ayuda}
def _b(nombre, lg, desc, plantilla, params, palabras, prueba):
    return {"nombre": nombre, "lenguaje": lg, "descripcion": desc, "plantilla": plantilla, "parametros": params,
            "palabras": palabras, "prueba": prueba, "origen": "practica_bloques (al azar)"}
CANDIDATOS = [
    _b("contar_lineas", "python", "Cuenta las líneas de un texto.", "{{var}} = len({{texto}}.splitlines())",
       {"var": _p(C, "n", "resultado"), "texto": _p(C, "texto", "variable con el texto")}, ["contar", "cuenta", "lineas", "líneas"],
       {"antes": "t = 'a\\nb\\nc'", "params": {"var": "n", "texto": "t"}, "despues": "print(n)", "esperado": "3"}),
    _b("contar_palabras", "python", "Cuenta las palabras de un texto.", "{{var}} = len({{texto}}.split())",
       {"var": _p(C, "n", "resultado"), "texto": _p(C, "texto", "variable con el texto")}, ["contar", "cuenta", "palabras"],
       {"antes": "t = 'hola waix hola'", "params": {"var": "n", "texto": "t"}, "despues": "print(n)", "esperado": "3"}),
    _b("ordenar_lista", "python", "Ordena una lista de menor a mayor (sin cambiar la original).", "{{var}} = sorted({{lista}})",
       {"var": _p(C, "ordenada", "resultado"), "lista": _p(C, "datos", "lista a ordenar")}, ["ordenar", "ordena", "sort", "menor", "mayor"],
       {"antes": "l = [3, 1, 2]", "params": {"var": "o", "lista": "l"}, "despues": "print(o, l)", "esperado": "[1, 2, 3] [3, 1, 2]"}),
    _b("sumar_lista", "python", "Suma los números de una lista.", "{{var}} = sum({{lista}})",
       {"var": _p(C, "total", "resultado"), "lista": _p(C, "datos", "lista de números")}, ["sumar", "suma", "total"],
       {"antes": "l = [1, 2, 3.5]", "params": {"var": "s", "lista": "l"}, "despues": "print(s)", "esperado": "6.5"}),
    _b("promedio", "python", "Promedio de una lista de números (0 si está vacía).", "{{var}} = sum({{lista}}) / len({{lista}}) if {{lista}} else 0",
       {"var": _p(C, "prom", "resultado"), "lista": _p(C, "datos", "lista de números")}, ["promedio", "media"],
       {"antes": "l = [2, 4]", "params": {"var": "p", "lista": "l"}, "despues": "print(p, sum([]) / 1 if [] else 0)", "esperado": "3.0 0"}),
    _b("validar_entero", "python", "Convierte un dato a entero; si no es un número, deja None.", "try:\n    {{var}} = int({{dato}})\nexcept (ValueError, TypeError):\n    {{var}} = None",
       {"var": _p(C, "n", "resultado"), "dato": _p(C, "dato", "texto a convertir")}, ["validar", "valida", "entero", "numero", "número", "int"],
       {"antes": "d = 'x12'", "params": {"var": "n", "dato": "d"}, "despues": "print(n)", "esperado": "None"}),
    _b("invertir_texto", "python", "Da vuelta un texto (o lista).", "{{var}} = {{texto}}[::-1]",
       {"var": _p(C, "al_reves", "resultado"), "texto": _p(C, "texto", "texto o lista")}, ["invertir", "invierte", "reves", "revés"],
       {"antes": "t = 'waix'", "params": {"var": "r", "texto": "t"}, "despues": "print(r)", "esperado": "xiaw"}),
    _b("filtrar_vacios", "python", "Quita los elementos vacíos o con solo espacios de una lista.", "{{var}} = [x for x in {{lista}} if str(x).strip()]",
       {"var": _p(C, "limpia", "resultado"), "lista": _p(C, "datos", "lista")}, ["filtrar", "vacios", "vacíos", "limpiar"],
       {"antes": "l = ['a', '', '  ', 'b']", "params": {"var": "f", "lista": "l"}, "despues": "print(f)", "esperado": "['a', 'b']"}),
    _b("existe_archivo", "python", "True si el archivo existe.", "import os\n{{var}} = os.path.isfile({{ruta}})",
       {"var": _p(C, "existe", "resultado"), "ruta": _p(T, "datos.txt", "ruta")}, ["existe", "archivo", "comprobar"],
       {"antes": "open('_e.txt', 'w').close()", "params": {"var": "e", "ruta": "_e.txt"}, "despues": "print(e)", "esperado": "True"}),
    _b("unicos", "python", "Quita repetidos de una lista manteniendo el orden.", "{{var}} = list(dict.fromkeys({{lista}}))",
       {"var": _p(C, "sin_repetir", "resultado"), "lista": _p(C, "datos", "lista")}, ["unicos", "únicos", "repetidos", "duplicados"],
       {"antes": "l = [3, 1, 3, 2, 1]", "params": {"var": "u", "lista": "l"}, "despues": "print(u)", "esperado": "[3, 1, 2]"}),
    _b("leer_json", "python", "Lee un archivo JSON a una variable.", "import json\nwith open({{ruta}}, encoding='utf-8') as _f:\n    {{var}} = json.load(_f)",
       {"var": _p(C, "datos", "resultado"), "ruta": _p(T, "datos.json", "ruta")}, ["leer", "lee", "json", "cargar"],
       {"antes": "open('_d.json', 'w').write('{\"a\": [1, 2]}')", "params": {"var": "d", "ruta": "_d.json"}, "despues": "print(d['a'][1])", "esperado": "2"}),
    _b("guardar_json", "python", "Guarda una variable como JSON en un archivo.", "import json\nwith open({{ruta}}, 'w', encoding='utf-8') as _f:\n    json.dump({{valor}}, _f, ensure_ascii=False)",
       {"valor": _p(C, "datos", "lo que se guarda"), "ruta": _p(T, "datos.json", "ruta")}, ["guardar", "guarda", "json"],
       {"params": {"valor": "{'ñ': 1}", "ruta": "_g.json"}, "despues": "print(open('_g.json', encoding='utf-8').read())", "esperado": "{\"ñ\": 1}"}),
    _b("validar_email", "python", "True si el texto tiene forma de correo (algo@algo.algo).", "import re\n{{var}} = bool(re.fullmatch(r'[^@\\s]+@[^@\\s]+\\.[^@\\s]+', {{dato}}))",
       {"var": _p(C, "valido", "resultado"), "dato": _p(C, "dato", "texto")}, ["validar", "valida", "email", "correo"],
       {"params": {"var": "v", "dato": "'waix@mail.com'"}, "despues": "print(v, bool(__import__('re').fullmatch(r'[^@\\s]+@[^@\\s]+\\.[^@\\s]+', 'mal@')))", "esperado": "True False"}),
    _b("contar_lineas", "bash", "Cuenta las líneas de un archivo.", "{{var}}=$(wc -l < {{ruta}})",
       {"var": _p(C, "n", "variable resultado"), "ruta": _p(T, "datos.txt", "ruta")}, ["contar", "cuenta", "lineas", "líneas", "wc"],
       {"antes": "printf 'a\\nb\\nc\\n' > _t.txt", "params": {"var": "n", "ruta": "_t.txt"}, "despues": "echo $n", "esperado": "3"}),
    _b("contar_palabras", "bash", "Cuenta las palabras de un archivo.", "{{var}}=$(wc -w < {{ruta}})",
       {"var": _p(C, "n", "variable resultado"), "ruta": _p(T, "datos.txt", "ruta")}, ["contar", "cuenta", "palabras", "wc"],
       {"antes": "printf 'hola waix\\nhola\\n' > _t.txt", "params": {"var": "n", "ruta": "_t.txt"}, "despues": "echo $n", "esperado": "3"}),
    _b("existe_archivo", "bash", "Hace una cosa si el archivo existe y otra si no.", "if [ -f {{ruta}} ]; then\n    {{si_existe}}\nelse\n    {{si_no}}\nfi",
       {"ruta": _p(T, "datos.txt", "ruta"), "si_existe": _p(C, ":", "comandos"), "si_no": _p(C, ":", "comandos")}, ["existe", "archivo", "comprobar"],
       {"params": {"ruta": "_no_esta.txt", "si_existe": "echo si", "si_no": "echo no"}, "esperado": "no"}),
    _b("ordenar_lineas", "bash", "Ordena las líneas de un archivo y las guarda en otro.", "sort {{ruta}} > {{destino}}",
       {"ruta": _p(T, "datos.txt", "origen"), "destino": _p(T, "ordenado.txt", "destino")}, ["ordenar", "ordena", "sort", "lineas"],
       {"antes": "printf 'c\\na\\nb\\n' > _t.txt", "params": {"ruta": "_t.txt", "destino": "_o.txt"}, "despues": "tr '\\n' ' ' < _o.txt", "esperado": "a b c"}),
    _b("validar_numero", "bash", "Decide si un dato es un número entero positivo.", "case {{dato}} in\n    ''|*[!0-9]*) {{si_no}} ;;\n    *) {{si}} ;;\nesac",
       {"dato": _p(C, "\"$1\"", "dato entre comillas"), "si": _p(C, ":", "si es número"), "si_no": _p(C, ":", "si no es")}, ["validar", "valida", "numero", "número", "entero"],
       {"antes": "d=12a", "params": {"dato": "\"$d\"", "si": "echo num", "si_no": "echo no_num"}, "esperado": "no_num"}),
    _b("sumar", "bash", "Suma dos enteros con aritmética de Bash.", "{{var}}=$(( {{a}} + {{b}} ))",
       {"var": _p(C, "total", "variable resultado"), "a": _p(C, "1", "número o $variable"), "b": _p(C, "1", "número o $variable")}, ["sumar", "suma", "total"],
       {"antes": "x=4", "params": {"var": "t", "a": "$x", "b": "3"}, "despues": "echo $t", "esperado": "7"}),
    _b("contar_coincidencias", "bash", "Cuenta las líneas de un archivo que contienen un texto.", "{{var}}=$(grep -c -- {{texto}} {{ruta}})",
       {"var": _p(C, "n", "variable resultado"), "texto": _p(T, "hola", "texto a buscar"), "ruta": _p(T, "datos.txt", "ruta")}, ["contar", "buscar", "grep", "coincidencias"],
       {"antes": "printf 'hola\\nchau\\nhola waix\\n' > _t.txt", "params": {"var": "n", "texto": "hola", "ruta": "_t.txt"}, "despues": "echo $n", "esperado": "2"}),
]


def practicar_bloque(e):
    if e["bloques"] >= MAX_BLOQUES: return log(parte="bloque", resultado="tope diario")
    caja = B.cargar_caja()
    tengo = {(b.get("nombre"), b.get("lenguaje")) for b in caja}
    libres = [c for c in CANDIDATOS if (c["nombre"], c["lenguaje"]) not in tengo]
    if not libres: return log(parte="bloque", resultado="la caja ya tiene todas las tareas de la lista")
    c = random.choice(libres)
    ok, det = B.probar(c)
    if not ok: return log(parte="bloque", bloque=c["nombre"], lenguaje=c["lenguaje"], resultado="no pasó la prueba", det=det)
    if SIMULAR: return log(parte="bloque", bloque=c["nombre"], lenguaje=c["lenguaje"], resultado="pasaría (simulado)")
    g, m = B.agregar(c)
    if g and m == "guardado": e["bloques"] += 1
    log(parte="bloque", bloque=c["nombre"], lenguaje=c["lenguaje"], resultado=m)


# ---------------- 2) diccionarios de prevención ----------------
def _e(lg, codigo, patron, causa, pista): return {"lenguaje": lg, "codigo": codigo, "pattern": patron, "cause": causa, "fix": pista}
ERRORES_COMUNES = [
    _e("python", "l = [1, 2]\nprint(l[2])", r"IndexError: list index out of range", "Se pidió una posición que la lista no tiene (van de 0 a len-1).", "Antes de usar l[i], compare i con len(l)."),
    _e("python", "d = {'a': 1}\nprint(d['b'])", r"KeyError: '", "Se pidió una clave que el diccionario no tiene.", "Use d.get(clave) o pregunte «clave in d» antes."),
    _e("python", "print(1 / 0)", r"ZeroDivisionError", "Se dividió por cero.", "Revise que el divisor no sea 0 antes de dividir."),
    _e("python", "print('n=' + 5)", r"can only concatenate str \(not \"\w+\"\) to str", "Se intentó unir texto con un número usando +.", "Convierta el número con str() o use un f-string."),
    _e("python", "print(5 + '1')", r"unsupported operand type\(s\) for \+: 'int' and 'str'", "Se sumó un número con un texto.", "Pase el texto a número con int()/float() antes de sumar."),
    _e("python", "int('3.5')", r"invalid literal for int\(\) with base 10", "int() recibió un texto que no es un entero (decimales, espacios o letras).", "Limpie el texto con strip() y use float() si puede traer decimales."),
    _e("python", "open('no_existe_waix_123.txt')", r"FileNotFoundError: \[Errno 2\]", "Se abrió un archivo que no existe en esa ruta.", "Compruebe la ruta con os.path.exists() antes de abrir."),
    _e("python", "x = None\nx.strip()", r"'NoneType' object has no attribute", "La variable quedó en None (una función no devolvió nada) y se usó como objeto.", "Revise que la función tenga return y compruebe «if x is None» antes."),
    _e("python", "[1, 2].split()", r"'list' object has no attribute", "Se usó un método de texto sobre una lista.", "Mire el tipo con type(); para texto, primero junte con ' '.join()."),
    _e("python", "n = 0\ndef f():\n    n += 1\nf()", r"UnboundLocalError|cannot access local variable", "Dentro de la función se cambia una variable de afuera sin declararla.", "Pase el valor como argumento y devuélvalo con return."),
    _e("python", "for x in 5:\n    pass", r"'int' object is not iterable", "Se intentó recorrer con for un número.", "Para repetir n veces use range(n)."),
    _e("python", "def f(a):\n    pass\nf()", r"missing \d+ required positional argument", "Se llamó a una función sin todos sus argumentos.", "Compare la llamada con la línea def: mismo número de argumentos."),
    _e("python", "import json\njson.loads('')", r"JSONDecodeError: Expecting value", "Se intentó leer JSON de un texto vacío o que no es JSON.", "Compruebe que el texto no esté vacío y empiece con { o [ antes de json.loads."),
    _e("python", "x = None\nx[0]", r"'NoneType' object is not subscriptable", "Se usó [ ] sobre algo que es None.", "Compruebe que la variable tenga datos antes de indexar."),
    _e("python", "def f():\n    return f()\nf()", r"RecursionError: maximum recursion depth", "Una función se llama a sí misma sin un caso que la detenga.", "Ponga primero un if que devuelva sin volver a llamarse."),
    _e("python", "a, b = [1, 2, 3]", r"too many values to unpack", "Hay más valores que variables al desempaquetar.", "Cuente los elementos (len) antes o use a, *resto = ..."),
    _e("python", "s = 'ab'\ns[0] = 'x'", r"'str' object does not support item assignment", "Los textos no se pueden cambiar letra por letra.", "Arme un texto nuevo (replace o cortes) en vez de asignar s[i]."),
    _e("python", "len(5)", r"object of type 'int' has no len\(\)", "Se pidió len() de un número.", "len() es para textos, listas y diccionarios; revise el tipo."),
    _e("python", "import math\nmath.sqrt(-1)", r"math domain error", "Se pidió una operación matemática imposible (raíz de negativo, log de 0).", "Compruebe el rango del número antes de llamar a math."),
    _e("python", "x = 1\n  y = 2", r"IndentationError: unexpected indent", "Una línea tiene sangría que no corresponde.", "Las líneas del mismo nivel empiezan en la misma columna; use 4 espacios."),
    _e("python", "print('hola)", r"unterminated string literal|EOL while scanning string literal", "Un texto no cerró sus comillas.", "Cuente las comillas: cada texto abre y cierra con la misma."),
    _e("python", "import modulo_que_no_existe_waix", r"ModuleNotFoundError: No module named", "Se importó un módulo que no está instalado o no está en la carpeta.", "Revise el nombre y sys.path; no instale paquetes sin permiso."),
    _e("python", "open('.')", r"IsADirectoryError", "Se intentó abrir una carpeta como si fuera archivo.", "Compruebe con os.path.isfile() que la ruta sea un archivo."),
    _e("python", "open('_b.bin', 'wb').write(b'\\xff\\xfe')\nopen('_b.bin', encoding='utf-8').read()", r"UnicodeDecodeError: 'utf-8' codec can't decode", "El archivo no es texto UTF-8 (o es binario).", "Abra binarios con 'rb' o use errors='replace' si solo necesita leer."),
    _e("python", "'abc'['a']", r"string indices must be integers", "Se usó un texto como si fuera un diccionario.", "Revise el tipo: quizá faltó json.loads() antes de usar ['clave']."),
    _e("bash", "comando_que_no_existe_waix", r"command not found", "The command is not installed or the name is misspelled.", "Check with command -v name before using it."),
    _e("bash", "cat no_existe_waix_123.txt", r"No such file or directory", "The file or folder does not exist at that path.", "Test with [ -f file ] (or -d) before using it."),
    _e("bash", "set -u\necho \"$NO_EXISTE_WAIX\"", r"unbound variable", "With set -u, a variable was used before being set.", "Give it a default: ${VAR:-default}."),
    _e("bash", "[ \"abc\" -gt 3 ]", r"integer (expression )?expected", "-gt/-lt/-eq compare numbers but got text.", "Validate the value is a number first (case or [[ =~ ]])."),
    _e("bash", "x=\n[ $x -eq 1 ]", r"unary operator expected", "An empty variable without quotes disappeared inside [ ].", "Always quote variables inside [ ]: \"$x\"."),
    _e("bash", "x=\"a b\"\n[ $x = \"a\" ]", r"too many arguments", "A variable with spaces, without quotes, became several words in [ ].", "Quote the variable: [ \"$x\" = ... ]."),
    _e("bash", "echo $((1 / 0))", r"division by 0", "Integer division by zero in $(( )).", "Check the divisor is not 0 before dividing."),
    _e("bash", "echo ${a b}", r"bad substitution", "Invalid ${...} syntax (space or wrong symbol inside the braces).", "Inside ${ } only the variable name and an operator like :-."),
    _e("bash", "printf 'echo hi\\n' > _s.sh\n./_s.sh", r"Permission denied", "The script has no execute permission (or the folder does not allow it).", "Run it with bash file.sh, or chmod +x only your own files."),
    _e("bash", "f=\"a b\"\necho hi > $f", r"ambiguous redirect", "The redirect target is empty or has spaces without quotes.", "Quote the file name after > and check it is not empty."),
    _e("bash", "cat .", r"Is a directory", "A folder was used where a file was expected.", "Test with [ -f path ] before reading."),
    _e("bash", "readonly A=1\nA=2", r"readonly variable", "Tried to change a variable marked readonly.", "Use a different variable name for values that change."),
    _e("bash", "exit abc", r"numeric argument required", "exit/return need a number.", "Use exit 0 (ok) or exit 1 (error)."),
    _e("bash", "export 1x=2", r"not a valid identifier", "Variable names cannot start with a number or contain - or spaces.", "Start the name with a letter or _."),
    _e("bash", "cd /no/existe/waix", r"cd: .*No such file or directory", "cd to a folder that does not exist.", "Use cd dir || exit 1 so the script does not continue in the wrong place."),
]


def _limpio(msg): return re.sub(r"\S*/(bloq|clon|estudio)_\w+/(m/)?", "", msg or "")


def _correr_error(c):
    rc, out, err = B.correr(c["codigo"], c["lenguaje"], timeout=10)
    return rc, _limpio((err or "").strip() or (out or "").strip())


def _cubierto(msg, ruta):
    try: L = json.load(open(ruta, encoding="utf-8"))
    except Exception: return None, []
    for e in L:
        try:
            if re.search(e.get("pattern", ""), msg, re.I): return e, L
        except re.error: continue
    return None, L


def _agregar_entrada(ruta, entrada, L):
    if any(x.get("pattern") == entrada["pattern"] for x in L): return False
    bak = ruta + ".bak-practica" + time.strftime("%Y%m%d")
    if not os.path.exists(bak): shutil.copy2(ruta, bak)
    L.append(entrada)
    json.dump(L, open(ruta + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); os.replace(ruta + ".tmp", ruta)
    return True


def _entrada(lg, patron, causa, pista, msg, origen):
    e = {"pattern": patron, "cause": causa, "fix": pista, "probado": f"{origen} {time.strftime('%d/%m')}"}
    if lg == "bash": e["mensaje_real"] = msg[-300:]
    return e


def practicar_error(e, intentos=4):
    if e["entradas"] >= MAX_ENTRADAS: return log(parte="error", resultado="tope diario")
    lista = ERRORES_COMUNES[:]; random.shuffle(lista); vistos = 0
    for c in lista:
        if vistos >= intentos: break
        vistos += 1
        rc, msg = _correr_error(c)
        if rc == 0 or not msg:
            log(parte="error", lenguaje=c["lenguaje"], resultado="no se provocó el error", codigo=c["codigo"]); continue
        if not re.search(c["pattern"], msg, re.I):
            log(parte="error", lenguaje=c["lenguaje"], resultado="el mensaje real no coincide con el patrón", msg=msg[-200:]); continue
        ruta = ERR[c["lenguaje"]]
        ya, L = _cubierto(msg, ruta)
        if ya:
            log(parte="error", lenguaje=c["lenguaje"], patron=c["pattern"], resultado="ya estaba en el diccionario", por=ya.get("pattern", "")[:60]); continue
        if SIMULAR: return log(parte="error", lenguaje=c["lenguaje"], patron=c["pattern"], resultado="se agregaría (simulado)", msg=msg[-200:])
        if _agregar_entrada(ruta, _entrada(c["lenguaje"], c["pattern"], c["cause"], c["fix"], msg, "practica_bloques: provocado"), L):
            e["entradas"] += 1
            return log(parte="error", lenguaje=c["lenguaje"], patron=c["pattern"], resultado="agregado", archivo=os.path.basename(ruta))
    log(parte="error", resultado="nada nuevo esta vez", probados=vistos)


# ---------------- 3) clonar para estudiar ----------------
_PRUEBA_PELIGROSA = re.compile(r"subprocess|urllib|socket|http|Popen|os\.system|rmtree|remove\(|unlink|kill|requests|shutil")


def _id(s): return re.sub(r"[^a-z0-9_]+", "_", s.lower())[:60]


def _correr_modelo(d):
    """Corre el modelo de la carpeta d en una copia temporal. (ok, salida, error)."""
    m = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    tmp = tempfile.mkdtemp(prefix="clon_")
    try:
        for f in os.listdir(d):
            if f != "meta.json": shutil.copy2(os.path.join(d, f), tmp)
        if m.get("prueba"):
            cmd = [sys.executable, "-c", m["prueba"]]
        else:
            cmd = [sys.executable if m["lenguaje"] == "python" else "bash", m["archivo"]]
        try: r = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, timeout=15)
        except subprocess.TimeoutExpired: return False, "", "timeout"
        return r.returncode == 0 and r.stdout.strip() == m["esperado"].strip(), r.stdout.strip(), r.stderr.strip()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def poblar_modelos(n=3):
    """Agrega hasta n modelos nuevos: programas de prueba de la caja y archivos aprobados de proyectos (py_func) que pasan solos."""
    if SIMULAR: return 0
    os.makedirs(MODELOS, exist_ok=True)
    hay = {x for x in os.listdir(MODELOS) if os.path.isdir(os.path.join(MODELOS, x))}
    if len(hay) >= MAX_MODELOS: return 0
    nuevos = 0
    cands = []
    for b in B.cargar_caja():
        cands.append(("caja", b))
    try:
        pdir = H("~/.waix/entrenamiento/proyectos")
        for f in sorted(os.listdir(pdir)):
            if not f.endswith(".json"): continue
            try: pr = json.load(open(os.path.join(pdir, f), encoding="utf-8"))
            except Exception: continue
            for pa in pr.get("pasos", []):
                ck = pa.get("check") or {}
                if pa.get("estado") == "ok" and ck.get("tipo") == "py_func" and str(pa.get("archivo", "")).endswith(".py") and not _PRUEBA_PELIGROSA.search(ck.get("prueba", "")):
                    cands.append(("proyecto", (pr, pa)))
    except Exception: pass
    random.shuffle(cands)
    for tipo, x in cands:
        if nuevos >= n: break
        tmp = tempfile.mkdtemp(prefix="modelo_")
        try:
            if tipo == "caja":
                ide = _id(f"caja_{x['lenguaje']}_{x['nombre']}")
                if ide in hay: continue
                arch = "programa.py" if x["lenguaje"] == "python" else "programa.sh"
                open(os.path.join(tmp, arch), "w").write(B.codigo_prueba(x) + "\n")
                meta = {"lenguaje": x["lenguaje"], "archivo": arch, "esperado": str(x["prueba"]["esperado"]), "origen": "caja de bloques: " + x["nombre"]}
            else:
                pr, pa = x; ide = _id(f"proy_{pr.get('slug')}_{pa['archivo'][:-3]}")
                if ide in hay: continue
                src = os.path.join(H(pr.get("dir") or f"~/waix/work/proyecto_{pr['slug']}"), pa["archivo"])
                if not os.path.isfile(src) or os.path.getsize(src) > 20000: continue
                shutil.copy2(src, os.path.join(tmp, pa["archivo"]))
                meta = {"lenguaje": "python", "archivo": pa["archivo"], "prueba": pa["check"]["prueba"], "esperado": pa["check"]["esperado"],
                        "origen": f"proyecto {pr.get('slug')} paso {pa.get('id')}"}
            json.dump(meta, open(os.path.join(tmp, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            ok, out, err = _correr_modelo(tmp)
            if not ok: continue  # solo código que pasa su prueba solo
            meta["copiado"] = time.strftime("%d/%m/%Y %H:%M")
            json.dump(meta, open(os.path.join(tmp, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            shutil.copytree(tmp, os.path.join(MODELOS, ide)); hay.add(ide); nuevos += 1
            log(parte="modelo", resultado="copiado", modelo=ide, origen=meta["origen"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return nuevos


# Cambios chicos: (nombre, lenguaje, función, causa, pista de prevención)
def _m_dos_puntos(s): return re.sub(r"^(\s*(def|if|for|while|else|try|except)\b[^\n]*):[ \t]*$", r"\1", s, count=1, flags=re.M)
def _m_parentesis(s):
    m = re.search(r"\)[ \t]*$", s, re.M); return s[:m.start()] + s[m.end():] if m else s
def _m_sangria(s): return re.sub(r"^([ \t]+)(\S)", r"\2", s, count=1, flags=re.M)
def _m_comillas(s):
    m = re.search(r"'([^'\n]*)'", s); return s[:m.end() - 1] + s[m.end():] if m else s
def _m_nombre(s):
    m = re.search(r"^def (\w+)\(", s, re.M); return s.replace(f"def {m.group(1)}(", f"def {m.group(1)}_x(", 1) if m else s
def _m_fi(s): return re.sub(r"^\s*(fi|done)\s*$\n?", "", s, count=1, flags=re.M)
def _m_corchete(s): return s.replace("[ ", "[", 1)
def _m_then(s): return re.sub(r";\s*(then|do)\b", "", s, count=1)
MUTACIONES = [
    ("quitar_dos_puntos", "python", _m_dos_puntos, "Faltan los dos puntos (:) al final de una línea def/if/for/while.", "Cada línea que abre un bloque termina en : y la siguiente va con sangría."),
    ("quitar_parentesis", "python", _m_parentesis, "Un paréntesis se abrió y no se cerró.", "Cuente ( y ) en la línea antes de guardar."),
    ("quitar_sangria", "python", _m_sangria, "Se perdió la sangría de una línea dentro de un bloque.", "Lo que va dentro de def/if/for lleva 4 espacios más."),
    ("quitar_comilla", "python", _m_comillas, "Un texto se abrió con comillas y no se cerró.", "Cada texto abre y cierra con la misma comilla."),
    ("renombrar_funcion", "python", _m_nombre, "Se cambió el nombre de una función y las llamadas usan el nombre viejo.", "Si renombra una función, busque y cambie todas sus llamadas."),
    ("quitar_fi_done", "bash", _m_fi, "Falta el cierre de un bloque (fi o done).", "Cada if termina en fi y cada for/while en done."),
    ("quitar_espacio_corchete", "bash", _m_corchete, "Falta el espacio después de [ en una condición.", "Escriba siempre [ espacio condición espacio ]."),
    ("quitar_then_do", "bash", _m_then, "Falta then (en if) o do (en for/while).", "Escriba if ...; then y for ...; do en la misma línea."),
]


def _patron_de(msg):
    """Patrón general del mensaje real: última línea con 'Error'/'error', sin rutas ni números de línea."""
    ls = [l.strip() for l in msg.splitlines() if l.strip()]
    if not ls: return ""
    ln = next((l for l in reversed(ls) if re.search(r"(Error|error|expected|unexpected|not found|never closed)", l)), ls[-1])
    ln = re.sub(r"^.*?line \d+:\s*", "", ln)  # bash: «archivo: line 3: »
    ln = re.sub(r"\s*\(.*?line \d+\)$", "", ln)
    ln = re.sub(r"\s+on line \d+$", "", ln)
    p = re.escape(ln[:90])
    p = re.sub(r"'(?:[^'\\]|\\.)*'", "'[^']*'", p); p = re.sub(r"`(?:[^'\\]|\\.)*'", "`[^']*'", p); p = re.sub(r"\d+", r"\\d+", p)
    try: return p if re.search(p, msg) else ""
    except re.error: return ""


def estudiar_clon(e):
    if e["clones"] >= MAX_CLONES: return log(parte="clon", resultado="tope diario")
    try: ms = [x for x in os.listdir(MODELOS) if os.path.isfile(os.path.join(MODELOS, x, "meta.json"))]
    except Exception: ms = []
    if not ms: return log(parte="clon", resultado="no hay modelos todavía")
    random.shuffle(ms); muts = []
    for ide in ms:
        d = os.path.join(MODELOS, ide)
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
        src = open(os.path.join(d, meta["archivo"]), encoding="utf-8").read()
        muts = [m for m in MUTACIONES if m[1] == meta["lenguaje"] and m[2](src) != src]
        if muts: break
    if not muts: return log(parte="clon", resultado="ningún cambio chico aplica a los modelos")
    nom, lg, fn, causa, pista = random.choice(muts)
    tmp = tempfile.mkdtemp(prefix="estudio_")
    try:
        shutil.copytree(d, os.path.join(tmp, "m"))
        open(os.path.join(tmp, "m", meta["archivo"]), "w", encoding="utf-8").write(fn(src))
        ok, out, err = _correr_modelo(os.path.join(tmp, "m"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not SIMULAR: e["clones"] += 1
    if ok: return log(parte="clon", modelo=ide, cambio=nom, resultado="siguió funcionando (el cambio no rompió nada)")
    msg = _limpio(err or out)
    if not err: return log(parte="clon", modelo=ide, cambio=nom, resultado="salida distinta sin mensaje de error", salida=out[-120:])
    ruta = ERR[lg]; ya, L = _cubierto(msg, ruta)
    if ya: return log(parte="clon", modelo=ide, cambio=nom, resultado="se rompió; el diccionario ya lo conoce", por=ya.get("pattern", "")[:60], msg=msg[-150:])
    if e["entradas"] >= MAX_ENTRADAS: return log(parte="clon", modelo=ide, cambio=nom, resultado="se rompió con error nuevo; tope diario de entradas", msg=msg[-150:])
    pat = _patron_de(msg)
    if not pat: return log(parte="clon", modelo=ide, cambio=nom, resultado="se rompió; no pude sacar un patrón seguro", msg=msg[-150:])
    if lg == "bash":  # el diccionario de Bash está en inglés
        causa, pista = {"quitar_fi_done": ("A block is missing its closing word (fi or done).", "Every if ends with fi and every for/while with done."),
                        "quitar_espacio_corchete": ("Missing space after [ in a test.", "Always write [ space condition space ]."),
                        "quitar_then_do": ("Missing then (if) or do (for/while).", "Write if ...; then and for ...; do on the same line.")}.get(nom, (causa, pista))
    if SIMULAR: return log(parte="clon", modelo=ide, cambio=nom, resultado="se agregaría (simulado)", patron=pat)
    if _agregar_entrada(ruta, _entrada(lg, pat, causa, pista, msg, f"practica_bloques: clon {nom}"), L):
        e["entradas"] += 1
        return log(parte="clon", modelo=ide, cambio=nom, resultado="agregado al diccionario", patron=pat, archivo=os.path.basename(ruta))
    log(parte="clon", modelo=ide, cambio=nom, resultado="patrón repetido", patron=pat)


def main():
    a = sys.argv[1:]
    if "--estado" in a:
        print(json.dumps(estado(), ensure_ascii=False)); return 0
    os.makedirs(WORK, exist_ok=True)
    try:  # una sola práctica a la vez
        if os.path.exists(LOCK) and time.time() - os.path.getmtime(LOCK) < 600: return log(parte="inicio", resultado="ya hay una práctica corriendo") or 0
        open(LOCK, "w").write(str(os.getpid()))
    except Exception: pass
    try:
        ram = ram_libre_mb()
        if ram and ram < RAM_MIN_MB: return log(parte="inicio", resultado=f"poca RAM libre ({ram} MB); lo dejo para después") or 0
        e = estado()
        if e["bloques"] >= MAX_BLOQUES and e["entradas"] >= MAX_ENTRADAS and e["clones"] >= MAX_CLONES:
            return log(parte="inicio", resultado="topes del día cumplidos") or 0
        practicar_bloque(e); guardar_estado(e)
        practicar_error(e); guardar_estado(e)
        try: poblar_modelos(3)
        except Exception as ex: log(parte="modelo", resultado="error al copiar", det=str(ex)[:200])
        if random.random() < 0.5 or "--forzar" in a or SIMULAR: estudiar_clon(e); guardar_estado(e)
        log(parte="fin", hoy=e)
    finally:
        try:
            if open(LOCK).read().strip() == str(os.getpid()): os.remove(LOCK)
        except Exception: pass
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
