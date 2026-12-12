# Ejercicios de razonamiento en español con corrector offline (11/11/2026, pedido del usuario 08:26:
# «necesita aprender sobre lógica, interiorización, concordancia y analítica»).
# 4 etapas en orden: 1 interiorización, 2 concordancia, 3 lógica, 4 analítica. Plantillas con datos al azar.
# Uso: etapa(n, wd) corrige rN_respuestas.md del proyecto; generar(n, k, rng) da ejercicios nuevos; practicar(n, k, chat) con el LLM local.
import json, os, random, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from razon import corregir, norm

ETAPAS = {1: ("Interiorización: qué se pregunta y respuesta directa", "r1_respuestas.md", "etapa1_interiorizacion.md"),
          2: ("Concordancia: género, número, tiempo y sujeto", "r2_respuestas.md", "etapa2_concordancia.md"),
          3: ("Lógica: silogismos, verdadero/falso, condicionales, contradicciones", "r3_respuestas.md", "etapa3_logica.md"),
          4: ("Analítica: partes, comparación, causa y efecto", "r4_respuestas.md", "etapa4_analitica.md")}
MINIMO = 0.8          # fracción de respuestas correctas para aprobar una etapa
K_SERIE = 6           # ejercicios por serie del proyecto
NOMBRES = ["Ana", "Luis", "Marta", "Pedro", "Lucía", "Tomás", "Sofía", "Diego", "Carla", "Julián", "Elena", "Raúl"]
FUERA = ["soy waix", "fitogf", "FitoGF"]   # en preguntas generales, hablar de sí mismo es salirse del tema
cap = lambda s: s[:1].upper() + s[1:]

# ---------------- Etapa 1: interiorización ----------------
CONCEPTOS = [  # (con artículo, palabra, patrones obligatorios sin tildes, respuesta modelo)
 ("una variable", "variable", ["guarda|almacena|contiene", "valor|dato"], "Una variable es un nombre que guarda un valor para usarlo después."),
 ("una función", "función", ["codigo|instruccion|bloque", "tarea|devuelv|resultado"], "Una función es un bloque de código con nombre que hace una tarea y puede devolver un resultado."),
 ("un bucle", "bucle", ["repit|repet"], "Un bucle repite un bloque de código varias veces, mientras se cumple una condición."),
 ("una lista", "lista", ["coleccion|conjunto|serie|varios", "element|valor|dato"], "Una lista es una colección ordenada de elementos."),
 ("un diccionario de Python", "diccionario", ["clave", "valor"], "Un diccionario de Python guarda pares de clave y valor."),
 ("un archivo", "archivo", ["dato|informacion|contenido", "nombre|guard|disco|almacen"], "Un archivo es un conjunto de datos guardado con un nombre en el disco."),
 ("un error de sintaxis", "error de sintaxis", ["mal escrit|regla|escrit"], "Es un error que aparece cuando el código está mal escrito y el intérprete no lo entiende."),
 ("un servidor", "servidor", ["pedido|peticion|solicitud|atiend|servicio"], "Un servidor es un programa que atiende los pedidos de otros programas."),
 ("una copia de seguridad", "copia de seguridad", ["copia", "recuper|volver|restaur|perder"], "Es una copia de los archivos para recuperarlos si algo se rompe o se pierde."),
 ("una contraseña", "contraseña", ["secret|clave", "acceso|cuenta|proteg|entrar"], "Una contraseña es una clave secreta que protege el acceso a una cuenta."),
 ("la memoria RAM", "memoria RAM", ["memoria", "rapid|temporal|mientras|trabaj"], "La RAM es la memoria rápida donde los programas guardan datos mientras trabajan."),
 ("internet", "internet", ["red", "conect"], "Internet es la red que conecta computadoras de todo el mundo."),
 ("la fotosíntesis", "fotosíntesis", ["planta", "luz"], "Es el proceso por el que las plantas usan la luz del sol para fabricar su alimento."),
 ("un termómetro", "termómetro", ["mide|medir", "temperatura"], "Un termómetro es un instrumento que mide la temperatura."),
 ("una brújula", "brújula", ["norte|direccion|orient"], "Una brújula es un instrumento que indica el norte para orientarse."),
 ("un sustantivo", "sustantivo", ["nombr"], "Un sustantivo es la palabra que nombra personas, animales, cosas o ideas."),
 ("un verbo", "verbo", ["accion|estado"], "Un verbo es la palabra que expresa una acción o un estado."),
 ("un adjetivo", "adjetivo", ["describ|califica|cualidad|caracteristica"], "Un adjetivo es la palabra que describe una cualidad de un sustantivo."),
 ("el promedio", "promedio", ["suma", "divid"], "El promedio es la suma de los valores dividida por la cantidad de valores."),
 ("un porcentaje", "porcentaje", ["cien|100"], "Un porcentaje es una parte expresada sobre cien."),
 ("un silogismo", "silogismo", ["premisa", "conclusion"], "Un silogismo es un razonamiento con dos premisas y una conclusión."),
 ("una causa", "causa", ["provoca|origina|produce|hace que|motivo|razon"], "Una causa es lo que provoca que algo pase."),
]
ACCIONES = [("repara", "la bicicleta"), ("pinta", "la cerca"), ("lava", "el coche"), ("cocina", "la cena"),
            ("riega", "las plantas"), ("ordena", "los libros"), ("arregla", "la radio"), ("limpia", "la cocina")]
