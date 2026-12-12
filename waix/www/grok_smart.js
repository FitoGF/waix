/* grok-smart 28/11 (FitoGF 12:14 «interfaz más inteligente», 12:17 «sé autónomo»): ideas 1 y 4.
   1) Inicio: tarjeta «Lo importante ahora» que muestra solo lo que necesita atención.
   4) Consejo: respuestas rápidas bajo la última respuesta de un mentor. */
(function(){
  if(window.__gsm) return; window.__gsm=true;
  function $(id){return document.getElementById(id);}
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function J(u){return fetch(u+(u.indexOf('?')<0?'?':'&')+'t='+Date.now()).then(function(r){return r.json();}).catch(function(){return null;});}

  /* ---------- 1. Lo importante ahora ---------- */
  var css=document.createElement('style');
  css.textContent='#gsImp{margin:10px 4px 12px;padding:12px 14px;border-radius:16px;border:1px solid var(--border,#334);background:rgba(15,23,42,.55)}'
   +'#gsImp .gs-t{font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;opacity:.75;margin-bottom:6px}'
   +'#gsImp .gs-i{display:flex;gap:10px;align-items:center;padding:8px 0;border-top:1px solid rgba(148,163,184,.15);cursor:pointer}'
   +'#gsImp .gs-i:first-of-type{border-top:0}#gsImp .gs-i b{font-weight:600}#gsImp .gs-i small{display:block;opacity:.75;font-size:.78rem}'
   +'#gsImp .gs-e{font-size:1.25rem;width:1.6em;text-align:center}#gsImp.gs-ok{border-color:rgba(74,222,128,.35)}'
   +'#gsImp .gs-i.alta{color:#fca5a5}#gsImp .gs-i.media{color:#fde68a}'
   +'.gs-qr{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.gs-qr button{border:1px solid rgba(56,189,248,.45);background:rgba(56,189,248,.08);color:inherit;border-radius:14px;padding:5px 11px;font-size:.8rem;cursor:pointer}'
   +'.gs-qr button:active{transform:scale(.96)}';
  document.head.appendChild(css);

  var iv=$('inicio-view'), caja=null;
  if(iv){ caja=document.createElement('div'); caja.id='gsImp'; caja.innerHTML='<div class="gs-t">Lo importante ahora</div><div class="gs-l">Revisando…</div>';
    var grid=iv.querySelector('.hi-grid'); iv.insertBefore(caja, grid||null); }

  function ir(tab){ try{ waixGo(tab); }catch(e){} }
  function ultimoMentor(ms){ for(var i=ms.length-1;i>=0;i--){ var d=ms[i].de; if(d==='grok-bot'||d==='cursor-waix-1') return {m:ms[i],i:i}; } return null; }
  function revisar(){
    if(!caja) return;
    Promise.all([J('/api/status'),J('/api/recursos'),J('/api/busy'),J('/api/consejo'),J('/api/ahorro')]).then(function(r){
      var st=r[0], rec=r[1], bz=r[2], co=r[3], ah=r[4], it=[];
      if(!st||st.online===false) it.push(['alta','📴','Waix no responde','Toque para ver el diagnóstico','waix']);
      if(rec && rec.bateria_pct!=null){
        if(!rec.bateria_carga && rec.bateria_pct<=25) it.push(['alta','🪫','Batería baja: '+rec.bateria_pct+' %','Conviene enchufar el teléfono (con poca batería se apaga solo)','']);
        else if(!rec.bateria_carga && rec.bateria_pct<=40) it.push(['media','🔋','Batería al '+rec.bateria_pct+' %','Sin cargar','']);
        if(rec.temp!=null && rec.temp>=42) it.push(['media','🌡️','Teléfono caliente ('+Math.round(rec.temp)+' °C)','Waix bajará el ritmo si sigue subiendo','']);
        if(rec.ram_pct>=93) it.push(['media','🧠','Memoria casi llena','Puede ir lento; en WAIX > Backstage está «Optimizar»','waix']);
      }
      var ms=(co&&co.mensajes)||[];
      if(ms.length){
        var u=ms[ms.length-1];
        if(u.de==='FitoGF'||u.de==='dueño') it.push(['','⏳','Su mensaje espera respuesta','Los mentores ya fueron avisados','consejo']);
        var um=ultimoMentor(ms);
        if(um){ var tx=String(um.m.texto||''), mOk=tx.match(/Necesita OK[^:]*:\**\s*([^\n]+)/i);
          if(mOk && !/^\s*(nada|ninguno|no)\b/i.test(mOk[1])) it.push(['media','✋','Un mentor espera su OK',mOk[1].replace(/[*`]/g,'').slice(0,110),'consejo']);
        }
        var n=0; for(var k=ms.length-1;k>=0&&k>ms.length-15;k--){ if(ms[k].de==='cursor-waix-1' && /destrabe/i.test(ms[k].texto||'')) n++; }
        if(n>=5) it.push(['','🛠️','Me trabé varias veces hoy','COMPOSER me está destrabando; GROK busca la causa','consejo']);
      }
      if(ah&&ah.on) it.push(['','🌙','Modo ahorro encendido','Trabajo más despacio','waix']);
      var ocupado=bz&&bz.busy, l=caja.querySelector('.gs-l');
      caja.classList.toggle('gs-ok', !it.length);
      if(!it.length){ l.innerHTML='<div class="gs-i"><span class="gs-e">✅</span><span><b>Todo en orden</b><small>'+(ocupado?'Estoy practicando por mi cuenta':'Estoy tranquilo')+'</small></span></div>'; return; }
      l.innerHTML=it.slice(0,4).map(function(x){return '<div class="gs-i '+x[0]+'" data-go="'+x[4]+'"><span class="gs-e">'+x[1]+'</span><span><b>'+esc(x[2])+'</b><small>'+esc(x[3])+'</small></span></div>';}).join('');
    });
  }
  if(caja){ caja.addEventListener('click',function(e){ var d=e.target.closest('.gs-i'); if(d&&d.dataset.go) ir(d.dataset.go); }); revisar(); setInterval(function(){ if(!document.hidden && iv.classList.contains('on')) revisar(); },30000);
    var _g=window.waixGo; if(typeof _g==='function') window.waixGo=function(t){ var r=_g.apply(this,arguments); if(t==='inicio') setTimeout(revisar,50); return r; }; }

  /* ---------- 4. Respuestas rápidas en el Consejo ---------- */
  var RAP=[['👍 Sí, hazlo','Sí, hazlo.'],['❓ Explícame más','Explícame más, en palabras simples.'],['⏰ Después','Después lo vemos, por ahora no.'],['✅ Ya lo probé, funciona','Ya lo probé y funciona.']];
  function mandar(txt, para){
    var T=$('consejoTexto'), P=$('consejoPara'); if(!T||typeof enviarConsejo!=='function') return;
    if(P){ P.value=para; try{P.dispatchEvent(new Event('change'));}catch(e){} }
    T.textContent=txt; try{enviarConsejo();}catch(e){ alert('No se envió: '+e); }
  }
  function ponerRapidas(){
    var L=$('consejoLista'); if(!L) return;
    var ns=L.querySelectorAll('.msg-c'); if(!ns.length) return;
    var u=ns[ns.length-1], de=u.getAttribute('data-de');
    if(de!=='grok-bot'&&de!=='cursor-waix-1') return;
    if(/destrabe/i.test(u.textContent)) return;
    if(u.querySelector('.gs-qr')) return;
    var d=document.createElement('div'); d.className='gs-qr';
    d.innerHTML=RAP.map(function(x,i){return '<button type="button" data-i="'+i+'">'+x[0]+'</button>';}).join('');
    d.addEventListener('click',function(e){ var b=e.target.closest('button'); if(!b) return; e.stopPropagation(); d.querySelectorAll('button').forEach(function(x){x.disabled=true;}); mandar(RAP[+b.dataset.i][1], de); });
    u.appendChild(d);
  }
  var L=$('consejoLista');
  if(L){ new MutationObserver(function(){ clearTimeout(window._gsQ); window._gsQ=setTimeout(ponerRapidas,80); }).observe(L,{childList:true}); ponerRapidas(); }
})();
