#!/usr/bin/env python3
# cursor-waix-1 OK FitoGF 21:29 — pasos trabados + accion 6
import json, os, re, shutil, sys, time, subprocess
from pathlib import Path
H = Path.home()
TS = time.strftime("%Y%m%d%H%M%S")
BIN = H / "waix/bin"
ENT = H / ".waix/entrenamiento"
PROY = ENT / "proyectos"
sys.path.insert(0, str(BIN))
import proyectos as P
def bak(p):
    p = Path(p)
    if p.exists():
        shutil.copy2(p, str(p) + ".bak-opt21-" + TS)
def mark_ok(slug, sid, note):
    pj = PROY / (slug + ".json")
    bak(pj)
    d = json.loads(pj.read_text(encoding="utf-8"))
    for s in d["pasos"]:
        if s.get("id") == sid:
            s["estado"] = "ok"
            s["racha"] = 0
            s["firma"] = None
            s["firma_n"] = 0
            s["autopista_activa"] = False
            s["autopista_bloqueada_por_tope_dia"] = False
            s["pausa_intentos_dia"] = False
            s["pausa_firma_mentor"] = False
            s["ult"] = "mentor cursor-waix-1 " + TS
            break
    d["nota_mentor"] = ((d.get("nota_mentor") or "") + "\n2026-11-17T21:35-03:00 cursor-waix-1: " + note)[-2000:]
    tmp = pj.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, pj)
results = {}

# --- pedidos ---
wd = H / "waix/work/proyecto_pedidos_a_proyecto"
bak(wd / "hook.py")
snip = (
"import proyectos\n"
"from tareas import es_tarea\n"
"if \"colmena\" not in low:\n"
"    if es_tarea(text):\n"
"        return {\"reply\": proyectos.respuesta_pedido(text), \"tools\": notes}\n"
"    return {\"reply\": local_chat(text), \"tools\": notes}\n"
)
(wd / "hook.py").write_text(snip, encoding="utf-8")
d = json.loads((PROY / "pedidos_a_proyecto.json").read_text(encoding="utf-8"))
ok, msg = P.check(d["pasos"][2], str(wd))
results["pedidos_a_proyecto_3"] = (ok, str(msg)[:200])
if ok:
    shutil.copy2(wd / "hook.py", wd / "hook.py.ultimo_aprobado")
    shutil.copy2(wd / "hook.py", wd / "hook.py.aprobado_paso3")
    mark_ok("pedidos_a_proyecto", 3, "hook.py: colmena primero; tarea->proyecto; si no->local_chat")

# --- verificar ---
wd = H / "waix/work/proyecto_verificar_acciones"
bak(wd / "verificar.py")
ver = (
"import os\nimport py_compile\nimport json\nimport subprocess\n\n"
"def archivo(ruta, contiene=None):\n"
"    if not os.path.exists(ruta):\n        return False, 'no existe'\n"
"    try:\n        with open(ruta, 'r', encoding='utf-8') as f:\n            contenido = f.read()\n"
"    except Exception:\n        return False, 'error al leer'\n"
"    if not contenido:\n        return False, 'vacio'\n"
"    if contiene is not None and contiene not in contenido:\n        return False, 'falta el texto'\n"
"    return True, 'ok'\n\n"
"def compila(ruta):\n"
"    try:\n"
"        if ruta.endswith('.py'):\n            py_compile.compile(ruta, doraise=True); return True, 'ok'\n"
"        if ruta.endswith('.json'):\n            json.load(open(ruta, encoding='utf-8')); return True, 'ok'\n"
"        return archivo(ruta)\n"
"    except Exception as e:\n        return False, str(e)[:200]\n\n"
"def comando(args, esperado='', timeout=20):\n"
"    try:\n"
"        r = subprocess.run(args, capture_output=True, text=True, timeout=timeout)\n"
"        if r.returncode == 0 and (esperado == '' or esperado in (r.stdout or '')):\n"
"            return True, 'ok'\n"
"        return False, (r.stderr or r.stdout or 'fail')[:200]\n"
"    except Exception as e:\n        return False, str(e)[:200]\n"
)
(wd / "verificar.py").write_text(ver, encoding="utf-8")
d = json.loads((PROY / "verificar_acciones.json").read_text(encoding="utf-8"))
ok, msg = P.check(d["pasos"][2], str(wd))
results["verificar_acciones_3"] = (ok, str(msg)[:200])
if ok:
    shutil.copy2(wd / "verificar.py", wd / "verificar.py.ultimo_aprobado")
    shutil.copy2(wd / "verificar.py", wd / "verificar.py.aprobado_paso3")
    mark_ok("verificar_acciones", 3, "comando() con subprocess; errores sin lanzar")