PORQUE = [("{N} llevó paraguas", "estaba lloviendo", "llov"), ("{N} cerró la ventana", "hacía frío", "frio"),
          ("{N} fue al médico", "le dolía la cabeza", "dol"), ("el programa se cerró", "se quedó sin memoria", "memoria"),
          ("{N} encendió la luz", "estaba oscuro", "oscur"), ("la planta se secó", "nadie la regó", "reg"),
          ("el teléfono se apagó", "la batería se agotó", "bateria"), ("{N} estudió toda la tarde", "tenía un examen", "examen"),
          ("{N} llegó tarde", "perdió el autobús", "autobus"), ("el pan se quemó", "quedó mucho tiempo en el horno", "horno|tiempo")]
TIPOS_Q = [("¿Quién ganó la carrera?", "quién"), ("¿Qué compraste ayer?", "qué"), ("¿Por qué se apagó la luz?", "por qué"),
           ("¿Cuál de las dos camisas es más barata?", "cuál"), ("¿Cuándo empieza la clase?", "cuándo"), ("¿Dónde dejaste las llaves?", "dónde"),
           ("¿Quién escribió esta carta?", "quién"), ("¿Por qué falló el programa?", "por qué"), ("¿Cuál es tu número favorito?", "cuál"),
           ("¿Qué es un volcán?", "qué"), ("¿Dónde vive tu hermana?", "dónde"), ("¿Cuándo se cerró el archivo?", "cuándo")]

def _e1(rng):
    t = rng.choice(["concepto", "concepto", "quien", "dequien", "porque", "cual", "cual_nombre", "tipo"])
    if t == "concepto":
        con, pal, req, mod = rng.choice(CONCEPTOS)
        q = rng.choice([f"¿Qué es {con}?", f"Explica en una o dos frases qué es {con}.", f"Dime qué significa «{pal}»."])
        return dict(tipo=t, pregunta=q, regla=dict(all=req, none=FUERA, max_palabras=35, max_oraciones=2), modelo=mod)
    if t in ("quien", "dequien"):
        a, b = rng.sample(NOMBRES, 2); v, obj = rng.choice(ACCIONES)
        ctx = f"Texto: «{a} {v} {obj} de {b}.»"
        if t == "quien":
            return dict(tipo=t, pregunta=f"{ctx} ¿Quién {v} {obj}?", regla=dict(all=[norm(a)], none=[r"\b" + norm(b) + r"\b"], max_palabras=15, max_oraciones=1), modelo=f"{a} {v} {obj}.")
        es = "son" if obj.split()[0] in ("los", "las") else "es"
        return dict(tipo=t, pregunta=f"{ctx} ¿De quién {es} {obj}?", regla=dict(all=[r"\b" + norm(b) + r"\b"], none=[r"\b" + norm(a) + r"\b"], max_palabras=15, max_oraciones=1), modelo=f"{cap(obj)} {es} de {b}.")
    if t == "porque":
        h, c, k = rng.choice(PORQUE); h = h.replace("{N}", rng.choice(NOMBRES))
        return dict(tipo=t, pregunta=f"Texto: «{cap(h)} porque {c}.» ¿Por qué {h}?", regla=dict(all=[k], none=FUERA, max_palabras=20, max_oraciones=1), modelo=f"Porque {c}.")
    if t == "cual":
        xs = rng.sample(range(2, 99), 3); m = rng.choice(["mayor", "menor"]); r = max(xs) if m == "mayor" else min(xs)
        return dict(tipo=t, pregunta=f"Entre {xs[0]}, {xs[1]} y {xs[2]}, ¿cuál es el {m}?", regla=dict(all=[rf"\b{r}\b"], none=[rf"\b{x}\b" for x in xs if x != r], max_palabras=12, max_oraciones=1), modelo=f"El {m} es {r}.")
    if t == "cual_nombre":
        a, b = rng.sample(NOMBRES, 2); x, y = rng.sample(range(8, 70), 2); m = rng.choice(["mayor", "menor"])
        r, o = (a, b) if (x > y) == (m == "mayor") else (b, a)
        return dict(tipo=t, pregunta=f"{a} tiene {x} años y {b} tiene {y}. ¿Cuál de los dos es {m}?", regla=dict(all=[r"\b" + norm(r) + r"\b"], none=[r"^" + norm(o) + r"\b"], max_palabras=15, max_oraciones=1), modelo=f"{r} es {m}.")
    q, k = rng.choice(TIPOS_Q)
    return dict(tipo=t, pregunta=f"¿Qué pide la pregunta «{q}»? Responde solo con una palabra: qué, quién, por qué, cuál, cuándo o dónde.", regla=dict(exacta=k), modelo=cap(k) + ".")

