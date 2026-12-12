import sys, os, time, json
sys.path.insert(0, os.path.expanduser("~/waix/bin"))
import colmena_web as C
xv = C.iniciar_pantalla(); d = None
try:
    d = C.iniciar_driver()
    d.get("https://duck.ai/"); time.sleep(7)
    info = d.execute_script(r'''
var res={msgs:[], dialogs:[]};
document.querySelectorAll('[data-testid]').forEach(function(e){
  res.msgs.push(e.getAttribute('data-testid')+' <'+e.tagName+'> '+(e.innerText||'').replace(/\n/g,' / ').slice(0,90));
});
document.querySelectorAll('[role=dialog],[aria-modal=true]').forEach(function(e){res.dialogs.push((e.innerText||'').slice(0,80))});
return res;''')
    seen=set()
    for m in info["msgs"]:
        if m not in seen: seen.add(m); print(m)
    print("dialogs", info["dialogs"])
finally:
    if d: d.quit()
    C._matar(xv)
