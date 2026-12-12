
import json, os, sys, subprocess, tempfile, shutil
H=os.path.expanduser
P=H("~/.waix/entrenamiento/proyectos/partituras_piano.json")
if os.path.exists(P): print("YA_EXISTE"); sys.exit(0)
def chk(prueba): return {"tipo":"py_func","prueba":prueba,"esperado":"OK"}
ctx="Notación simple: nota = letra C D E F G A B, opcional # o b, y octava (C4 = do central = MIDI 60, A4 = 69). Partitura en texto: tokens separados por espacio 'nota/duración' (4 = negra, 8 = corchea, 2 = blanca, 1 = redonda); 'R/4' es silencio."
pasos=[
 ("nota_a_midi(nombre)->int: 'C4'->60, 'A4'->69, 'C#4'->61, 'Db4'->61, 'B3'->59.","notas.py",
  "from notas import nota_a_midi as f\nok=(f('C4')==60 and f('A4')==69 and f('C#4')==61 and f('Db4')==61 and f('B3')==59 and f('C5')==72)\nprint('OK' if ok else 'FALLA')\n"),
 ("midi_a_nota(n)->str con sostenidos: 60->'C4', 61->'C#4', 69->'A4', 59->'B3'. Mantén nota_a_midi.","notas.py",
  "from notas import midi_a_nota as f, nota_a_midi as g\nok=(f(60)=='C4' and f(61)=='C#4' and f(69)=='A4' and f(59)=='B3' and all(g(f(n))==n for n in range(48,84)))\nprint('OK' if ok else 'FALLA')\n"),
 ("frecuencia(midi)->float redondeada a 2 decimales: 440*2**((midi-69)/12). 69->440.0, 60->261.63.","notas.py",
  "from notas import frecuencia as f\nok=(f(69)==440.0 and f(60)==261.63 and f(81)==880.0)\nprint('OK' if ok else 'FALLA')\n"),
 ("leer_partitura(texto)->list de dicts {'nota': midi o None si es 'R', 'dur': int}. 'C4/4 R/8 A4/2' -> [{'nota':60,'dur':4},{'nota':None,'dur':8},{'nota':69,'dur':2}]. Importa nota_a_midi de notas.py.","partitura.py",
  "from partitura import leer_partitura as f\nok=(f('C4/4 R/8 A4/2')==[{'nota':60,'dur':4},{'nota':None,'dur':8},{'nota':69,'dur':2}] and f('')==[] and f('  D4/1 ')==[{'nota':62,'dur':1}])\nprint('OK' if ok else 'FALLA')\n"),
 ("escribir_partitura(lista)->str: lo inverso de leer_partitura, tokens unidos por un espacio; silencio como 'R'. Mantén leer_partitura.","partitura.py",
  "from partitura import escribir_partitura as w, leer_partitura as r\nt='C4/4 R/8 A4/2 C#5/16'\nok=(w(r(t))==t and w([])=='' and w([{'nota':60,'dur':4}])=='C4/4')\nprint('OK' if ok else 'FALLA')\n"),
 ("a_tonos(lista, bpm)->list de (frecuencia, ms): ms = int(240000/(bpm*dur)); silencio = frecuencia 0. Con bpm 60: negra (4) = 1000 ms. Mantén lo anterior.","partitura.py",
  "from partitura import a_tonos as f\nok=(f([{'nota':69,'dur':4},{'nota':None,'dur':8}],60)==[(440.0,1000),(0,500)] and f([{'nota':60,'dur':2}],120)==[(261.63,1000)])\nprint('OK' if ok else 'FALLA')\n"),
]
d={"slug":"partituras_piano","nombre":"Partituras: leer y escribir (piano)","urgente":False,
 "creado":"2026-12-05T15:25-03:00","estado":"activo","copiar":[],"destino":[],"saltar":False,"prioridad":1.6,
 "dir":"~/waix/work/proyecto_partituras_piano",
 "chat_claves":["partitura","partituras","piano","música","nota musical","nuevo proyecto"],
 "leccion":"Una partitura es una lista de notas con duración: si la sé leer y escribir como texto, el piano la puede tocar.",
 "pedido":"FitoGF 05/12 15:16-15:20: Nuevo proyecto para Waix: leer y escribir partituras de música, integrado al piano APK. Al terminar, Waix también debe poder leer partituras con el detector VR.",
 "nota_mentor":"2026-12-05T15:25-03:00 GROK: fase 1 (este proyecto): notación en texto -> MIDI/frecuencias -> tonos para el piano. Al aprobarse, GROK integra al piano APK (cargar/tocar/guardar partitura) y compila. Fase 2 (proyecto siguiente, al terminar): partitura_vr = leer partituras con la cámara del detector VR.",
 "siguiente":"partitura_vr","pausa":False,"detenido_manual":False,"pausa_hasta":0,"mentor":"grok-bot","proyecto_base":"piano_apk","pasos":[]}
for i,(t,a,p) in enumerate(pasos,1):
  d["pasos"].append({"id":i,"tarea":t,"archivo":a,"fmt":"python","check":chk(p),"contexto":ctx,"estado":"pendiente","racha":0,"pistas_dadas":0,"intentos":0})
# prueba con solucion de referencia (fuera del proyecto)
ref={"notas.py":"""
B={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
def nota_a_midi(s):
    v=B[s[0]];r=s[1:]
    if r[:1]=='#': v+=1;r=r[1:]
    elif r[:1]=='b': v-=1;r=r[1:]
    return v+12*(int(r)+1)
def midi_a_nota(n): return N[n%12]+str(n//12-1)
def frecuencia(m): return round(440*2**((m-69)/12),2)
""","partitura.py":"""
from notas import nota_a_midi, midi_a_nota, frecuencia
def leer_partitura(t):
    o=[]
    for k in t.split():
        a,b=k.split('/');o.append({'nota':None if a=='R' else nota_a_midi(a),'dur':int(b)})
    return o
def escribir_partitura(l): return ' '.join(('R' if x['nota'] is None else midi_a_nota(x['nota']))+'/'+str(x['dur']) for x in l)
def a_tonos(l,bpm): return [(0 if x['nota'] is None else frecuencia(x['nota']),int(240000/(bpm*x['dur']))) for x in l]
"""}
w=tempfile.mkdtemp()
for k,v in ref.items(): open(os.path.join(w,k),"w").write(v)
bad=0
for s in d["pasos"]:
  o=subprocess.run([sys.executable,"-c",s["check"]["prueba"]],cwd=w,capture_output=True,text=True,timeout=20).stdout.strip()
  print(s["id"],o); bad+= o!="OK"
shutil.rmtree(w)
if bad: print("NO_GUARDADO"); sys.exit(1)
os.makedirs(H(d["dir"]),exist_ok=True)
json.dump(d,open(P,"w"),ensure_ascii=False,indent=1)
sys.path.insert(0,H("~/waix/bin")); import proyectos
x=[p for p in proyectos.listar() if p.get("slug")=="partituras_piano"]
print("LISTAR", len(x), len(x[0]["pasos"]) if x else 0)