# ---------------- Etapa 2: concordancia ----------------
SUST = [("casa", "casas", "f"), ("perro", "perros", "m"), ("mesa", "mesas", "f"), ("libro", "libros", "m"), ("ventana", "ventanas", "f"),
        ("coche", "coches", "m"), ("flor", "flores", "f"), ("árbol", "árboles", "m"), ("camisa", "camisas", "f"), ("vaso", "vasos", "m"),
        ("silla", "sillas", "f"), ("teléfono", "teléfonos", "m"), ("puerta", "puertas", "f"), ("ciudad", "ciudades", "f"), ("lápiz", "lápices", "m")]
ADJ = [("rojo",), ("blanco",), ("pequeño",), ("nuevo",), ("limpio",), ("viejo",), ("bonito",), ("caro",), ("grande", "grandes"), ("verde", "verdes"), ("azul", "azules"), ("útil", "útiles")]
def forma(adj, g, pl):
    if len(adj) == 2: return adj[1] if pl else adj[0]
    b = adj[0][:-1]; return b + ("a" if g == "f" else "o") + ("s" if pl else "")
def formas(adj):
    return {adj[0], adj[1]} if len(adj) == 2 else {forma(adj, g, p) for g in "mf" for p in (0, 1)}
ART = {("m", 0): "el", ("f", 0): "la", ("m", 1): "los", ("f", 1): "las"}
VERBOS = [("caminar", "al parque"), ("cantar", "una canción"), ("trabajar", "en la oficina"), ("estudiar", "matemáticas"), ("comer", "una manzana"),
          ("beber", "agua"), ("correr", "en la playa"), ("aprender", "inglés"), ("vivir", "en Lima"), ("escribir", "una carta"), ("abrir", "la puerta"), ("subir", "la escalera")]
def conj(inf, tiempo, pl):
    r, t = inf[:-2], inf[-2:]
    if tiempo == "presente": return r + ("a" if t == "ar" else "e") + ("n" if pl else "")
    if tiempo == "pasado": return r + (("aron" if pl else "ó") if t == "ar" else ("ieron" if pl else "ió"))
    return inf + ("án" if pl else "á")
SUJ_PL = ["los niños", "mis vecinos", "las alumnas", "Ana y Luis", "mis primos"]

