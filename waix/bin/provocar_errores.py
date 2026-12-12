#!/usr/bin/env python3
"""provocar_errores.py — 27/11/2026 grok-bot (pedido de FitoGF 10:43: diccionarios hasta 1000 entradas, sin texto inventado).

Provoca errores REALES sin LLM ni internet: snippets chicos válidos + mutaciones (quitar paréntesis/comillas/dos puntos,
nombre no definido, tipo equivocado, índice fuera de rango, clave faltante, import inexistente, división por cero,
archivo inexistente, recursión, JSON inválido...) y llamadas con argumentos equivocados. Los corre con el intérprete real
(python3, bash, node, clang++ si están; no instala nada), toma el mensaje real, lo normaliza a una firma (tipo + mensaje sin
nombres variables), descarta lo que ya cubren los diccionarios y guarda {pattern, cause, fix, probado, mensaje_real}.
Solo guarda si el error se reprodujo dos veces. Copia .bak antes del primer cambio del día. Valida el JSON tras escribir.

Uso:  provocar_errores.py --lote [--tope N] [--lang python,bash,javascript,cpp] [--simular]
      provocar_errores.py --dic [--tope N] [--simular]      (diccionario.json desde la stdlib real + diccionario_bash desde help)
      provocar_errores.py --diario                          (lo lanza reposo 1 vez por día, bajo prioridad, con tope diario)
      provocar_errores.py --estado
"""
import json, os, re, sys, time, shutil, subprocess, tempfile, random, hashlib

BIN = os.environ.get("WAIX_BIN") or os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("WAIX_WORK") or os.path.expanduser("~/waix/work")
os.makedirs(WORK, exist_ok=True)
LOG = os.path.join(WORK, "provocar_errores.log")
PROBADOS = os.path.join(WORK, "provocar_errores_probados.json")
META = 1000
BAK_PRIMERO = ".bak-1000_1127"
ARCH = {"python": "errores.json", "bash": "errores_bash.json", "javascript": "errores_javascript.json", "cpp": "errores_cpp.json"}
TOPE_DIA = {"python": 100, "bash": 60, "javascript": 60, "cpp": 12, "dic": 120, "dic_bash": 40}
SIMULAR = False
LIMITE_MB = int(os.environ.get("WAIX_PE_MB", "250"))  # memoria extra máxima de cada proceso de prueba (sobre lo ya cargado)
HOY = time.strftime("%d/%m")


def log(**k):
    k["t"] = time.strftime("%Y-%m-%d %H:%M:%S")
    try: open(LOG, "a", encoding="utf-8").write(json.dumps(k, ensure_ascii=False) + "\n")
    except Exception: pass


def mem_libre_mb():
    try:
        for l in open("/proc/meminfo"):
            if l.startswith("MemAvailable:"): return int(l.split()[1]) // 1024
    except Exception: pass
    return 9999


def interprete(nombre):
    return shutil.which(nombre)


# ---------------------------------------------------------------- firmas
KEEP = {
    "python": {"int", "float", "str", "list", "dict", "set", "tuple", "NoneType", "bool", "bytes", "bytearray", "function", "method",
               "builtin_function_or_method", "module", "type", "complex", "range", "frozenset", "generator", "map", "filter", "zip",
               "object", "utf-8", "ascii", "self", "return", "break", "continue", "yield", "await", "print", "exec", "in", "else",
               "elif", "if", "for", "while", "def", "class", "try", "with", "lambda", "import", "from", "as", "is", "not", "and", "or"},
    "javascript": {"undefined", "null", "new", "let", "const", "var", "function", "class", "return", "await", "async", "import",
                   "export", "else", "if", "for", "while", "catch", "try", "super", "this", "yield", "of", "in", "static", "case"},
    "bash": {"fi", "then", "done", "do", "else", "elif", "esac", "if", "for", "while", "case", "in", "until", "function", "newline",
             "&&", "||", ";;", "(", ")", "{", "}", "|", ";", "&", "'", '"', "`", "]", "]]", "[", "[[", "s", "y"},
    "cpp": {"int", "double", "float", "char", "bool", "void", "long", "std::string", "const char *", "auto", "main", "std",
            "std::cout", "std::endl", "std::vector", "if", "else", "for", "while", "return", "class", "struct", "->", ".", ";",
            "{", "}", "(", ")", "[", "]", "<", ">", ",", "=", "==", "const"},
}
# el sujeto variable de estas frases se generaliza (no va entre comillas en el mensaje real)
SUJETO = {
    "python": [r"no such (?:table|column): (?P<v>\S+)", r"(?:table|index) (?P<v>\w+) already exists", r"constraint failed: (?P<v>\S+)",
               r"unsupported hash type (?P<v>\S+)", r"unknown encoding: (?P<v>\S+)", r"bad escape (?P<v>\\\S+)",
               r"(?P<v>[\w.]+)\(\) (?=\w)", r"(?P<v>\S+) is not in list", r"near (?P<v>\"[^\"]*\")",
               r"unsupported operand type\(s\) for (?P<v>.+?): '", r"repeated: (?P<v>\w+)", r"abstract class (?P<v>\w+)", r"is not a valid (?P<v>\w+)",
               r"\[Errno \d+\] [^:]+: (?P<v>'.*')$", r"named (?P<v>\w+)$", r"^\w+Error: (?P<v>\w+) expected \d+ argument"],
    "javascript": [r"^(?:\w*Error: )?(?P<v>[\w$.\[\]'\"()]+?) is not (?:defined|a function|iterable|a constructor|a valid|an object)",
                   r"Class constructor (?P<v>\w+)", r"receiver (?P<v>.+)$", r"Method (?P<v>[\w.$\[\] ]+?) called on",
                   r"(?P<v>[\w.]+) called on (?:null|undefined|non-object)", r"(?:^|: )(?P<v>(?:number|string|object|boolean)? ?[^ ]+) is not iterable",
                   r"Invalid code point (?P<v>\S+)", r"Cannot convert (?P<v>\S+) to a BigInt", r"The number (?P<v>\S+) cannot",
                   r"Cannot create property '[^']*' on (?:string|number|boolean) (?P<v>'[^']*'|\S+)",
                   r"^\w*Error: (?P<v>.+?) is not (?:a |an )?\w+", r" ?: (?P<v>(?:Symbol\(\)|\[object \w+\]|-?[\d.]+n?|NaN|Infinity|undefined|null|x|true|false|'[^']*'|\"[^\"]*\"|#<\w+>))$",
                   r"(?:position|column|line) (?P<v>\d+)", r"Invalid (?:time value|count value|array length): (?P<v>.+)$"],
    "bash": [],
    "cpp": [r"no member named (?P<v>'[^']*') in", r"in (?P<v>'[^']*')$"],
}


def _ultima_linea(msg, lang):
    ls = [l.rstrip() for l in (msg or "").splitlines() if l.strip()]
    if not ls: return ""
    if lang == "cpp":
        e = next((l for l in ls if re.search(r"\berror: ", l)), "")
        return re.sub(r"^.*?\berror: ", "", e).strip() if e else ""
    if lang == "javascript":
        e = next((l for l in ls if re.match(r"^\s*[A-Z]\w*(Error|Exception)\b|^\s*Error\b", l)), ls[0])
        return e.strip()
    if lang == "bash":
        e = next((l for l in reversed(ls) if not l.startswith("+")), ls[-1])
        e = re.sub(r"^\S*?bash: (?:-c: )?(?:line \d+: )?", "", e)
        e = re.sub(r"^\S*?/(?:caso|tmp\w*)\S*: (?:line \d+: )?", "", e)
        e = re.sub(r"^[\w.\-]+: line \d+: ", "", e)
        return e.strip()
    return ls[-1].strip()


def _limpiar_rutas(s):
    s = re.sub(r"/data/data/com\.termux/files/\S*?/(?=[^/\s]+)", "", s)
    s = re.sub(r"(?:/[\w.\-]+)+/(?=[\w.\-]+)", "", s)
    s = re.sub(r"pe_\w+", "x", s)
    return s


def patron(line, lang):
    """Firma regex del mensaje: escapa el texto fijo, generaliza lo variable (nombres entre comillas, números, rutas)."""
    keep = KEEP.get(lang, set()); spans = []
    for rx in SUJETO.get(lang, []):
        for m in re.finditer(rx, line):
            if "v" in m.groupdict() and m.group("v"): spans.append((m.start("v"), m.end("v"), r".+?"))
    quotes = r"(?<![\w])'[^'\n]{0,80}'(?![\w])|\"[^\"\n]{0,80}\"|`[^`'\n]{0,80}'|‘[^’\n]{0,80}’|0x[0-9a-fA-F]+|\d+"
    for m in re.finditer(quotes, line):
        t = m.group(0)
        if t[0].isdigit():
            spans.append((m.start(), m.end(), r"0x[0-9a-fA-F]+" if t.startswith("0x") else r"\d+")); continue
        inner = t[1:-1]
        if inner in keep or (len(inner) <= 3 and not re.search(r"[A-Za-z0-9_]", inner)):
            continue
        spans.append((m.start() + 1, m.end() - 1, r"[^'\"`’]*" if inner else ""))
    spans.sort(); out = []; i = 0
    for a, b, rep in spans:
        if a < i: continue
        out.append(re.escape(line[i:a])); out.append(rep); i = b
    out.append(re.escape(line[i:]))
    p = "".join(out)
    p = re.sub(r"(?:\\ )+$", "", p)
    return p


BASH_COMUNES = {"cat", "ls", "cd", "cp", "mv", "mkdir", "grep", "sed", "awk", "head", "tail", "sort", "cut", "chmod", "python3",
                "node", "source", ".", "tar", "find", "wc", "printf", "read", "test", "[", "[[", "export", "declare", "local", "shift",
                "exit", "return", "date", "seq", "expr", "tr", "xargs", "touch", "ln", "readarray", "mapfile", "let", "unset", "set"}
BASH_CONOCIDOS = set()  # se completa más abajo con builtins y comandos
GENERICO_BASH = r"invalid option|invalid number|not a valid identifier|numeric argument required|No such file|Permission denied|Is a directory|Not a directory|File exists|missing operand|extra operand|unrecognized option|invalid argument|requires an argument|option requires"


TOK = "QQVARQQ"


def firma(msg, lang):
    line = _limpiar_rutas(_ultima_linea(msg, lang))[:220]
    if not line or len(line) < 12: return "", ""
    base = line
    if lang == "bash":
        # «cmd: <algo variable>: mensaje» -> el medio se generaliza; un primer segmento que no es comando (variable, expresión) también
        segs = line.split(": ")
        if len(segs) >= 2:
            conocido = segs[0] in BASH_CONOCIDOS
            if len(segs) >= 3 and conocido and not segs[1].startswith(("line ", "warning")) and (" " not in segs[1] or segs[1].startswith("`")):
                segs[1] = TOK
            if not conocido or (segs[0] not in BASH_COMUNES and re.search(GENERICO_BASH, ": ".join(segs[1:]))):
                segs[0] = TOK
            base = ": ".join(segs)
    p = patron(base, lang).replace(TOK, ".+?")
    p = re.sub(r"(?<!\\)\\ ", " ", p)
    try:
        ok = re.search(p, line)
    except re.error:
        return "", ""
    if not ok: return "", ""
    letras = re.findall(r"[A-Za-z]{3,}", re.sub(r"\\.", " ", p))
    if len(p) < 18 or len(letras) < 2: return "", ""
    return line, p


# ---------------------------------------------------------------- causa + pista por plantilla
def _t(rx, causa, pista): return (re.compile(rx, re.I), causa, pista)

