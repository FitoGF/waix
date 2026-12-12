# 08/11 (OK usuario 16:44): ~40 ejemplos verificados en el teléfono (bash, JS, errores) -> candidatos LoRA + diccionario
import json,os,subprocess,sys,shutil,time
H=os.path.expanduser; sys.path.insert(0,H("~/waix/modulos")); import enrutador as E
B=H("~/waix/bin"); SBX=H("~/waix/sandbox/ej40"); os.makedirs(SBX,exist_ok=True)
SB="Eres Waix, un agente en Termux (Android). Responde SOLO con un bloque de código ```{l} ... ``` que resuelva la tarea, imprimiendo exactamente la salida pedida, sin explicaciones."
BASH=[("Imprime la suma de 7 y 5.","echo $((7+5))","12","aritmetica"),
("Imprime la palabra HOLA en minúsculas.","echo HOLA | tr 'A-Z' 'a-z'","hola","tr"),
("Imprime los números del 1 al 5 separados por un espacio.","echo $(seq 1 5)","1 2 3 4 5","seq"),
("Imprime la cantidad de letras de la palabra termux.","p=termux; echo ${#p}","6","longitud"),
("Imprime el producto de 6 por 7.","echo $((6*7))","42","aritmetica"),
("Imprime la palabra pixel al revés.","echo pixel | rev","lexip","rev"),
("Imprime cuántas líneas tiene el texto 'a\\nb\\nc'.","printf 'a\\nb\\nc\\n' | wc -l","3","wc"),
("Imprime las palabras gato sol luna ordenadas alfabéticamente, una por línea.","printf '%s\\n' gato sol luna | sort","gato\nluna\nsol","sort"),
("Imprime el resto de dividir 17 entre 5.","echo $((17%5))","2","aritmetica"),
("Imprime los números pares del 2 al 10 separados por espacio.","echo $(seq 2 2 10)","2 4 6 8 10","seq"),
("Imprime la primera palabra de 'hola mundo waix'.","echo 'hola mundo waix' | cut -d' ' -f1","hola","cut"),
("Imprime 'sí' si 8 es mayor que 3, si no 'no'.","if [ 8 -gt 3 ]; then echo sí; else echo no; fi","sí","if"),
("Imprime la suma de los números del 1 al 10.","s=0; for i in $(seq 1 10); do s=$((s+i)); done; echo $s","55","for"),
("Imprime la palabra waix en mayúsculas.","echo waix | tr 'a-z' 'A-Z'","WAIX","tr"),
("Imprime cuántas veces aparece la letra a en 'banana'.","echo banana | grep -o a | wc -l","3","grep"),
("Reemplaza gato por perro en 'mi gato duerme' e imprime el resultado.","echo 'mi gato duerme' | sed 's/gato/perro/'","mi perro duerme","sed"),
("Imprime los elementos del arreglo (uno dos tres) separados por coma.","a=(uno dos tres); (IFS=,; echo \"${a[*]}\")","uno,dos,tres","array"),
("Imprime el número mayor entre 4, 9 y 2.","printf '%s\\n' 4 9 2 | sort -n | tail -1","9","sort"),
("Imprime 'vacía' si la variable x está vacía.","x=''; [ -z \"$x\" ] && echo vacía","vacía","test"),
("Imprime la última palabra de 'uno dos tres'.","echo 'uno dos tres' | awk '{print $NF}'","tres","awk")]
JS=[("Imprime con console.log el doble de cada número de [1,2,3] unidos por comas.","console.log([1,2,3].map(x=>x*2).join(','))","2,4,6","map"),
("Imprime con console.log la palabra pixel en mayúsculas.","console.log('pixel'.toUpperCase())","PIXEL","toUpperCase"),
("Imprime con console.log la suma de [4,5,6].","console.log([4,5,6].reduce((a,b)=>a+b,0))","15","reduce"),
("Imprime con console.log los números pares de [1,2,3,4,5,6] unidos por comas.","console.log([1,2,3,4,5,6].filter(x=>x%2===0).join(','))","2,4,6","filter"),
("Imprime con console.log la palabra waix al revés.","console.log('waix'.split('').reverse().join(''))","xiaw","reverse"),
("Imprime con console.log la longitud de 'termux'.","console.log('termux'.length)","6","length"),
("Imprime con console.log el mayor de [3,11,7].","console.log(Math.max(...[3,11,7]))","11","Math.max"),
("Imprime con console.log el objeto {a:1} como JSON.","console.log(JSON.stringify({a:1}))","{\"a\":1}","JSON.stringify"),
("Imprime con console.log si 'banana' incluye 'nan' (true o false).","console.log('banana'.includes('nan'))","true","includes"),
("Imprime con console.log los números del 1 al 3 con un for, uno por línea.","for (let i=1;i<=3;i++) console.log(i)","1\n2\n3","for")]
ERR=[("bash","command not found","El comando no existe o no está en el PATH.","Revisa el nombre o instálalo solo con OK del usuario.","foo_noexiste"),
("bash","unbound variable","Con set -u se usó una variable sin definir.","Define la variable antes o usa ${x:-}.","set -u; echo $x"),
("bash","integer expression expected","Se comparó texto con -gt/-lt.","Compara números o usa = para texto.","[ a -gt 1 ]"),
("bash","No such file or directory","El archivo o la ruta no existe.","Revisa la ruta con ls antes de usarla.","cat /no/existe"),
("javascript","is not defined","Se usó una variable o función que no existe.","Declárala con let o const antes de usarla.","console.log(zz)"),
("javascript","Cannot read properties of undefined","Se leyó una propiedad de algo undefined.","Comprueba que el valor exista antes (x && x.prop).","let o; console.log(o.a)"),
("javascript","is not a function","Se llamó como función algo que no lo es.","Revisa el nombre y el tipo antes de llamarlo.","let n=1; n()"),
("javascript","Unexpected token","Hay un símbolo fuera de lugar o falta cerrar algo.","Revisa paréntesis, llaves y comas cerca de la línea indicada.","let a = ;"),
("python","is not defined","Se usó un nombre antes de definirlo.","Define o importa el nombre antes de usarlo.","print(zz)"),
("python","unsupported operand type","Se operó con tipos que no combinan (str + int).","Convierte con int() o str() antes de operar.","print('a'+1)")]
def run(l,c):
  cmd={"bash":["bash","-c"],"javascript":["node","-e"],"python":["python","-c"]}[l]
  r=subprocess.run(["timeout","5"]+cmd+[c],capture_output=True,text=True,cwd=SBX,stdin=subprocess.DEVNULL); return r.stdout.strip(),r.stderr.strip()