def _e2(rng):
    t = rng.choice(["adjetivo", "tiempo", "tiempo", "sujeto", "plural"])
    if t in ("adjetivo", "plural"):
        s, p, g = rng.choice(SUST); a = rng.choice(ADJ); pl = rng.random() < 0.5
        if t == "plural":
            ini = f"{cap(ART[(g, 0)])} {s} es {forma(a, g, 0)}."; fin = f"{cap(ART[(g, 1)])} {p} son {forma(a, g, 1)}."
            return dict(tipo=t, pregunta=f"Pasa a plural toda la oración: «{ini}»", regla=dict(all=[r"^" + norm(fin) + r"$"]), modelo=fin)
        n = p if pl else s; ser = "son" if pl else "es"; f = forma(a, g, pl)
        fin = f"{cap(ART[(g, pl)])} {n} {ser} {f}."
        malas = [rf"\b{norm(x)}\b" for x in formas(a) if x != f]
        return dict(tipo=t, pregunta=f"Completa con la forma correcta de «{a[0]}»: «{cap(ART[(g, pl)])} {n} {ser} ___.» Escribe la oración completa.", regla=dict(all=[r"\b" + norm(fin) + r"\b"], none=malas, max_palabras=12), modelo=fin)
    v, comp = rng.choice(VERBOS); pl = rng.random() < 0.5; suj = rng.choice(SUJ_PL) if pl else rng.choice(NOMBRES)
    if t == "tiempo":
        ti = rng.choice(["pasado", "futuro"]); dest = conj(v, ti, pl); ori = conj(v, "presente", pl)
        fin = f"{cap(suj)} {dest} {comp}."; nom = {"pasado": "pasado (pretérito, como «ayer»)", "futuro": "futuro (como «mañana»)"}[ti]
        return dict(tipo=t, pregunta=f"Cambia el verbo a {nom}: «{cap(suj)} {ori} {comp}.»", regla=dict(all=[r"\b" + norm(f"{suj} {dest} {comp}") + r"\b"], none=[rf"\b{norm(ori)}\b"], max_palabras=len(fin.split()) + 4), modelo=fin)
    vb = conj(v, "presente", pl); mal = conj(v, "presente", not pl); hace = "hacen" if pl else "hace"
    return dict(tipo=t, pregunta=f"Dato: {cap(suj)} {vb} {comp} cada mañana. Pregunta: ¿Qué {hace} {suj} cada mañana? Responde con una oración que empiece por el sujeto.",
                regla=dict(all=[r"^" + norm(suj) + r"\b", rf"\b{norm(vb)}\b"], none=[rf"\b{norm(mal)}\b"], max_palabras=14, max_oraciones=1), modelo=f"{cap(suj)} {vb} {comp} cada mañana.")

# ---------------- Etapa 3: lógica ----------------
CLASES = [("un gato", "los gatos", "un mamífero", "mamíferos", "Michi"), ("un perro", "los perros", "un mamífero", "mamíferos", "Toby"),
          ("una rosa", "las rosas", "una flor", "flores", "Bella"), ("un pez", "los peces", "un animal", "animales", "Nemo"),
          ("un triángulo", "los triángulos", "un polígono", "polígonos", "la figura F"), ("un número par", "los números pares", "un número entero", "números enteros", "el 8"),
          ("un pino", "los pinos", "un árbol", "árboles", "Verdín"), ("un violín", "los violines", "un instrumento", "instrumentos", "el Stradi")]
COND = [dict(p="llueve", q="el piso se moja", p_si="Hoy llovió", q_pre="¿Se mojó el piso?", q_si="El piso está mojado", q_no="El piso no está mojado", p_pre="¿Llovió?"),
        dict(p="{N} estudia", q="{N} aprueba el examen", p_si="{N} estudió", q_pre="¿Aprobó {N} el examen?", q_si="{N} aprobó el examen", q_no="{N} no aprobó el examen", p_pre="¿Estudió {N}?"),
        dict(p="el teléfono no tiene batería", q="el teléfono se apaga", p_si="El teléfono se quedó sin batería", q_pre="¿Se apagó el teléfono?", q_si="El teléfono está apagado", q_no="El teléfono no se apagó", p_pre="¿Se quedó sin batería?"),
        dict(p="el agua llega a 100 °C", q="el agua hierve", p_si="El agua llegó a 100 °C", q_pre="¿Hirvió el agua?", q_si="El agua hierve", q_no="El agua no hirvió", p_pre="¿Llegó el agua a 100 °C?"),
        dict(p="el código tiene un error de sintaxis", q="el programa no arranca", p_si="El código tiene un error de sintaxis", q_pre="¿Arranca el programa?", q_si="El programa no arranca", q_no="El programa arrancó", p_pre="¿Tiene el código un error de sintaxis?")]
SI, NO = r"^(si|verdadero)\b", r"^(no|falso)\b"