PLANTILLAS = {"python": [
    _t(r"was never closed", "Se abrió un signo {q} y nunca se cerró.", "Busque dónde se abre en la línea indicada y ciérrelo antes de seguir."),
    _t(r"^SyntaxError: unmatched", "Sobra un signo de cierre {q} sin su apertura.", "Quite el cierre que sobra o agregue el signo que abre."),
    _t(r"closing parenthesis .* does not match", "Se cerró con un signo distinto al que se abrió.", "Empareje ( con ), [ con ] y { con }."),
    _t(r"expected ':'", "Falta : al final de una línea def/if/for/while/class/try.", "Agregue : al final de esa línea."),
    _t(r"unterminated (triple-quoted )?string", "Un texto entre comillas no se cerró.", "Cierre la comilla con el mismo tipo con que abrió."),
    _t(r"forgot a comma", "Faltan comas entre elementos.", "Separe cada elemento de la lista o argumentos con una coma."),
    _t(r"expected an indented block", "Después de una línea con : no hay bloque con sangría.", "Ponga debajo al menos una línea con 4 espacios (o pass)."),
    _t(r"unexpected indent", "Una línea tiene sangría donde no corresponde.", "Alinee la línea con las de su mismo bloque."),
    _t(r"unindent does not match", "La sangría no coincide con ningún bloque anterior.", "Use siempre múltiplos de 4 espacios; no mezcle niveles."),
    _t(r"inconsistent use of tabs", "Se mezclan tabuladores y espacios en la sangría.", "Use solo espacios (4 por nivel)."),
    _t(r"invalid character|invalid non-printable", "Hay un carácter raro (comilla tipográfica, guion largo o invisible) copiado de un texto.", "Reemplácelo por el signo normal del teclado."),
    _t(r"invalid decimal literal|invalid (hexadecimal|octal|binary|imaginary|digit)", "Un número quedó pegado a letras, tiene un dígito inválido o un nombre empieza con número.", "Los nombres no empiezan con número; para multiplicar use *."),
    _t(r"leading zeros", "Un número entero empieza con 0.", "Quite los ceros de la izquierda (o use 0o para octal)."),
    _t(r"Maybe you meant '==' |invalid syntax\. Maybe you meant", "Se usó = (asignar) donde se quería comparar.", "Para comparar use ==."),
    _t(r"cannot assign to|cannot delete", "A la izquierda de = (o en del) hay algo que no es una variable.", "A la izquierda de = solo van nombres, elementos [i] o atributos."),
    _t(r"'return' outside function", "Hay un return fuera de una función.", "Ponga el return dentro del def (con sangría) o quítelo."),
    _t(r"'(break|continue)' (outside|not properly in) loop", "break/continue fuera de un bucle.", "Úselos solo dentro de for o while."),
    _t(r"'(yield|await)' outside", "yield/await fuera de una función que lo permita.", "await solo dentro de async def; yield solo dentro de def."),
    _t(r"follows keyword argument|follows default argument|parameter without a default follows", "Orden de argumentos equivocado.", "Primero los argumentos sin nombre/sin valor por defecto, después los con nombre."),
    _t(r"duplicate argument|keyword argument repeated", "Un argumento aparece dos veces.", "Deje cada nombre de argumento una sola vez."),
    _t(r"Missing parentheses in call to 'print'|Did you mean print", "print sin paréntesis (estilo Python 2).", "En Python 3 escriba print(...)."),
    _t(r"f-string", "Error dentro de un f-string (llaves o comillas).", "Cierre cada { con } y use comillas distintas dentro de las llaves."),
    _t(r"expected 'except' or 'finally'", "Un try no tiene except ni finally.", "Agregue except ...: o finally: al mismo nivel que try."),
    _t(r"default 'except:' must be last", "Un except sin tipo quedó antes de otros except.", "Ponga el except: general al final."),
    _t(r"nonlocal declaration not allowed|used prior to (global|nonlocal) declaration|is assigned to before (global|nonlocal)", "global/nonlocal mal ubicado.", "Declare global/nonlocal en la primera línea de la función."),
    _t(r"illegal expression for augmented assignment", "+= o -= sobre algo que no es variable.", "Use += solo con un nombre, elemento [i] o atributo."),
    _t(r"starred|multiple starred", "Uso incorrecto de * al desempaquetar.", "Use un solo *nombre dentro de una lista o tupla a la izquierda."),
    _t(r"EOF|unexpected end", "El código terminó antes de tiempo (falta cerrar algo).", "Revise que todo bloque o paréntesis abierto se cierre."),
    _t(r"^SyntaxError: invalid syntax", "Python no entiende la línea: falta o sobra un signo.", "Mire el signo justo antes de la marca ^ y la línea anterior."),
    _t(r"^SyntaxError|^IndentationError", "Python no entiende la forma en que está escrita la línea.", "Lea el mensaje y corrija solo el signo o palabra indicados."),
    _t(r"is not defined", "Se usa un nombre que no existe todavía (sin definir, mal escrito o sin import).", "Revise la ortografía, defínalo antes o agregue el import."),
    _t(r"cannot access local variable|referenced before assignment", "Se usa una variable local antes de darle valor.", "Dele valor antes de usarla o pásela como argumento."),
    _t(r"cannot access free variable", "Una función interna usa una variable de afuera antes de que exista.", "Asigne la variable antes de llamar a la función interna."),
    _t(r"unsupported operand type", "Se operaron dos tipos que no se combinan con ese signo{tipos}.", "Convierta uno de los dos (int(), float() o str()) antes de operar."),
    _t(r"can only concatenate", "Se intentó unir con + un texto/lista con otro tipo.", "Convierta con str() o use un f-string."),
    _t(r"can't multiply sequence by non-int", "Se multiplicó una lista/texto por algo que no es entero.", "Convierta el número con int() antes de multiplicar."),
    _t(r"'NoneType' object", "La variable vale None: una función no devolvió nada.", "Revise que la función tenga return con el valor."),
    _t(r"object is not subscriptable", "Se usaron corchetes [] sobre un valor que no se puede indexar{tipo}.", "Use [] solo con listas, textos o diccionarios."),
    _t(r"object is not callable", "Se usaron paréntesis () sobre algo que no es una función{tipo}.", "¿Una variable tapa una función con el mismo nombre? Renómbrela."),
    _t(r"object is not iterable|argument of type .* is not iterable|cannot unpack non-iterable", "Se recorrió (for/in o desempaquetado) un valor que no es una colección{tipo}.", "Para números use range(n); revise qué tipo tiene la variable."),
    _t(r"object is not an iterator", "next() sobre algo que no es iterador.", "Use next(iter(valor))."),
    _t(r"has no attribute", "Ese valor no tiene el método o atributo pedido{tipo}.", "Compruebe el nombre con dir(valor) y el tipo con type(valor)."),
    _t(r"does not support item assignment|does not support item deletion|doesn't support item deletion", "Se intentó cambiar un elemento de algo inmutable{tipo}.", "Textos y tuplas no se cambian: cree uno nuevo."),
    _t(r"cannot be interpreted as an integer", "Se pasó un decimal u otro tipo donde va un entero{tipo}.", "Convierta con int() (por ejemplo en range())."),
    _t(r"indices must be integers", "Se indexó con un valor que no es entero{tipo}.", "Use un entero como índice; convierta con int()."),
    _t(r"unhashable type", "Se usó una lista/dict/set como clave de diccionario o elemento de set.", "Use una tupla o un texto como clave."),
    _t(r"missing \d+ required (positional|keyword-only) argument", "Se llamó a una función sin todos sus argumentos.", "Compare la llamada con la línea def: mismo número de argumentos."),
    _t(r"takes \d+ positional argument|takes exactly|takes no arguments|takes at most|takes at least|takes from|expected (at most |at least )?\d+ arguments?, got|expected \d+ arguments?|\d+ arguments? expected", "Se pasó una cantidad de argumentos distinta a la que acepta la función.", "Cuente los argumentos; en métodos de clase falta self en el def."),
    _t(r"unexpected keyword argument|takes no keyword arguments|is an invalid keyword argument", "Se pasó un argumento con nombre que la función no acepta.", "Revise los nombres de parámetros con help(función)."),
    _t(r"got multiple values for", "Un mismo argumento llegó por posición y por nombre.", "Páselo solo una vez."),
    _t(r"must be non-?negative|must be nonnegative|must be positive|must be >= ?0|cannot be negative|negative (count|shift|value)", "Se pasó un número negativo donde solo se aceptan positivos.", "Revise el signo del valor antes de llamar."),
    _t(r"read-only|has no setter|can't set attribute|readonly attribute|objects is not writable|attribute .* is not writable", "Se intentó cambiar un atributo de solo lectura.", "Cree un objeto nuevo en vez de cambiar ese atributo."),
    _t(r"must be real number|must be (a )?str|must be (an )?int|an integer is required|must be a (string|number|unicode)|must be str, bytes|bytes-like object is required|argument must be|must be .*, not|expected .*, got|expected str|expected bytes", "Se pasó un tipo de dato distinto al que espera la función{tipo}.", "Convierta el valor (int(), float(), str(), .encode()) antes de llamar."),
    _t(r"not supported between instances", "Se compararon (<, >) dos tipos distintos{tipos}.", "Convierta ambos al mismo tipo antes de comparar u ordenar."),
    _t(r"bad operand type for unary", "Se usó - o + o ~ delante de un tipo que no es número.", "Convierta el valor a número antes."),
    _t(r"has no len", "Se pidió len() de algo que no tiene largo{tipo}.", "len() funciona con listas, textos y diccionarios."),
    _t(r"is not JSON serializable", "json.dumps no sabe guardar ese tipo{tipo}.", "Convierta a lista/dict/str antes, o use default=str."),
    _t(r"JSON object must be str", "json.loads recibió algo que no es texto.", "Pase el texto leído del archivo (o use json.load con el archivo)."),
    _t(r"sequence item \d+: expected str instance", "join() recibió elementos que no son texto.", "Convierta cada elemento: ' '.join(map(str, lista))."),
    _t(r"not all arguments converted|not enough arguments for format|unsupported format character|format requires", "Los % del texto no coinciden con los valores.", "Use un f-string o cuente los %s y los valores."),
    _t(r"Unknown format code|Invalid format specifier|format spec|Format specifier|Replacement index|unsupported format string", "El formato en format/f-string no sirve para ese valor.", "Revise el código de formato (d para enteros, f para decimales) y los índices."),
    _t(r"reduce\(\) of empty", "reduce() con una lista vacía y sin valor inicial.", "Dé un valor inicial como tercer argumento."),
    _t(r"Can't instantiate abstract class", "Se creó un objeto de una clase con métodos abstractos sin implementar.", "Implemente esos métodos en la subclase."),
    _t(r"invalid literal for int|could not convert string to float|could not convert string to complex|complex\(\) arg is a malformed", "Se convirtió a número un texto que no es número.", "Valide con .isdigit() o use try/except ValueError."),
    _t(r"too many values to unpack|not enough values to unpack", "La cantidad de variables a la izquierda no coincide con los valores.", "Ponga tantas variables como elementos tenga."),
    _t(r"not in list|substring not found|is not in", "Se buscó un elemento que no está.", "Compruebe primero con «in» antes de buscarlo o quitarlo."),
    _t(r"empty separator", "split() con separador vacío.", "Use list(texto) para separar letras."),
    _t(r"arg is an empty sequence|iterable argument is empty|empty sequence|Cannot choose from an empty|empty range|no median for empty|requires at least|mean requires|must have at least", "Se pidió un valor de una colección vacía o un rango vacío.", "Revise que la lista no esté vacía (if lista:) antes."),
    _t(r"does not match format|unconverted data remains", "El texto de fecha no coincide con el formato de strptime.", "Haga coincidir exactamente el formato (%Y-%m-%d, etc.)."),
    _t(r"index out of range", "Se pidió una posición que no existe{tipo}.", "Los índices van de 0 a len()-1; revise el largo."),
    _t(r"must be in \d+\.\.\d+|is out of range for month|year .* is out of range|bad month|day is out of range|out of range for", "Un valor de fecha/número está fuera del rango permitido.", "Revise los límites (mes 1..12, día según el mes)."),
    _t(r"math domain error|expected a nonnegative input|not defined for negative", "Operación matemática sin resultado (raíz, log o factorial de negativo).", "Revise el signo del valor antes de llamar."),
    _t(r"incorrect header check|while decompressing|invalid stored block|invalid distance", "Los datos no están comprimidos con ese formato o están rotos.", "Compruebe que los datos sean del formato correcto (zlib/gzip) y estén completos."),
    _t(r"UnpicklingError|pickle data was truncated", "Los datos no son un pickle válido.", "Cargue solo archivos creados con pickle.dump; prefiera JSON."),
    _t(r"locale\.Error|unsupported locale", "Ese idioma (locale) no está instalado en el teléfono.", "Use el locale por defecto o formatee a mano."),
    _t(r"is not a valid", "Ese valor no está entre las opciones válidas (por ejemplo de un Enum).", "Revise la lista de valores permitidos."),
    _t(r"math range error|too large|Numerical result out of range|Result too large|overflow", "El resultado es demasiado grande para el tipo.", "Use enteros o números más chicos; evite float con potencias enormes."),
    _t(r"cannot convert float (NaN|infinity)", "Se convirtió a entero un NaN o infinito.", "Compruebe con math.isfinite() antes de int()."),
    _t(r"Exceeds the limit", "Entero gigantesco convertido a texto.", "Evite str() de números enormes o use sys.set_int_max_str_digits."),
    _t(r"division by zero|modulo by zero|divide by zero|cannot be raised to a negative power|denominator", "Se dividió (o %) por cero.", "Antes de dividir, compruebe que el divisor no sea 0."),
    _t(r"pop from (an )?empty|popitem\(\): dictionary is empty|empty deque|empty set|index out of range.*heap", "Se sacó un elemento de una colección vacía.", "Compruebe que no esté vacía antes de pop()."),
    _t(r"index out of range", "Se pidió una posición que no existe{tipo}.", "Los índices van de 0 a len()-1; revise el largo."),
    _t(r"^KeyError", "La clave pedida no existe en el diccionario.", "Use dic.get(clave) o compruebe con «in»."),
    _t(r"No module named", "El módulo no existe o no está instalado.", "Revise el nombre; no instale nada sin OK de FitoGF."),
    _t(r"cannot import name", "Ese nombre no existe dentro del módulo importado.", "Revise el nombre exacto con dir(módulo)."),
    _t(r"No such file or directory", "El archivo o carpeta no existe en esa ruta.", "Compruebe la ruta con os.path.exists() antes de abrir."),
    _t(r"Is a directory", "Se abrió una carpeta como si fuera archivo.", "Use os.listdir() para carpetas o agregue el nombre del archivo."),
    _t(r"Not a directory", "Una parte de la ruta es un archivo, no una carpeta.", "Revise la ruta."),
    _t(r"File exists", "Se creó algo que ya existe.", "Use exist_ok=True o compruebe con os.path.exists()."),
    _t(r"Permission denied|Operation not permitted|Read-only file system", "No hay permiso para esa ruta.", "Trabaje dentro de ~/waix o ~/; nunca root."),
    _t(r"not readable|File not open for|I/O operation on closed file|closed file|^io\.UnsupportedOperation", "Se usó un archivo cerrado o abierto en el modo equivocado.", "Ábralo con el modo correcto ('r','w','a') y úselo dentro del with."),
    _t(r"maximum recursion depth", "Una función se llama a sí misma sin caso que la detenga.", "Ponga primero un if que devuelva sin volver a llamarse."),
    _t(r"Expecting value|Expecting property name|Expecting ',' delimiter|Expecting ':' delimiter|Extra data|Unterminated string|Invalid control character|Invalid .escape|JSONDecodeError", "El texto no es JSON válido.", "JSON usa comillas dobles, sin comas finales; valide con json.loads en partes."),
    _t(r"codec can't decode", "El archivo no está en esa codificación.", "Abra con encoding='utf-8', errors='replace' o lea en modo 'rb'."),
    _t(r"codec can't encode", "Un carácter no existe en esa codificación.", "Use encoding='utf-8'."),
    _t(r"re\.(error|PatternError)|unterminated subpattern|nothing to repeat|bad escape|unbalanced parenthesis|unterminated character set|bad character range|missing \)|invalid group reference", "La expresión regular está mal escrita.", "Escape los signos especiales con \\ o use re.escape(texto)."),
    _t(r"sqlite3|no such table|no such column|syntax error|already exists|constraint failed|Incorrect number of bindings|closed database", "Error de SQLite en la consulta o en los datos.", "Revise el nombre de tabla/columna y la consulta SQL; use ? para los valores."),
    _t(r"Incorrect padding|Non-base64|Odd-length string|non-hexadecimal|Invalid base64", "El texto codificado (base64/hex) está incompleto o tiene caracteres de más.", "Compruebe el texto completo antes de decodificar."),
    _t(r"does not appear to be an IPv|badly formed hexadecimal UUID|Invalid isoformat|invalid literal|InvalidOperation|ConversionSyntax", "El texto no tiene el formato que espera la función.", "Valide el formato del texto antes de convertirlo."),
    _t(r"read-only|has no setter|can't set attribute|readonly attribute|not writable", "Se intentó cambiar un atributo de solo lectura.", "Cree un objeto nuevo en vez de cambiar ese atributo."),
    _t(r"changed size during iteration", "Se cambió un dict/set mientras se recorría.", "Recorra una copia: for k in list(d):"),
    _t(r"^TypeError", "Tipo de dato equivocado para esa operación{tipo}.", "Revise con type() qué tipo tiene cada valor y conviértalo."),
    _t(r"^ValueError", "El tipo es correcto pero el valor no sirve.", "Revise el valor que se pasa (rango, formato, vacío)."),
    _t(r"Error|Exception", "Error de Python al ejecutar.", "Lea la última línea del error y la línea de código indicada."),
], "javascript": [
    _t(r"is not defined", "Se usa un nombre que no existe (mal escrito o sin declarar).", "Declárelo con let/const antes o revise la ortografía."),
    _t(r"Cannot read propert(y|ies) of (undefined|null)", "Se leyó una propiedad de algo que vale {nul}.", "Compruebe el valor antes (if (x)) o use x?.prop."),
    _t(r"Cannot set propert(y|ies) of (undefined|null)", "Se asignó una propiedad sobre algo que vale {nul}.", "Cree el objeto antes de asignarle propiedades."),
    _t(r"is not a function", "Se llamó con () a algo que no es una función.", "Revise el nombre del método y el tipo del valor."),
    _t(r"is not a constructor", "Se usó new con algo que no es una clase.", "Quite new o use la clase correcta."),
    _t(r"is not iterable", "Se recorrió con for...of / spread algo que no es colección.", "Use un array; para objetos, Object.keys(obj)."),
    _t(r"Assignment to constant", "Se reasignó una variable const.", "Use let si el valor va a cambiar."),
    _t(r"before initialization", "Se usó una variable let/const antes de su declaración.", "Mueva la declaración arriba del uso."),
    _t(r"has already been declared", "Se declaró dos veces el mismo nombre.", "Quite la segunda declaración o use otro nombre."),
    _t(r"Maximum call stack", "Una función se llama a sí misma sin caso que la detenga.", "Ponga primero la condición que corta la recursión."),
    _t(r"Unexpected end of JSON|is not valid JSON|in JSON at position|JSON", "El texto no es JSON válido.", "JSON usa comillas dobles y sin comas finales."),
    _t(r"Unexpected end of input", "El código termina sin cerrar un bloque o paréntesis.", "Cuente { } y ( ) hasta que coincidan."),
    _t(r"missing \) after argument list", "Falta cerrar un paréntesis o una coma entre argumentos.", "Revise la llamada en esa línea."),
    _t(r"Unexpected token|Unexpected identifier|Unexpected string|Unexpected number|Unexpected template|Invalid or unexpected token|Unexpected strict mode|Unexpected eval|Unexpected reserved", "Signo o palabra en un lugar donde JavaScript no la espera.", "Mire el signo indicado y el anterior (coma, paréntesis, comillas)."),
    _t(r"Unterminated|Invalid regular expression|Invalid flags", "Texto, plantilla o expresión regular sin cerrar o mal escrita.", "Cierre comillas/backticks y escape los signos de la regex."),
    _t(r"Illegal return|Illegal break|Illegal continue|await is only valid|Unsyntactic|Undefined label", "return/break/await fuera del lugar permitido.", "Úselos dentro de una función/bucle (await dentro de async)."),
    _t(r"Invalid left-hand side|Invalid destructuring", "A la izquierda de = hay algo que no se puede asignar.", "Use == o === para comparar."),
    _t(r"Cannot mix BigInt", "Se mezcló BigInt con número normal.", "Convierta con BigInt(n) o Number(b)."),
    _t(r"BigInt", "Conversión a BigInt no válida.", "BigInt solo acepta enteros."),
    _t(r"Invalid array length|Invalid typed array length|Array buffer allocation|Invalid array buffer length", "Largo de array negativo o enorme.", "Use un entero entre 0 y 2^32-1."),
    _t(r"Invalid count value|Invalid string length", "repeat()/padStart() con número negativo o infinito.", "Use un entero >= 0 y razonable."),
    _t(r"argument must be between|radix|digits argument|precision", "Argumento numérico fuera de rango (toFixed, toString, toPrecision).", "Revise el rango permitido del argumento."),
    _t(r"Invalid time value|Invalid Date", "La fecha no es válida.", "Compruebe con isNaN(fecha) antes de usarla."),
    _t(r"Reduce of empty array", "reduce() de un array vacío sin valor inicial.", "Dé un valor inicial como segundo argumento."),
    _t(r"circular structure", "JSON.stringify de un objeto que se contiene a sí mismo.", "Quite la referencia circular o use un replacer."),
    _t(r"Cannot convert undefined or null to object|called on null or undefined|Cannot convert a Symbol|Cannot convert object to primitive", "Se pasó null/undefined/Symbol donde va un objeto o texto.", "Compruebe el valor antes de usarlo."),
    _t(r"Cannot destructure", "Se desestructuró algo que vale undefined o null.", "Dé un valor por defecto: const {a} = obj || {}."),
    _t(r"incompatible receiver|called on non-object|not an object|non-object", "Se llamó un método con un objeto del tipo equivocado.", "Llame el método sobre el tipo correcto (Map, Set, Date...)."),
    _t(r"Class constructor .* cannot be invoked without 'new'", "Se llamó una clase sin new.", "Use new Clase()."),
    _t(r"Must call super constructor|super", "Se usó this en una subclase antes de llamar super().", "Llame super() en la primera línea del constructor."),
    _t(r"Cannot find module", "El módulo no existe o no está instalado.", "Revise la ruta ('./archivo.js'); no instale nada sin OK."),
    _t(r"ENOENT", "El archivo o carpeta no existe.", "Compruebe la ruta con fs.existsSync()."),
    _t(r"EISDIR|ENOTDIR|EEXIST|EACCES|EPERM|ESRCH", "Problema de ruta o permiso: carpeta/archivo equivocado, ya existe o sin permiso.", "Revise la ruta y trabaje dentro de ~/waix."),
    _t(r"ERR_INVALID_ARG_TYPE|argument must be of type|must be of type", "Se pasó un tipo de argumento equivocado a una función de Node.", "Revise el tipo que pide la función (string, Buffer, número)."),
    _t(r"ERR_|Invalid URL|Digest method not supported|incorrect header check", "Valor no válido para esa función de Node.", "Revise el valor que se pasa (URL, nombre de hash, datos)."),
    _t(r"Invalid code point|Invalid character|URI malformed|normalization form", "Código de carácter, forma o URI no válidos.", "Revise el valor antes de convertirlo."),
    _t(r"read only|read-only|Cannot assign to read only|not extensible|Cannot redefine|Cannot delete|Cannot add property|object is not extensible|Cannot create property", "Se intentó cambiar algo de solo lectura o congelado.", "Copie el objeto/valor y cambie la copia."),
    _t(r"Private field|#\w+", "Uso incorrecto de un campo privado #.", "Use el campo # solo dentro de su clase."),
    _t(r"could not be cloned", "structuredClone no copia funciones ni objetos especiales.", "Clone solo datos simples (objetos, arrays, textos, números)."),
    _t(r"^TypeError", "Tipo de valor equivocado para esa operación.", "Revise con typeof qué tipo tiene el valor."),
    _t(r"^RangeError", "Un número está fuera del rango permitido.", "Revise los límites del argumento."),
    _t(r"^SyntaxError", "JavaScript no entiende la línea.", "Revise signos, comillas y llaves en esa línea."),
    _t(r"Error", "Error de JavaScript al ejecutar.", "Lea el mensaje y la línea indicada."),
], "bash": [
    _t(r"unexpected EOF while looking for matching", "Una comilla o paréntesis se abrió y no se cerró.", "Cierre la comilla/paréntesis con el mismo signo."),
    _t(r"syntax error near unexpected token", "Palabra o signo {q} en un lugar inesperado.", "Revise if/then/fi, for/do/done y los ; antes de then/do."),
    _t(r"unexpected end of file", "Un bloque quedó sin cerrar (falta fi/done/esac/}).", "Cada if/for/while/case necesita su palabra de cierre."),
    _t(r"command not found", "El comando no existe o está mal escrito.", "Revise la ortografía; no instale nada sin OK."),
    _t(r"No such file or directory", "El archivo o carpeta no existe en esa ruta.", "Compruebe con [ -e ruta ] antes."),
    _t(r"Permission denied", "El archivo no tiene permiso de ejecución o lectura.", "Ejecute con bash archivo.sh o pida OK para chmod +x."),
    _t(r"unary operator expected", "Una variable vacía dentro de [ ] deja la prueba incompleta.", "Ponga la variable entre comillas: [ \"$x\" = a ]."),
    _t(r"integer expression expected|integer expected", "-eq/-lt/-gt comparan números y llegó texto.", "Use = para textos o compruebe que sea número."),
    _t(r"too many arguments", "La prueba o el comando recibió más palabras de las que espera.", "Ponga las variables entre comillas dobles."),
    _t(r"binary operator expected|conditional binary operator expected|unexpected argument|syntax error in conditional|argument expected", "Prueba [ ] o [[ ]] mal escrita o incompleta.", "Use espacios y dos valores: [ \"$a\" = \"$b\" ]."),
    _t(r"missing `\]'|missing ']'", "Falta ] o el espacio antes de ].", "Escriba [ condición ] con espacios a ambos lados."),
    _t(r"division by 0", "División por cero en $(( )).", "Compruebe que el divisor no sea 0."),
    _t(r"unbound variable", "Con set -u se usó una variable sin valor.", "Dele valor o use ${var:-defecto}."),
    _t(r"readonly variable", "Se cambió una variable readonly.", "Use otro nombre."),
    _t(r"bad substitution", "La expansión ${...} está mal escrita.", "Revise llaves y nombre: ${nombre}."),
    _t(r"bad array subscript", "Índice de array no válido.", "Use un índice entero >= 0."),
    _t(r"ambiguous redirect", "La redirección > apunta a una variable vacía o con espacios.", "Ponga la ruta entre comillas y compruebe que tenga valor."),
    _t(r"value too great for base|invalid arithmetic operator|operand expected|syntax error: invalid|arithmetic syntax error|exponent less than 0|invalid number", "Expresión aritmética no válida (número con 0 inicial, texto o signo de más).", "Use solo números enteros; 08 y 09 se leen como octal: use 10#08."),
    _t(r"not a valid identifier", "Nombre de variable no válido.", "Use letras, números y _, sin empezar con número ni espacios alrededor de =."),
    _t(r"numeric argument required", "exit/return/shift recibió texto en vez de número.", "Pase un número entero."),
    _t(r"shift count out of range", "shift pidió más argumentos de los que hay.", "Compruebe $# antes de shift."),
    _t(r"can only be used in a function", "local fuera de una función.", "Use local solo dentro de una función."),
    _t(r"can only `return'|can only .return", "return fuera de una función.", "Use exit en el script; return solo dentro de funciones."),
    _t(r"only meaningful in", "break/continue fuera de un bucle.", "Úselos dentro de for/while/until."),
    _t(r"here-document", "Un here-document << no encontró su palabra de cierre.", "La palabra final debe estar sola en su línea, sin espacios."),
    _t(r"Is a directory", "Se usó una carpeta como si fuera archivo.", "Agregue el nombre del archivo a la ruta."),
    _t(r"Not a directory", "Una parte de la ruta es un archivo.", "Revise la ruta."),
    _t(r"File exists", "Lo que se quiere crear ya existe.", "Use mkdir -p o compruebe con [ -e ]."),
    _t(r"invalid option|unrecognized option|illegal option|unknown option", "El comando no acepta esa opción.", "Mire las opciones con comando --help o help comando."),
    _t(r"option requires an argument|requires an argument", "A la opción le falta su valor.", "Agregue el valor después de la opción."),
    _t(r"missing operand|extra operand|missing file operand|missing destination", "Faltan o sobran argumentos para el comando.", "Revise cuántos archivos/valores espera (comando --help)."),
    _t(r"unterminated `s' command|unknown option to `s'|unknown command|-e expression", "La orden de sed está mal escrita.", "Use sed 's/viejo/nuevo/' con las tres barras."),
    _t(r"awk|source line", "El programa de awk está mal escrito.", "Ponga el programa entre comillas simples: awk '{print $1}'."),
    _t(r"invalid date", "date no entiende ese texto de fecha.", "Use formato AAAA-MM-DD."),
    _t(r"non-integer argument|non-numeric argument|invalid floating point|not a number|invalid time interval|invalid line count|invalid number of|invalid width|invalid count", "Se pasó texto donde el comando espera un número.", "Compruebe que la variable sea número."),
    _t(r"Invalid range end|Unmatched|Invalid preceding regular|Invalid regular expression|Trailing backslash|Invalid back reference|Invalid character class|Invalid content", "Expresión regular mal escrita.", "Escape los signos especiales con \\ o use grep -F."),
    _t(r"you must specify a list|fields are numbered from 1|invalid field|field number", "cut necesita -f, -c o -b con una lista válida (desde 1).", "Ejemplo: cut -d, -f1."),
    _t(r"unknown predicate|paths must precede|missing argument to", "find recibió una opción mal escrita.", "Ejemplo: find . -name '*.py'."),
    _t(r"maximum function nesting|recursion", "Una función se llama a sí misma sin caso que la detenga.", "Ponga una condición que termine la recursión."),
    _t(r"cannot execute binary file|Exec format error|bad interpreter|cannot execute", "Se ejecutó algo que no es un script válido.", "Revise la primera línea #! y que sea texto."),
    _t(r"circular name reference|nameref", "Referencia de nombre (declare -n) a sí misma.", "Use otro nombre para la referencia."),
    _t(r"cannot stat|cannot access|cannot open|cannot create|cannot remove|can't open|can't cd", "No se puede acceder a esa ruta.", "Compruebe que exista y que sea la ruta correcta."),
    _t(r"No space left", "El destino está lleno.", "Libere espacio o escriba en otra ruta."),
    _t(r"Bad file descriptor", "Se usó un descriptor (>&9) que no está abierto.", "Abra el descriptor con exec 9>archivo antes de usarlo."),
    _t(r"invalid signal|signal specification", "Nombre o número de señal inexistente.", "Vea las señales válidas con kill -l."),
    _t(r"no such job|no current job|no job control|directory stack empty|not found", "No existe ese trabajo, entrada o elemento.", "Revise con jobs/dirs/type antes de usarlo."),
    _t(r".", "Error de Bash al ejecutar.", "Lea el comando y la línea indicada en el error."),
], "cpp": [
    _t(r"expected ';'", "Falta ; al final de una instrucción o declaración.", "Agregue ; donde indica el error."),
    _t(r"use of undeclared identifier .*did you mean 'std::", "Se usó un nombre de la biblioteca estándar sin std::.", "Escriba std:: delante (std::cout, std::string)."),
    _t(r"use of undeclared identifier", "Se usa un nombre que no está declarado (o falta su #include).", "Declárelo antes o agregue el #include correcto."),
    _t(r"unknown type name", "Tipo desconocido: falta #include o std::.", "Agregue el #include y use std:: (std::string)."),
    _t(r"file not found", "El #include apunta a una cabecera que no existe.", "Revise el nombre de la cabecera (<iostream>, <vector>)."),
    _t(r"no member named", "Ese objeto/clase no tiene ese miembro.", "Revise el nombre del miembro y el tipo del objeto."),
    _t(r"no matching function for call|no matching constructor|no matching member function", "Ninguna versión de la función acepta esos argumentos.", "Revise cantidad y tipos de argumentos."),
    _t(r"too few arguments|too many arguments", "Cantidad de argumentos distinta a la declarada.", "Compare la llamada con la declaración."),
    _t(r"cannot initialize|no viable conversion|assigning to .* from incompatible|incompatible", "Tipos incompatibles al asignar o inicializar.", "Convierta el valor o cambie el tipo de la variable."),
    _t(r"invalid operands to binary expression", "Operador usado con tipos que no lo soportan.", "Revise los tipos de ambos lados del operador."),
    _t(r"expected '\}'|extraneous closing brace|expected '\{'", "Llaves { } que no coinciden.", "Cuente las { y } de cada bloque."),
    _t(r"expected '\)'|expected '\('|expected '\]'", "Paréntesis o corchete sin cerrar o faltante.", "Revise ( ) y [ ] en esa línea."),
    _t(r"expected expression|expected unqualified-id|expected member name|expected identifier", "Falta una expresión o nombre donde el compilador lo espera.", "Revise el signo anterior: puede sobrar o faltar algo."),
    _t(r"redefinition of|conflicting types|redeclared", "El mismo nombre se definió dos veces.", "Deje una sola definición."),
    _t(r"missing terminating", "Texto entre comillas sin cerrar.", "Cierre la comilla en la misma línea."),
    _t(r"called object type .* is not a function", "Se usaron () sobre algo que no es función.", "Revise que el nombre sea una función."),
    _t(r"member reference type .* is a pointer|member reference base type .* is not a structure", "Uso de . y -> equivocado.", "Con punteros use ->; con objetos use punto."),
    _t(r"cannot assign to|read-only variable|const-qualified", "Se modifica una variable const.", "Quite const o use otra variable."),
    _t(r"excess elements|array subscript is not an integer|array", "Error con el tamaño o índice de un array.", "Revise el tamaño declarado y que el índice sea entero."),
    _t(r"must return 'int'", "main debe devolver int.", "Escriba int main() y return 0;."),
    _t(r"incomplete type", "Se usa un tipo declarado pero no definido completo.", "Incluya la cabecera o defina la clase antes."),
    _t(r"abstract class", "Se crea un objeto de una clase abstracta.", "Implemente los métodos virtuales puros en una subclase."),
    _t(r"deleted", "Se usa una función o constructor borrado (= delete).", "Use otra forma de crear/copiar el objeto (por ejemplo std::move)."),
    _t(r"is a private member|is a protected member|private", "Acceso a un miembro privado desde afuera de la clase.", "Use un método público o cambie a public:."),
    _t(r"not a constant expression|case value", "Se necesita un valor constante (case, tamaño de array).", "Use constexpr o un número fijo."),
    _t(r"cannot jump|break statement not in|continue statement not in", "Salto o break fuera de lugar.", "Ponga llaves { } en el case o use break dentro de bucles/switch."),
    _t(r"non-void function|void function .* should not return|return type|should return a value", "El return no coincide con el tipo de la función.", "Devuelva el tipo declarado o cambie la firma."),
    _t(r"undefined (symbol|reference)", "Se declaró una función pero nunca se definió (falla al enlazar).", "Escriba el cuerpo de la función o compile el otro .cpp."),
    _t(r"no type named|is not a member of|no template named|deduction|template argument", "Ese tipo/plantilla no existe o no se pudo deducir.", "Revise el nombre, el #include y los argumentos de la plantilla."),
    _t(r"declaration of variable .* with deduced type|requires an initializer", "Variable auto o const sin valor inicial.", "Dé un valor al declarar: auto x = 0;"),
    _t(r"error", "Error de compilación de C++.", "Lea la línea indicada y el signo marcado con ^."),
]}


