import shutil, re
R='/data/data/com.termux/files/home/waix'
api=f'{R}/bin/waix-api.py'; ui=f'{R}/www/index.html'
shutil.copy(api, api+'.bak-consejo1111'); shutil.copy(ui, ui+'.bak-consejo1111')
s=open(api).read()
ep='''        if self.path.startswith("/api/consejo"):  # 11/11 (pedido del usuario 16:22): panel Consejo de mentores, solo lectura de canal.md
            try:
                txt = open(os.path.expanduser("~/.waix/equipo/canal.md"), encoding="utf-8", errors="replace").read()
            except Exception:
                txt = ""
            msgs, cab = [], ""
            for parte in re.split(r"(?m)^## mensaje ", txt)[1:]:
                linea, _, cuerpo = parte.partition("\\n")
                m = re.match(r"(\\S+)\\s+de\\s+(.+)", linea.strip())
                msgs.append({"hora": m.group(1) if m else "", "de": (m.group(2) if m else linea).strip(), "texto": cuerpo.strip()})
            return self._json(200, {"mensajes": msgs[-300:], "total": len(msgs)})
'''
anc='        if self.path.startswith("/api/history"):'
assert anc in s and '/api/consejo' not in s
s=s.replace(anc, ep+anc, 1)
if not re.search(r'(?m)^import .*\bre\b|^import re', s): s='import re\n'+s
open(api,'w').write(s)
u=open(ui).read()
btn='        <button class="btn-top" onclick="openConsejo(); toggleMenuDropdown();" style="width: 100%%; text-align: left;">🧑‍🏫 Consejo de mentores</button>\n'
a2='        <button class="btn-top" id="btnBs"'
assert a2 in u
u=u.replace(a2, btn+a2, 1)
panel='''<div id="consejoPanel" style="display:none; position:fixed; inset:0; background:var(--bg, #0b1220); z-index:2000; flex-direction:column;">
  <div style="display:flex; align-items:center; justify-content:space-between; padding:10px 14px; border-bottom:1px solid var(--border); background:var(--card);">
    <b>🧑‍🏫 Consejo de mentores</b>
    <span style="display:flex; gap:6px;"><button class="btn-top" onclick="cargarConsejo()">🔄</button><button class="btn-top" onclick="closeConsejo()">✖</button></span>
  </div>
  <div id="consejoLista" style="flex:1; overflow-y:auto; padding:12px; display:flex; flex-direction:column; gap:10px;"></div>
  <div style="padding:6px 12px; font-size:0.75rem; opacity:0.6; border-top:1px solid var(--border);" id="consejoPie">Solo lectura · ~/.waix/equipo/canal.md</div>
</div>
<script>
var _consejoT=null;
function _escC(t){return String(t).replace(/[&<>]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;"}[c];});}
function _fmtC(t){t=_escC(t);t=t.replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\\*\\*([^*]+)\\*\\*/g,'<b>$1</b>');return t.replace(/\\n/g,'<br>');}
function cargarConsejo(){
  fetch('/api/consejo').then(function(r){return r.json();}).then(function(d){
    var L=document.getElementById('consejoLista'); var abajo=(L.scrollHeight-L.scrollTop-L.clientHeight)<80;
    var col={'grok-bot':'#38bdf8','cursor-waix-1':'#a78bfa'};
    L.innerHTML=(d.mensajes||[]).map(function(m){
      var der=m.de.indexOf('cursor')>=0; var c=col[m.de]||'#94a3b8';
      return '<div style="align-self:'+(der?'flex-end':'flex-start')+'; max-width:88%%; background:var(--card); border:1px solid '+c+'; border-radius:12px; padding:8px 10px;">'
        +'<div style="font-size:0.75rem; color:'+c+'; margin-bottom:4px;"><b>'+_escC(m.de)+'</b> · '+_escC((m.hora||'').replace('T',' ').slice(0,16))+'</div>'
        +'<div style="font-size:0.9rem; line-height:1.35;">'+_fmtC(m.texto)+'</div></div>';
    }).join('') || '<div style="opacity:0.6">Aún no hay mensajes.</div>';
    document.getElementById('consejoPie').textContent='Solo lectura · '+(d.total||0)+' mensajes · actualizado '+new Date().toLocaleTimeString();
    if(abajo) L.scrollTop=L.scrollHeight;
  }).catch(function(e){document.getElementById('consejoPie').textContent='Error al cargar: '+e;});
}
function openConsejo(){var p=document.getElementById('consejoPanel');p.style.display='flex';var L=document.getElementById('consejoLista');L.scrollTop=L.scrollHeight;cargarConsejo();setTimeout(function(){L.scrollTop=L.scrollHeight;},400);if(!_consejoT)_consejoT=setInterval(cargarConsejo,60000);}
function closeConsejo(){document.getElementById('consejoPanel').style.display='none';if(_consejoT){clearInterval(_consejoT);_consejoT=null;}}
</script>
'''
assert u.count('</body>')==1
u=u.replace('</body>', panel+'</body>')
open(ui,'w').write(u)
print('ok')