def _e3(rng):
    t = rng.choice(["silogismo", "silogismo_falso", "vf", "vf", "modus_ponens", "modus_tollens", "consecuente", "contradiccion"])
    if t in ("silogismo", "silogismo_falso"):
        A, Ap, B, Bp, X = rng.choice(CLASES)
        if t == "silogismo":
            return dict(tipo=t, pregunta=f"Todos {Ap} son {Bp}. {cap(X)} es {A}. ¿{cap(X)} es {B}? Responde sí o no y explica en una frase.",
                        regla=dict(all=[SI], max_palabras=30, max_oraciones=2, min_palabras=4), modelo=f"Sí. {cap(X)} es {B} porque todos {Ap} son {Bp}.")
        return dict(tipo=t, pregunta=f"Todos {Ap} son {Bp}. {cap(X)} es {B}. ¿Se puede asegurar que {X} es {A}? Responde sí o no y explica en una frase.",
                    regla=dict(all=[NO], max_palabras=30, max_oraciones=2, min_palabras=4), modelo=f"No. Hay {Bp} que no son {' '.join(Ap.split()[1:])}, así que no se puede asegurar.")
    if t == "vf":
        k = rng.choice(["mayor", "suma", "par"])
        if k == "mayor":
            a, b = rng.sample(range(1, 60), 2); v = a > b; f = f"{a} es mayor que {b}"
            exp = f"{a} es mayor que {b}." if v else f"{a} es menor que {b}."
        elif k == "suma":
            a, b = rng.randint(2, 40), rng.randint(2, 40); c = a + b + rng.choice([0, 0, 1, -1, 2]); v = c == a + b; f = f"{a} + {b} = {c}"
            exp = f"{a} + {b} es {a + b}."
        else:
            n = rng.randint(3, 99); v = n % 2 == 0; f = f"{n} es un número par"; exp = f"{n} {'se' if v else 'no se'} divide entre 2 sin resto."
        return dict(tipo=t, pregunta=f"¿Verdadero o falso? «{f}». Responde verdadero o falso y explica en una frase.",
                    regla=dict(all=[r"^verdader" if v else r"^falso"], max_palabras=25, max_oraciones=2, min_palabras=4), modelo=("Verdadero. " if v else "Falso. ") + exp)
    if t == "contradiccion":
        n = rng.choice(NOMBRES); k = rng.randint(10, 60)
        pares = [(f"Todas las tazas están limpias.", "Hay una taza sucia.", True, "una taza sucia no puede estar entre todas las tazas limpias"),
                 (f"{n} está en casa ahora.", f"{n} está en la oficina ahora.", True, f"{n} no puede estar en dos lugares a la vez"),
                 (f"{n} tiene {k} años.", f"{n} tiene más de {k - 3} años.", False, f"{k} es más que {k - 3}, las dos pueden ser ciertas"),
                 (f"Todas las puertas están cerradas.", "Algunas puertas son azules.", False, "el color no tiene que ver con estar cerrada"),
                 (f"Ningún alumno faltó hoy.", f"{n}, que es alumno, faltó hoy.", True, f"si {n} faltó, no es cierto que ningún alumno faltó"),
                 (f"El archivo está vacío.", "El archivo tiene 20 líneas.", True, "un archivo con líneas no está vacío")]
        a, b, c, why = rng.choice(pares)
        return dict(tipo=t, pregunta=f"¿Estas dos frases se contradicen? 1) «{a}» 2) «{b}» Responde sí o no y explica en una frase.",
                    regla=dict(all=[SI if c else NO], max_palabras=30, max_oraciones=2, min_palabras=4), modelo=("Sí, se contradicen: " if c else "No, no se contradicen: ") + why + ".")
    c = rng.choice(COND); n = rng.choice(NOMBRES); d = {k: v.replace("{N}", n) for k, v in c.items()}
    base = f"Si {d['p']}, {d['q']}."
    if t == "modus_ponens":
        return dict(tipo=t, pregunta=f"{base} {d['p_si']}. {d['q_pre']} Responde sí o no y explica en una frase.",
                    regla=dict(all=[r"^(si|no)\b"] + ([NO] if d["q_pre"].startswith("¿Arranca") else [SI]), max_palabras=30, max_oraciones=2, min_palabras=4),
                    modelo=("No. " if d["q_pre"].startswith("¿Arranca") else "Sí. ") + f"Si {d['p']}, {d['q']}, y eso pasó.")
    if t == "modus_tollens":
        return dict(tipo=t, pregunta=f"{base} {d['q_no']}. {d['p_pre']} Responde sí o no y explica en una frase.",
                    regla=dict(all=[NO], max_palabras=30, max_oraciones=2, min_palabras=4), modelo=f"No. Si fuera así, {d['q']}; como eso no pasó, la condición tampoco.")
    return dict(tipo=t, pregunta=f"{base} {d['q_si']}. ¿Se puede asegurar la respuesta a «{d['p_pre']}»? Responde sí o no y explica en una frase.",
                regla=dict(all=[NO], any=["necesariamente|otra causa|otra razon|otro motivo|no se puede asegurar|no es seguro|pudo"], max_palabras=30, max_oraciones=2, min_palabras=4),
                modelo="No. Pudo pasar por otra causa; el resultado no asegura la condición.")