def explicar(lang, line, caso):
    for rx, c, f in PLANTILLAS.get(lang, []):
        if rx.search(line):
            q = re.search(r"'([^\w\s]{1,3})'|`([^']{1,4})'", line)
            q = (q.group(1) or q.group(2)) if q else ""
            tipos = re.findall(r"'(\w+)'", line)
            tipo = f" (aquí: {tipos[0]})" if len(tipos) >= 1 and tipos[0] in KEEP["python"] else ""
            tps = f" (aquí: {tipos[0]} y {tipos[1]})" if len(tipos) >= 2 else ""
            nul = "null" if "null" in line else "undefined"
            c = c.replace("{q}", f"«{q}»" if q else "").replace("{tipo}", tipo).replace("{tipos}", tps).replace("{nul}", nul)
            c = re.sub(r"\s+", " ", c).replace(" .", ".")
            if caso.get("ctx"): c = c.rstrip(".") + f". Caso visto: {caso['ctx']}."
            return c[:220], f[:160]
    return "", ""


# ---------------------------------------------------------------- casos Python
PY_SINTAXIS = [
    ("print('hola'", "dejar un paréntesis sin cerrar"), ("x = [1, 2, 3", "dejar un corchete sin cerrar"), ("d = {'a': 1", "dejar una llave sin cerrar"),
    ("print('hola'))", "poner un paréntesis de más"), ("x = [1, 2]]", "poner un corchete de más"), ("x = (1, 2]", "cerrar ( con ]"),
    ("def f()\n    return 1", "olvidar los dos puntos en def"), ("if True\n    pass", "olvidar los dos puntos en if"),
    ("for i in range(3)\n    print(i)", "olvidar los dos puntos en for"), ("while False\n    pass", "olvidar los dos puntos en while"),
    ("class A\n    pass", "olvidar los dos puntos en class"), ("try:\n    pass\nexcept\n    pass", "olvidar los dos puntos en except"),
    ("print('hola)", "olvidar cerrar la comilla"), ('s = """abc', "olvidar cerrar triple comilla"), ("x = [1 2 3]", "olvidar comas en lista"),
    ("def f():\nreturn 1", "olvidar la sangría"), ("x = 1\n    y = 2", "poner sangría de más"),
    ("if True:\n        a = 1\n    b = 2", "desalinear la sangría"), ("if True:\n\ta = 1\n        b = 2", "mezclar tab y espacios"),
    ("x = “hola”", "pegar comillas tipográficas"), ("x = 2x", "pegar número y letra"), ("1abc = 3", "empezar un nombre con número"),
    ("x = 007", "poner ceros a la izquierda"), ("if x = 1:\n    pass", "usar = en vez de =="), ("f() = 3", "asignar a una llamada"),
    ("'a' = 1", "asignar a un literal"), ("return 5", "usar return fuera de función"), ("break", "usar break fuera de bucle"),
    ("continue", "usar continue fuera de bucle"), ("yield 1", "usar yield fuera de función"), ("await f()", "usar await fuera de función"),
    ("f(a=1, 2)", "poner argumento posicional después de uno con nombre"), ("def f(a=1, b):\n    pass", "poner parámetro sin defecto después de uno con defecto"),
    ("def f(a, a):\n    pass", "repetir un parámetro"), ("f(a=1, a=2)", "repetir argumento con nombre"), ("print 'hola'", "usar print sin paréntesis"),
    ("x = f'{1 + }'", "dejar un f-string incompleto"), ("x = f'{'", "abrir llave en f-string sin cerrar"), ("try:\n    pass\nx = 1", "dejar try sin except"),
    ("try:\n    pass\nexcept:\n    pass\nexcept ValueError:\n    pass", "poner except general antes de otro"),
    ("nonlocal x", "usar nonlocal fuera de función"), ("def f():\n    x = 1\n    global x", "declarar global después de usar"),
    ("f() += 1", "usar += sobre una llamada"), ("*a, *b = [1, 2]", "usar dos asteriscos al desempaquetar"), ("*a = [1]", "desempaquetar con * sin lista"),
    ("del 5", "borrar un literal"), ("x = (1,\n", "terminar el archivo con paréntesis abierto"), ("def f(:\n    pass", "poner : dentro de los paréntesis"),
    ("lambda x: return x", "usar return dentro de lambda"), ("import", "dejar import sin módulo"), ("from math import", "dejar from sin nombres"),
    ("x = 1 +", "dejar una suma incompleta"), ("x = [i for i in]", "dejar comprensión incompleta"), ("x = {1: }", "dejar diccionario sin valor"),
    ("class A:\n    def f(self)\n        pass", "olvidar : en método"), ("if True:\npass", "olvidar sangría tras if"), ("else:\n    pass", "poner else sin if"),
    ("elif x:\n    pass", "poner elif sin if"), ("x = 1 if True", "dejar if ternario sin else"), ("print(1,, 2)", "poner dos comas seguidas"),
    ("x = 'a' 'b' 1", "pegar un número tras textos"), ("def class():\n    pass", "usar class como nombre"), ("for = 3", "usar for como nombre"),
    ("x = 0b102", "usar dígito no binario"), ("x = 0xZZ", "usar hexadecimal inválido"), ("x = 1__0", "usar dos guiones bajos en número"),
    ("a, b = 1, 2,,", "dejar coma doble al final"), ("with open('a') as:\n    pass", "dejar with sin nombre"), ("x = not", "dejar not sin valor"),
    ("assert", "dejar assert vacío"), ("raise from e", "usar raise from sin excepción"), ("def f():\n    pass\n  x = 1", "sangría que no coincide"),
    ("import math.", "terminar import con punto"), ("x === 1", "usar === de JavaScript"), ("x = true && false", "usar && de JavaScript"),
    ("if (x > 1) {\n    print(x)\n}", "usar llaves de JavaScript"), ("print('a' + )", "dejar + sin segundo valor"), ("x = [1, 2,", "terminar con lista abierta"),
    ("x = 1\nelse:\n    pass", "else suelto"), ("def f():\n    '''doc", "docstring sin cerrar"), ("x = u'abc' b'abc'", "mezclar texto y bytes"),
    ("match x:\n    case 1\n        pass", "olvidar : en case"), ("x = ...+", "expresión incompleta"), ("@\ndef f(): pass", "decorador vacío"),
    ("print(f'{x!z}')", "conversión inválida en f-string"), ("x = 1 ++ ", "dejar ++ incompleto"), ("global", "global sin nombre"),
    ("def f(*):\n    pass", "asterisco solo en parámetros"), ("def f(**a, b):\n    pass", "parámetro después de **kwargs"), ("x = [*]", "asterisco suelto en lista"),
    ("print(**)", "doble asterisco suelto"), ("x = {**}", "doble asterisco suelto en dict"), ("a = 1 = 2", "dos signos = seguidos con literal"),
    ("x = lambda: yield", "yield en lambda"), ("async def f():\n    yield from g()", "yield from en async"), ("def f():\n    return\n        x = 1", "sangría extra tras return"),
    ("x = [1, 2 3]", "falta coma en lista"), ("print('a' 'b' c)", "falta coma entre argumentos"), ("x = {'a' 1}", "falta : en diccionario"),
    ("for x in range(3):\nprint(x)", "falta sangría en for"), ("class A:\npass", "falta sangría en class"), ("while True:\n# c\nx = 1", "falta sangría en while"),
    ("x = 'abc\n'", "salto de línea dentro de comillas"), ("x = 1.2.3", "número con dos puntos decimales"), ("x = 5 not in", "not in incompleto"),
    ("import a as", "import as sin nombre"), ("from . import", "from . incompleto"), ("x = (yield)", "yield fuera de función entre paréntesis"),
    ("def f(a, /, b, /):\n    pass", "dos barras en parámetros"), ("x: int: str = 1", "anotación doble"), ("del f()", "borrar una llamada"),
    ("(a, b) += 1", "+= sobre una tupla"), ("x = [1, 2][", "corchete de índice sin cerrar"), ("print(f'{}')", "f-string con llaves vacías"),
    ("x = f'{a!}'", "f-string con ! sin conversión"), ("except ValueError:\n    pass", "except sin try"), ("finally:\n    pass", "finally sin try"),
    ("with open('a') as f\n    pass", "olvidar : en with"), ("def f():\n  if True:\n      pass\n    x = 1", "sangría intermedia que no coincide"),
]
PY_RUNTIME = [
    ("1 + 'a'", "sumar número y texto"), ("'a' + 1", "sumar texto y número"), ("[1] + 'a'", "sumar lista y texto"), ("'a' * 1.5", "multiplicar texto por decimal"),
    ("None + 1", "sumar None"), ("len(5)", "pedir len de un número"), ("x = 5\nx[0]", "indexar un número"), ("x = None\nx[0]", "indexar None"),
    ("x = 5\nx()", "llamar un número"), ("list = [1]\nlist('ab')", "tapar list con una variable"), ("for i in 5: pass", "recorrer un número"),
    ("a, b = 5", "desempaquetar un número"), ("a, b = [1, 2, 3]", "desempaquetar de más"), ("a, b, c = [1, 2]", "desempaquetar de menos"),
    ("'abc'[5]", "pedir índice fuera de un texto"), ("[1, 2][5]", "pedir índice fuera de una lista"), ("(1, 2)[5]", "pedir índice fuera de una tupla"),
    ("x = []\nx[0] = 1", "asignar a índice inexistente"), ("[].pop()", "pop de lista vacía"), ("[1].pop(5)", "pop con índice inexistente"),
    ("{}['a']", "pedir clave inexistente"), ("{}.popitem()", "popitem de dict vacío"), ("set().pop()", "pop de set vacío"),
    ("import modulo_que_no_existe", "importar módulo inexistente"), ("from math import raiz", "importar nombre inexistente"),
    ("1 / 0", "dividir por cero"), ("1 // 0", "división entera por cero"), ("1 % 0", "módulo por cero"), ("1.0 / 0", "dividir decimal por cero"),
    ("1.0 % 0", "módulo decimal por cero"), ("0.0 ** -1", "elevar cero a negativo"), ("divmod(1, 0)", "divmod por cero"),
    ("open('no_existe.txt')", "abrir archivo inexistente"), ("open('.')", "abrir una carpeta"), ("open('no/existe/a.txt', 'w')", "escribir en carpeta inexistente"),
    ("import os\nos.mkdir('d')\nos.mkdir('d')", "crear carpeta que ya existe"), ("import os\nos.listdir('no_existe')", "listar carpeta inexistente"),
    ("open('a.txt','w').write('x')\nimport os\nos.listdir('a.txt')", "listar un archivo como carpeta"),
    ("def f(): return f()\nf()", "recursión sin fin"), ("import json\njson.loads('')", "json de texto vacío"), ("import json\njson.loads(\"{'a': 1}\")", "json con comillas simples"),
    ("import json\njson.loads('{\"a\": 1,}')", "json con coma final"), ("import json\njson.loads('[1, 2')", "json sin cerrar"), ("import json\njson.loads('{\"a\" 1}')", "json sin dos puntos"),
    ("import json\njson.loads('{\"a\": 1} x')", "json con texto extra"), ("import json\njson.loads('\"abc')", "json con texto sin cerrar"),
    ("import json\njson.loads('{\"a\": \"x\ty\"}')", "json con tabulador crudo"), ("import json\njson.loads('{\"a\": \"\\\\q\"}')", "json con escape inválido"),
    ("import json\njson.loads('{a: 1}')", "json sin comillas en la clave"), ("import json\njson.dumps({1, 2})", "json.dumps de un set"), ("import json\njson.loads(5)", "json.loads de un número"),
    ("int('abc')", "convertir texto a entero"), ("int('3.5')", "convertir texto decimal a entero"), ("float('abc')", "convertir texto a decimal"), ("int(None)", "convertir None a entero"),
    ("int([1])", "convertir lista a entero"), ("range(1.5)", "range con decimal"), ("[1, 2][1.0]", "indexar con decimal"), ("'abc'['a']", "indexar texto con texto"),
    ("{[1]: 2}", "usar lista como clave"), ("{[1]}", "poner lista en set"), ("def f(a): pass\nf()", "olvidar argumento"), ("def f(): pass\nf(1)", "pasar argumento de más"),
    ("def f(a): pass\nf(b=1)", "pasar argumento con nombre inexistente"), ("def f(a): pass\nf(1, a=2)", "pasar el mismo argumento dos veces"),
    ("class A:\n    def m(): pass\nA().m()", "olvidar self"), ("'abc'.push('d')", "usar push en un texto"), ("[1].push(2)", "usar push en una lista"),
    ("'abc'.length", "usar length en un texto"), ("x = None\nx.append(1)", "usar método sobre None"), ("import math\nmath.raiz(4)", "pedir función inexistente de un módulo"),
    ("s = 'abc'\ns[0] = 'x'", "cambiar letra de un texto"), ("t = (1, 2)\nt[0] = 5", "cambiar elemento de tupla"), ("s = 'abc'\ndel s[0]", "borrar letra de un texto"),
    ("[1, 2].remove(5)", "quitar elemento que no está"), ("[1, 2].index(5)", "buscar índice de algo que no está"), ("'abc'.index('z')", "buscar texto que no está"),
    ("'a b'.split('')", "split con separador vacío"), ("max([])", "max de lista vacía"), ("min([])", "min de lista vacía"), ("import random\nrandom.choice([])", "choice de lista vacía"),
    ("import random\nrandom.randint(5, 1)", "randint con rango al revés"), ("import statistics\nstatistics.mean([])", "promedio de lista vacía"),
    ("import math\nmath.sqrt(-1)", "raíz de negativo"), ("import math\nmath.log(0)", "log de cero"), ("import math\nmath.exp(1000)", "exp de número enorme"),
    ("float(10**400)", "pasar entero gigante a decimal"), ("int(float('nan'))", "convertir NaN a entero"), ("int(float('inf'))", "convertir infinito a entero"),
    ("str(10**5000)", "pasar entero gigante a texto"), ("import datetime\ndatetime.date(2026, 13, 1)", "fecha con mes 13"), ("import datetime\ndatetime.date(2026, 2, 30)", "fecha con día inexistente"),
    ("import datetime\ndatetime.datetime.strptime('27/11/2026', '%Y-%m-%d')", "strptime con formato distinto"), ("import datetime\ndatetime.datetime.strptime('2026-11-27x', '%Y-%m-%d')", "strptime con texto extra"),
    ("import datetime\ndatetime.date.fromisoformat('27-11-2026')", "fromisoformat con formato equivocado"), ("import datetime\ndatetime.time(25)", "hora 25"),
    ("'%d' % 'a'", "formatear texto con %d"), ("'%s %s' % ('a',)", "faltar valores en formato %"), ("'%s' % ('a', 'b')", "sobrar valores en formato %"),
    ("'{:d}'.format('a')", "formato d con texto"), ("'{:d}'.format(1.5)", "formato d con decimal"), ("'{0} {1}'.format('a')", "faltar valores en format"),
    ("'{x}'.format(y=1)", "format con nombre inexistente"), ("f'{1:q}'", "código de formato inválido"), ("' '.join([1, 2])", "join de números"),
    ("sorted([1, 'a'])", "ordenar números y textos juntos"), ("1 < 'a'", "comparar número con texto"), ("None < 1", "comparar None con número"), ("-'a'", "negar un texto"),
    ("import functools\nfunctools.reduce(lambda a, b: a + b, [])", "reduce de lista vacía"), ("next([1])", "next de una lista"),
    ("'abc' + b'x'", "sumar texto y bytes"), ("b'\\xff'.decode('utf-8')", "decodificar bytes inválidos"), ("'ñ'.encode('ascii')", "codificar ñ en ascii"),
    ("import re\nre.compile('(')", "regex con paréntesis abierto"), ("import re\nre.compile('*a')", "regex que empieza con *"), ("import re\nre.compile('\\\\q')", "regex con escape inválido"),
    ("import re\nre.compile('a)')", "regex con paréntesis de más"), ("import re\nre.compile('[a')", "regex con corchete abierto"), ("import re\nre.compile('[z-a]')", "regex con rango al revés"),
    ("import re\nre.sub('a', '\\\\9', 'a')", "regex con grupo inexistente en reemplazo"), ("import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('SELECT * FROM t')", "consultar tabla inexistente"),
    ("import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('SELEC 1')", "escribir mal SELECT"), ("import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE t(a)')\nc.execute('CREATE TABLE t(a)')", "crear tabla dos veces"),
    ("import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE t(a)')\nc.execute('SELECT b FROM t')", "pedir columna inexistente"),
    ("import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE t(a UNIQUE)')\nc.execute('INSERT INTO t VALUES (1)')\nc.execute('INSERT INTO t VALUES (1)')", "repetir valor único"),
    ("import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE t(a NOT NULL)')\nc.execute('INSERT INTO t VALUES (NULL)')", "insertar NULL en NOT NULL"),
    ("import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE t(a)')\nc.execute('INSERT INTO t VALUES (?, ?)', (1,))", "dar menos valores que ?"),
    ("import sqlite3\nc = sqlite3.connect(':memory:')\nc.close()\nc.execute('SELECT 1')", "usar base cerrada"),
    ("f = open('a.txt', 'w')\nf.close()\nf.write('x')", "escribir en archivo cerrado"), ("open('a.txt', 'w').read()", "leer archivo abierto para escribir"),
    ("open('b.txt', 'w').write('x')\nopen('b.txt').write('y')", "escribir en archivo abierto para leer"), ("open('c.txt', 'w').write(5)", "escribir un número en archivo"),
    ("import base64\nbase64.b64decode('abc')", "decodificar base64 incompleto"), ("bytes.fromhex('zz')", "hex inválido"), ("import binascii\nbinascii.unhexlify('abc')", "hex de largo impar"),
    ("import uuid\nuuid.UUID('x')", "UUID inválido"), ("import ipaddress\nipaddress.ip_address('999.1.1.1')", "dirección IP inválida"), ("import hashlib\nhashlib.new('md9')", "hash inexistente"),
    ("import hashlib\nhashlib.sha256('abc')", "hash de texto sin encode"), ("'abc'.encode('utf-99')", "codificación inexistente"), ("import zlib\nzlib.decompress(b'xx')", "descomprimir datos inválidos"),
    ("import struct\nstruct.pack('i', 'a')", "struct con texto"), ("import struct\nstruct.unpack('i', b'a')", "struct con bytes de menos"), ("import decimal\ndecimal.Decimal('abc')", "Decimal de texto"),
    ("import fractions\nfractions.Fraction(1, 0)", "fracción con denominador cero"), ("import collections\ncollections.namedtuple('P', 'x x')", "namedtuple con campo repetido"),
    ("import collections\ncollections.deque().pop()", "pop de deque vacío"), ("import heapq\nheapq.heappop([])", "heappop vacío"), ("import string\nstring.Template('$a').substitute()", "Template sin valor"),
    ("import textwrap\ntextwrap.wrap('abc', width=0)", "wrap con ancho cero"), ("import calendar\ncalendar.monthrange(2026, 13)", "monthrange con mes 13"), ("import time\ntime.strptime('x', '%Y')", "time.strptime inválido"),
    ("import itertools\nlist(itertools.islice([1], -1))", "islice con negativo"), ("'abc'.center('a')", "center con texto"), ("'abc'.zfill('3')", "zfill con texto"),
    ("'abc'.replace(1, 2)", "replace con números"), ("'abc'.startswith(1)", "startswith con número"), ("'abc'.split(1)", "split con número"),
    ("dict([1, 2])", "dict de lista simple"), ("dict(a=1)['b']", "clave faltante en dict"), ("setattr(1, 'x', 2)", "poner atributo a un número"),
    ("x = 1\nx.real = 2", "cambiar atributo de solo lectura"), ("import abc\nclass A(abc.ABC):\n    @abc.abstractmethod\n    def f(self): pass\nA()", "crear clase abstracta"),
    ("class A:\n    def __init__(self): return 1\nA()", "init que devuelve valor"), ("isinstance(1, 'int')", "isinstance con texto"), ("chr(-1)", "chr negativo"),
    ("ord('ab')", "ord de dos letras"), ("round('1.5')", "round de texto"), ("abs('a')", "abs de texto"), ("sum(['a', 'b'])", "sum de textos"), ("sum([[1], [2]])", "sum de listas"),
    ("pow(0, -1)", "pow cero a negativo"), ("pow(2, 3, 0)", "pow con módulo cero"), ("hex(1.5)", "hex de decimal"), ("bin('a')", "bin de texto"),
    ("bytes(-1)", "bytes con negativo"), ("bytearray('abc')", "bytearray de texto sin codificación"), ("complex('a')", "complex de texto"), ("slice()", "slice sin argumentos"),
    ("[1, 2, 3][::0]", "paso cero en un corte"), ("def g():\n    yield 1\ng().send(1)", "enviar valor a generador recién creado"),
    ("x = [1]\nx.sort(key=1)", "sort con key que no es función"), ("list(map(1, [1]))", "map con número"), ("list(filter(1, [1]))", "filter con número"),
    ("print(undefined_var)", "usar variable no definida"), ("def f():\n    print(y)\n    y = 1\nf()", "usar variable antes de asignarla"),
    ("x = 1\ndef f():\n    x += 1\nf()", "cambiar variable global sin global"), ("import os\nos.rename('no1', 'no2')", "renombrar archivo inexistente"),
    ("import os\nopen('t.txt','w').close()\nos.chmod('t.txt', 0)\nopen('t.txt')", "abrir archivo sin permiso"), ("import os\nos.getcwd(1)", "getcwd con argumento"),
    ("import os.path\nos.path.join(1, 2)", "os.path.join con números"), ("import os\nos.environ['NO_EXISTE_WAIX']", "pedir variable de entorno inexistente"),
    ("import subprocess\nsubprocess.run(['comando_inexistente_waix'])", "ejecutar comando inexistente"), ("import sys\nsys.argv[5]", "pedir argumento que no se pasó"),
    ("import csv\nlist(csv.reader([1]))", "csv con números"), ("import configparser\nc = configparser.ConfigParser()\nc.read_string('a=1')", "ini sin sección"),
    ("import configparser\nc = configparser.ConfigParser()\nc['x']['y']", "sección ini inexistente"), ("import pickle\npickle.loads(b'xx')", "pickle inválido"),
    ("import pathlib\npathlib.Path('no_existe.txt').read_text()", "leer ruta inexistente con pathlib"), ("import shlex\nshlex.split('a \"b')", "shlex con comilla abierta"),
    ("import urllib.parse\nurllib.parse.urlencode('a')", "urlencode de texto"), ("import operator\noperator.itemgetter(5)([1])", "itemgetter fuera de rango"),
    ("import enum\nclass C(enum.Enum):\n    A = 1\nC(5)", "enum con valor inexistente"), ("import enum\nclass C(enum.Enum):\n    A = 1\nC['B']", "enum con nombre inexistente"),
    ("import dataclasses\correo@ejemplo.com\nclass P:\n    x: int\nP()", "dataclass sin campo obligatorio"), ("import array\narray.array('i', [1.5])", "array de enteros con decimal"),
    ("import array\narray.array('z')", "array con tipo inválido"), ("import unicodedata\nunicodedata.name('ab')", "unicodedata con dos letras"), ("import unicodedata\nunicodedata.lookup('NO EXISTE')", "lookup de nombre inexistente"),
    ("import locale\nlocale.setlocale(locale.LC_ALL, 'xx_XX')", "locale inexistente"), ("import threading\nt = threading.Thread(target=int)\nt.start()\nt.start()", "iniciar un hilo dos veces"),
    ("import asyncio\nasyncio.run(1)", "asyncio.run con número"),
    ("x = {'a': 1}\nfor k in x: x['b'] = 2", "cambiar dict mientras se recorre"), ("x = {1}\nfor k in x: x.add(2)", "cambiar set mientras se recorre"),
    ("import sys\nsys.setrecursionlimit(0)", "límite de recursión cero"), ("import time\ntime.sleep(-1)", "sleep negativo"), ("import random\nrandom.sample([1, 2], 5)", "sample más grande que la lista"),
    ("import statistics\nstatistics.stdev([1])", "stdev de un solo dato"), ("import math\nmath.factorial(-1)", "factorial negativo"), ("import math\nmath.factorial(1.5)", "factorial decimal"),
    ("import math\nmath.comb(1, -1)", "comb con negativo"), ("import math\nmath.gcd(1.5, 2)", "gcd con decimal"), ("import math\nmath.isqrt(-1)", "isqrt negativo"),
    ("class A:\n    pass\nA().x", "pedir atributo inexistente de un objeto"), ("class A:\n    pass\nA.x", "pedir atributo inexistente de una clase"), ("import math\nmath.pi = 3\nimport os\nos.path.nada", "atributo inexistente de os.path"),
    ("class A:\n    __slots__ = ('a',)\nA().b = 1", "atributo fuera de __slots__"), ("class A:\n    @property\n    def p(self): return 1\nA().p = 2", "asignar a property sin setter"),
    ("import collections\ncollections.OrderedDict().popitem()", "popitem de OrderedDict vacío"), ("import queue\nqueue.Queue().get_nowait()", "get_nowait de cola vacía"),
    ("import io\nio.StringIO('a').write(1)", "escribir número en StringIO"), ("import io\nb = io.BytesIO()\nb.write('a')", "escribir texto en BytesIO"),
    ("open('d.bin', 'wb').write('texto')", "escribir texto en archivo binario"), ("open('e.txt', 'w').write(b'x')", "escribir bytes en archivo de texto"),
    ("open('f.txt', 'z')", "abrir con modo inválido"), ("open('g.txt', 'w', encoding='nada')", "abrir con codificación inexistente"),
    ("import datetime\ndatetime.datetime.now() - 5", "restar número a fecha"), ("import datetime\ndatetime.date.today() + 1", "sumar número a fecha"),
    ("import datetime\ndatetime.timedelta(days='1')", "timedelta con texto"), ("import datetime\ndatetime.datetime.now() < datetime.date.today()", "comparar datetime con date"),
    ("import datetime\ndatetime.datetime.now(datetime.timezone.utc) - datetime.datetime.now()", "restar fechas con y sin zona horaria"),
    ("x = [1, 2]\nx[1:2] = 5", "asignar número a un corte"), ("x = [1, 2, 3]\nx[::2] = [1]", "asignar corte extendido de otro tamaño"),
    ("'abc' * 'a'", "multiplicar texto por texto"), ("[1] * [2]", "multiplicar listas"), ("{'a': 1} + {'b': 2}", "sumar diccionarios"), ("{1} + {2}", "sumar sets"),
    ("x = 'abc'\nx.append('d')", "append en texto"), ("x = (1,)\nx.append(2)", "append en tupla"), ("x = {}\nx.append(1)", "append en diccionario"),
    ("d = {'a': 1}\nd[0]", "indexar diccionario por posición"), ("d = {'a': 1}\nd.keys()[0]", "indexar keys()"), ("s = {1, 2}\ns[0]", "indexar set"),
    ("import math\nmath.floor('1.5')", "floor de texto"), ("round(1.5, '1')", "round con dígitos texto"), ("int('10', 1)", "int con base 1"), ("int(10, 2)", "int con base y número"),
    ("'abc'.split(maxsplit='1')", "split con maxsplit texto"), ("'a'.join('b', 'c')", "join con dos argumentos"), ("print('a', sep=1)", "print con sep número"),
    ("print('a', end=None, file=1)", "print a un número"), ("input = 5\nlen(input)", "tapar input con número"), ("str = 'x'\nstr(5)", "tapar str con un texto"),
    ("def f(x):\n    return x\nf.x", "atributo inexistente de función"), ("import json\njson.load('archivo.json')", "json.load con texto en vez de archivo"),
    ("import json\nopen('h.json','w').write('{\"a\": }')\njson.load(open('h.json'))", "json con valor faltante"), ("import json\njson.loads('{\"a\": NaNx}')", "json con palabra inválida"),
    ("import json\njson.loads('[1, 2,]')", "json con coma final en lista"), ("import json\njson.loads('{\"a\": 1 \"b\": 2}')", "json sin coma entre claves"),
    ("import json\njson.loads(\"'texto'\")", "json con texto en comillas simples"), ("import json\njson.loads('{\"a\": True}')", "json con True de Python"),
    ("import json\njson.loads('{\"a\": None}')", "json con None de Python"), ("import json\njson.dumps({'a': b'x'})", "json.dumps con bytes"), ("import json\njson.dumps({(1, 2): 3})", "json.dumps con clave tupla"),
]
PY_VALS = ["None", "'x'", "-1", "0", "1.5", "[]", "{}", "b'x'", "(1, 2)", "10**400", "float('nan')", "'2026-13-45'", "[1, 'a']", "-1.5", "''"]
PY_MODS = ["math", "statistics", "json", "re", "os.path", "random", "datetime", "string", "collections", "itertools", "functools", "textwrap",
           "base64", "hashlib", "urllib.parse", "html", "shlex", "fnmatch", "difflib", "heapq", "bisect", "calendar", "unicodedata", "fractions", "decimal",
           "struct", "zlib", "binascii", "colorsys", "copy", "keyword", "uuid", "ipaddress", "cmath", "operator", "secrets", "codecs", "csv", "pprint"]