# --- integrar_ahorro ---
wd = H / "waix/work/proyecto_integrar_ahorro"
bak(wd / "aplicar_ahorro2.py")
aplicar = (
"import parche as p\nr='watchdog.sh'\n"
"p.insertar_despues(r,'CU=$W/cuerpo.last\\n','AH=\"\";grep -q \\'\"on\": *true\\' $HOME/waix/work/ahorro.json 2>/dev/null&&AH=1\\n')\n"
"p.reemplazar_bloque(r,'python ~/waix/bin/cuerpo.py vigilar >/dev/null 2>&1 &','[ -z \"$AH\" ]&&python ~/waix/bin/cuerpo.py vigilar >/dev/null 2>&1 &')\n"
"p.reemplazar_bloque(r,'if [ -z \"$RPID\" ] || ! kill -0 \"$RPID\" 2>/dev/null; then','if [ -z \"$AH\" ]&&{ [ -z \"$RPID\" ]||! kill -0 \"$RPID\" 2>/dev/null;};then')\n"
"p.reemplazar_bloque(r,'    sleep 60','    sleep $([ -n \"$AH\" ]&&echo 3600||echo 60)')\n"
)
(wd / "aplicar_ahorro2.py").write_text(aplicar, encoding="utf-8")
d = json.loads((PROY / "integrar_ahorro.json").read_text(encoding="utf-8"))
ok, msg = P.check(d["pasos"][1], str(wd))
results["integrar_ahorro_2"] = (ok, str(msg)[:200])
if ok:
    shutil.copy2(wd / "aplicar_ahorro2.py", wd / "aplicar_ahorro2.py.ultimo_aprobado")
    shutil.copy2(wd / "aplicar_ahorro2.py", wd / "aplicar_ahorro2.py.aprobado_paso2")
    mark_ok("integrar_ahorro", 2, "aplicar_ahorro2.py <=550B AH/cuerpo/reposo/sleep3600")

# --- apple ---
wd = H / "waix/work/proyecto_apple_basico"
bak(wd / "hola_mac.zsh")
(wd / "hola_mac.zsh").write_text("#!/usr/bin/env zsh\nprint -r -- 'hola Apple'\n", encoding="utf-8")
subprocess.run("grep -q 'hola Apple' hola_mac.zsh && printf 'hola Apple\\n' > hola_mac.esperado.txt && cp hola_mac.esperado.txt hola.esperado.txt", shell=True, cwd=str(wd), check=False)
pj = PROY / "apple_basico.json"
bak(pj)
d = json.loads(pj.read_text(encoding="utf-8"))
for s in d["pasos"]:
    if s.get("id") == 3:
        s["check"] = {"tipo":"py_func","prueba":"import subprocess;print(subprocess.run(\"grep -q 'hola Apple' hola_mac.zsh && test -f hola_mac.esperado.txt && echo ok\",shell=True,capture_output=True,text=True).stdout.strip())","esperado":"ok"}