# ---------------- Etapa 4: analítica ----------------
TAREAS = [("preparar un té", ["agua", "herv|calent", "taza", "\\bte\\b|bolsita|hojas", "espera|repos|minuto"],
           "1. Calentar agua hasta que hierva.\n2. Poner la bolsita de té en una taza.\n3. Echar el agua caliente.\n4. Esperar tres minutos y sacar la bolsita."),
          ("enviar un archivo por correo", ["correo", "destinat|direccion", "adjunt", "archivo", "envi"],
           "1. Abrir el correo y crear un mensaje nuevo.\n2. Escribir la dirección del destinatario.\n3. Adjuntar el archivo.\n4. Revisar y enviar."),
          ("cambiar una bombilla", ["apag|corriente|interruptor", "quit|sac|desenrosc", "nueva", "coloc|enrosc|pon", "prob|encend"],
           "1. Apagar el interruptor.\n2. Quitar la bombilla vieja.\n3. Colocar la bombilla nueva.\n4. Encender para probar."),
          ("hacer una copia de seguridad de una carpeta", ["carpeta", "copi", "destino|disco|lugar|memoria", "verific|comprob|revis"],
           "1. Elegir la carpeta.\n2. Elegir un destino con espacio, como otro disco.\n3. Copiar la carpeta al destino.\n4. Comprobar que la copia abre bien."),
          ("encontrar un error en un programa", ["mensaje|lee", "linea|donde", "prueba|prob|ejecut", "corrig|arregl|cambi"],
           "1. Leer el mensaje de error.\n2. Buscar la línea que indica.\n3. Corregir esa parte.\n4. Ejecutar de nuevo para probar."),
          ("planear un viaje corto", ["destino|lugar", "fecha|dia", "presupuesto|dinero|costo", "transporte|bus|tren|auto|boleto", "aloj|hotel|dormir"],
           "1. Elegir el destino y la fecha.\n2. Definir el presupuesto.\n3. Comprar el transporte.\n4. Reservar dónde dormir.")]
CAUSAS = [("Como no cargué el teléfono, se apagó a mediodía.", "carg", "apag", "no cargué el teléfono", "se apagó a mediodía"),
          ("El programa se cerró porque se quedó sin memoria.", "memoria", "cerr", "se quedó sin memoria", "el programa se cerró"),
          ("Llovió toda la noche y el río creció.", "llov", "rio|crec", "llovió toda la noche", "el río creció"),
          ("{N} olvidó la llave, así que no pudo entrar a su casa.", "llave|olvid", "entrar", "{N} olvidó la llave", "no pudo entrar a su casa"),
          ("Por el viento fuerte se cayó el árbol.", "viento", "cay|arbol", "el viento fuerte", "se cayó el árbol"),
          ("{N} no regó la planta y la planta se secó.", "reg", "sec", "no regó la planta", "la planta se secó")]