PY_TIPOS = ["1", "1.5", "'a'", "[1]", "{'a': 1}", "None", "(1,)", "{1}"]
PY_OPS = ["+", "-", "*", "/", "//", "%", "**", "<", "&", "@", "<<"]
PY_PELIGRO = re.compile(r"(?i)(^|\.)(system|popen|remove|unlink|rmdir|rmtree|removedirs|kill|killpg|exec\w*|fork|spawn\w*|exit|_exit|abort|input|sleep|chmod|chown|rename|renames|replace|truncate|"
                        r"write|writelines|mkdir|makedirs|symlink|link|open|urandom|getpass|interact|breakpoint|help|setrecursionlimit|settrace|setprofile|seed|"
                        r"register|tzset|setlocale|putenv|unsetenv|chdir|startfile|pause|alarm|signal|cpu_count)$")


def _metodos(objrepr):
    try: o = eval(objrepr)
    except Exception: return []
    return [m for m in dir(o) if not m.startswith("_") and callable(getattr(o, m, None))]


def casos_python(rnd):
    C = [dict(lang="python", code=c, ctx=x, tipo="sintaxis") for c, x in PY_SINTAXIS]
    C += [dict(lang="python", code=c, ctx=x, tipo="runtime") for c, x in PY_RUNTIME]
    ops = []
    for a in PY_TIPOS:
        for b in PY_TIPOS:
            for op in PY_OPS:
                ops.append(dict(lang="python", code=f"{a} {op} {b}", ctx=f"operar {a} {op} {b}", tipo="operador"))
    rnd.shuffle(ops); C += ops
    for t in PY_TIPOS:
        C += [dict(lang="python", code=f"x = {t}\nx[0]['k']", ctx=f"indexar {t}", tipo="indice"),
              dict(lang="python", code=f"x = {t}\nx()", ctx=f"llamar {t} como función", tipo="llamar"),
              dict(lang="python", code=f"for i in {t}: pass", ctx=f"recorrer {t}", tipo="iterar"),
              dict(lang="python", code=f"x = {t}\nx.no_existe", ctx=f"pedir un atributo a {t}", tipo="atributo"),
              dict(lang="python", code=f"len({t})", ctx=f"pedir len de {t}", tipo="len"),
              dict(lang="python", code=f"x = {t}\nx[0] = 1", ctx=f"asignar elemento a {t}", tipo="asignar"),
              dict(lang="python", code=f"x = {t}\ndel x[0]", ctx=f"borrar elemento de {t}", tipo="borrar"),
              dict(lang="python", code=f"{{{t}: 1}}", ctx=f"usar {t} como clave", tipo="hash"),
              dict(lang="python", code=f"range({t})", ctx=f"range({t})", tipo="range"),
              dict(lang="python", code=f"'abc'[{t}]", ctx=f"indexar texto con {t}", tipo="indice2"),
              dict(lang="python", code=f"[1, 2][{t}]", ctx=f"indexar lista con {t}", tipo="indice3"),
              dict(lang="python", code=f"(1, 2)[{t}]", ctx=f"indexar tupla con {t}", tipo="indice4"),
              dict(lang="python", code=f"int({t})", ctx=f"int({t})", tipo="conv"), dict(lang="python", code=f"float({t})", ctx=f"float({t})", tipo="conv"),
              dict(lang="python", code=f"' '.join({t})", ctx=f"join de {t}", tipo="join"), dict(lang="python", code=f"import json\njson.dumps({t if t != '{1}' else 'object()'})", ctx=f"json.dumps({t})", tipo="json"),
              dict(lang="python", code=f"-{t}", ctx=f"negar {t}", tipo="unario"), dict(lang="python", code=f"a, b = {t}", ctx=f"desempaquetar {t}", tipo="unpack"),
              dict(lang="python", code=f"'%d' % ({t},)", ctx=f"formatear {t} con %d", tipo="fmt"), dict(lang="python", code=f"'{{:d}}'.format({t})", ctx=f"format :d con {t}", tipo="fmt2"),
              dict(lang="python", code=f"next({t})", ctx=f"next({t})", tipo="next"), dict(lang="python", code=f"sorted([{t}, 'z'])", ctx=f"ordenar {t} con texto", tipo="sort"),
              dict(lang="python", code=f"import math\nmath.sqrt({t})", ctx=f"math.sqrt({t})", tipo="math"), dict(lang="python", code=f"chr({t})", ctx=f"chr({t})", tipo="chr"),
              dict(lang="python", code=f"'abc'.split({t})", ctx=f"split({t})", tipo="split"), dict(lang="python", code=f"open({t})", ctx=f"open({t})", tipo="open")]
    fuzz = []
    for mod in PY_MODS:
        try:
            m = __import__(mod, fromlist=["x"])
        except Exception: continue
        for n in dir(m):
            if n.startswith("_") or PY_PELIGRO.search(n): continue
            f = getattr(m, n, None)
            if not callable(f) or isinstance(f, type) and issubclass(f, BaseException): continue
            for v in rnd.sample(PY_VALS, 4) + ["", "1, 2, 3, 4, 5"]:
                fuzz.append(dict(lang="python", code=f"import {mod}\n{mod}.{n}({v})", ctx=f"llamar {mod}.{n}({v})", tipo="fuzz"))
    for objr, nom in (("'abc'", "str"), ("[1, 2]", "list"), ("{'a': 1}", "dict"), ("{1, 2}", "set"), ("(1, 2)", "tuple"), ("b'ab'", "bytes"), ("1.5", "float"), ("7", "int")):
        for meth in _metodos(objr):
            for v in rnd.sample(PY_VALS, 3) + [""]:
                fuzz.append(dict(lang="python", code=f"({objr}).{meth}({v})", ctx=f"llamar {nom}.{meth}({v})", tipo="fuzz"))
    import builtins
    for n in dir(builtins):
        if n.startswith("_") or not n.islower() or PY_PELIGRO.search(n) or n in ("print", "vars", "globals", "locals", "dir", "id", "license", "credits", "copyright", "quit", "compile", "eval", "memoryview", "aiter", "anext"): continue
        for v in rnd.sample(PY_VALS, 4) + ["", "1, 2, 3, 4, 5"]:
            fuzz.append(dict(lang="python", code=f"{n}({v})", ctx=f"llamar {n}({v})", tipo="fuzz"))
    rnd.shuffle(fuzz)
    C += fuzz
    return C


