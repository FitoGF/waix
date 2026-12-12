import sys, os, time, json
sys.path.insert(0, os.path.expanduser("~/waix/bin"))
import colmena_web as C
xv = C.iniciar_pantalla(); d = None
try:
    d = C.iniciar_driver()
    d.get("https://duck.ai/"); time.sleep(7)
    C.aceptar_bienvenida(d)
    C.enviar(d, "Responde en español neutro. ¿Cuál es la capital de Australia? Responde en una frase.")
    time.sleep(12)
    C.aceptar_bienvenida(d)
    time.sleep(5)
    info = d.execute_script(r'''
var out=[];
document.querySelectorAll('*').forEach(function(e){
  var t=(e.innerText||'').trim();
  if(/bots use|Select all squares|2nd Opinion|Canberra|Jump to latest/i.test(t) && e.children.length<6){
    var cs=getComputedStyle(e); var r=e.getBoundingClientRect();
    out.push({tag:e.tagName, cls:(e.className&&e.className.toString)?e.className.toString().slice(0,90):'', role:e.getAttribute('role'), testid:e.getAttribute('data-testid'), vis:cs.display!='none'&&cs.visibility!='hidden'&&r.width>0, txt:t.slice(0,80)});
  }
});
var frames=[].slice.call(document.querySelectorAll('iframe')).map(function(f){return f.src.slice(0,80)});
var dialogs=[].slice.call(document.querySelectorAll('[role=dialog],[aria-modal=true]')).map(function(e){return e.tagName+'|'+(e.className||'').toString().slice(0,60)+'|'+(e.innerText||'').slice(0,60)});
return {out:out.slice(0,25), frames:frames, dialogs:dialogs};
''')
    print(json.dumps(info, ensure_ascii=False, indent=0)[:5000])
    print("bloqueo:", C.bloqueo(d), "caja:", C._caja(d) is not None)
    d.save_screenshot(os.path.expanduser("~/waix/work/cw_dump.png"))
finally:
    if d: d.quit()
    C._matar(xv)
