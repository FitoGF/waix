import json, os, time, sys
sys.path.insert(0, os.path.expanduser("~/waix/bin"))
H = os.path.expanduser
PDIR = H("~/.waix/entrenamiento/proyectos")
T = time.time()
CTX = "Práctica del mentor (pedido de FitoGF, Consejo 16/11 21:40): aprender una de las dificultades de hoy. Trabaje solo en el directorio de este proyecto."
def P(i, tarea, archivo, fmt, chk, pistas):
    return dict(id=i, tarea=tarea, archivo=archivo, fmt=fmt, check=chk, contexto=CTX, pistas=pistas, estado="pendiente", racha=0, pistas_dadas=0, intentos=0)
def PR(slug, nombre, pedido, pasos, prio):
    return dict(slug=slug, nombre=nombre, prioridad=prio, urgente=False, pedido=pedido, creado=T, estado="activo", copiar=[], destino=[], saltar=False,
                nota_mentor="2026-11-16T21:45-03:00 grok-bot: práctica de una lección de lecciones.md (pedido de FitoGF).", pasos=pasos)
L = []
L.append(PR("practica_dos_archivos", "Práctica: si hay que cambiar dos archivos, hacer mi parte y avisar",
  "Aprender qué hacer cuando un paso pide cambiar dos archivos a la vez.", [
  P(1, "Escribe parte_a.py con una función sumar(a, b) que devuelva a + b. Solo este archivo: la otra parte (parte_b.py) la hará el mentor.", "parte_a.py", "python",
    dict(tipo="py_func", prueba="import parte_a;print(parte_a.sumar(2,3))", esperado="5"),
    ["¿Escribiste solo parte_a.py?", "def sumar(a, b): return a + b", "No toques parte_b.py: esa parte la pide el paso siguiente al mentor."]),
  P(2, "Escribe aviso_mentor.md: un aviso corto al mentor que diga que parte_a.py ya está hecho y probado, y que falta parte_b.py (que use sumar). Una línea por idea, empezando con '-'.", "aviso_mentor.md", "markdown",
    dict(tipo="regex", si=[r"parte_a\.py", r"parte_b\.py", r"(?i)falta", r"(?i)mentor", r"(?m)^\s*-\s+\S"], no=[r"\A\s*[\{\[]"]),
    ["¿El aviso dice qué hiciste y qué falta?", "Nombra los dos archivos: parte_a.py (hecho) y parte_b.py (falta).", "Ejemplo de línea: - Mentor: falta parte_b.py"])], 1.2))
L.append(PR("practica_cambiar_de_forma", "Práctica: después de 3 fallos iguales, cambiar de forma",
  "Aprender la regla: 3 fallos iguales → cambiar de forma; 10 → pedir ayuda una vez.", [
  P(1, "Escribe decidir.py con que_hago(fallos_iguales): devuelve 'repetir' si son menos de 3, 'cambiar' si son de 3 a 9, y 'pedir_ayuda' si son 10 o más.", "decidir.py", "python",
    dict(tipo="py_func", prueba="import decidir as d;print(*[d.que_hago(n) for n in (0,2,3,9,10,50)])", esperado="repetir repetir cambiar cambiar pedir_ayuda pedir_ayuda"),
    ["¿Qué devuelve con 3? ¿Y con 10?", "Usa if n < 3 ... elif n < 10 ... else ...", "El 3 ya es 'cambiar' y el 10 ya es 'pedir_ayuda'."])], 1.21))
L.append(PR("practica_empezar_con_codigo", "Práctica: entregar el programa directo, sin plan ni texto antes",
  "Aprender que la respuesta empieza con el código, sin plan y sin comillas especiales copiadas de las pistas.", [
  P(1, "Escribe saludo.py con una función saludar(nombre) que devuelva 'Hola, ' + nombre. El archivo empieza directamente con código (def), sin explicación, sin plan y sin comillas especiales como “ ” o « ».", "saludo.py", "python",
    dict(tipo="regex", compilar="py", si=[r"\A\s*(def|import|from|#)", r"def saludar\("], no=[r"[“”«»]", r"\A\s*[\{\[]", r"(?i)\A\s*(plan|paso|aquí|aqui)"]),
    ["¿La primera línea es código?", "Empieza con: def saludar(nombre):", "Usa comillas normales ' o \", nunca “ ” ni « »."])], 1.22))