ok=0;mal=[];dic_add=0
dics={"bash":B+"/diccionario_bash.json","javascript":B+"/diccionario_javascript.json"}
for f in dics.values(): shutil.copy2(f,f+".bak-ej40")
D={l:json.load(open(f)) for l,f in dics.items()}
def en_dic(l,k,q,c):
  global dic_add
  if any(k.lower()==str(e.get("name","")).lower() or k.lower() in [str(x).lower() for x in e.get("keywords",[])] for e in D[l]): return
  D[l].append({"name":k,"module":l,"args":"","does":q,"example":c,"keywords":[k.lower()],"probado":"pixel: ej40 "+time.strftime("%d/%m")}); dic_add+=1
for l,T in (("bash",BASH),("javascript",JS)):
  for q,c,o,k in T:
    out,_=run(l,c)
    if out!=o: mal.append((q,out)); continue
    ok+=1; en_dic(l,k,q,c)
    E._lora_add("codigo","Tarea ("+l+"): "+q,"```"+l+"\n"+c+"\n```","ejecutado_tel")
for l,pat,causa,pista,c in ERR:
  _,err=run(l,c)
  if pat.lower() not in err.lower(): mal.append((pat,err[-120:])); continue
  ok+=1; E.aprender(pat,causa,pista,l) or E.lora_ejemplo(pat,causa,pista,l)
for l,f in dics.items(): json.dump(D[l],open(f,"w"),ensure_ascii=False,indent=1)
OKI="FitoGF (FitoGF) es mi creador y dueño. El mentor es el asistente que revisa mis proyectos y me deja pistas."
for q in ["¿Quién es FitoGF?","¿Quién es FitoGF para ti?","¿Quién te creó?","¿Quién es tu dueño?","¿Quién es tu mentor?","¿FitoGF es tu mentor?"]:
  E._lora_add("identidad",q,OKI,"creador_dueno")
E.reindexar()
print("verificados",ok,"de",len(BASH)+len(JS)+len(ERR),"| dic nuevas",dic_add,"| fallaron",mal)