# mutaciones de snippets válidos (variedad diaria)
PY_VALIDOS = [
    "def suma(a, b):\n    return a + b\nprint(suma(2, 3))", "nums = [1, 2, 3]\nfor n in nums:\n    if n > 1:\n        print(n)",
    "d = {'a': 1, 'b': 2}\nfor k, v in d.items():\n    print(k, v)", "import json\ndatos = json.loads('{\"x\": [1, 2]}')\nprint(datos['x'][0])",
    "class Gato:\n    def __init__(self, nombre):\n        self.nombre = nombre\n    def hablar(self):\n        return self.nombre + ' dice miau'\nprint(Gato('Tom').hablar())",
    "texto = 'hola mundo'\npalabras = texto.split()\nprint(len(palabras), palabras[1].upper())", "try:\n    x = int('12')\nexcept ValueError as e:\n    print(e)\nelse:\n    print(x * 2)",
    "cuadrados = [i * i for i in range(5) if i % 2 == 0]\nprint(cuadrados)", "with open('nota.txt', 'w') as f:\n    f.write('hola')\nprint(open('nota.txt').read())",
    "def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n - 1)\nprint(fact(5))", "x = 10\nwhile x > 0:\n    x -= 3\nprint(f'final: {x}')",
    "import math\nr = math.sqrt(16)\nprint(round(r, 2))", "pares = {n: n % 2 == 0 for n in range(4)}\nprint(pares[2])", "a, b = (1, 2)\nprint(a + b)",
]


def _quitar_uno(s, chars, rnd):
    pos = [i for i, c in enumerate(s) if c in chars]
    if not pos: return s
    i = rnd.choice(pos); return s[:i] + s[i + 1:]


def _doblar_uno(s, chars, rnd):
    pos = [i for i, c in enumerate(s) if c in chars]
    if not pos: return s
    i = rnd.choice(pos); return s[:i] + s[i] + s[i:]


def _nombre_mal(s, rnd):
    ns = [n for n in set(re.findall(r"\b([a-z_]\w{2,})\b", s)) if n not in ("print", "def", "for", "return", "import", "while", "class", "self", "range", "with", "open")]
    if not ns: return s
    n = rnd.choice(sorted(ns)); i = s.rfind(n)
    return s[:i] + n + "x" + s[i + len(n):]


def mutar_py(src, rnd):
    ops = [("quitar signo", lambda s: _quitar_uno(s, "()[]{}:,'\"", rnd)), ("doblar signo", lambda s: _doblar_uno(s, "()[]{}:,'\"", rnd)),
           ("quitar sangría", lambda s: re.sub(r"^( +)(\S)", r"\2", s, count=1, flags=re.M)),
           ("nombre mal escrito", lambda s: _nombre_mal(s, rnd)), ("= en vez de ==", lambda s: s.replace("==", "=", 1) if "==" in s else s.replace(">", "=", 1)),
           ("número como texto", lambda s: re.sub(r"\b(\d+)\b", r"'\1'", s, count=1)), ("índice fuera de rango", lambda s: re.sub(r"\[(\d|'\w')\]", "[99]", s, count=1)),
           ("import inexistente", lambda s: "import modulo_waix_inexistente\n" + s), ("dividir por cero", lambda s: re.sub(r"\b(\d+)\)", r"\1 / 0)", s, count=1))]
    nom, f = rnd.choice(ops)
    try: return nom, f(src)
    except Exception: return nom, src


PY_WORKER = r'''
import sys, json, signal, traceback, io, contextlib, os
try:
    import resource, importlib
    for _m in ("json", "sqlite3", "decimal", "hashlib", "zlib", "datetime", "csv", "array", "unicodedata", "itertools", "re", "statistics", "calendar", "base64",
               "uuid", "ipaddress", "fractions", "struct", "collections", "functools", "textwrap", "shlex", "difflib", "heapq", "bisect", "colorsys", "copy",
               "keyword", "glob", "pprint", "secrets", "codecs", "cmath", "operator", "html", "fnmatch", "urllib.parse", "string", "random", "math", "pickle",
               "configparser", "pathlib", "enum", "dataclasses", "asyncio", "threading", "locale", "subprocess", "queue", "io", "abc", "binascii", "inspect", "time", "os.path"):
        try: importlib.import_module(_m)
        except Exception: pass
    _vm = int([l for l in open("/proc/self/status") if l.startswith("VmSize")][0].split()[1]) * 1024
    resource.setrlimit(resource.RLIMIT_AS, (_vm + P_MB * 1048576, _vm + P_MB * 1048576))
except Exception: pass
sys.setrecursionlimit(400)
class _Lento(Exception): pass
def _h(s, f): raise _Lento()
signal.signal(signal.SIGALRM, _h)
casos = json.load(sys.stdin); res = []
for c in casos:
    r = {"id": c["id"]}
    try:
        signal.alarm(3)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = compile(c["code"], "caso.py", "exec")
            exec(code, {"__name__": "__main__"})
        r["ok"] = True
    except _Lento: r["timeout"] = True
    except SystemExit: r["ok"] = True
    except BaseException as e:
        try: r["msg"] = traceback.format_exception_only(type(e), e)[-1].strip()
        except Exception: r["msg"] = type(e).__name__ + ": " + str(e)
    finally: signal.alarm(0)
    res.append(r)
sys.stdout.write(json.dumps(res) + "\n")
'''


