
import os,sys,shutil
W=os.path.expanduser('~/waix/www/dev_usuario.js'); P=os.path.expanduser('~/waix/bin/dev_usuario.py'); I=os.path.expanduser('~/waix/www/index.html')
js=open(W,encoding='utf-8').read(); pyc=open(P,encoding='utf-8').read(); ih=open(I,encoding='utf-8').read()
def R(s,a,b):
    n=s.count(a)
    if n!=1: print('FALLA',n,a[:70]); sys.exit(1)
    return s.replace(a,b)
js=R(js,"var cur={x:prev?prev.x:0, y:prev?prev.y:0}, st0=el.getAttribute('style'), arr=null;","var cur={x:prev?prev.x:0, y:prev?prev.y:0, s:prev&&prev.s?prev.s:1, r:prev&&prev.r?prev.r:0}, st0=el.getAttribute('style'), arr=null, pinza=null; /* 28/11 21:00 GROK: pedido de FitoGF (20:54) — agrandar/achicar y girar con botones o pellizcando con dos dedos */")
js=R(js,"'<div>✋ Arrastre '+esc(nombre(el))+' con el dedo.</div>","'<div>✋ Arrastre '+esc(nombre(el))+' con un dedo · 🤏 pellizque con dos para agrandar, achicar o girar.</div>")
js=R(js,"""<button type="button" data-m="cen">⊕ Centrar</button></div>'+""","""<button type="button" data-m="cen">⊕ Centrar</button></div>'+
      '<div class="g3mv-f"><button type="button" data-m="esc" data-v="0.9">➖ Achicar</button><button type="button" data-m="esc" data-v="1.1">➕ Agrandar</button><button type="button" data-m="rot" data-v="-15">⟲ Girar</button><button type="button" data-m="rot" data-v="15">⟳ Girar</button><button type="button" data-m="uno" style="flex:0 0 44px">1:1</button></div>'+""")
js=R(js,"el.style.setProperty('translate',cur.x+'px '+cur.y+'px','important');\n    var r1=el.getBoundingClientRect()","el.style.setProperty('translate',cur.x+'px '+cur.y+'px','important'); el.style.setProperty('scale','1','important'); el.style.setProperty('rotate','0deg','important');\n    var r1=el.getBoundingClientRect()")
js=R(js,"      var x=base.l+cur.x, y=base.t+cur.y;","      var ws=base.w*cur.s, hs=base.h*cur.s, ox=(base.w-ws)/2, oy=(base.h-hs)/2; var x=base.l+ox+cur.x, y=base.t+oy+cur.y;")
js=R(js,"pegar(x,base.w,lx,'x'):null, my=(op.iman||op.sim)?pegar(y,base.h,ly,'y'):null;","pegar(x,ws,lx,'x'):null, my=(op.iman||op.sim)?pegar(y,hs,ly,'y'):null;")
js=R(js,"      cur.x=Math.round(x-base.l); cur.y=Math.round(y-base.t);","      cur.x=Math.round(x-base.l-ox); cur.y=Math.round(y-base.t-oy);")
js=R(js,"      var ii=$('g3mvInfo'); if(ii) ii.textContent=t;","      t=(t?t+' · ':'')+'🔍 '+Math.round(cur.s*100)+'% · ⟳ '+Math.round(cur.r)+'°';\n      var ii=$('g3mvInfo'); if(ii) ii.textContent=t;")
js=R(js,"function pinta(){ el.style.setProperty('translate',cur.x+'px '+cur.y+'px','important'); info(); lugarBar(); }","function pinta(){ el.style.setProperty('translate',cur.x+'px '+cur.y+'px','important'); el.style.setProperty('scale',String(cur.s),'important'); el.style.setProperty('rotate',cur.r+'deg','important'); info(); lugarBar(); }")
js=R(js,"    function dn(e){ if(enBar(e)) return; e.stopPropagation(); if(e.cancelable) e.preventDefault(); var q=pt(e); arr={x:q.clientX,y:q.clientY,bx:cur.x,by:cur.y}; }","""    function esTP(e){ return /^pointer/.test(e.type) && e.pointerType==='touch'; } /* el dedo lo manejan los eventos touch */
    function dosDedos(t){ var a=t[0], b=t[1], dx=b.clientX-a.clientX, dy=b.clientY-a.clientY; return {d:Math.max(1,Math.hypot(dx,dy)), a:Math.atan2(dy,dx)*180/Math.PI, cx:(a.clientX+b.clientX)/2, cy:(a.clientY+b.clientY)/2}; }
    function limS(s){ return Math.max(0.2, Math.min(5, s)); }
    function giro(r){ while(r>180) r-=360; while(r<-180) r+=360; return r; }
    function iniPinza(t){ var g=dosDedos(t); pinza={d:g.d,a:g.a,cx:g.cx,cy:g.cy,s:cur.s,r:cur.r,bx:cur.x,by:cur.y}; arr=null; }
    function dn(e){ if(enBar(e)) return; e.stopPropagation(); if(e.cancelable) e.preventDefault(); if(esTP(e)) return;
      if(e.touches && e.touches.length>=2){ iniPinza(e.touches); return; }
      var q=pt(e); arr={x:q.clientX,y:q.clientY,bx:cur.x,by:cur.y}; }""")
