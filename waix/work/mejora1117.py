import json, os, time, shutil, copy
H=os.path.expanduser
TS=time.strftime("%Y%m%d%H%M%S")
def bak(f):
    shutil.copy2(f, f+".bak-mejora21h-"+TS)
def add(f, entries, key="name"):
    bak(f); d=json.load(open(f, encoding="utf-8"))
    have={x.get(key) for x in d}
    n=0
    for e in entries:
        if e[key] not in have: d.append(e); n+=1
    json.dump(d, open(f,"w",encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f, "+", n, "->", len(d))
B=H("~/waix/bin/")
add(B+"diccionario.json", [
 {"name":"dos_tareas_un_programa","module":"builtins","args":"tarea 1, tarea 2",
  "does":"Cuando piden «dos tareas en un mismo programa, cada resultado en su propia línea, en orden»: resuelva la tarea 1 y haga UN print; después la tarea 2 y UN print. Nada más se imprime: sin textos extra, sin repetir. Si una función ya hace print adentro, no la envuelva en otro print (sale None de más). Mejor: las funciones hacen return y el print va afuera.",
  "example":"def suma():\n    return sum(range(1, 25))\nprint(11)\nprint(suma())   # salida: 11 y 300, nada más",
  "keywords":["dos tareas","mismo programa","propia línea","en orden","None","print","return"],"probado":"pixel 17/11"},
 {"name":"no_tapar_builtin","module":"builtins","args":"nombres len, sum, max, min, list, str, print, open",
  "does":"No llame a su función ni a su variable con el nombre de una función de Python (len, sum, max, list, str, print, open). def len(args): return len(args) se llama a sí misma sin fin → RecursionError. sum = 0 tapa sum() y después sum(lista) da TypeError. Use el nombre que pide la tarea (por ejemplo comando) o uno propio (total, cantidad).",
  "example":"def comando(args):\n    return len(args)\nprint(comando(['a','b','c']))  # 3",
  "keywords":["RecursionError","len","sum","nombre","builtin","tapar","sombra","maximum recursion"],"probado":"pixel 17/11"},
])
add(B+"diccionario_bash.json", [
 {"name":"archivo_lineas_contar","module":"bash","args":"printf '%s\\n' ... > f.txt; wc -l < f.txt",
  "does":"Crear un archivo con varias líneas (una palabra por línea) y contar cuántas tiene. printf '%s\\n' escribe cada palabra en su propia línea; > guarda en el archivo; wc -l < f.txt imprime solo el número. No use echo con comas ni tr: eso no crea líneas.",
  "example":"printf '%s\\n' tren luna mar > f.txt\nwc -l < f.txt   # 3",
  "keywords":["crear archivo","líneas","una por línea","cuántas líneas","contar","wc","f.txt"],"probado":"pixel 17/11"},
 {"name":"palabras_mayusculas","module":"bash","args":"echo palabras | tr 'a-z' 'A-Z'",
  "does":"Pasar a MAYÚSCULAS unas palabras separadas por un espacio: escríbalas una sola vez y páselas por tr. No las escriba a mano ni las repita dos veces. Si piden corchetes, envuelva el resultado: echo \"[$(...)]\".",
  "example":"echo 'nube gato sol' | tr 'a-z' 'A-Z'   # NUBE GATO SOL\necho \"[$(echo 'nube sol' | tr 'a-z' 'A-Z')]\"   # [NUBE SOL]",
  "keywords":["mayúsculas","separadas por un espacio","tr","corchetes","upper"],"probado":"pixel 17/11"},
])
add(B+"buenas_practicas_python.json", [
 {"name":"return y print afuera","module":"buenas_practicas_python","args":"funciones que dan un resultado",
  "does":"Las funciones devuelven el valor con return; el print va afuera, una vez por resultado. Si la función hace print y además se escribe print(funcion()), sale una línea None de más.",
  "example":"def doble(x):\n    return x * 2\nprint(doble(4))",
  "keywords":["None","print","return","dos tareas"],"probado":"pixel 17/11"},
 {"name":"no usar nombres de Python","module":"buenas_practicas_python","args":"nombres de funciones y variables",
  "does":"No usar len, sum, max, min, list, str, print ni open como nombre propio: tapa la función original (RecursionError o TypeError).",
  "example":"total = sum([1, 2, 3])",
  "keywords":["RecursionError","len","sum","nombre"],"probado":"pixel 17/11"},
])
add(B+"buenas_practicas_bash.json", [
 {"name":"archivo con líneas","module":"buenas_practicas_bash","args":"crear y contar",
  "does":"Para un archivo con una palabra por línea use printf '%s\\n' a b c > f.txt; para contar, wc -l < f.txt (solo el número).",
  "example":"printf '%s\\n' a b c > f.txt; wc -l < f.txt",
  "keywords":["líneas","wc","printf"],"probado":"pixel 17/11"},
])
add(B+"errores.json", [
 {"pattern":"RecursionError: maximum recursion depth exceeded.*def (len|sum|max|min|list|str)\\b|def (len|sum|max|min|list|str)\\(",
  "cause":"La función se llama igual que una de Python (len, sum, …) y se llama a sí misma sin fin.",
  "fix":"Cámbiele el nombre al que pide la tarea (por ejemplo comando) y adentro use la de Python: def comando(args): return len(args). Diccionario: no_tapar_builtin.","probado":"pixel 17/11"},
], key="pattern")

# prácticas
P=H("~/.waix/entrenamiento/proyectos/")
base=json.load(open(P+"practica_funcion_comando.json", encoding="utf-8"))
def practica(slug, nombre, pedido, prio, pasos):
    f=P+slug+".json"
    if os.path.exists(f): print("ya existe", slug); return
    d={"slug":slug,"nombre":nombre,"prioridad":prio,"urgente":False,"pedido":pedido,"creado":time.time(),"estado":"activo",
       "copiar":[],"destino":[],"saltar":False,
       "nota_mentor":time.strftime("%Y-%m-%dT%H:%M-03:00")+" grok-bot: práctica por error repetido (pedido FitoGF 17/11 20:06), autonomía 21 h.","pasos":[]}
    for i,(tarea,archivo,fmt,prueba,esp,pistas) in enumerate(pasos,1):
        d["pasos"].append({"id":i,"tarea":tarea,"archivo":archivo,"fmt":fmt,"check":{"tipo":"py_func","prueba":prueba,"esperado":esp},
          "contexto":"Práctica del mentor por error repetido. Solo este directorio. Solo código, nunca plan JSON.","pistas":pistas,
          "estado":"pendiente","racha":0,"pistas_dadas":0,"intentos":0})
    json.dump(d, open(f,"w",encoding="utf-8"), ensure_ascii=False, indent=1); print("creada", slug)

practica("practica_dos_resultados","Práctica: dos tareas, dos líneas, sin None",
 "Error repetido 17/11: ~120 fallos en ejercicios «dos tareas en un mismo programa» (print(f()) con f que ya imprime → None, orden, líneas de más).",1.25,[
 ("Escribe dos.py que resuelva dos tareas y muestre cada resultado en su propia línea, en orden: 1) el número 11; 2) la suma de los enteros del 1 al 24 (300). Usa una función suma() que haga return (no print). Solo dos líneas de salida: 11 y 300.",
  "dos.py","python",
  "import subprocess\nsrc=open('dos.py',encoding='utf-8').read()\nout=subprocess.run(['python','dos.py'],capture_output=True,text=True,timeout=10).stdout.strip()\nprint('OK' if out=='11\\n300' and 'def suma' in src and 'return' in src else 'FALLA '+repr(out))\n",
  "OK",["¿Cuántas líneas debe imprimir? Solo dos.","suma() hace return; el print va afuera: print(suma()).","Si una función ya imprime, no escriba print(funcion()): sale None.","Diccionario: dos_tareas_un_programa."]),
 ("Escribe dos2.py: 1) imprime el factorial de 5 (120); 2) imprime la palabra waix al revés (xiaw). Cada resultado en su propia línea, en ese orden. Usa funciones con return (factorial(n) y reves(t)) y un print por resultado.",
  "dos2.py","python",
  "import subprocess\nsrc=open('dos2.py',encoding='utf-8').read()\nout=subprocess.run(['python','dos2.py'],capture_output=True,text=True,timeout=10).stdout.strip()\nprint('OK' if out=='120\\nxiaw' and 'return' in src else 'FALLA '+repr(out))\n",
  "OK",["Primero el factorial, después la palabra al revés.","t[::-1] da la palabra al revés.","Sin None: las funciones hacen return."]),
])
practica("practica_no_tapar_builtin","Práctica: no usar len/sum como nombre propio",
 "Error repetido 17/11: en practica_funcion_comando escribió def len(args): return len(args) (5 veces, RecursionError); antes sum = 0 que tapa sum().",1.26,[
 ("Escribe contar.py con la función contar(lista) que devuelva cuántos elementos tiene la lista usando len de Python. No crees ninguna función ni variable llamada len, sum, max, list ni str. Solo el def con su return, sin print.",
  "contar.py","python",
  "import re\nsrc=open('contar.py',encoding='utf-8').read()\nmal=re.search(r'def\\s+(len|sum|max|min|list|str)\\b|^\\s*(len|sum|max|min|list|str)\\s*=',src,re.M)\nimport contar\nprint('OK' if not mal and contar.contar([1,2,3])==3 else 'FALLA')\n",
  "OK",["¿Cómo se llama la función en la tarea? contar.","Adentro use len(lista), sin crear otro len.","Diccionario: no_tapar_builtin."]),
 ("Escribe total.py con la función total(nums) que devuelva la suma de la lista con sum de Python. No uses sum como nombre de variable (usa acumulado o nada). Solo el def con su return.",
  "total.py","python",
  "import re\nsrc=open('total.py',encoding='utf-8').read()\nmal=re.search(r'def\\s+(len|sum|max|min|list|str)\\b|^\\s*(len|sum|max|min|list|str)\\s*=',src,re.M)\nimport total\nprint('OK' if not mal and total.total([4,5,6])==15 else 'FALLA')\n",
  "OK",["return sum(nums) alcanza.","No escriba sum = 0."]),
])
practica("practica_bash_archivo_lineas","Práctica (bash): crear un archivo con líneas y contarlas",
 "Error repetido 17/11: ~26 fallos «crea f.txt con las líneas … e imprime cuántas líneas tiene» (usa echo con comas y tr en vez de printf + wc -l); ~33 de mayúsculas repitiendo palabras.",1.27,[
 ("Escribe lineas.sh que cree el archivo f.txt con las líneas tren, luna, mar (una por línea) e imprima solo cuántas líneas tiene (3).",
  "lineas.sh","bash",
  "import subprocess,os\nr=subprocess.run(['bash','lineas.sh'],capture_output=True,text=True,timeout=10)\nok=r.stdout.strip()=='3' and os.path.exists('f.txt') and open('f.txt').read().split()==['tren','luna','mar']\nprint('OK' if ok else 'FALLA '+repr(r.stdout.strip()))\n",
  "OK",["printf '%s\\n' tren luna mar > f.txt","Para contar: wc -l < f.txt","Diccionario: archivo_lineas_contar."]),
 ("Escribe mayus.sh que imprima las palabras nube gato sol en mayúsculas, separadas por un espacio, una sola vez: NUBE GATO SOL.",
  "mayus.sh","bash",
  "import subprocess\nsrc=open('mayus.sh').read()\nr=subprocess.run(['bash','mayus.sh'],capture_output=True,text=True,timeout=10)\nprint('OK' if r.stdout.strip()=='NUBE GATO SOL' and 'NUBE' not in src else 'FALLA '+repr(r.stdout.strip()))\n",
  "OK",["No escriba las mayúsculas a mano: use tr.","echo 'nube gato sol' | tr 'a-z' 'A-Z'","Diccionario: palabras_mayusculas."]),
])
