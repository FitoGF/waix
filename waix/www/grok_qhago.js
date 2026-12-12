/* grok-qhago 28/11 (FitoGF 13:00 «Sí, hazlo»): idea 2, botón «¿Qué hago ahora?».
   Un toque y responde en una línea qué falta y qué necesita de FitoGF. Sin internet, sin modelo: lee el estado de la app. */
(function(){
  if(window.__gqh) return; window.__gqh=true;
  function $(id){return document.getElementById(id);}
  function J(u){return fetch(u+(u.indexOf('?')<0?'?':'&')+'t='+Date.now()).then(function(r){return r.json();}).catch(function(){return null;});}
  var css=document.createElement('style');
  css.textContent='.gqhBtn{font-size:1rem}'
   +'.gqhBtn:active{transform:scale(.95)}'
   +'#gqhOut{position:fixed;left:12px;right:12px;top:64px;z-index:9991;padding:12px 14px;border-radius:16px;background:rgba(15,23,42,.97);border:1px solid rgba(56,189,248,.45);color:#f1f5f9;font-size:.92rem;line-height:1.35;box-shadow:0 6px 24px rgba(0,0,0,.5);display:none}'
   +'#gqhOut b{color:#7dd3fc}#gqhOut .gqh-go{margin-top:8px;display:flex;gap:8px}#gqhOut button{border:1px solid rgba(148,163,184,.4);background:transparent;color:inherit;border-radius:12px;padding:4px 10px;font-size:.8rem}';
  document.head.appendChild(css);
  function mk(id){ var x=document.createElement('button'); x.id=id; x.type='button'; x.className='btn-top gqhBtn'; x.textContent='❔'; x.title='¿Qué hago ahora?'; x.setAttribute('aria-label','¿Qué hago ahora?'); return x; }
  var o=document.createElement('div'); o.id='gqhOut'; document.body.appendChild(o);
  var bs=[];
  /* 28/11 21:05 FitoGF: el botón va dentro del chip de estado de GROK, esquina inferior derecha */
  css.textContent+='#chip-grok-bot{position:relative}#chip-grok-bot .gqhChip{position:absolute;right:8px;bottom:6px;width:22px;height:22px;padding:0;border-radius:50%;border:1px solid rgba(56,189,248,.5);background:rgba(15,23,42,.9);color:#7dd3fc;font-size:.85rem;line-height:20px;text-align:center;cursor:pointer;z-index:2}#consejoEstadoBar{align-items:stretch}#consejoEstadoBar>.mentor-chip{align-self:stretch;flex:1 1 0;min-width:0}';
  function ponerEnChip(){
    var ch=$('chip-grok-bot'); if(!ch) return false;
    if(ch.querySelector('.gqhChip')) return true;
    var b=mk('gqhBtn'); b.className='gqhChip'; ch.appendChild(b); bs.push(b); enganchar(b); return true;
  }
  function ir(t){ try{ waixGo(t); }catch(e){} }
  function ultimoMentor(ms){ for(var i=ms.length-1;i>=0;i--){ var d=ms[i].de; if(d==='grok-bot'||d==='cursor-waix-1') return ms[i]; } return null; }
  function limpiar(s){ return String(s||'').replace(/[*`#]/g,'').replace(/\s+/g,' ').trim(); }
  function pensar(){
    return Promise.all([J('/api/status'),J('/api/recursos'),J('/api/busy'),J('/api/consejo')]).then(function(r){
      var st=r[0], rec=r[1], bz=r[2], co=r[3], ms=(co&&co.mensajes)||[];
      if(!st||st.online===false) return ['Waix no responde. <b>Usted:</b> toque «Reiniciar Waix» en WAIX.','waix'];
      if(rec&&rec.bateria_pct!=null&&!rec.bateria_carga&&rec.bateria_pct<=25) return ['Batería al '+rec.bateria_pct+' %. <b>Usted:</b> enchufe el teléfono ahora.',''];
      var u=ms.length?ms[ms.length-1]:null;
      if(u&&(u.de==='FitoGF'||u.de==='dueño')) return ['Nada por ahora: los mentores están respondiendo su último mensaje.','consejo'];
      var m=ultimoMentor(ms);
      if(m){
        var tx=String(m.texto||''), ok=tx.match(/Necesita OK[^:]*:\**\s*([^\n]+)/i);
        if(ok && !/^\s*(nada|ninguno|no)\b/i.test(limpiar(ok[1]))) return ['Un mentor espera su OK: '+limpiar(ok[1]).slice(0,120),'consejo'];
        var arriba=limpiar(tx.split('---detalles---')[0]);
        if(/toque|pruebe|probar|recargar/i.test(arriba)) return ['Probar lo último que hizo '+(m.de==='grok-bot'?'GROK':'Manus')+' y decirle si funciona.','consejo'];
        if(/elija|¿|\?/.test(arriba.slice(-200))) return [(m.de==='grok-bot'?'GROK':'Manus')+' le hizo una pregunta: contestarla en el chat.','consejo'];
      }
      if(rec&&rec.ram_pct>=93) return ['Memoria casi llena. <b>Usted:</b> puede tocar «Optimizar» en WAIX > Backstage.','waix'];
      return idea((bz&&bz.busy)?'Estoy practicando solo y todo va bien.':'Todo en orden, sin un objetivo ahora.');
    });
  }
  var _ideas=null, _ideaAct=null;
  function idea(pre){
    var P=_ideas?Promise.resolve(_ideas):fetch('/ideas_waix.json?t='+Date.now()).then(function(r){return r.json();}).then(function(j){_ideas=(j&&j.ideas)||[];return _ideas;}).catch(function(){return [];});
    return P.then(function(L){
      if(!L.length){ _ideaAct=null; return ['Nada: '+pre+' Si quiere, mándele una tarea a Waix.','']; }
      var i=0; try{ i=(parseInt(localStorage.getItem('gqhIdea')||'0',10)||0)%L.length; localStorage.setItem('gqhIdea',String((i+1)%L.length)); }catch(e){}
      var d=L[i]; _ideaAct=d;
      return [pre+'<br>💡 <b>Idea para Waix ('+d.tipo+'):</b> '+d.t+(d.por?'<br><small>Para qué: '+d.por+'</small>':''),'','<button data-a="otra">Otra idea</button><button data-a="pedir">Pedirla</button>'];
    });
  }
  function pintar(x){
    o.innerHTML='<div>'+x[0]+'</div><div class="gqh-go">'+(x[1]?'<button data-g="'+x[1]+'">Ir</button>':'')+(x[2]||'')+'<button data-g="">Cerrar</button></div>';
    clearTimeout(t); t=setTimeout(function(){o.style.display='none';},x[2]?40000:20000);
  }
  var t=null;
  function enganchar(b){ b.addEventListener('click',function(e){ e.stopPropagation(); e.preventDefault();
    o.style.display='block'; o.innerHTML='Pensando…';
    pensar().then(pintar);
  }); }
  if(!ponerEnChip()){ var n=0, iv=setInterval(function(){ if(ponerEnChip()||++n>40) clearInterval(iv); },500); }
  setInterval(ponerEnChip,5000);
  o.addEventListener('click',function(e){ var k=e.target.closest('button'); if(!k) return; var a=k.dataset.a;
    if(a==='otra'){ e.stopPropagation(); idea('Otra opción:').then(pintar); return; }
    if(a==='pedir'){ e.stopPropagation(); o.style.display='none'; var d=_ideaAct; ir('consejo');
      /* 29/11 FitoGF: «Pedirla» no hacía nada: consejoTexto es contenteditable (no tiene .value) y waixGo podía no abrir el panel */
      setTimeout(function(){ try{ var P=$('consejoPanel'); if(P&&(!P.style.display||P.style.display==='none')&&typeof openConsejo==='function') openConsejo(); }catch(_){}
        var T=$('consejoTexto'); if(T&&d){ T.textContent='Quiero que Waix haga esto ('+d.tipo+'): '+d.t; T.focus();
          try{ var R=document.createRange(); R.selectNodeContents(T); R.collapse(false); var S=window.getSelection(); S.removeAllRanges(); S.addRange(R); }catch(_){}
          try{ actualizarConsejoAccion(); }catch(_){} } },400); return; }
    o.style.display='none'; if(k.dataset.g) ir(k.dataset.g); });
})();