js=R(js,"    function mv(e){ if(!arr){ if(!enBar(e)) e.stopPropagation(); return; } e.stopPropagation();","""    function mv(e){
      if(pinza && e.touches && e.touches.length>=2){ e.stopPropagation(); if(e.cancelable) e.preventDefault();
        var g=dosDedos(e.touches), s=limS(pinza.s*g.d/pinza.d), r=giro(pinza.r+giro(g.a-pinza.a));
        if(op.iman){ var r15=Math.round(r/15)*15; if(Math.abs(r-r15)<=4) r=r15; if(Math.abs(s-1)<=0.04) s=1; }
        cur.s=Math.round(s*100)/100; cur.r=Math.round(r); cur.x=Math.round(pinza.bx+g.cx-pinza.cx); cur.y=Math.round(pinza.by+g.cy-pinza.cy); pinta(); return; }
      if(esTP(e) || !arr){ if(!enBar(e)) e.stopPropagation(); if((arr||pinza) && e.cancelable) e.preventDefault(); return; } e.stopPropagation();""")
js=R(js,"    function up(e){ if(!enBar(e)) e.stopPropagation(); if(arr)","""    function up(e){ if(!enBar(e)) e.stopPropagation(); if(esTP(e)) return;
      if(pinza){ if(e.touches && e.touches.length>=2){ iniPinza(e.touches); return; } pinza=null; if(e.touches && e.touches.length===1){ var q1=e.touches[0]; arr={x:q1.clientX,y:q1.clientY,bx:cur.x,by:cur.y}; } else arr=null; return; }
      if(arr)""")
js=R(js,"      if(m==='cero'){ cur={x:0,y:0}; pinta(); return; }","""      if(m==='esc'){ cur.s=Math.round(limS(cur.s*(+b.getAttribute('data-v')))*100)/100; if(Math.abs(cur.s-1)<0.03) cur.s=1; pinta(); return; }
      if(m==='rot'){ cur.r=giro(cur.r+(+b.getAttribute('data-v'))); pinta(); return; }
      if(m==='uno'){ cur.s=1; cur.r=0; pinta(); return; }
      if(m==='cero'){ cur={x:0,y:0,s:1,r:0}; pinta(); return; }""")
js=R(js,"((cur.x||cur.y)?'movido a mano'","((cur.x||cur.y||cur.s!==1||cur.r)?'movido o ajustado a mano'")
js=R(js,"if(cur.x||cur.y) lista.push(","if(cur.x||cur.y||cur.s!==1||cur.r) lista.push(")
js=R(js,"desp:{x:cur.x,y:cur.y}}","desp:{x:cur.x,y:cur.y,s:cur.s,r:cur.r}}")
pyc=R(pyc,"""            if dx or dy:
                o["desp"] = {"x": dx, "y": dy}""","""            ds = max(0.2, min(5.0, round(float(d.get("s") or 1), 2)))
            dr = max(-360, min(360, int(round(float(d.get("r") or 0)))))
            if dx or dy or ds != 1 or dr:  # 28/11 GROK: escala y giro (pedido de FitoGF 20:54)
                o["desp"] = {"x": dx, "y": dy}
                if ds != 1:
                    o["desp"]["s"] = ds
                if dr:
                    o["desp"]["r"] = dr""")
pyc=R(pyc,"""            r.append("translate:%dpx %dpx !important" % (c["desp"].get("x", 0), c["desp"].get("y", 0)))""","""            r.append("translate:%dpx %dpx !important" % (c["desp"].get("x", 0), c["desp"].get("y", 0)))
            if c["desp"].get("s"):
                r.append("scale:%s !important" % c["desp"]["s"])
            if c["desp"].get("r"):
                r.append("rotate:%ddeg !important" % c["desp"]["r"])""")
ih=R(ih,"/dev_usuario.js?v=1128h","/dev_usuario.js?v=1128i")
for f in (W,P,I):
    b=f+'.bak-grok-pinza1128'
    if os.path.exists(b): print('YA EXISTE',b); sys.exit(1)
for f in (W,P,I): shutil.copy2(f,f+'.bak-grok-pinza1128')
open(W,'w',encoding='utf-8').write(js); open(P,'w',encoding='utf-8').write(pyc); open(I,'w',encoding='utf-8').write(ih)
print('OK')