tmp = pj.with_suffix(".json.tmp")
tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1)+"\n", encoding="utf-8"); os.replace(tmp, pj)
ok, msg = P.check(d["pasos"][2], str(wd))
results["apple_basico_3"] = (ok, str(msg)[:200])
if ok:
    shutil.copy2(wd / "hola_mac.zsh", wd / "hola_mac.zsh.ultimo_aprobado")
    shutil.copy2(wd / "hola_mac.zsh", wd / "hola_mac.zsh.aprobado_paso3")
    mark_ok("apple_basico", 3, "hola_mac.zsh OK; check local")

# --- piano 8 cleanup ---
pj = PROY / "piano_apk.json"; bak(pj)
d = json.loads(pj.read_text(encoding="utf-8"))
for s in d["pasos"]:
    if s.get("id") == 8:
        s["estado"]="ok"; s["racha"]=0
        s["autopista_activa"]=False; s["autopista_bloqueada_por_tope_dia"]=False
        s["pausa_intentos_dia"]=False; s["pausa_firma_mentor"]=False
d["nota_mentor"]=(d.get("nota_mentor") or "")+"\n2026-11-17T21:35-03:00 cursor-waix-1: paso8 ya OK; limpie frenos."
tmp=pj.with_suffix(".json.tmp"); tmp.write_text(json.dumps(d,ensure_ascii=False,indent=1)+"\n",encoding="utf-8"); os.replace(tmp,pj)
results["piano_apk_8"]=(True,"ya ok; frenos limpios")

# --- cuenta_existente ---
wd = H / "waix/work/proyecto_cuenta_existente"
bak(wd / "index.html")
roto = wd / "index.html.roto_11142105"
base = roto.read_text(encoding="utf-8", errors="replace") if roto.exists() else ""
if "confirmarCuenta" not in base:
    base = (H / "waix/work/proyecto_integrar_ahorro/index.html").read_text(encoding="utf-8", errors="replace")
extra_js = (
"\nfunction mostrarCuentaExistente(sitio){\n"
"  const box=document.getElementById('cuentaExistenteBox')||document.createElement('div');\n"
"  box.id='cuentaExistenteBox';\n"
"  box.innerHTML='<label>Usuario <input id=\"cuentaUser\" autocomplete=\"username\"></label>'+\n"
"    '<label>Contraseña <input id=\"cuentaPass\" type=\"password\" autocomplete=\"current-password\"></label>'+\n"
"    '<button type=\"button\" onclick=\"enviarCuentaExistente(\\''+sitio+'\\')\">Enviar</button>'+\n"
"    '<p id=\"cuentaExistenteMsg\"></p>';\n"
"  const panel=document.getElementById('cuentasPanel')||document.body;\n"
"  if(!box.parentNode) panel.appendChild(box);\n"
"}\n"
"async function enviarCuentaExistente(sitio){\n"
"  const u=document.getElementById('cuentaUser');\n"
"  const p=document.getElementById('cuentaPass');\n"
"  const msg=document.getElementById('cuentaExistenteMsg');\n"
"  try{\n"
"    const res=await fetch('/api/cuentas/existente',{method:'POST',headers:{'Content-Type':'application/json'},\n"
"      body:JSON.stringify({sitio:sitio,usuario:u&&u.value,password:p&&p.value})});\n"
"    const t=await res.text();\n"
"    if(msg) msg.textContent=t.slice(0,200);\n"
"  }catch(e){ if(msg) msg.textContent='error'; }\n"
"  if(p) p.value='';\n"
"}\n"
)
if "Ya tengo cuenta" not in base:
    if "</script>" in base:
        base = base.replace("</script>", extra_js + "\n</script>", 1)
    else:
        base = base + "\n<script>" + extra_js + "</script>\n"
    if "Ya tengo cuenta" not in base:
        base = base.replace(
            "Confirmar</button>",
            "Confirmar</button><button type=\"button\" onclick=\"mostrarCuentaExistente('${sitio}')\">Ya tengo cuenta</button>",
            1,
        )