L.append(PR("practica_parche_grande", "Práctica: en un archivo grande, cambiar solo lo necesario",
  "Aprender a no reescribir un archivo largo entero: cambiar solo las líneas que hacen falta (parche).", [
  P(1, "grande.py ya existe y es largo (80 funciones f0..f79, cada fN(x) devuelve x*N). Solo f40 está mal: devuelve x + 40. Arréglala para que devuelva x * 40, sin reescribir el archivo entero y sin perder ninguna otra función.", "grande.py", "python",
    dict(tipo="py_func", prueba="import grande as g;print(g.f40(2), g.f79(2), len([n for n in dir(g) if n[0]=='f' and n[1:].isdigit()]))", esperado="80 158 80"),
    ["¿Cambiaste solo f40?", "Un parche: VIEJO = la línea 'return x + 40', NUEVO = 'return x * 40'.", "Si reescribes todo, se corta y se pierden funciones."])], 1.23))
L.append(PR("practica_ultima_linea_sola", "Práctica: la última línea va sola, sin «si es el programa principal»",
  "Aprender que la prueba carga el archivo como módulo: la llamada final va sola, sin if __name__ == '__main__'.", [
  P(1, "Escribe nota.py con dos funciones: nota() que devuelva 'DO' y tocar() que imprima nota(). La última línea del archivo es tocar() sola, a nivel de módulo, sin if __name__ == '__main__'.", "nota.py", "python",
    dict(tipo="py_func", prueba="import runpy;runpy.run_path('nota.py')", esperado="DO"),
    ["¿Se imprime DO cuando el archivo se carga como módulo?", "runpy.run_path no pone __name__ == '__main__'.", "Última línea: tocar()  (sin if delante)."])], 1.24))
L.append(PR("practica_mismo_nombre", "Práctica: usar el mismo nombre en todo el archivo",
  "Aprender a no mezclar nombres parecidos (como agora y ahora) dentro del mismo archivo.", [
  P(1, "Escribe reloj.py con una variable ahora = 5 y una función doble() que devuelva ahora * 2. Usa siempre el nombre ahora (nunca agora).", "reloj.py", "python",
    dict(tipo="py_func", prueba="import reloj;s=open('reloj.py').read();print(reloj.doble(), 'agora' in s)", esperado="10 False"),
    ["¿Escribiste el nombre igual en las dos partes?", "Busca 'agora' en tu archivo: no debe aparecer.", "ahora = 5 y luego return ahora * 2."])], 1.25))
hechos = []
for pr in L:
    f = os.path.join(PDIR, pr["slug"] + ".json")
    if os.path.exists(f): hechos.append(pr["slug"] + " YA EXISTE"); continue
    wd = H("~/waix/work/proyecto_" + pr["slug"]); os.makedirs(wd, exist_ok=True)
    if pr["slug"] == "practica_parche_grande":
        src = '"""Archivo largo de práctica: 80 funciones."""\n\n' + "".join(f"def f{i}(x):\n    \"\"\"Devuelve x por {i}.\"\"\"\n    return x {'+' if i==40 else '*'} {i}\n\n\n" for i in range(80))
        open(os.path.join(wd, "grande.py"), "w").write(src)
    json.dump(pr, open(f, "w"), ensure_ascii=False, indent=1)
    open(os.path.join(wd, "STATUS"), "w").write("activo\n")
    hechos.append(pr["slug"] + " creado")
print("\n".join(hechos))
# verificación: compila regex y listar los ve
import re
for pr in L:
    for p in pr["pasos"]:
        for r in p["check"].get("si", []) + p["check"].get("no", []): re.compile(r)
import proyectos as PJ
print([ (p["slug"], p["estado"]) for p in PJ.listar() if p["slug"].startswith("practica_") ])