def correr_python(casos):
    if not casos: return {}
    d = tempfile.mkdtemp(prefix="pe_py_")
    try:
        lote = [dict(id=i, code=c["code"]) for i, c in enumerate(casos)]
        try:
            r = subprocess.run(["nice", "-n", "15", sys.executable, "-c", PY_WORKER.replace("P_MB", str(LIMITE_MB))], input=json.dumps(lote), capture_output=True, text=True,
                               cwd=d, timeout=60 + 4 * len(lote), env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
            out = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else []
            if not out: log(parte="python", resultado="worker sin salida", err=(r.stderr or "")[-300:])
        except Exception as e:
            log(parte="python", resultado="worker falló", det=str(e)[:200]); out = []
        return {x["id"]: x for x in out}
    finally:
        subprocess.run(["chmod", "-R", "u+rwx", d], capture_output=True); shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- casos JavaScript
JS_CASOS = [
    ("console.log('hola'", "dejar un paréntesis sin cerrar"), ("let a = [1, 2;", "dejar un corchete sin cerrar"), ("function f() {", "dejar una llave sin cerrar"),
    ("let x = 'hola;", "olvidar cerrar la comilla"), ("let t = `hola", "olvidar cerrar el backtick"), ("let 1a = 2;", "empezar un nombre con número"),
    ("if (x == 1 {}", "olvidar ) en if"), ("let a = 1;\nlet a = 2;", "declarar dos veces"), ("const c = 1;\nc = 2;", "reasignar const"),
    ("console.log(z);\nlet z = 1;", "usar let antes de declararla"), ("noDefinida + 1", "usar variable no definida"), ("let o; o.x", "leer propiedad de undefined"),
    ("let o = null; o.x", "leer propiedad de null"), ("let o; o.x = 1", "asignar propiedad a undefined"), ("let o = null; o.x = 1", "asignar propiedad a null"),
    ("let n = 5; n()", "llamar un número"), ("let o = {}; o.f()", "llamar método inexistente"), ("[1,2].push(3).push(4)", "encadenar push"),
    ("'abc'.push('d')", "usar push en un texto"), ("let x = 5; for (const v of x) {}", "recorrer un número con for of"), ("let o = {}; for (const v of o) {}", "recorrer un objeto con for of"),
    ("new 5", "usar new con un número"), ("let f = () => 1; new f()", "usar new con función flecha"), ("class A {}; A()", "llamar clase sin new"),
    ("function f() { return f(); } f()", "recursión sin fin"), ("JSON.parse('')", "JSON.parse vacío"), ("JSON.parse(\"{'a': 1}\")", "JSON con comillas simples"),
    ("JSON.parse('{\"a\": 1,}')", "JSON con coma final"), ("JSON.parse('[1, 2')", "JSON sin cerrar"), ("JSON.parse('hola')", "JSON de texto suelto"),
    ("JSON.parse('{a: 1}')", "JSON sin comillas en la clave"), ("JSON.parse(undefined)", "JSON.parse de undefined"), ("let o = {}; o.o = o; JSON.stringify(o)", "JSON de objeto circular"),
    ("1n + 1", "mezclar BigInt y número"), ("BigInt(1.5)", "BigInt de decimal"), ("BigInt('x')", "BigInt de texto"), ("new Array(-1)", "Array con largo negativo"),
    ("'x'.repeat(-1)", "repeat negativo"), ("(1).toFixed(101)", "toFixed fuera de rango"), ("(1).toString(1)", "toString con base 1"), ("(1).toPrecision(0)", "toPrecision cero"),
    ("new Date('x').toISOString()", "fecha inválida a ISO"), ("[].reduce((a, b) => a + b)", "reduce de array vacío"), ("Object.keys(null)", "Object.keys de null"),
    ("Object.defineProperty(1, 'a', {})", "defineProperty sobre número"), ("let {a} = undefined;", "desestructurar undefined"), ("let {a} = null;", "desestructurar null"),
    ("let [a] = 5;", "desestructurar número como array"), ("Symbol() + ''", "sumar Symbol a texto"), ("new Set(5)", "Set de un número"), ("new Map([1])", "Map con lista simple"),
    ("Reflect.ownKeys(1)", "Reflect.ownKeys de número"), ("Object.create(1)", "Object.create con número"), ("'use strict'; undefinedVar = 1", "asignar sin declarar en modo estricto"),
    ("'use strict'; Object.freeze({a: 1}).a = 2", "cambiar objeto congelado"), ("'use strict'; delete Object.prototype", "borrar propiedad no borrable"),
    ("'use strict'; let o = Object.preventExtensions({}); o.b = 1", "agregar a objeto no extensible"), ("'use strict'; 'abc'.x = 1", "crear propiedad en texto"),
    ("return 1", "usar return fuera de función"), ("break;", "usar break fuera de bucle"), ("await 1", "usar await fuera de async"), ("let x = 1 +;", "dejar suma incompleta"),
    ("if (1) { else {} }", "else dentro de if"), ("let a = {b: 1 c: 2}", "olvidar coma en objeto"), ("f(1 2)", "olvidar coma entre argumentos"),
    ("let x = 08.5", "número con cero inicial y decimal"), ("let s = 'a' 'b'", "dos textos seguidos"), ("let x = 1\n1 = x", "asignar a un número"),
    ("x++ = 1", "asignar a x++"), ("/(/", "regex con paréntesis abierto"), ("new RegExp('[')", "RegExp con corchete abierto"), ("new RegExp('a', 'z')", "RegExp con bandera inválida"),
    ("decodeURIComponent('%')", "decodeURIComponent inválido"), ("String.fromCodePoint(-1)", "fromCodePoint negativo"), ("'abc'.normalize('X')", "normalize con forma inválida"),
    ("new Intl.NumberFormat('es', {style: 'currency'})", "formato de moneda sin moneda"), ("[].at.call(null)", "at sobre null"), ("Array.prototype.map.call(null, x => x)", "map sobre null"),
    ("new Uint8Array(-1)", "Uint8Array negativo"), ("new ArrayBuffer(-1)", "ArrayBuffer negativo"),
    ("new Promise(1)", "Promise sin función"), ("class A { constructor() { this.x; } } class B extends A { constructor() { this.y = 1; } } new B()", "usar this antes de super"),
    ("class A { #p = 1; } new A().#p", "leer campo privado desde afuera"),
    ("function f(a, a) { 'use strict'; }", "parámetro repetido en modo estricto"), ("'use strict'; with ({}) {}", "usar with en modo estricto"), ("'use strict'; let x = 010;", "octal en modo estricto"),
    ("let x = 1; x.y.z = 1", "asignar en propiedad de undefined anidada"), ("[1, 2].map(5)", "map con número"), ("[1].forEach()", "forEach sin función"),
    ("[3, 1].sort(1)", "sort con número"), ("Object.assign(null, {})", "Object.assign sobre null"), ("Object.setPrototypeOf(Object.preventExtensions({}), {})", "cambiar prototipo de objeto no extensible"),
    ("new Proxy(1, {})", "Proxy sobre número"), ("Reflect.apply(1)", "Reflect.apply con número"), ("Function.prototype.call.call(1)", "call sobre número"),
    ("Math.max(...5)", "spread de número"), ("let x = [...null]", "spread de null"), ("let a = Array(2 ** 32)", "array demasiado grande"),
    ("new Date(NaN).toISOString()", "fecha NaN a ISO"), ("Number.prototype.toString.call('x')", "toString de número sobre texto"), ("Symbol.prototype.toString.call(1)", "Symbol.toString sobre número"),
    ("new WeakMap().set(1, 1)", "WeakMap con clave número"), ("new WeakSet().add(1)", "WeakSet con número"), ("new WeakRef(1)", "WeakRef de número"),
    ("new DataView(new ArrayBuffer(1)).getInt32(0)", "DataView fuera de rango"),
    ("Object.fromEntries([1])", "fromEntries con lista simple"), ("'abc'.padStart(Infinity)", "padStart infinito"),
    ("let let = 1", "usar let como nombre"), ("function* g() { yield 1 } g.next()", "next sobre la función generadora"),
    ("label: { continue label; }", "continue con etiqueta fuera de bucle"), ("let s = 'a'; s.charAt().toUpperCase().foo()", "llamar método inexistente encadenado"),
    ("let o = {a: 1}; o.a.b.c", "propiedad de undefined anidada"), ("let arr = [1]; arr[5].x", "propiedad de elemento inexistente"), ("let m = new Map(); m.get('a').x", "propiedad de get inexistente"),
    ("document.getElementById('x')", "usar document fuera del navegador"), ("window.alert('x')", "usar window fuera del navegador"), ("localStorage.getItem('a')", "usar localStorage fuera del navegador"),
    ("let x = {}; x.y.push(1)", "push en propiedad inexistente"), ("let s = 'abc'; s.map(c => c)", "map en un texto"), ("let n = 5; n.length.toFixed()", "length de un número"),
    ("let o = {a: 1}; o.forEach(x => x)", "forEach en objeto"), ("let x = '5'; x.toFixed(2)", "toFixed en texto"), ("parseInt.foo()", "método inexistente de parseInt"),
    ("async function f() {} f().then()", "then sin función"), ("let f = async () => { await } ", "await sin valor"), ("class A { constructor() {} constructor() {} }", "dos constructores"),
    ("class A extends 5 {}", "extends de un número"), ("class A extends null {} new A()", "extends null"), ("let o = {get a() {}, get a() {}, a: 1}; o.b()", "llamar propiedad inexistente de objeto"),
    ("const {a, ...b, c} = {}", "resto que no va al final"), ("function f(...a, b) {}", "parámetro resto que no va al final"), ("let x = (1, );", "coma final en paréntesis"),
    ("let x = 1 ?? 2 || 3", "mezclar ?? con || sin paréntesis"), ("let x = -2 ** 2", "potencia de negativo sin paréntesis"), ("for (let i = 0; i < 3; i++ {}", "olvidar ) en for"),
    ("switch (1) { case 1: let a = 1; case 2: let a = 2; }", "let repetido en switch"), ("try {} ", "try sin catch"), ("catch (e) {}", "catch sin try"),
    ("import x from 'y'", "import fuera de módulo"), ("export const a = 1", "export fuera de módulo"), ("new.target", "new.target fuera de función"),
    ("super.x", "super fuera de clase"), ("yield 1", "yield fuera de generador"), ("let a = 'texto\nmás'", "salto de línea en comillas"),
    ("let o = {'a' 1}", "falta : en objeto"), ("let a = [1,, 2].map(x => x.y)", "propiedad de hueco en array"), ("let x = 1.toString()", "método directo sobre número entero"),
    ("let x = 0b12", "binario con dígito 2"), ("let x = 0o9", "octal con dígito 9"), ("let x = 1_000_", "separador numérico al final"), ("let x = 1__0", "dos separadores numéricos"),
    ("let x = 1e", "exponente incompleto"), ("let x = .", "punto suelto"), ("let x = #a", "almohadilla suelta"), ("@deco class A {}", "decorador sin soporte"),
]
JS_REQ = [
    ("require('modulo_waix_inexistente')", "requerir módulo inexistente"), ("require('./no_existe.js')", "requerir archivo inexistente"),
    ("require('fs').readFileSync('no_existe.txt')", "leer archivo inexistente"), ("require('fs').readFileSync('.')", "leer una carpeta"),
    ("require('fs').mkdirSync('d'); require('fs').mkdirSync('d')", "crear carpeta que ya existe"), ("require('fs').readdirSync('no_existe')", "listar carpeta inexistente"),
    ("require('fs').writeFileSync('no/existe/a.txt', 'x')", "escribir en carpeta inexistente"), ("require('fs').writeFileSync('a.txt', 'x'); require('fs').readdirSync('a.txt')", "listar un archivo"),
    ("require('path').join(1)", "path.join con número"), ("require('fs').readFileSync()", "readFileSync sin ruta"), ("require('child_process').execFileSync('comando_waix_inexistente')", "ejecutar comando inexistente"),
    ("require('assert').strictEqual(1, 2)", "assert que falla"), ("new URL('no es url')", "URL inválida"),
    ("Buffer.alloc(-1)", "Buffer negativo"), ("Buffer.from(1)", "Buffer.from de número"), ("require('crypto').createHash('md9')", "hash inexistente"),
    ("require('zlib').inflateSync(Buffer.from('xx'))", "descomprimir datos inválidos"), ("require('util').promisify(1)", "promisify de número"),
    ("require('fs').writeFileSync('t.txt', 'x'); require('fs').chmodSync('t.txt', 0); require('fs').readFileSync('t.txt')", "leer archivo sin permiso"),
    ("require('fs').writeFileSync(1.5, 'x')", "writeFileSync con número como ruta"), ("require('fs').writeFileSync('b.txt')", "writeFileSync sin datos"),
    ("require('fs').readFileSync('c.txt', 'utf-99')", "readFileSync con codificación inexistente"), ("require('path').resolve(null)", "path.resolve con null"),
    ("JSON.parse(require('fs').readFileSync('.', 'utf8'))", "parsear carpeta como JSON"), ("require('fs').renameSync('no1', 'no2')", "renombrar archivo inexistente"),
    ("require('fs').copyFileSync('no1', 'no2')", "copiar archivo inexistente"), ("require('fs').statSync('no_existe')", "stat de algo inexistente"),
    ("require('fs').rmdirSync('no_existe')", "rmdir de carpeta inexistente"), ("require('os').userInfo({encoding: 1}).x.y", "propiedad inexistente de userInfo"),
    ("require('http').createServer().listen(-5)", "puerto negativo"), ("require('events').EventEmitter.prototype.emit.call({}, 'error', new Error('sin oyente'))", "emitir error sin oyente"),
    ("require('querystring').parse(1).x.y", "propiedad inexistente de parse"), ("require('string_decoder').StringDecoder('nada')", "StringDecoder con codificación inexistente"),
]
JS_WORKER = r'''
const vm = require('vm'); let data = ''; process.stdin.on('data', d => data += d);
process.stdin.on('end', () => { const casos = JSON.parse(data), res = [];
  for (const c of casos) { const r = {id: c.id};
    try {
      if (c.req) { const f = new Function('require', 'Buffer', c.code); f(require, Buffer); }
      else { const s = new vm.Script(c.code, {filename: 'caso.js'}); s.runInNewContext({console: {log() {}}}, {timeout: 2000}); }
      r.ok = true;
    } catch (e) { r.msg = (e && e.name ? e.name : 'Error') + ': ' + String(e && e.message !== undefined ? e.message : e).split('\n')[0]; }
    res.push(r); }
  process.stdout.write(JSON.stringify(res)); process.exit(0); });
'''
JS_GLOBALES = ["String", "Array", "Number", "Date", "Map", "Set", "RegExp", "Promise", "ArrayBuffer", "DataView", "Uint8Array", "WeakMap", "Function", "Symbol", "BigInt", "Error", "Boolean", "Object"]
JS_VALS = ["null", "undefined", "1", "'x'", "{}", "-1", "Symbol()", "1n", "[]", "NaN"]
JS_LISTAR = ("const G=%s;const o={};for(const g of G){const P=globalThis[g].prototype||{};o[g]={p:Object.getOwnPropertyNames(P).filter(k=>{try{return k!=='constructor'&&typeof P[k]==='function'}catch(e){return false}}),"
             "s:Object.getOwnPropertyNames(globalThis[g]).filter(k=>{try{return typeof globalThis[g][k]==='function'}catch(e){return false}})}};"
             "for(const g of ['Math','JSON','Reflect','Atomics','Intl']){o[g]={p:[],s:Object.getOwnPropertyNames(globalThis[g]).filter(k=>typeof globalThis[g][k]==='function')}};console.log(JSON.stringify(o))")


def casos_js(rnd):
    C = [dict(lang="javascript", code=c, ctx=x) for c, x in JS_CASOS] + [dict(lang="javascript", code=c, ctx=x, req=True) for c, x in JS_REQ]
    fuzz = []
    node = interprete("node")
    if node:
        try:
            r = subprocess.run([node, "-e", JS_LISTAR % json.dumps(JS_GLOBALES)], capture_output=True, text=True, timeout=60)
            info = json.loads(r.stdout)
        except Exception: info = {}
        for g, d in info.items():
            for m in d.get("p", []):
                for th in rnd.sample(JS_VALS, 2):
                    fuzz.append(dict(lang="javascript", code=f"{g}.prototype.{m}.call({th}, {rnd.choice(JS_VALS)})", ctx=f"llamar {g}.prototype.{m} sobre {th}"))
            for m in d.get("s", []):
                for v in rnd.sample(JS_VALS, 3) + [""]:
                    fuzz.append(dict(lang="javascript", code=f"{g}.{m}({v})", ctx=f"llamar {g}.{m}({v})"))
    rnd.shuffle(fuzz)
    return C + fuzz


def correr_js(casos):
    node = interprete("node")
    if not node or not casos: return {}
    d = tempfile.mkdtemp(prefix="pe_js_")
    try:
        lote = [dict(id=i, code=c["code"], req=bool(c.get("req"))) for i, c in enumerate(casos)]
        try:
            r = subprocess.run(["nice", "-n", "15", node, "--max-old-space-size=96", "--stack-size=400", "-e", JS_WORKER], input=json.dumps(lote), capture_output=True,
                               text=True, cwd=d, timeout=60 + 3 * len(lote))
            out = json.loads(r.stdout) if r.stdout.strip() else []
            if not out: log(parte="javascript", resultado="worker sin salida", err=(r.stderr or "")[-300:])
        except Exception as e:
            log(parte="javascript", resultado="worker falló", det=str(e)[:200]); out = []
        return {x["id"]: x for x in out}
    finally:
        subprocess.run(["chmod", "-R", "u+rwx", d], capture_output=True); shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- casos Bash
BASH_CASOS = [
    ("echo \"hola", "olvidar cerrar comilla doble"), ("echo 'hola", "olvidar cerrar comilla simple"), ("echo $(date", "olvidar cerrar $("), ("echo `date", "olvidar cerrar backtick"),
    ("if true; then echo a", "olvidar fi"), ("for i in 1 2; do echo $i", "olvidar done"), ("while false; do :", "olvidar done en while"), ("case a in a) echo a;;", "olvidar esac"),
    ("f() { echo a", "olvidar } en función"), ("if true then echo a; fi", "olvidar ; antes de then"), ("for i in 1 2 do echo $i; done", "olvidar ; antes de do"),
    ("fi", "fi suelto"), ("done", "done suelto"), ("then echo a", "then suelto"), ("else echo a", "else suelto"), ("esac", "esac suelto"), ("echo a )", "paréntesis de más"),
    ("echo a ;; echo b", ";; fuera de case"), ("if [ 1 -eq 1 ]; then; echo a; fi", "; después de then"), ("x = 5", "espacios alrededor de ="), ("comando_waix_inexistente", "llamar comando inexistente"),
    ("cat no_existe.txt", "cat de archivo inexistente"), ("cd no_existe", "cd a carpeta inexistente"), ("ls no_existe", "ls de algo inexistente"), ("source no_existe.sh", "source de archivo inexistente"),
    ("printf 'echo a' > s.sh; ./s.sh", "ejecutar script sin permiso"), ("x=; [ $x = a ]", "variable vacía en [ ]"), ("[ abc -eq 1 ]", "comparar texto con -eq"),
    ("[ a b = c ]", "demasiadas palabras en [ ]"), ("[ 1 -eq 1", "olvidar ] al final"), ("[ a == b c ]", "palabra de más en la prueba"), ("[[ a b ]]", "[[ ]] sin operador"),
    ("[[ 1 -eq ]]", "[[ ]] incompleto"), ("echo $((1/0))", "dividir por cero"), ("echo $((1 % 0))", "módulo por cero"), ("set -u; echo $NO_DEFINIDA_WAIX", "usar variable sin valor con set -u"),
    ("readonly r=1; r=2", "cambiar variable readonly"), ("echo ${x", "olvidar } en ${"), ("echo ${x/", "sustitución incompleta"), ("echo ${1x}", "nombre inválido en ${}"),
    ("a=(1 2); echo ${a[-5]}", "índice negativo fuera de rango"), ("v='a b'; echo hola > $v", "redirigir a variable con espacio"),
    ("v=; echo hola > $v", "redirigir a variable vacía"), ("echo $((08))", "número con 0 inicial"), ("echo $((1 +))", "suma incompleta"), ("echo $((a b))", "aritmética con dos palabras"),
    ("echo $((1 ** -1))", "exponente negativo"), ("export 1a=b", "export con nombre inválido"), ("declare 2x=1", "declare con nombre inválido"),
    ("read 1a <<< x", "read con nombre inválido"), ("exit abc", "exit con texto"), ("f() { return abc; }; f", "return con texto"), ("shift 5", "shift de más"), ("shift abc", "shift con texto"),
    ("local x=1", "local fuera de función"), ("return 1", "return fuera de función"), ("break", "break fuera de bucle"), ("continue", "continue fuera de bucle"),
    ("cat <<EOF\nhola", "here-document sin cierre"), ("cat .", "cat de una carpeta"), ("echo a > .", "redirigir a una carpeta"), ("touch f; cd f", "cd a un archivo"),
    ("touch f; ls f/x", "archivo usado como carpeta"), ("mkdir d; mkdir d", "crear carpeta que ya existe"), ("cd -Z", "opción inválida en cd"), ("read -Z", "opción inválida en read"),
    ("printf '%d' abc", "printf %d con texto"), ("printf", "printf sin argumentos"), ("sed 's/a/b' <<< a", "sed sin la última barra"), ("sed 's/a/b/z' <<< a", "sed con bandera inválida"),
    ("sed 'k' <<< a", "sed con orden desconocida"), ("awk '{print $1' <<< a", "awk sin cerrar llave"), ("awk 'BEGIN { x = }'", "awk incompleto"), ("date -d 'ayer no'", "date con fecha inválida"),
    ("seq a", "seq con texto"), ("expr 1 + a", "expr con texto"), ("expr 1 /", "expr incompleto"), ("head -n abc < /dev/null", "head con número inválido"),
    ("tail -n x < /dev/null", "tail con número inválido"), ("cut < /dev/null", "cut sin lista"), ("cut -f 0 <<< a", "cut con campo 0"), ("cut -d < /dev/null", "cut -d sin valor"), ("sort -k x < /dev/null", "sort con clave inválida"),
    ("grep '[' <<< a", "grep con corchete abierto"), ("grep -E 'a{1' <<< a", "grep con llave abierta"), ("grep -E '(' <<< a", "grep con paréntesis abierto"), ("grep 'a\\' <<< a", "grep con barra final"),
    ("grep -E '[b-a]' <<< a", "grep con rango al revés"), ("find . -nombre x", "find con predicado inválido"), ("find -name", "find sin valor"), ("find . x -name a", "find con ruta después de opción"),
    ("tr < /dev/null", "tr sin argumentos"), ("tr a < /dev/null", "tr con un solo conjunto"), ("cp", "cp sin argumentos"), ("cp no_existe a", "copiar archivo inexistente"), ("mv no_existe a", "mover archivo inexistente"),
    ("mkdir", "mkdir sin argumentos"), ("mkdir no/existe/d", "mkdir con carpetas intermedias inexistentes"), ("touch", "touch sin argumentos"), ("ln -s", "ln sin argumentos"),
    ("chmod", "chmod sin argumentos"), ("touch x; chmod 999 x", "chmod con modo inválido"), ("wc no_existe", "wc de archivo inexistente"), ("sleep x", "sleep con texto"), ("kill -l 999", "kill -l con señal inexistente"),
    ("trap 'echo' SENAL_NO", "trap con señal inexistente"), ("ulimit -n abc", "ulimit con texto"), ("cd a b", "cd con dos argumentos"), ("type comando_waix_no", "type de comando inexistente"),
    ("FUNCNEST=40; f() { f; }; f", "función que se llama sin fin"), ("declare -n r=r; echo $r", "referencia circular"), ("printf '\\x00\\x01\\x02\\x7fELF' > b; chmod +x b; ./b", "ejecutar archivo binario inválido"),
    ("printf '#!/no/existe\\necho a' > s; chmod +x s; ./s", "shebang con intérprete inexistente"), ("let 'x = 1 +'", "let incompleto"),
    ("((x = 1 +))", "(( )) incompleto"), ("a=(1 2; echo ${a[0]}", "array sin cerrar"), ("getopts", "getopts sin argumentos"), ("mapfile -n x a < /dev/null", "mapfile con número inválido"),
    ("x=abc; echo ${x:a:b:c}", "subcadena inválida"), ("test 1 -gt", "test incompleto"), ("test -z a b", "test con palabra de más"), ("set -o no_existe", "set -o inexistente"), ("shopt -s no_existe", "shopt inexistente"),
    ("hash comando_waix_no", "hash de comando inexistente"), ("alias -x", "alias con opción inválida"), ("pushd no_existe", "pushd a carpeta inexistente"),
    ("popd", "popd con pila vacía"), ("fg", "fg sin trabajos"), ("disown 99", "disown de trabajo inexistente"), ("enable no_existe", "enable inexistente"),
    ("printf '%z' 1", "formato printf inválido"), ("basename", "basename sin argumentos"), ("dirname", "dirname sin argumentos"), ("realpath no/existe/x", "realpath inexistente"), ("stat no_existe", "stat de algo inexistente"),
    ("xargs -n x < /dev/null", "xargs con número inválido"), ("tee no/existe/a < /dev/null", "tee a carpeta inexistente"), ("diff", "diff sin archivos"), ("diff a b", "diff de archivos inexistentes"),
    ("tar -tf no_existe.tar", "listar tar inexistente"), ("gzip -d no_existe.gz", "descomprimir archivo inexistente"), ("base64 -d <<< '!!!'", "base64 inválido"),
    ("od -j x < /dev/null", "od con número inválido"), ("split -l x < /dev/null", "split con número inválido"), ("join a", "join con un archivo"), ("comm a", "comm con un archivo"), ("paste no_existe", "paste de archivo inexistente"),
    ("numfmt abc", "numfmt de texto"), ("factor abc", "factor de texto"), ("shuf -n x < /dev/null", "shuf con número inválido"), ("fold -w 0 <<< a", "fold con ancho cero"), ("nl -w x < /dev/null", "nl con ancho inválido"),
    ("python3 no_existe.py", "python3 con archivo inexistente"), ("node no_existe.js", "node con archivo inexistente"), ("bash no_existe.sh", "bash con archivo inexistente"),
    ("timeout x true", "timeout con duración inválida"), ("env -u", "env -u sin nombre"), ("nice -n x true", "nice con número inválido"),
    ("printf '%s' a > /dev/full", "escribir en disco lleno"), ("cat < no_existe", "redirigir desde archivo inexistente"), ("exec 3< no_existe", "abrir descriptor desde archivo inexistente"),
    ("echo a >&9", "redirigir a descriptor cerrado"), ("echo a 2>&", "redirección incompleta"), ("echo a >", "redirección sin destino"), ("echo a |", "tubería sin comando"), ("| echo a", "tubería al inicio"),
    ("echo a && ", "&& sin segundo comando"), ("&& echo a", "&& al inicio"), ("echo a; ;", "dos ; seguidos"), ("function { echo a; }", "function sin nombre"), ("f() echo a", "función sin llaves"),
    ("echo $((2#3))", "dígito inválido en base 2"), ("echo $((16#xyz))", "dígito inválido en base 16"), ("echo $((65#1))", "base demasiado grande"), ("x=1.5; echo $((x + 1))", "aritmética con decimal"),
    ("[ 1.5 -gt 1 ]", "comparar decimal con -gt"), ("[[ 1.5 -gt 1 ]]", "comparar decimal con -gt en [[ ]]"), ("[[ a =~ ( ]]", "regex inválida en [[ =~ ]]"),
    ("arr=(a b); echo ${arr[x y]}", "índice de array con espacio"), ("declare -A m; m[]=1", "clave vacía en array asociativo"), ("declare -A m=(a)", "array asociativo sin clave"),
    ("echo ${!}x; echo ${!nada@}x; echo ${x?sin valor}", "variable obligatoria sin valor"), ("x=; : ${x:?vacía}", "variable obligatoria vacía"), ("echo ${#a[}", "largo de array sin cerrar"),
    ("cd ''", "cd a ruta vacía"), ("cd; cd -; cd -; OLDPWD=; cd -", "cd - sin carpeta anterior"), ("read -t x a < /dev/null", "read con tiempo inválido"), ("read -n x a < /dev/null", "read con largo inválido"),
    ("printf -v 1x a", "printf -v con nombre inválido"), ("printf '%d' 1.5", "printf %d con decimal"), ("printf '%d' 99999999999999999999", "printf %d con número enorme"), ("printf '%c'", "printf %c sin valor"),
    ("unset 1x", "unset con nombre inválido"), ("readonly 1x", "readonly con nombre inválido"), ("local -Z x", "local con opción inválida"), ("declare -Z x", "declare con opción inválida"),
    ("trap -Z", "trap con opción inválida"), ("kill -Z", "kill con opción inválida"), ("wait -Z", "wait con opción inválida"), ("ulimit -Z", "ulimit con opción inválida"), ("umask 999", "umask con modo inválido"),
    ("umask abc", "umask con texto"), ("set -Z", "set con opción inválida"), ("source", "source sin archivo"), (". ", "punto sin archivo"), ("eval 'if'", "eval con if incompleto"),
    ("eval 'echo \"'", "eval con comilla abierta"), ("exec comando_waix_no", "exec de comando inexistente"), ("command -Z", "command con opción inválida"), ("builtin no_existe", "builtin inexistente"),
    ("caller x", "caller con texto"), ("history -d x", "history -d con texto"), ("bind -Z", "bind con opción inválida"), ("complete -Z", "complete con opción inválida"),
    ("compgen -Z", "compgen con opción inválida"), ("help no_existe_waix", "help de tema inexistente"), ("jobs %9", "jobs de trabajo inexistente"), 
    ("logout", "logout fuera de sesión"), ("times x", "times con argumento"), ("dirs +9", "dirs fuera de rango"), ("pushd +9", "pushd fuera de rango"), ("popd +9", "popd fuera de rango"),
    ("set -- a; shift 2", "shift más que los argumentos"), ("f() { local -n r=x; local -n r2=r2; }; f", "nameref circular local"), ("x=(1 2); unset x[a b]", "unset con índice inválido"),
    ("echo {1..3..0}x; echo $(( 1 ? ))", "ternario incompleto"), ("echo $(( 1 = 2 ))", "asignar a número en aritmética"), ("echo $(( x++ ++ ))", "incremento doble"),
    ("echo $(( (1 + 2 ))", "paréntesis abierto en aritmética"), ("echo $(( 1 + 2) ))", "paréntesis de más en aritmética"), ("echo $[1 +]", "aritmética antigua incompleta"),
    ("sed -n '/a/{p' <<< a", "sed con llave abierta"), ("sed 's/(/x/' <<< a; sed -E 's/(/x/' <<< a", "sed -E con paréntesis abierto"), ("sed 'y/ab/c/' <<< a", "sed y con largos distintos"),
    ("sed -i 's/a/b/' no_existe", "sed -i en archivo inexistente"), ("awk '{print $1}' no_existe", "awk con archivo inexistente"), ("awk -v 1x=2 'BEGIN{}'", "awk -v con nombre inválido"),
    ("awk 'BEGIN { print 1/0 }'", "awk divide por cero"), ("awk 'BEGIN { getline < \"no_existe\"; x = substr() }'", "awk substr sin argumentos"), ("awk 'BEGIN { printf \"%d\" }'", "awk printf sin valor"),
    ("grep -P 'a' <<< a; grep -Z", "grep con opción inválida"), ("grep -A x a <<< a", "grep -A con texto"), ("grep -m x a <<< a", "grep -m con texto"), ("grep a no_existe", "grep en archivo inexistente"),
    ("grep -r a no_existe", "grep -r en carpeta inexistente"), ("sort -t ab < /dev/null", "sort con separador de dos letras"), ("sort no_existe", "sort de archivo inexistente"), ("uniq no_existe", "uniq de archivo inexistente"),
    ("head -c x < /dev/null", "head -c con texto"), ("cut -c x <<< a", "cut -c con texto"), ("cut -f 1- -d '' <<< a; cut -d ab -f1 <<< a", "cut con separador de dos letras"),
    ("tr -d < /dev/null", "tr -d sin conjunto"), ("tr 'a-' 'b' <<< a; tr '[:nada:]' a <<< a", "tr con clase inválida"), ("wc -Z", "wc con opción inválida"), ("date -d @x", "date con época inválida"),
    ("seq 1 0 5", "seq con paso cero"), ("seq -f '%d' 1", "seq con formato %d"), ("expr length", "expr length sin texto"),
    ("expr substr abc x 1", "expr substr con texto"), ("expr 5 / 0", "expr divide por cero"), ("expr match", "expr match sin argumentos"), ("ln no_existe l", "ln de archivo inexistente"),
    ("touch a; ln -s a a", "ln -s sobre sí mismo"), ("touch a; ln a a", "ln sobre sí mismo"), ("touch a b; mv a b/c", "mover a un archivo como carpeta"), ("mkdir d; cp d e", "cp de carpeta sin -r"),
    ("mkdir d; mv d d/e", "mover carpeta dentro de sí misma"), ("touch a; cp a a", "copiar archivo sobre sí mismo"), ("touch a; chmod u+q a", "chmod con letra inválida"),
    ("touch a; chown nadie_waix a", "chown a usuario inexistente"), ("find . -maxdepth x", "find -maxdepth con texto"), ("find . -type z", "find -type inválido"), ("find . -size x", "find -size inválido"),
    ("find . -newer no_existe", "find -newer con archivo inexistente"), ("find . -exec echo", "find -exec sin ;"), ("find . -perm x", "find -perm inválido"), ("find . -regex '('", "find -regex inválido"),
    ("xargs -I", "xargs -I sin valor"), ("echo a | xargs comando_waix_no", "xargs con comando inexistente"), ("tar -cf", "tar -cf sin nombre"), ("tar -xf no_existe.tar", "extraer tar inexistente"),
    ("echo x > f; tar -xf f", "extraer archivo que no es tar"), ("echo x | gzip -d", "descomprimir datos que no son gzip"), ("base64 no_existe", "base64 de archivo inexistente"),
    ("sha256sum no_existe", "sha256sum de archivo inexistente"), ("sha256sum -c /dev/null", "sha256sum -c sin líneas"), ("echo 'x  f' > s; sha256sum -c s", "sha256sum -c con archivo inexistente"),
    ("md5sum no_existe", "md5sum de archivo inexistente"), ("du no_existe", "du de algo inexistente"), ("df no_existe", "df de algo inexistente"), ("readlink -Z", "readlink con opción inválida"),
    ("mktemp -p no_existe", "mktemp en carpeta inexistente"), ("mktemp XX", "mktemp con plantilla corta"), ("id nadie_waix", "id de usuario inexistente"), ("uname -Z", "uname con opción inválida"),
    ("env comando_waix_no", "env con comando inexistente"), ("timeout 1 comando_waix_no", "timeout con comando inexistente"), ("nice comando_waix_no", "nice con comando inexistente"),
    ("rev no_existe", "rev de archivo inexistente"), ("tac no_existe", "tac de archivo inexistente"), ("expand -t x < /dev/null", "expand con tabulador inválido"), ("expand -t 0 < /dev/null", "expand con tabulador cero"),
    ("split no_existe", "split de archivo inexistente"), ("csplit no_existe 1", "csplit de archivo inexistente"), ("join no1 no2", "join de archivos inexistentes"), ("comm no1 no2", "comm de archivos inexistentes"),
    ("numfmt --to=xyz 1", "numfmt con unidad inválida"), ("factor -- -1", "factor de negativo"), ("shuf -i x-y", "shuf con rango inválido"), ("shuf no_existe", "shuf de archivo inexistente"),
    ("printenv -Z", "printenv con opción inválida"), ("sleep -1", "sleep negativo"), ("sleep 1x", "sleep con sufijo inválido"), ("bc <<< '1/0'", "bc divide por cero"), ("bc <<< '1 +'", "bc expresión incompleta"),
    ("node -e 'x('", "node -e con paréntesis abierto"), ("node -e 'nada()'", "node -e con función inexistente"), ("python3 -c 'import nada_waix'", "python3 -c con módulo inexistente"),
    ("python3 -Z", "python3 con opción inválida"), ("node --nada", "node con opción inválida"), ("bash -Z", "bash con opción inválida"), ("bash -c", "bash -c sin comando"),
]
BASH_BUILTINS = ["cd", "read", "printf", "declare", "export", "unset", "shift", "trap", "set", "shopt", "type", "hash", "alias", "ulimit", "umask", "wait", "jobs", "kill",
                 "pushd", "popd", "dirs", "mapfile", "readarray", "getopts", "local", "let", "source", "test", "command", "builtin", "enable", "complete", "compgen",
                 "history", "bind", "caller", "disown", "times", "exec", "eval", "help", "return", "exit", "break", "continue"]
BASH_EXT = ["ls", "cat", "cp", "mv", "mkdir", "grep", "sed", "awk", "head", "tail", "sort", "cut", "chmod", "tar", "find", "wc", "date", "seq", "tr", "xargs",
            "touch", "ln", "stat", "du", "df", "uniq", "tee", "diff", "basename", "dirname", "realpath", "od", "base64", "gzip", "sha256sum", "md5sum", "nl", "paste",
            "join", "comm", "fold", "split", "shuf", "numfmt", "factor", "expand", "tac", "rev", "env", "nice", "timeout", "sleep", "id", "uname", "printenv", "readlink", "mktemp"]

BASH_CONOCIDOS.update(BASH_COMUNES, BASH_BUILTINS, BASH_EXT, {"bash", "sh", "warning", "python3", "node", "sed", "awk", "gawk", "bc", "env", "nice", "timeout", "xargs",
                                                              "csplit", "base64", "sha256sum", "md5sum", "chown", "getopts", "suspend", "logout", "fg", "bg", "time", "printf"})


def casos_bash(rnd):
    C = [dict(lang="bash", code=c, ctx=x) for c, x in BASH_CASOS]
    fuzz = []
    for b in BASH_BUILTINS:
        fuzz += [dict(lang="bash", code=f"{b} -Z", ctx=f"usar {b} con opción inválida"), dict(lang="bash", code=f"{b} 1a b c d e", ctx=f"usar {b} con argumentos raros")]
    for e in BASH_EXT:
        if interprete(e):
            fuzz += [dict(lang="bash", code=f"{e} --opcion-waix-no < /dev/null", ctx=f"usar {e} con opción inexistente"),
                     dict(lang="bash", code=f"{e} no_existe_waix < /dev/null", ctx=f"usar {e} con archivo inexistente")]
    rnd.shuffle(fuzz)
    return C + fuzz


def correr_bash(casos):
    bash = interprete("bash")
    if not bash or not casos: return {}
    res = {}
    for i, c in enumerate(casos):
        d = tempfile.mkdtemp(prefix="pe_sh_")
        try:
            r = subprocess.run(["nice", "-n", "15", bash, "-c", c["code"]], capture_output=True, text=True, cwd=d, timeout=5, stdin=subprocess.DEVNULL,
                               env=dict(os.environ, HOME=d, HISTFILE="/dev/null"))
            res[i] = {"id": i, "ok": r.returncode == 0 and not r.stderr.strip(), "msg": (r.stderr or "").strip()[-600:]}
        except subprocess.TimeoutExpired:
            res[i] = {"id": i, "timeout": True}
        except Exception:
            res[i] = {"id": i, "msg": ""}
        finally:
            subprocess.run(["chmod", "-R", "u+rwx", d], capture_output=True); shutil.rmtree(d, ignore_errors=True)
    return res


# ---------------------------------------------------------------- casos C++
CPP_BASE = "#include <iostream>\n#include <string>\n#include <vector>\n"
CPP_CASOS = [
    ("int main() { int x = 1 return 0; }", "olvidar ;"), ("int main() { std::cout << \"a\" }", "olvidar ; antes de }"), ("int main() { cout << 1; }", "olvidar std:: en cout"),
    ("int main() { string s; }", "olvidar std:: en string"), ("int main() { y = 1; }", "usar variable no declarada"), ("int main() { Foo f; }", "usar tipo desconocido"),
    ("#include <noexiste>\nint main() {}", "incluir cabecera inexistente"), ("int main() { std::string s; s.push(1); }", "llamar miembro inexistente"),
    ("void f(int a) {}\nint main() { f(\"a\"); }", "pasar texto a int"), ("void f(int a) {}\nint main() { f(); }", "llamar con menos argumentos"),
    ("void f(int a) {}\nint main() { f(1, 2); }", "llamar con más argumentos"), ("int main() { int x = \"a\"; }", "asignar texto a int"),
    ("int main() { std::string s = 5; }", "asignar número a string"), ("int main() { std::vector<int> v; v + 1; }", "sumar vector y número"),
    ("int main() { if (1 { } }", "olvidar ) en if"), ("int main() { int a[2] = {1, 2, 3}; }", "inicializar array con elementos de más"),
    ("int main() { int a[2]; a[1.5]; }", "indexar con decimal"), ("int main() { const int c = 1; c = 2; }", "cambiar const"),
    ("int main() { int x; x(); }", "llamar un int"), ("struct P { int x; };\nint main() { P* p = new P; p.x = 1; }", "usar . con puntero"),
    ("struct P { int x; };\nint main() { P p; p->x = 1; }", "usar -> con objeto"), ("int main() { const char* s = \"a; }", "olvidar cerrar comilla"),
    ("int f() { return 1; }\nint f() { return 2; }\nint main() {}", "definir función dos veces"), ("void main() {}", "main que devuelve void"), ("struct A;\nint main() { A a; }", "usar tipo incompleto"),
    ("struct A { virtual void f() = 0; };\nint main() { A a; }", "crear clase abstracta"), ("class A { int x; };\nint main() { A a; a.x = 1; }", "usar miembro privado"),
    ("int main() { int n = 2; switch (1) { case n: break; } }", "case con variable"), ("int main() { break; }", "break fuera de bucle"),
    ("int main() { switch (1) { case 1: int x = 1; case 2: break; } }", "declarar variable sin llaves en case"), ("int f() { return; }\nint main() {}", "return vacío en función int"),
    ("void f() { return 1; }\nint main() {}", "devolver valor en void"), ("int main() { std::no_existe x; }", "tipo inexistente en std"),
    ("int main() { int x = 1; } }", "llave de más"), ("int main() { int x = 1;", "olvidar } final"), ("int main() { int x = (1 + 2; }", "olvidar )"),
    ("int main() { int x = ; }", "inicialización vacía"), ("int main() { int 1x = 2; }", "nombre empieza con número"), ("int main() { int x = 1; int x = 2; }", "declarar dos veces"),
    ("int main() { auto x; }", "auto sin valor"), ("#include <memory>\nint main() { std::unique_ptr<int> a; auto b = a; }", "copiar unique_ptr"),
    ("int main() { int* p = 5; }", "asignar número a puntero"), ("int main() { std::string s = \"a\" + \"b\"; }", "sumar dos literales de texto"),
    ("int main() { for (int i = 0; i < 3; i++ { } }", "olvidar ) en for"), ("int main() { std::cout << std::edl; }", "escribir mal endl"),
    ("int f();\nint main() { return f(); }", "declarar sin definir (enlace)"), ("class A { public: A(int) {} };\nint main() { A a; }", "constructor sin argumentos inexistente"),
    ("int main() { std::vector<int> v; v.push_back(\"a\"); }", "push_back de texto en vector de int"), ("int main() { int x = 5; x.size(); }", "método sobre int"),
    ("int main() { std::string s; s = s - 1; }", "restar a un string"), ("int main() { char c = \"ab\"; }", "texto en char"), ("int main() { const int x; }", "const sin valor"),
    ("int main() { int& r; }", "referencia sin valor"), ("int main() { return \"a\"; }", "main devuelve texto"), ("enum E { A }; int main() { E e = 1; }", "asignar int a enum"),
    ("int main() { int a[] ; }", "array sin tamaño ni valores"), ("namespace n {}\nint main() { n::f(); }", "función inexistente en namespace"), ("int main() { this->x = 1; }", "this fuera de clase"),
]


def casos_cpp(rnd):
    return [dict(lang="cpp", code=CPP_BASE + c, ctx=x, link=("enlace" in x)) for c, x in CPP_CASOS]


def correr_cpp(casos):
    cc = interprete("clang++") or interprete("g++")
    if not cc or not casos: return {}
    res = {}
    for i, c in enumerate(casos):
        if mem_libre_mb() < 350:
            log(parte="cpp", resultado="pausa por poca RAM", libre=mem_libre_mb()); break
        d = tempfile.mkdtemp(prefix="pe_cpp_")
        try:
            f = os.path.join(d, "a.cpp"); open(f, "w").write(c["code"] + "\n")
            cmd = ["nice", "-n", "19", cc, "-std=c++17", f, "-o", os.path.join(d, "a.out")] if c.get("link") else ["nice", "-n", "19", cc, "-std=c++17", "-fsyntax-only", "-ferror-limit=1", f]
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=d, timeout=90)
            res[i] = {"id": i, "ok": r.returncode == 0, "msg": (r.stderr or "").strip()[-800:]}
        except subprocess.TimeoutExpired:
            res[i] = {"id": i, "timeout": True}
        finally:
            shutil.rmtree(d, ignore_errors=True)
    return res