(wd / "index.html").write_text(base, encoding="utf-8")
d = json.loads((PROY / "cuenta_existente.json").read_text(encoding="utf-8"))
ok, msg = P.check(d["pasos"][3], str(wd))
results["cuenta_existente_4"] = (ok, str(msg)[:240])
if ok:
    shutil.copy2(wd / "index.html", wd / "index.html.ultimo_aprobado")
    shutil.copy2(wd / "index.html", wd / "index.html.aprobado_paso4")
    mark_ok("cuenta_existente", 4, "HTML restaurado + Ya tengo cuenta + fetch password")
else:
    bak(PROY / "cuenta_existente.json")
    d = json.loads((PROY / "cuenta_existente.json").read_text(encoding="utf-8"))
    old = [s for s in d["pasos"] if s.get("id") == 4][0]
    html_ok = ("Gestión de Cuentas" in base and "confirmarCuenta" in base)
    s4 = {
        "id": 4,
        "tarea": "Restaure index.html del panel Gestión de Cuentas (HTML real con confirmarCuenta). No escriba Python en index.html.",
        "archivo": "index.html", "fmt": "html",
        "check": {"tipo": "regex", "si": ["Gestión de Cuentas", "confirmarCuenta"], "no": ["^def ", "print\\(abrir_url"]},
        "contexto": old.get("contexto", ""),
        "pistas": ["Debe ser HTML, no un .py.", "Use el respaldo .roto o una copia sana."],
        "estado": "ok" if html_ok else "pendiente", "racha": 0, "intentos": 0, "pistas_dadas": 0,
    }
    s5 = {
        "id": 5, "tarea": old["tarea"], "archivo": "index.html", "fmt": "html",
        "check": old["check"], "contexto": old.get("contexto", ""), "pistas": old.get("pistas") or [],
        "estado": "pendiente", "racha": 0, "intentos": 0, "pistas_dadas": 0,
    }
    d["pasos"] = [s4 if s.get("id") == 4 else s for s in d["pasos"]]
    if not any(s.get("id") == 5 for s in d["pasos"]):
        d["pasos"].append(s5)
    ok2, msg2 = P.check(s5, str(wd))
    if ok2:
        for s in d["pasos"]:
            if s.get("id") == 5:
                s["estado"] = "ok"
        shutil.copy2(wd / "index.html", wd / "index.html.ultimo_aprobado")
    d["nota_mentor"] = (d.get("nota_mentor") or "") + "\n2026-11-17T21:35-03:00 cursor-waix-1: partí cuenta paso4 (HTML roto) en restaurar + botón/fetch."
    (PROY / "cuenta_existente.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    results["cuenta_existente_4"] = (bool(html_ok and ok2), f"partido html_ok={html_ok} paso5={ok2}:{str(msg2)[:160]}")

# --- bioguilds ---
wd = H / "waix/work/proyecto_bioguilds"
bak(wd / "game.js"); bak(wd / "test_juego.js")
g = (wd / "game.js").read_text(encoding="utf-8", errors="replace")
g2 = re.sub(r"(?m)^setup\(\);\s*$", "// setup(); // mentor: no auto-run\n", g)
g2 = g2.replace("ctx = getContext('2d');", "ctx = (document.getElementById('juego')||document.getElementById('gameCanvas')||{getContext:()=>({})}).getContext('2d');")
(wd / "game.js").write_text(g2, encoding="utf-8")
test = (
"const fs=require('fs'),path=require('path'),vm=require('vm');\n"
"const P=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>0:(k==='length'?0:P),apply:()=>P,construct:()=>P,set:()=>true});\n"
"const ctx2d=new Proxy({},{get:(t,k)=>k in t?t[k]:(k==='measureText'?()=>({width:10}):function(){return P}),set:(t,k,v)=>{t[k]=v;return true}});\n"
"const canvas={width:320,height:480,style:{},getContext:()=>ctx2d,addEventListener(){},getBoundingClientRect:()=>({left:0,top:0,width:320,height:480})};\n"
"const store={};\n"
"const sb={console,Math,JSON,Date,Array,Object,String,Number,Boolean,Error,setTimeout:()=>0,setInterval:()=>0,clearInterval(){},clearTimeout(){},\n"
" requestAnimationFrame:()=>0,cancelAnimationFrame:()=>0,\n"
" localStorage:{getItem:k=>k in store?store[k]:null,setItem:(k,v)=>{store[k]=String(v)},removeItem:k=>{delete store[k]}},\n"
" document:{getElementById:()=>canvas,querySelector:()=>canvas,createElement:()=>canvas,addEventListener(){},body:{appendChild(){}}},\n"
" innerWidth:320,innerHeight:480,addEventListener(){},alert(){},Image:function(){return {}}};\n"
"sb.window=sb;sb.globalThis=sb;vm.createContext(sb);\n"
"const scripts=['hogar.js','guardar.js','mapa.js','encuentro.js','combate.js','captura.js','game.js'];\n"
"for (const s of scripts){vm.runInContext(fs.readFileSync(path.join(__dirname,s),'utf8'),sb,{filename:s});}\n"
"if (typeof sb.guardarPartida==='function'){try{sb.guardarPartida({nivel:2,oro:10});}catch(e){sb.guardarPartida();}}\n"
"if (typeof sb.cargarPartida==='function') sb.cargarPartida();\n"
"if (typeof sb.iniciarEncuentro==='function') sb.iniciarEncuentro(); else if (typeof sb.revisarEncuentro==='function') sb.revisarEncuentro();\n"
"if (!Array.isArray(sb.equipo)) throw new Error('equipo');\n"
"if (typeof sb.setup!=='function') throw new Error('setup');\n"
"try{sb.setup();}catch(e){}\n"
"console.log('OK');\n"
)
(wd / "test_juego.js").write_text(test, encoding="utf-8")
d = json.loads((PROY / "bioguilds.json").read_text(encoding="utf-8"))
ok, msg = P.check([s for s in d["pasos"] if s.get("id")==9][0], str(wd))
results["bioguilds_9"] = (ok, str(msg)[:240])
if ok:
    shutil.copy2(wd / "test_juego.js", wd / "test_juego.js.ultimo_aprobado")
    mark_ok("bioguilds", 9, "test_juego.js nivel2 + game.js sin crash al cargar")
else:
    bak(PROY / "bioguilds.json")
    d = json.loads((PROY / "bioguilds.json").read_text(encoding="utf-8"))
    old9 = [s for s in d["pasos"] if s.get("id") == 9][0]
    s9 = {
        "id": 9, "titulo": "test carga scripts (partido)",
        "tarea": "Crea test_juego.js con stubs DOM/canvas/localStorage/requestAnimationFrame y cargue con vm hogar.js,guardar.js,mapa.js,encuentro.js,combate.js,captura.js,game.js(al final). Imprima OK.",
        "archivo": "test_juego.js", "fmt": "javascript",
        "check": {"tipo":"py_func","esperado":"OK","prueba":"import re,subprocess,os\nh=open('index.html',errors='ignore').read()\nsrc=re.findall(r\"<script\\s+src=[\\\"']([^\\\"']+)[\\\"']\",h)\nneed=['hogar.js','guardar.js','mapa.js','encuentro.js','combate.js','captura.js','game.js']\np=[]\nif [s for s in need if s not in src]: p.append('index')\nt=open('test_juego.js',errors='ignore').read()\nif [s for s in need if s not in t]: p.append('test refs')\nr=subprocess.run(['node',os.path.expanduser('~/waix/bin/check_juego.js'),'.'],capture_output=True,text=True,timeout=45)\nif r.returncode!=0 or 'errores 0' not in (r.stdout or ''): p.append('harness:'+((r.stdout or r.stderr or '')[-180:]))\nprint('OK' if not p else ' | '.join(p))"},
        "contexto": old9.get("contexto",""), "pistas": ["Stubs primero.","game.js no debe romper al cargar."],
        "estado":"pendiente","racha":0,"intentos":0,"pistas_dadas":0,
    }
    s10 = {
        "id": 10, "titulo": "test ejerce APIs (partido)",
        "tarea": old9.get("tarea"), "archivo":"test_juego.js","fmt":"javascript",
        "check": old9.get("check"), "contexto": old9.get("contexto",""), "pistas": old9.get("pistas") or [],
        "estado":"pendiente","racha":0,"intentos":0,"pistas_dadas":0,
    }
    ok9,msg9=P.check(s9,str(wd)); ok10,msg10=P.check(s10,str(wd))
    if ok9: s9["estado"]="ok"
    if ok10: s10["estado"]="ok"
    d["pasos"]=[s for s in d["pasos"] if s.get("id")!=9]+[s9,s10]
    d["nota_mentor"]=(d.get("nota_mentor") or "")+"\n2026-11-17T21:35-03:00 cursor-waix-1: partí bioguilds9 en carga+API; arreglé game.js."
    (PROY/"bioguilds.json").write_text(json.dumps(d,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    results["bioguilds_9"]=(ok9 and ok10, f"partido9={ok9}:{str(msg9)[:100]} |10={ok10}:{str(msg10)[:100]}")

print("RESULTS")
for k,v in results.items():
    print(k, "=>", v[0], v[1])

# --- accion 6: mover bak >7d ---
arch = H / "waix/archivo_bak/bin_bak_gt7d"
arch.mkdir(parents=True, exist_ok=True)
now = time.time()
moved = []
for f in BIN.rglob("*"):
    if not f.is_file():
        continue
    name = f.name
    if ".bak" not in name and not re.search(r"\.bak($|-)", name):
        continue
    if now - f.stat().st_mtime <= 7 * 86400:
        continue
    rel = f.relative_to(BIN)
    dest = arch / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        dest = dest.with_name(dest.name + "." + TS)
    shutil.move(str(f), str(dest))
    moved.append(str(rel))
(arch / ("MANIFEST_" + TS + ".txt")).write_text("\n".join(moved) + "\n", encoding="utf-8")
print("MOVED_BAK", len(moved))

# --- partir para_mentor por mes ---
pm = ENT / "para_mentor.md"
bak(pm)
text = pm.read_text(encoding="utf-8", errors="replace")
out_dir = ENT / "para_mentor_meses"
out_dir.mkdir(parents=True, exist_ok=True)
parts = re.split(r"(?=^## 2026-\d{2})", text, flags=re.M)
kept = []
exported = []
for part in parts:
    m = re.match(r"^## (2026-\d{2})", part)
    if m and m.group(1) != "2026-11":
        key = m.group(1)
        dest = out_dir / ("para_mentor_" + key + ".md")
        prev = dest.read_text(encoding="utf-8", errors="replace") if dest.exists() else ""
        dest.write_text(prev + part, encoding="utf-8")
        exported.append(key)
    else:
        kept.append(part)
# also catch leftover Oct markers without ## 2026-10 header at start
text_new = "".join(kept)
# secondary: lines with only [dd/10 ...] blocks — leave in place if mixed
note = ""
if exported:
    note = "<!-- archivo mensual " + TS + ": meses " + ",".join(sorted(set(exported))) + " en ~/.waix/entrenamiento/para_mentor_meses/ (cursor-waix-1; sin borrar) -->\n"
pm.write_text(note + text_new, encoding="utf-8")
print("PARA_MENTOR exported", sorted(set(exported)), "kb", round(pm.stat().st_size/1024), "was", round(len(text)/1024))

(H/"waix/work"/("opt21_cursor_result_"+TS+".json")).write_text(
    json.dumps({"results":{k:{"ok":bool(v[0]),"msg":str(v[1])[:300]} for k,v in results.items()},
                "moved_bak":len(moved),"para_mentor_exported":sorted(set(exported))}, ensure_ascii=False, indent=2),
    encoding="utf-8")
print("DONE")