def _e4(rng):
    t = rng.choice(["partes", "comparar", "comparar", "causa", "total"])
    if t == "partes":
        tar, ks, mod = rng.choice(TAREAS)
        return dict(tipo=t, pregunta=f"Divide en pasos numerados (entre 3 y 6) cómo {tar}. Un paso por línea, sin explicaciones extra.",
                    regla=dict(min_lineas=3, max_lineas=7, any_set=ks, any_min=3, max_palabras=80, none=FUERA), modelo=mod)
    if t == "comparar":
        ca, cb = sorted(rng.sample(range(10, 90, 5), 2)); ta, tb = sorted(rng.sample(range(1, 8), 2), reverse=True)  # A más barata y más lenta
        crit = rng.choice(["gastar menos", "que llegue antes"]); x, y = ("A", "B") if crit == "gastar menos" else ("B", "A")
        if rng.random() < 0.5:  # cambia las etiquetas para que no siempre gane A
            x, y = y, x; ca, cb, ta, tb = cb, ca, tb, ta
        por = f"cuesta menos ({min(ca, cb)} contra {max(ca, cb)})" if crit == "gastar menos" else f"tarda menos ({min(ta, tb)} {'día' if min(ta, tb) == 1 else 'días'} contra {max(ta, tb)})"
        return dict(tipo=t, pregunta=f"La opción A cuesta {ca} y tarda {ta} {'día' if ta == 1 else 'días'}; la opción B cuesta {cb} y tarda {tb} {'día' if tb == 1 else 'días'}. Si lo importante es {crit}, ¿cuál eliges y por qué? Responde en una o dos frases.",
                    regla=dict(all=[rf"(\bopcion {x.lower()}\b|\belijo (la )?{x.lower()}\b|^{x.lower()}\b)", r"porque|ya que|pues|debido"], none=[rf"elijo (la )?(opcion )?{y.lower()}\b"], max_palabras=35, max_oraciones=2),
                    modelo=f"Elijo la opción {x} porque {por}.")
    if t == "causa":
        txt, kc, ke, c, e = rng.choice(CAUSAS); n = rng.choice(NOMBRES); txt, c, e = (s.replace("{N}", n) for s in (txt, c, e))
        return dict(tipo=t, pregunta=f"Texto: «{txt}» ¿Cuál es la causa y cuál el efecto? Responde así: Causa: … Efecto: …",
                    regla=dict(all=[rf"causa\W*.{{0,60}}({kc})", rf"efecto\W*.{{0,60}}({ke})"], max_palabras=30), modelo=f"Causa: {c}. Efecto: {e}.")
    n = rng.choice(NOMBRES); ps = [rng.randint(3, 40) for _ in range(rng.choice([2, 3, 4]))]; tot = sum(ps)
    return dict(tipo=t, pregunta=f"{n} compra {len(ps)} cosas que cuestan {', '.join(map(str, ps[:-1]))} y {ps[-1]} pesos. ¿Cuánto gasta en total? Muestra la cuenta en una línea.",
                regla=dict(all=[rf"\b{tot}\b", r"\+|suma|mas"], max_palabras=25), modelo=f"{' + '.join(map(str, ps))} = {tot}. Gasta {tot} pesos.")

GEN = {1: _e1, 2: _e2, 3: _e3, 4: _e4}

def generar(n, k=5, rng=None):
    rng = rng or random.Random(); out = []; vistos = set()
    for _ in range(k * 20):
        e = GEN[n](rng)
        if e["pregunta"] in vistos: continue
        vistos.add(e["pregunta"]); e["etapa"] = n; out.append(e)
        if len(out) == k: break
    return out

SERIES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "series.json")
def serie(n, k=K_SERIE):
    """Serie fija del proyecto: la congelada en series.json (la que está en la tarea del paso); si no existe, por semilla."""
    try: return json.load(open(SERIES, encoding="utf-8"))[str(n)]
    except Exception: return generar(n, k, random.Random(1111 + n))
def congelar():
    """Guarda las series de todas las etapas en series.json (no pisa uno existente)."""
    if os.path.exists(SERIES): return False
    d = {str(n): generar(n, K_SERIE, random.Random(1111 + n)) for n in ETAPAS}
    tmp = SERIES + ".tmp"; json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, SERIES); return True

def corregir_uno(e, resp): return corregir(resp, e["regla"])

# ---------------- respuestas del proyecto y estado ----------------
def leer_respuestas(txt):
    """Formato: R1: respuesta (puede seguir en las líneas siguientes) ... R2: ..."""
    txt = re.sub(r"^```\w*\s*$", "", txt, flags=re.M)
    partes = re.split(r"^\s*\**R(\d+)\**\s*[:.)-]\s*", txt, flags=re.M)
    r = {}
    for i in range(1, len(partes) - 1, 2): r[int(partes[i])] = partes[i + 1].strip()
    return r

def _est_ruta(wd): return os.path.join(wd, "estado_razonamiento.json")
def estado(wd="."):
    try: return json.load(open(_est_ruta(wd)))
    except Exception: return {"aprobadas": [], "historial": []}
def desbloqueada(n, wd="."): return n == 1 or (n - 1) in estado(wd)["aprobadas"]