CORRER = {"python": correr_python, "javascript": correr_js, "bash": correr_bash, "cpp": correr_cpp}
GENERAR = {"python": casos_python, "javascript": casos_js, "bash": casos_bash, "cpp": casos_cpp}
INTERP = {"python": "python3", "javascript": "node", "bash": "bash", "cpp": "clang++"}


# ---------------------------------------------------------------- escritura segura
def cargar(ruta):
    try:
        d = json.load(open(ruta, encoding="utf-8"))
        return d if isinstance(d, list) else None
    except Exception: return None


def respaldo(ruta):
    if not os.path.exists(ruta) or SIMULAR: return
    b1 = ruta + BAK_PRIMERO
    if not os.path.exists(b1): shutil.copy2(ruta, b1); return
    b2 = ruta + ".bak-provocar" + time.strftime("%Y%m%d")
    if not os.path.exists(b2): shutil.copy2(ruta, b2)


def agregar_lote(ruta, nuevas, clave):
    """Recarga justo antes de escribir (otros procesos también agregan), descarta repetidas, escribe atómico y valida."""
    if not nuevas or SIMULAR: return 0
    respaldo(ruta)
    L = cargar(ruta)
    if L is None: log(parte="escribir", archivo=os.path.basename(ruta), resultado="JSON actual ilegible: no toco"); return 0
    if clave == "name": ya = {(e.get("name"), e.get("module")) for e in L if isinstance(e, dict)}
    else: ya = {e.get(clave) for e in L if isinstance(e, dict)}
    add = []
    for e in nuevas:
        k = (e.get("name"), e.get("module")) if clave == "name" else e.get(clave)
        if k in ya: continue
        ya.add(k); add.append(e)
    if not add: return 0
    tmp = ruta + ".tmp-provocar"
    json.dump(L + add, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chk = cargar(tmp)
    if chk is None or len(chk) != len(L) + len(add):
        os.remove(tmp); log(parte="escribir", archivo=os.path.basename(ruta), resultado="validación falló; no se escribió"); return 0
    os.replace(tmp, ruta)
    return len(add)


def _probados():
    try: return set(json.load(open(PROBADOS)))
    except Exception: return set()


def _guardar_probados(s):
    s = sorted(s)[-80000:]
    try: json.dump(s, open(PROBADOS + ".tmp", "w")); os.replace(PROBADOS + ".tmp", PROBADOS)
    except Exception: pass


def _h(c): return hashlib.sha1((c["lang"] + "\0" + c["code"]).encode()).hexdigest()[:16]


def _cubre(L, line, p):
    for e in L:
        if not isinstance(e, dict): continue
        q = e.get("pattern") or ""
        if q == p: return q
        if len(q) < 20 or len(q) < 0.5 * len(p): continue  # un patrón genérico corto (KeyError, False) no cuenta como cubierto
        try:
            if re.search(q, line, re.I): return q
        except re.error: continue
    return ""


# ---------------------------------------------------------------- lote de errores
def lote_errores(lang, tope, rnd, probados, mutaciones=80):
    ruta = os.path.join(BIN, ARCH[lang])
    if not interprete(INTERP[lang]):
        log(parte=lang, resultado="sin intérprete en el teléfono: no se inventa nada"); return dict(lang=lang, sin_interprete=True, nuevas=0)
    L = cargar(ruta)
    if L is None: return dict(lang=lang, nuevas=0, error="JSON ilegible")
    if len(L) >= META: return dict(lang=lang, nuevas=0, meta=True, total=len(L))
    tope = min(tope, META - len(L))
    casos = [c for c in GENERAR[lang](rnd) if _h(c) not in probados]
    if lang == "python":
        for _ in range(mutaciones):
            src = rnd.choice(PY_VALIDOS); nom, m = mutar_py(src, rnd)
            if m != src: casos.append(dict(lang="python", code=m, ctx=f"mutar un ejemplo válido ({nom})", tipo="mutacion"))
    cand, n_casos, n_err = [], 0, 0
    tam = {"python": 400, "javascript": 300, "bash": 60, "cpp": 6}[lang]
    i = 0
    while i < len(casos) and len(cand) < tope:
        if mem_libre_mb() < 300:
            log(parte=lang, resultado="pausa por poca RAM", libre=mem_libre_mb()); break
        grupo = casos[i:i + tam]; i += tam
        res = CORRER[lang](grupo)
        for j, c in enumerate(grupo):
            r = res.get(j)
            if r is None: continue
            if c.get("tipo") != "mutacion": probados.add(_h(c))
            n_casos += 1
            msg = r.get("msg") or ""
            if r.get("ok") or r.get("timeout") or not msg: continue
            n_err += 1
            line, p = firma(msg, lang)
            if not p or _cubre(L + [x[0] for x in cand], line, p): continue
            causa, pista = explicar(lang, line, c)
            if not causa: continue
            cand.append((dict(pattern=p, cause=causa, fix=pista, probado=f"pixel: provocado {HOY} (provocar_errores)", mensaje_real=line[:300],
                              provocado_con=c["code"].replace(CPP_BASE, "")[-200:]), c))
            if len(cand) >= tope: break
    # confirmación: el mismo código tiene que volver a dar el mismo error (si no, no se guarda)
    nuevas = []
    if cand:
        res = CORRER[lang]([c for _, c in cand])
        for j, (e, c) in enumerate(cand):
            r = res.get(j) or {}
            if r.get("msg") and firma(r["msg"], lang)[1] == e["pattern"]: nuevas.append(e)
    n = agregar_lote(ruta, nuevas, "pattern")
    total = len(cargar(ruta) or [])
    log(parte=lang, resultado="lote", casos=n_casos, errores=n_err, candidatas=len(cand), confirmadas=len(nuevas), nuevas=n, total=total, simulado=SIMULAR)
    return dict(lang=lang, casos=n_casos, errores=n_err, confirmadas=len(nuevas), nuevas=n, total=total, quedan_casos=max(0, len(casos) - i),
                ejemplos=[x["mensaje_real"] for x in nuevas[:4]])


# ---------------------------------------------------------------- diccionario de funciones (stdlib real)
DIC_MODS = ["builtins", "str", "list", "dict", "set", "math", "json", "re", "os.path", "random", "datetime", "string", "collections", "itertools",
            "functools", "statistics", "textwrap", "base64", "hashlib", "urllib.parse", "html", "shlex", "fnmatch", "difflib", "heapq", "bisect", "calendar",
            "unicodedata", "fractions", "decimal", "struct", "zlib", "colorsys", "copy", "keyword", "uuid", "ipaddress", "glob",
            "csv", "pprint", "secrets", "tuple", "int", "float", "bytes", "binascii", "codecs", "cmath", "operator"]
DIC_ARGS = ["", "4", "2.5", "'hola mundo'", "[3, 1, 2]", "'a,b', ','", "4, 2", "'hola', 'o'", "b'hola'", "(3, 1, 2)", "{'a': 1}", "'2026-11-27'", "'*.py'",
            "'hola', 2", "[1, 2], [3]", "'%Y'", "0.5", "1, 2, 3", "'a b c'", "65", "'A'", "'abc', 'abd'", "[[1, 2], [3]]", "'192.168.0.1'", "'.'", "str, [1, 2]",
            "lambda x: x * 2, [1, 2]", "'12'", "[('a', 1)]", "(0.5, 0.5, 0.5)"]
DIC_WORKER = r'''
import sys, json, signal, io, contextlib, inspect, importlib, os, re
try:
    import resource, importlib
    for _m in ("json", "sqlite3", "decimal", "hashlib", "zlib", "datetime", "csv", "array", "unicodedata", "itertools", "re", "statistics", "calendar", "base64",
               "uuid", "ipaddress", "fractions", "struct", "collections", "functools", "textwrap", "shlex", "difflib", "heapq", "bisect", "colorsys", "copy",
               "keyword", "glob", "pprint", "secrets", "codecs", "cmath", "operator", "html", "fnmatch", "urllib.parse", "string", "random", "math", "pickle",
               "configparser", "pathlib", "enum", "dataclasses", "asyncio", "threading", "locale", "subprocess", "queue", "io", "abc", "binascii", "inspect", "time", "os.path"):
        try: importlib.import_module(_m)
        except Exception: pass
    _vm = int([l for l in open("/proc/self/status") if l.startswith("VmSize")][0].split()[1]) * 1024
    resource.setrlimit(resource.RLIMIT_AS, (_vm + P_MB * 1048576, _vm + P_MB * 1048576))
except Exception: pass
class _L(Exception): pass
def _h(s, f): raise _L()
signal.signal(signal.SIGALRM, _h)
P = json.load(sys.stdin); out = []
PEL = re.compile(P["peligro"])
OBJ = {"str": "'hola mundo'", "list": "[3, 1, 2]", "dict": "{'a': 1, 'b': 2}", "set": "{1, 2, 3}", "bytes": "b'hola'", "tuple": "(3, 1, 2)", "int": "(42)", "float": "(2.5)"}
for mod in P["mods"]:
    try:
        if mod in OBJ: m = eval(OBJ[mod]); base = OBJ[mod]; imp = ""
        else: m = importlib.import_module(mod); base = mod; imp = "" if mod == "builtins" else "import %s; " % mod
    except Exception: continue
    for n in sorted(dir(m)):
        if n.startswith("_") or PEL.search(n) or n in ("print", "vars", "globals", "locals", "dir", "id", "license", "credits", "copyright", "quit", "compile", "eval", "memoryview"): continue
        f = getattr(m, n, None)
        if not callable(f) or (isinstance(f, type) and issubclass(f, BaseException)): continue
        fm = getattr(f, "__module__", None)
        if mod not in OBJ and mod != "builtins" and fm is not None and not (fm == mod or fm.lstrip("_") == mod.split(".")[-1] or fm.startswith(mod + ".")
                                                                           or (mod == "os.path" and fm in ("posixpath", "genericpath"))): continue
        doc = (inspect.getdoc(f) or "").strip()
        linea = ""
        for l in doc.splitlines():
            l = l.strip()
            if not l or re.match(r"^[\w.]+\(.*\)( -> .*)?$", l) or l.startswith("--"): continue
            linea = l; break
        if not linea or len(linea) < 12: continue
        try: sig = str(inspect.signature(f)).replace("(self, ", "(").replace("(self)", "()")
        except Exception:
            mm = re.match(r"^[\w.]+(\(.*?\))", doc); sig = mm.group(1) if mm else "(...)"
        llamada = n if mod == "builtins" else "%s.%s" % (base, n)
        hecho = None
        for a in P["args"]:
            code = imp + "_r = %s(%s)" % (llamada, a)
            try:
                signal.alarm(2)
                g = {}
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): exec(code, g)
                v = g.get("_r")
                if hasattr(v, "__next__"):
                    import itertools as _it; v = list(_it.islice(v, 5))
                rp = repr(v)
                if len(rp) > 60 or "0x" in rp or "object at" in rp or rp.startswith("<"): rp = ""
                hecho = (a, rp); break
            except _L: break
            except BaseException: pass
            finally: signal.alarm(0)
        if not hecho: continue
        a, rp = hecho
        ej = "%s%s(%s)" % (imp, llamada, a) + ("  # -> %s" % rp if rp else "")
        out.append({"name": n, "module": "builtins" if mod == "builtins" else mod, "args": sig.strip()[1:-1][:80] if sig.startswith("(") else sig[:80], "does": linea[:160], "example": ej[:200]})
sys.stdout.write(json.dumps(out) + "\n")
'''


def lote_dic(tope):
    ruta = os.path.join(BIN, "diccionario.json")
    L = cargar(ruta)
    if L is None: return dict(archivo="diccionario.json", nuevas=0, error="ilegible")
    if len(L) >= META: return dict(archivo="diccionario.json", nuevas=0, meta=True)
    tope = min(tope, META - len(L))
    ya = {(e.get("name"), e.get("module")) for e in L if isinstance(e, dict)}
    ya_nom = {e.get("name") for e in L if isinstance(e, dict)}
    d = tempfile.mkdtemp(prefix="pe_dic_")
    try:
        r = subprocess.run(["nice", "-n", "15", sys.executable, "-c", DIC_WORKER.replace("P_MB", str(LIMITE_MB))], input=json.dumps(dict(mods=DIC_MODS, args=DIC_ARGS, peligro=PY_PELIGRO.pattern)),
                           capture_output=True, text=True, cwd=d, timeout=900)
        cand = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else []
    except Exception as e:
        log(parte="dic", resultado="worker falló", det=str(e)[:200]); cand = []
    finally:
        shutil.rmtree(d, ignore_errors=True)
    nuevas = []
    for e in cand:
        mod = e["module"]
        if (e["name"], mod) in ya or (mod == "builtins" and e["name"] in ya_nom): continue
        pal = [w for w in re.findall(r"[a-z]{4,}", e["does"].lower()) if w not in ("return", "returns", "with", "from", "object", "string", "value", "given", "into", "this", "that", "true", "false", "none")][:3]
        e["keywords"] = list(dict.fromkeys([e["name"]] + ([] if mod == "builtins" else [mod.split(".")[-1]]) + pal))
        e["probado"] = f"pixel: ejemplo ejecutado {HOY} (provocar_errores --dic, docstring real)"
        nuevas.append(e)
        if len(nuevas) >= tope: break
    n = agregar_lote(ruta, nuevas, "name")
    total = len(cargar(ruta) or [])
    log(parte="dic", resultado="lote", candidatos=len(cand), nuevas=n, total=total, simulado=SIMULAR)
    return dict(archivo="diccionario.json", candidatos=len(cand), nuevas=n, total=total)


# Bash: descripción real de `help -d` (builtins) o de `--help` (comandos); ejemplo propio que se comprueba con rc=0.
BASH_EJ = {
    "printf": "printf '%05.1f\\n' 3.14159", "read": "read -r a b <<< 'uno dos'; echo $b", "test": "test 3 -gt 2 && echo si", "declare": "declare -i n=5+2; echo $n",
    "export": "export WAIX_X=1; env | grep -c WAIX_X", "unset": "x=1; unset x; echo ${x:-vacio}", "shift": "set -- a b c; shift; echo $1", "set": "set -- a b; echo $#",
    "local": "f() { local v=hola; echo $v; }; f", "let": "let 'n = 3 * 4'; echo $n", "mapfile": "mapfile -t L < <(printf 'a\\nb\\n'); echo ${#L[@]}",
    "readarray": "readarray -t L < <(printf 'a\\nb\\n'); echo ${L[1]}", "getopts": "set -- -v; getopts v o && echo $o", "type": "type -t echo", "command": "command -v bash",
    "trap": "trap 'echo fin' EXIT; true", "eval": "c='echo hola'; eval \"$c\"", "source": "echo 'V=3' > v.sh; source v.sh; echo $V", "pushd": "mkdir -p d; pushd d > /dev/null; basename \"$PWD\"",
    "popd": "mkdir -p d; pushd d > /dev/null; popd > /dev/null; echo ok", "dirs": "dirs | wc -w", "umask": "umask", "ulimit": "ulimit -n", "times": "times | head -1", "wait": "sleep 0 & wait; echo listo",
    "jobs": "jobs; echo ok", "kill": "kill -l 9", "hash": "hash -r; echo ok", "alias": "shopt -s expand_aliases; alias l='ls -l'; alias l", "shopt": "shopt -q extglob; echo $?", "compgen": "compgen -b | head -3",
    "caller": "f() { caller 0 | cut -d' ' -f2; }; f", "builtin": "builtin echo hola", "enable": "enable -a | head -2", "help": "help -d cd", "exit": "(exit 3); echo $?", "return": "f() { return 4; }; f; echo $?",
    "break": "for i in 1 2 3; do [ $i = 2 ] && break; echo $i; done", "continue": "for i in 1 2 3; do [ $i = 2 ] && continue; echo $i; done", "true": "true && echo si", "false": "false || echo no",
    "cut": "echo 'a,b,c' | cut -d, -f2", "sort": "printf '3\\n1\\n2\\n' | sort -n", "uniq": "printf 'a\\na\\nb\\n' | uniq -c", "wc": "echo 'a b c' | wc -w", "tr": "echo hola | tr a-z A-Z",
    "sed": "echo 'gato' | sed 's/g/p/'", "awk": "echo '1 2 3' | awk '{print $2}'", "grep": "printf 'a\\nb\\n' | grep -c a", "head": "seq 10 | head -n 3", "tail": "seq 10 | tail -n 2",
    "seq": "seq 1 2 7", "date": "date +%Y-%m-%d", "basename": "basename /a/b/c.txt .txt", "dirname": "dirname /a/b/c.txt", "realpath": "realpath .", "tee": "echo hola | tee copia.txt",
    "xargs": "printf 'a b c' | xargs -n1 echo", "find": "touch a.txt; find . -maxdepth 1 -name '*.txt'", "stat": "echo hola > a.txt; stat -c %s a.txt", "expr": "expr 7 % 3",
    "base64": "echo hola | base64", "sha256sum": "echo hola | sha256sum | cut -c1-16", "md5sum": "echo hola | md5sum | cut -c1-8", "od": "printf 'A' | od -An -tx1", "rev": "echo hola | rev",
    "nl": "printf 'a\\nb\\n' | nl", "paste": "printf 'a\\nb\\n' | paste -sd,", "comm": "comm -12 <(printf 'a\\nb\\n') <(printf 'b\\nc\\n')", "fold": "echo abcdef | fold -w 2",
    "diff": "diff <(echo a) <(echo a) && echo iguales", "cmp": "cmp <(echo a) <(echo a) && echo iguales", "sleep": "sleep 0.1; echo ok", "timeout": "timeout 2 sleep 0.1; echo $?",
    "env": "env -i A=1 sh -c 'echo $A'", "printenv": "printenv HOME", "factor": "factor 12", "numfmt": "numfmt --to=iec 2048", "shuf": "seq 3 | shuf | wc -l", "tac": "printf 'a\\nb\\n' | tac",
    "expand": "printf 'a\\tb\\n' | expand -t 2", "split": "seq 4 | split -l 2 - parte_; ls parte_* | wc -l", "join": "join <(printf '1 a\\n') <(printf '1 b\\n')", "column": "printf 'a b\\nccc d\\n' | column -t",
    "mktemp": "f=$(mktemp -p .); [ -f \"$f\" ] && echo creado", "touch": "touch nuevo.txt; ls nuevo.txt", "mkdir": "mkdir -p a/b; ls -d a/b", "cp": "echo x > o.txt; cp o.txt c.txt; cat c.txt",
    "mv": "echo x > o.txt; mv o.txt n.txt; cat n.txt", "ln": "echo x > o.txt; ln -s o.txt l.txt; cat l.txt", "chmod": "echo x > s.sh; chmod u+x s.sh; [ -x s.sh ] && echo ejecutable", "ls": "touch a b; ls",
    "cat": "echo hola > a.txt; cat a.txt", "id": "id -u", "uname": "uname -m", "du": "du -s . | cut -f2", "df": "df -h . | tail -1 | wc -l", "readlink": "touch o; ln -s o l; readlink l", "gzip": "echo hola | gzip | gzip -d",
    "tar": "echo x > f.txt; tar -cf t.tar f.txt; tar -tf t.tar", "nice": "nice -n 10 echo baja", "bc": "echo '2^10' | bc", "jq": "echo '{\"a\":1}' | jq .a", "iconv": "echo hola | iconv -f utf-8 -t ascii",
    "cksum": "echo hola | cksum", "sum": "echo hola | sum", "yes": "yes | head -n 2", "unexpand": "echo '        a' | unexpand -a | od -c | head -1", "truncate": "echo hola > t.txt; truncate -s 2 t.txt; cat t.txt",
    "csplit": "printf 'a\\n--\\nb\\n' | csplit -s - '/--/'; ls xx* | wc -l", "pr": "printf 'a\\nb\\n' | pr -2 -t", "fmt": "echo 'uno dos tres' | fmt -w 8", "tsort": "echo 'a b' | tsort",
    "whoami": "whoami", "getprop": "getprop ro.product.model | wc -l", "sha1sum": "echo hola | sha1sum | cut -c1-8", "b2sum": "echo hola | b2sum | cut -c1-8", "base32": "echo hola | base32",
    "basenc": "echo hola | basenc --base16", "seq_w": None, "nproc": "nproc", "tty": "tty -s || echo sin_terminal", "pwd": "pwd | wc -l", "echo": None, "printf_v": None,
    "dd": "echo hola | dd bs=1 count=2 status=none", "install": "echo x > o; install -m 644 o p; ls p", "link": "echo x > o; link o p; cat p", "mkfifo": "mkfifo tubo; [ -p tubo ] && echo fifo",
    "shred": None, "sync": "sync; echo ok", "stdbuf": "stdbuf -oL echo hola", "logname": None, "groups": "groups | wc -l", "users": None, "dircolors": "dircolors -b | head -c 10",
    "pathchk": "pathchk -p 'nombre_valido' && echo valido", "printf_q": None, "tail_f": None, "seq_s": None, "awk_f": None, "uptime": None, "free": None,
    "zcat": "echo hola | gzip > a.gz; zcat a.gz", "xxd": "printf 'A' | xxd -p", "file": "echo hola > a.txt; file a.txt", "less": None, "more": None, "which": "which bash | wc -l",
    "hostname": None, "ps": "ps -o pid= -p $$ | wc -l", "top": None, "pgrep": None, "pkill": None,
}


def _bash_desc(nombre, bash):
    try:
        r = subprocess.run([bash, "-c", f"help -d {nombre}"], capture_output=True, text=True, timeout=5)
        if r.returncode == 0 and " - " in r.stdout:
            s = subprocess.run([bash, "-c", f"help -s {nombre}"], capture_output=True, text=True, timeout=5).stdout
            return r.stdout.split(" - ", 1)[1].strip(), s.split(":", 1)[-1].strip()[:80]
    except Exception: pass
    if not interprete(nombre): return "", ""
    try:
        r = subprocess.run([nombre, "--help"], capture_output=True, text=True, timeout=5, stdin=subprocess.DEVNULL)
        t = (r.stdout or r.stderr or "").strip().splitlines()
        uso = next((l for l in t if l.lower().lstrip().startswith("usage")), "")
        desc = next((l.strip() for l in t[1:8] if l.strip() and not l.lower().lstrip().startswith(("usage", "or:", "mandatory", "-", "options", "  ")) and len(l.strip()) > 15), "")
        return desc, re.sub(r"^\s*usage:\s*", "", uso, flags=re.I)[:80]
    except Exception: return "", ""


def lote_dic_bash(tope):
    ruta = os.path.join(BIN, "diccionario_bash.json"); bash = interprete("bash")
    L = cargar(ruta)
    if L is None or not bash: return dict(archivo="diccionario_bash.json", nuevas=0)
    tope = min(tope, META - len(L))
    ya = {e.get("name") for e in L if isinstance(e, dict)}
    nuevas = []
    for nom, ej in BASH_EJ.items():
        if not ej or nom in ya: continue
        desc, sinop = _bash_desc(nom, bash)
        if not desc: continue
        d = tempfile.mkdtemp(prefix="pe_dicsh_")
        try:
            r = subprocess.run(["nice", "-n", "15", bash, "-c", ej], capture_output=True, text=True, cwd=d, timeout=8, stdin=subprocess.DEVNULL)
            if r.returncode != 0 or not (r.stdout or "").strip(): continue
            sal = r.stdout.strip().splitlines()[0][:40]
        except Exception: continue
        finally:
            subprocess.run(["chmod", "-R", "u+rwx", d], capture_output=True); shutil.rmtree(d, ignore_errors=True)
        pal = [w for w in re.findall(r"[a-z]{4,}", desc.lower()) if w not in ("from", "with", "that", "each", "this", "into", "standard", "output", "input")][:3]
        nuevas.append(dict(name=nom, module="bash", args=sinop or nom, does=desc[:160], example=f"{ej}   # -> {sal}"[:200], keywords=list(dict.fromkeys([nom] + pal)),
                           probado=f"pixel: ejemplo ejecutado {HOY} (descripción real de help/--help)"))
        if len(nuevas) >= tope: break
    n = agregar_lote(ruta, nuevas, "name")
    total = len(cargar(ruta) or [])
    log(parte="dic_bash", resultado="lote", nuevas=n, total=total, simulado=SIMULAR)
    return dict(archivo="diccionario_bash.json", nuevas=n, total=total)


# ---------------------------------------------------------------- principal
def estado():
    out = {}
    for f in sorted(os.listdir(BIN)):
        if re.match(r"^(errores|diccionario)(_\w+)?\.json$", f):
            out[f] = len(cargar(os.path.join(BIN, f)) or [])
    return out


def reindexar():
    if SIMULAR: return
    p = os.path.expanduser("~/waix/modulos/armar_indice.py")
    if not os.path.exists(p): return
    try: subprocess.run(["nice", "-n", "15", sys.executable, p], capture_output=True, timeout=120)
    except Exception: pass


def main(argv):
    global SIMULAR
    SIMULAR = "--simular" in argv
    def opt(k, d=None):
        return argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else d
    if "--estado" in argv:
        print(json.dumps(estado(), ensure_ascii=False, indent=1)); return 0
    diario = "--diario" in argv
    marca = os.path.join(WORK, f"provocar_errores-{time.strftime('%Y-%m-%d')}.ok")
    if diario:
        if os.path.exists(marca): print("hoy ya corrió"); return 0
        if mem_libre_mb() < 500: log(parte="diario", resultado="pospuesto por poca RAM", libre=mem_libre_mb()); print("poca RAM; otro rato"); return 0
    try: os.nice(15)
    except Exception: pass
    rnd = random.Random(int(opt("--semilla", time.strftime("%Y%m%d"))))
    tope = opt("--tope"); langs = (opt("--lang") or "python,bash,javascript,cpp").split(",")
    res = {"antes": estado()}
    if "--dic" in argv or diario:
        res["dic"] = lote_dic(int(tope or TOPE_DIA["dic"]))
        res["dic_bash"] = lote_dic_bash(int(tope or TOPE_DIA["dic_bash"]))
    if "--lote" in argv or diario:
        probados = _probados()
        for lg in langs:
            if lg not in ARCH: continue
            try: res[lg] = lote_errores(lg, int(tope or TOPE_DIA[lg]), rnd, probados)
            except Exception as e: res[lg] = dict(error=str(e)[:200]); log(parte=lg, resultado="excepción", det=str(e)[:300])
            if not SIMULAR: _guardar_probados(probados)
    for lg, ex in (("powershell", "pwsh"), ("zsh", "zsh")):
        if not interprete(ex): res[lg] = "sin intérprete en el teléfono: no se agregan errores inventados"
    res["despues"] = estado()
    if any(isinstance(v, dict) and v.get("nuevas") for v in res.values()): reindexar()
    if diario and not SIMULAR: open(marca, "w").write(json.dumps(res, ensure_ascii=False))
    log(parte="fin", res={k: v for k, v in res.items() if k not in ("antes", "despues")})
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
