import json,os,shutil,time
ts=time.strftime("%Y-%m-%dT%H:%M:%S")+"-03:00"
for p in [os.path.expanduser("~/.waix/equipo/uso_mentores.json"),os.path.expanduser("~/waix/www/uso_mentores.json")]:
    shutil.copy(p,p+".bak-grok1205b")
    d=json.load(open(p,encoding="utf-8"))
    for k in ("grok_bot","premium"):
        g=d.get(k) or {}
        g.update(pct_usado=22.5,reinicio="2026-12-11T19:54:00-03:00",reinicio_texto="vie 11 dic 19:54",actualizado=ts,sin_cupo=False,modo_ahorro=False,fuente="consulta de cupo "+ts)
        d[k]=g
    d["actualizado"]=ts
    json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
# parche UI
f=os.path.expanduser("~/waix/www/index.html")
s=open(f,encoding="utf-8").read()
old="var h='<div class=\"cp-title\"><span><b>Cupo Premium</b>'+btn+'</span><span>'+pctTxt+' usado'+sub+'</span></div>'+bar;"
assert s.count(old)==1, "no old"
new="var _ac='';try{var _ad=new Date(Date.parse(u.actualizado||''));if(!isNaN(_ad))_ac=' · dato '+('0'+_ad.getDate()).slice(-2)+'/'+('0'+(_ad.getMonth()+1)).slice(-2)+' '+('0'+_ad.getHours()).slice(-2)+':'+('0'+_ad.getMinutes()).slice(-2);}catch(e){}\n  var h='<div class=\"cp-title\"><span><b>Cupo Premium</b>'+btn+'</span><span>'+pctTxt+' usado'+sub+_ac+'</span></div>'+bar;"
old2="    if(btn){ btn.disabled=false; btn.classList.remove('cp-spin'); }\n  });"
assert s.count(old2)==1, "no old2"
new2="    if(btn){ btn.disabled=false; btn.classList.remove('cp-spin'); try{ var _b=document.querySelector('#cupoPremiumBar .cp-refrescar'); if(_b){ _b.textContent='✅'; setTimeout(function(){ try{ var _c=document.querySelector('#cupoPremiumBar .cp-refrescar'); if(_c) _c.textContent='🔄'; }catch(e){} }, 1500); } }catch(e){} }\n  });"
shutil.copy(f,f+".bak-grok-cupo1205b")
s=s.replace(old,new).replace(old2,new2)
open(f,"w",encoding="utf-8").write(s)
print("ok",ts)