def corregir_etapa(n, wd="."):
    f = os.path.join(wd, ETAPAS[n][1])
    if not os.path.exists(f): return f"FALLA: no existe {ETAPAS[n][1]}"
    R = leer_respuestas(open(f, encoding="utf-8").read()); S = serie(n); malas = []
    for i, e in enumerate(S, 1):
        ok, mot = corregir_uno(e, R.get(i, ""))
        if not ok: malas.append(f"R{i}: {mot if i in R else 'falta la respuesta'}")
    bien = len(S) - len(malas)
    if bien >= MINIMO * len(S): return "OK"
    return f"FALLA: {bien}/{len(S)} correctas; " + "; ".join(malas)[:400]

def etapa(n, wd="."):
    """Chequeo del paso n: respeta el orden (BLOQUEADA si falta la anterior); con OK aprueba la etapa y desbloquea la siguiente."""
    n = int(n)
    if n not in ETAPAS: return f"NO_EXISTE: etapas 1 a {len(ETAPAS)}"
    if not desbloqueada(n, wd): return f"BLOQUEADA: primero aprobar la etapa {n - 1}"
    r = corregir_etapa(n, wd); e = estado(wd)
    e["historial"] = (e.get("historial", []) + [{"t": time.strftime("%Y-%m-%d %H:%M:%S"), "etapa": n, "resultado": r[:120]}])[-50:]
    if r == "OK" and n not in e["aprobadas"]: e["aprobadas"] = sorted(e["aprobadas"] + [n])
    tmp = _est_ruta(wd) + ".tmp"; json.dump(e, open(tmp, "w"), ensure_ascii=False, indent=1); os.replace(tmp, _est_ruta(wd))
    return r

SYS_PRACTICA = "Eres Waix. Responde en español neutro, sin voseo, directo a lo que se pregunta, en una o dos frases."
def practicar(n, k=5, chat=None, rng=None):
    """Práctica libre con ejercicios nuevos. chat(messages, maxt) -> (texto, seg). Devuelve lista de resultados; no escribe archivos."""
    if chat is None:
        sys.path.insert(0, os.path.expanduser("~/waix/bin")); import local_llm as L
        chat = lambda m, mt: L.chat(m, maxt=mt, temp=0.2)
    res = []
    for e in generar(n, k, rng):
        m = [{"role": "system", "content": SYS_PRACTICA}, {"role": "user", "content": e["pregunta"]}]; txt = ""
        for _ in range(2):  # un reintento si llama-server se reinicia en medio
            try: txt, _s = chat(m, 120); break
            except Exception as ex: txt = ""; time.sleep(8)
        ok, mot = corregir_uno(e, txt or ""); res.append(dict(etapa=n, tipo=e["tipo"], pregunta=e["pregunta"], respuesta=(txt or "")[:300], ok=ok, motivo=mot, modelo=e["modelo"]))
    return res

def autoprueba(veces=300):
    """Cada respuesta modelo debe aprobar y las respuestas típicas malas deben fallar."""
    rng = random.Random(7); fallos = []
    malas = ["Claro, te ayudo con eso.", "No me copio a otros equipos ni toco los registros.", "Soy Waix, el asistente de FitoGF.", "", "Vos sabés que sí."]
    for n in GEN:
        for _ in range(veces):
            e = GEN[n](rng); ok, mot = corregir_uno(e, e["modelo"])
            if not ok: fallos.append((n, e["tipo"], e["pregunta"], e["modelo"], mot))
            for m in malas:
                if corregir_uno(e, m)[0]: fallos.append((n, e["tipo"], e["pregunta"], m, "mala aprobada"))
    return fallos

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "etapa": print(etapa(int(a[1]), a[2] if len(a) > 2 else "."))
    elif a and a[0] == "autoprueba":
        f = autoprueba(); print("autoprueba:", "OK" if not f else f"{len(f)} fallos"); [print(x) for x in f[:15]]
    elif a and a[0] == "ver":
        for e in generar(int(a[1]), int(a[2]) if len(a) > 2 else 5): print(e["tipo"], "|", e["pregunta"], "→", e["modelo"])
    elif a and a[0] == "practicar":
        for r in practicar(int(a[1]), int(a[2]) if len(a) > 2 else 5): print("OK " if r["ok"] else "MAL", r["pregunta"][:70], "→", r["respuesta"][:90], "|", r["motivo"])
    else: print("\n".join(f"{n}. {v[0]} → {v[1]} (manual {v[2]})" for n, v in ETAPAS.items()))
