import os,shutil
H=os.path.expanduser("~/waix")
api=H+"/bin/waix-api.py"; idx=H+"/www/index.html"
shutil.copy(api,api+".bak-consejo2-1111"); shutil.copy(idx,idx+".bak-consejo2-1111")
s=open(api,encoding="utf-8").read()
import re as _re
mm=_re.search(r"    def do_POST\(self\):\n(?:.*\n){1,6}?\s+body = \{\}\n", s)
assert mm
anchor=None
nuevo='''        if self.path.startswith("/api/consejo"):  # 11/11 16:25: el dueño escribe al consejo desde el panel
            t = str(body.get("texto") or "").strip()[:4000]
            if not t: return self._json(400, {"error": "texto vacío"})
            t = "\\n".join((" " + l) if l.startswith("## mensaje") else l for l in t.splitlines())
            hora = time.strftime("%Y-%m-%dT%H:%M:%S") + "-03:00"
            try:
                with open(os.path.expanduser("~/.waix/equipo/canal.md"), "a", encoding="utf-8") as f:
                    f.write("\\n## mensaje %s de dueño\\n%s\\n" % (hora, t))
            except Exception as e: return self._json(500, {"error": str(e)[:200]})
            return self._json(200, {"ok": True, "hora": hora})
'''
s=s[:mm.end()]+nuevo+s[mm.end():]
open(api,"w",encoding="utf-8").write(s)
h=open(idx,encoding="utf-8").read()
old='  <div style="padding:6px 12px; font-size:0.75rem; opacity:0.6; border-top:1px solid var(--border);" id="consejoPie">Solo lectura · ~/.waix/equipo/canal.md</div>'
assert h.count(old)==1
h=h.replace(old,'''  <div style="display:flex; gap:6px; padding:8px 10px; border-top:1px solid var(--border); background:var(--card);">
    <textarea id="consejoTexto" rows="2" placeholder="Escriba al consejo (grok-bot y cursor-waix-1)…" style="flex:1; resize:none; border-radius:10px; padding:8px; background:var(--bg, #0b1220); color:inherit; border:1px solid var(--border); font:inherit;"></textarea>
    <button class="btn-top" id="consejoEnviar" onclick="enviarConsejo()">➤</button>
  </div>
  <div style="padding:4px 12px; font-size:0.75rem; opacity:0.6;" id="consejoPie">~/.waix/equipo/canal.md</div>''')
h=h.replace("var der=m.de.indexOf('cursor')>=0; var c=col[m.de]||'#94a3b8';","var der=(m.de=='dueño'); var c=col[m.de]||(der?'#4ade80':'#94a3b8');")
h=h.replace("textContent='Solo lectura · '+(d.total||0)","textContent=(d.total||0)")
h=h.replace("function openConsejo(){",'''function enviarConsejo(){
  var T=document.getElementById('consejoTexto'), B=document.getElementById('consejoEnviar'), t=T.value.trim(); if(!t) return;
  B.disabled=true;
  fetch('/api/consejo',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texto:t})}).then(function(r){return r.json();}).then(function(d){
    B.disabled=false; if(d.ok){T.value='';var L=document.getElementById('consejoLista');cargarConsejo();setTimeout(function(){L.scrollTop=L.scrollHeight;},500);} else alert('No se envió: '+(d.error||''));
  }).catch(function(e){B.disabled=false;alert('No se envió: '+e);});
}
function openConsejo(){''',1)
open(idx,"w",encoding="utf-8").write(h)
print("ok", h.count("enviarConsejo"), "der=(m.de=='dueño')" in h)
