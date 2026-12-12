/* grok-ordenador 12/12 (FitoGF 00:41): «En curso» con estilo «Ordenador de Manus»: ventana con archivo/pensamiento,
   pestañas Diferencias/Original/Modificado, «Waix está utilizando …», línea de tiempo y «Saltar a en vivo». */
(function(){
  if(window.__gord) return; window.__gord=true;
  function $(id){return document.getElementById(id);}
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  var vieja=$('enCursoPantalla'), pane=$('enCursoPane');
  if(!vieja||!pane) return;
  vieja.id='enCursoPantallaVieja'; vieja.style.display='none'; // la vista anterior deja de dibujarse
  var css=document.createElement('style');
  css.textContent='#waixOrd{flex:1 1 0;min-height:300px;margin:0 12px calc(12px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:12px;color:#e5e7eb;background:#161616;border-radius:18px;padding:14px 12px 16px;box-sizing:border-box;overflow:hidden}'
  +'#waixOrd .wo-h{text-align:center;font-weight:700;font-size:1.05rem;color:#f3f4f6}'
  +'#waixOrd .wo-win{flex:1 1 0;min-height:180px;display:flex;flex-direction:column;background:#232323;border:1px solid #333;border-radius:14px;overflow:hidden;position:relative}'
  +'#waixOrd .wo-tt{padding:9px 12px;text-align:center;font-size:.82rem;color:#a3a3a3;border-bottom:1px solid #333;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
  +'#waixOrd .wo-bd{flex:1 1 0;overflow:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:10px 12px 52px;font-size:.86rem;line-height:1.5}'
  +'#waixOrd pre{margin:0;font:12px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap;word-break:break-word}'
  +'#waixOrd .ln{display:block;padding:0 4px}#waixOrd .ad{background:rgba(34,197,94,.20)}#waixOrd .rm{background:rgba(239,68,68,.22);text-decoration:line-through;opacity:.85}'
  +'#waixOrd .wo-tabs{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);display:flex;gap:2px;background:#1b1b1b;border:1px solid #3a3a3a;border-radius:999px;padding:3px}'
  +'#waixOrd .wo-tabs button{border:0;background:none;color:#a3a3a3;font-size:.78rem;padding:6px 12px;border-radius:999px}#waixOrd .wo-tabs button.on{background:#333;color:#fff}'
  +'#waixOrd .wo-now{font-size:1rem;font-weight:650;color:#fafafa;margin-bottom:10px;white-space:pre-wrap}'
  +'#waixOrd .wo-sec{font-size:.68rem;letter-spacing:.06em;text-transform:uppercase;color:#9ca3af;margin:10px 0 3px}'
  +'#waixOrd .wo-use{display:flex;gap:12px;align-items:center}#waixOrd .wo-ic{flex:0 0 40px;height:40px;border-radius:10px;background:#262626;border:1px solid #3a3a3a;display:flex;align-items:center;justify-content:center;font-size:1.1rem}'
  +'#waixOrd .wo-u1{font-weight:650;font-size:.98rem;color:#f5f5f5}#waixOrd .wo-u2{font-size:.78rem;color:#9ca3af;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:calc(100vw - 110px)}'
  +'#waixOrd input[type=range]{width:100%;accent-color:#d4d4d4}'
  +'#waixOrd .wo-ctl{display:flex;align-items:center;justify-content:space-between;padding:0 10px}#waixOrd .wo-ctl button{background:none;border:0;color:#e5e5e5;font-size:1.5rem;padding:4px 10px}'
  +'#waixOrd .wo-ctl .wo-live{font-size:.85rem;background:#2a2a2a;border:1px solid #3f3f3f;border-radius:999px;padding:8px 16px}#waixOrd .wo-ctl .wo-live.on{border-color:#22c55e;color:#86efac}';
  document.head.appendChild(css);
  var box=document.createElement('div'); box.id='waixOrd';
  box.innerHTML='<div class="wo-h">Ordenador de Waix</div>'
   +'<div class="wo-win"><div class="wo-tt" id="woTt">…</div><div class="wo-bd" id="woBd">Cargando…</div><div class="wo-tabs" id="woTabs" style="display:none"><button data-v="dif" class="on">Diferencias</button><button data-v="ori">Original</button><button data-v="mod">Modificado</button></div></div>'
   +'<div class="wo-use"><div class="wo-ic" id="woIc">🧠</div><div style="min-width:0"><div class="wo-u1" id="woU1">Waix está pensando</div><div class="wo-u2" id="woU2"></div></div></div>'
   +'<input type="range" id="woSl" min="0" max="0" value="0">'
   +'<div class="wo-ctl"><button id="woPrev" aria-label="Anterior">⏮</button><button class="wo-live on" id="woLive">▶ En vivo</button><button id="woNext" aria-label="Siguiente">⏭</button></div>';
  vieja.parentNode.insertBefore(box, vieja.nextSibling);

  var frames=[], idx=-1, vivo=true, vista='dif', lastKey='', lastCodeT=0;
  try{ frames=JSON.parse(sessionStorage.getItem('woFrames')||'[]')||[]; }catch(e){ frames=[]; }
  function guardar(){ try{ sessionStorage.setItem('woFrames', JSON.stringify(frames.slice(-40))); }catch(e){} }

  var HERR=[[/proyectos\.py/,'Proyectos','🧩'],[/navegador|selenium|chromium/i,'Navegador','🌐'],[/colmena|nube|openrouter/i,'Colmena','🐝'],[/nutrir/i,'Aprendizaje','📚'],[/entreno|lora/i,'Entrenamiento','🏋️'],[/llama-server/,'Modelo local','🧠'],[/reposo\.py/,'Reposo','🌙']];
  function herramienta(h){ h=h||[]; for(var i=0;i<HERR.length;i++){ for(var j=0;j<h.length;j++){ if(HERR[i][0].test(String(h[j]))) return [HERR[i][1],HERR[i][2]]; } } return h.length?[String(h[0]).replace(/\.py$/,''),'🛠️']:['Pensamiento','🧠']; }
  var SOFT=/con calma|contento|me concentro|cierro este ejercicio contento/i;
  function frameDeBusy(b){
    var u=b.usando||{}, hilo=(b.hilo||[]).slice(-24), act='';
    for(var k=hilo.length-1;k>=0;k--){ var t=String(hilo[k].yo||hilo[k].texto||'').trim(); if(t&&!SOFT.test(t)){ act=t; break; } }
    var paso=String(b.step||u.paso||b.detail||'').trim();
    if(!act) act=paso||(b.busy?'Trabajando…':'En reposo.');
    var raz=[]; hilo.forEach(function(h){ var t=String(h.yo||h.texto||'').trim(); if(t&&t!==act&&!SOFT.test(t)&&raz.indexOf(t)<0&&!/^Enunciado:/i.test(t)) raz.push(t); });
    (u.analisis||b.pensamiento||[]).forEach(function(t){ t=String(t||'').trim(); if(t&&t!==act&&raz.indexOf(t)<0) raz.push(t); });
    var hr=herramienta(u.herramientas), a=b.ahora||{};
    return {k:'p', t:Date.now(), tool:hr[0], ic:hr[1], sub:paso||act, titulo:(a.titulo&&!/reposo/i.test(a.slug||'')?a.titulo:'Pensamiento de Waix'),
      now:act, enun:String(b.enunciado||a.enunciado||'').trim(), esp:String(u.esperado||a.esperado||''), raz:raz.slice(-10),
      herr:(u.herramientas||[]).slice(0,8), dic:(u.diccionarios||[]).slice(0,6), modelo:u.modelo||''};
  }
  function frameDeCodigo(c){
    return {k:'c', t:Math.round((c.t||0)*1000)||Date.now(), tool:'Editor', ic:'✏️', titulo:c.archivo||'archivo',
      sub:(c.ok?'✅ ':'❌ ')+(c.proyecto?c.proyecto+' · ':'')+'paso '+(c.paso||'?')+' · '+(c.detalle||c.tarea||''), ori:c.original||'', mod:c.modificado||'', ok:!!c.ok};
  }
  function lineas(s){ s=String(s||''); return s?s.split('\n'):[]; }
  function diff(a,b){
    a=lineas(a); b=lineas(b);
    if(a.length*b.length>160000){ return b.map(function(x){return [' ',x];}); }
    var n=a.length,m=b.length,L=[],i,j; for(i=0;i<=n;i++){ L.push(new Uint16Array(m+1)); }
    for(i=n-1;i>=0;i--) for(j=m-1;j>=0;j--) L[i][j]=a[i]===b[j]?L[i+1][j+1]+1:Math.max(L[i+1][j],L[i][j+1]);
    var out=[]; i=0;j=0; while(i<n&&j<m){ if(a[i]===b[j]){ out.push([' ',a[i]]); i++; j++; } else if(L[i+1][j]>=L[i][j+1]){ out.push(['-',a[i]]); i++; } else { out.push(['+',b[j]]); j++; } }
    while(i<n) out.push(['-',a[i++]]); while(j<m) out.push(['+',b[j++]]); return out;
  }
  function pintar(){
    if(!frames.length) return;
    if(vivo||idx<0||idx>=frames.length) idx=frames.length-1;
    var f=frames[idx], sl=$('woSl'), bd=$('woBd');
    sl.max=String(frames.length-1); sl.value=String(idx);
    $('woLive').classList.toggle('on', vivo); $('woLive').textContent=vivo?'● En vivo':'▶ Saltar a en vivo';
    $('woIc').textContent=f.ic||'🧠';
    $('woU1').textContent=f.k==='c'?'Waix está utilizando Editor':(f.tool==='Pensamiento'?'Waix está pensando':'Waix está utilizando '+f.tool);
    $('woU2').textContent=f.sub||'';
    $('woTt').textContent=f.titulo||'';
    $('woTabs').style.display=f.k==='c'?'flex':'none';
    var sc=bd.scrollTop, h='';
    if(f.k==='c'){
      if(vista==='ori') h='<pre>'+esc(f.ori||'(archivo nuevo, sin original)')+'</pre>';
      else if(vista==='mod') h='<pre>'+esc(f.mod)+'</pre>';
      else h='<pre>'+diff(f.ori,f.mod).map(function(p){ return '<span class="ln'+(p[0]==='+'?' ad':p[0]==='-'?' rm':'')+'">'+(p[0]===' '?'  ':p[0]+' ')+esc(p[1])+'</span>'; }).join('')+'</pre>';
    } else {
      h='<div class="wo-now">'+esc(f.now)+'</div>';
      if(f.enun) h+='<div class="wo-sec">Enunciado</div><div>'+esc(f.enun)+'</div>';
      if(f.esp) h+='<div class="wo-sec">Resultado esperado</div><div>'+esc(f.esp)+'</div>';
      if(f.raz&&f.raz.length) h+='<div class="wo-sec">Razonamiento</div><div>'+f.raz.map(function(x,i){return (i+1)+'. '+esc(x);}).join('<br>')+'</div>';
      if(f.herr&&f.herr.length) h+='<div class="wo-sec">Herramientas</div><div>'+f.herr.map(esc).join(' · ')+'</div>';
      if(f.dic&&f.dic.length) h+='<div class="wo-sec">Diccionarios</div><div>'+f.dic.map(esc).join('<br>')+'</div>';
      if(f.modelo) h+='<div class="wo-sec">Modelo</div><div>'+esc(f.modelo)+'</div>';
    }
    h+='<div style="margin-top:10px;font-size:.7rem;color:#6b7280">'+new Date(f.t).toLocaleTimeString()+' · '+(idx+1)+' de '+frames.length+'</div>';
    if(bd._h!==h){ bd.innerHTML=h; bd._h=h; bd.scrollTop=vivo&&bd._idx!==idx?0:sc; bd._idx=idx; }
  }
  function agregar(f){
    var key=f.k+'|'+f.titulo+'|'+(f.k==='c'?f.t:f.now+'|'+f.sub+'|'+(f.raz||[]).join('|'));
    if(key===lastKey) return; lastKey=key;
    frames.push(f); if(frames.length>60) frames=frames.slice(-60); guardar();
  }
  var _inflight=false;
  async function cargar(){
    if(document.hidden||_inflight||pane.style.display==='none'||!$('waixOrd').offsetParent) return;
    _inflight=true;
    try{
      var r=await Promise.all([fetch('/api/busy?t='+Date.now()).catch(function(){return null;}), fetch('/vivo_codigo.json?t='+Date.now()).catch(function(){return null;})]);
      var b=(r[0]&&r[0].ok)?await r[0].json():null, c=(r[1]&&r[1].ok)?await r[1].json().catch(function(){return null;}):null;
      if(c && c.t && c.t>lastCodeT){ var nuevo=!lastCodeT||(Date.now()/1000-c.t)<600; lastCodeT=c.t; if(nuevo) agregar(frameDeCodigo(c)); }
      if(b) agregar(frameDeBusy(b));
      pintar();
    }catch(e){ $('woBd').textContent='No se pudo leer lo que hace Waix: '+e; }
    finally{ _inflight=false; }
  }
  $('woSl').addEventListener('input', function(){ idx=+this.value; vivo=idx>=frames.length-1; pintar(); });
  $('woPrev').onclick=function(){ if(idx>0){ idx--; vivo=false; pintar(); } };
  $('woNext').onclick=function(){ if(idx<frames.length-1){ idx++; vivo=idx>=frames.length-1; pintar(); } };
  $('woLive').onclick=function(){ vivo=true; pintar(); };
  $('woTabs').addEventListener('click', function(e){ var b=e.target.closest('button[data-v]'); if(!b) return; vista=b.dataset.v; [].forEach.call(this.children,function(x){x.classList.toggle('on',x===b);}); $('woBd')._h=''; pintar(); });
  pintar(); cargar(); setInterval(cargar, 5000);
})();
