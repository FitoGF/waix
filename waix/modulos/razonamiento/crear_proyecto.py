# Crea el proyecto «razonamiento» en la cola de Waix (11/11/2026, pedido del usuario 08:26). No pisa uno existente.
import json, os, sys, time
H = os.path.expanduser; DIR = os.path.dirname(os.path.abspath(__file__)); PD = H("~/.waix/entrenamiento/proyectos"); F = os.path.join(PD, "razonamiento.json")
sys.path.insert(0, DIR)
import ejercicios as X
CHK = "import sys,os;sys.path.insert(0,os.path.expanduser('~/waix/modulos/razonamiento'));import ejercicios as X;print(X.etapa(%d,'.'))"
PISTAS = {1: ["Responde SOLO lo que se pregunta, en 1 o 2 frases; nada de normas ni de quién eres.", "Empieza la respuesta con las palabras de la pregunta: «Un termómetro es…», «El mayor es…».", "Formato: una línea por respuesta, R1: … R2: …"],
          2: ["Artículo, sustantivo y adjetivo en el mismo género y número: «Las casas son rojas».", "Pasado: -ó / -aron (ar), -ió / -ieron (er, ir). Futuro: infinitivo + á / án.", "Si la pregunta dice «¿Qué hacen los niños?», empieza con «Los niños» y el verbo en plural."],
          3: ["Empieza con Sí, No, Verdadero o Falso y explica en una frase.", "Si P entonces Q: que Q pase NO asegura P (pudo ser otra causa).", "Calcula antes de decir verdadero o falso."],
          4: ["Pasos: líneas «1. …», «2. …» debajo de R1:, entre 3 y 6.", "Al comparar, elige según el criterio pedido y da los números.", "Causa y efecto con el formato «Causa: … Efecto: …»."]}
def manual(n): return open(os.path.join(DIR, X.ETAPAS[n][2]), encoding="utf-8").read()
def tarea(n):
    qs = "\n".join(f"R{i}: {e['pregunta']}" for i, e in enumerate(X.serie(n), 1))
    return (f"[Etapa {n}] {X.ETAPAS[n][0]}. Escribe {X.ETAPAS[n][1]} con UNA respuesta por pregunta, cada una empezando con su etiqueta "
            f"(R1:, R2:, …), en español neutro y sin voseo, directa y breve (1 o 2 frases; en pasos, líneas numeradas debajo de la etiqueta). Preguntas:\n{qs}\n"
            f"Ejemplo de formato (con otras preguntas):\nR1: Un reloj es un instrumento que mide el tiempo.\nR2: El menor es 4.")
def proyecto():
    pasos = [dict(id=n, etapa=n, titulo=f"Etapa {n}: {X.ETAPAS[n][0]}", tarea=tarea(n), archivo=X.ETAPAS[n][1], fmt="markdown",
                  check=dict(tipo="py_func", prueba=CHK % n, esperado="OK"), contexto=f"Manual de la etapa {n}:\n" + manual(n)[:1100],
                  pistas=PISTAS[n], estado="pendiente", racha=0, pistas_dadas=0, intentos=0) for n in X.ETAPAS]
    return dict(slug="razonamiento", nombre="Razonamiento: interiorización, concordancia, lógica y analítica", prioridad=2, urgente=False,
                pedido="Pedido del usuario 11/11 08:26: «Continúa diciendo frases sin mucho sentido, necesita aprender sobre lógica, interiorización, concordancia y analítica». Una etapa por paso, en orden, con manual y corrector offline.",
                creado=time.time(), estado="activo", etapa_activa=1, copiar=[], destino=[], saltar=False,
                plan="~/waix/modulos/razonamiento/plan.md", dir="~/waix/work/proyecto_razonamiento", chat_claves=["razonamiento", "lógica", "concordancia", "interiorización", "analítica"], pasos=pasos)
if __name__ == "__main__":
    if os.path.exists(F): print("ya existe", F); raise SystemExit(0)
    X.congelar(); pr = proyecto(); os.makedirs(H(pr["dir"]), exist_ok=True)
    tmp = F + ".tmp-razon"; json.dump(pr, open(tmp, "w"), ensure_ascii=False, indent=1); json.load(open(tmp)); os.replace(tmp, F)
    print("creado", F, len(pr["pasos"]), "pasos")
