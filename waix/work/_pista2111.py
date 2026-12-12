import sys, os, json, shutil, time
sys.path.insert(0, os.path.expanduser("~/waix/bin"))
import consulta
print(consulta.agregar_error({"pattern": r"UnboundLocalError: cannot access local variable|local variable '\w+' referenced before assignment",
  "cause": "Inside the function you assign that name later, so Python treats it as local and it is read before it gets a value.",
  "fix": "Do not reassign a parameter; use another name or give it a value before the first use."}))
print(consulta.agregar_error({"pattern": r"positional argument follows keyword argument",
  "cause": "In a call, a plain value was written after a name=value argument.",
  "fix": "Put plain values first, in def order; name=value arguments go last, e.g. f(a, b, f=70)."}))
for e in ["UnboundLocalError: cannot access local variable 'claves' where it is not associated with a value",
          "SyntaxError: positional argument follows keyword argument",
          "AttributeError: module 'waix_b7_animacion' has no attribute 'interpolar'"]:
    print(consulta.error_pista(e))
pista = ("Paso 7 (pedidos 20:19 y 20:30). Tres errores, los tres en tu diccionario (consulta.error_pista). "
 "1) «has no attribute 'interpolar'» (escalón 1): la prueba busca una función llamada EXACTAMENTE interpolar; tu b7 define b1_cubo, que es de la etapa 1. "
 "Empieza solo con def interpolar(claves, t) y def suavizar(x), sin main. "
 "2) «UnboundLocalError 'claves'» (escalón 1): dentro de la función no vuelvas a asignar claves; usa el parámetro como llega. "
 "3) «positional argument follows keyword argument» (escalón 1): en una llamada, los nombre=valor van al final.")
print(len(pista))
PM = os.path.expanduser("~/.waix/entrenamiento/para_mentor.md"); PI = os.path.expanduser("~/.waix/entrenamiento/pide_mentor.jsonl")
for f in (PM, PI): shutil.copy2(f, f + ".bak-2111")
open(PM, "a", encoding="utf-8").write("\n## pista bases_3d paso 7\n" + pista + "\n")
t = time.strftime("%Y-%m-%dT%H:%M")
open(PI, "a", encoding="utf-8").write(json.dumps({"hora": t + ":00", "de": "mentor", "tipo": "respuesta", "t": t + "-03:00", "id": "bases_3d_7",
  "pedido": "2026-11-11T20:19:36/20:30:15", "escalon": {"no attribute interpolar": 1, "UnboundLocalError claves": 1, "positional follows keyword": 1}, "pista": pista}, ensure_ascii=False) + "\n")
print("ok")
