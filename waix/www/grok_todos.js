/* grok-todos v3 28/11 17:10 (FitoGF 17:03 «aún no están correctamente fusionados»): cada mensaje de mentores se coloca en su lugar por hora, mezclado con la conversación de Waix (antes quedaban todos juntos al final).
   grok-todos v2 28/11 15:35 (FitoGF 15:28: "integrar todo el chat de mentores con el de Waix"): el Chat muestra toda la conversacion del Consejo (mensajes de FitoGF y respuestas de GROK/COMPOSER con sus detalles), en orden, sin duplicar lo escrito desde el Chat. */
(function(){
  if(window.__gtodos) return; window.__gtodos=true;
  var st=document.createElement('style');
  st.textContent='.msg.gt-mentor{border-left:3px solid #a78bfa;background:rgba(167,139,250,.10)}.msg.gt-fito{border-right:3px solid #a78bfa}.gt-ver{display:inline-block;margin-top:6px;font-size:.8rem;color:#a78bfa;cursor:pointer;text-decoration:underline}.gt-det{display:none;margin-top:6px;font-size:.85rem;white-space:pre-wrap;opacity:.9}.gt-det.on{display:block}';
  document.head.appendChild(st);
  var vistos={}; var primera=true;
  function nombre(de){ de=String(de||''); if(/grok/i.test(de)) return 'GROK'; if(/cursor|composer/i.test(de)) return 'COMPOSER'; if(/fito|due/i.test(de)) return 'FITO'; return ''; }
  function limpiar(t){ return String(t||'').replace(/^\*\*Para:\*\*[^\n]*\n?/i,'').replace(/^\*\*Asunto:\*\*[^\n]*\n?/im,'').trim(); }
  function partes(t){ t=limpiar(t); var p=t.split(/\n\s*-{3}\s*detalles\s*-{3}\s*\n?/i); return {corto:p[0].trim(), det:(p.slice(1).join('\n')||'').trim()}; }
  function norm(s){ return String(s||'').replace(/\s+/g,' ').trim().slice(0,80).toLowerCase(); }
  function yaEnChat(t){
    var n=norm(t); if(!n) return true;
    var us=document.querySelectorAll('#log .msg.user'); for(var i=us.length-1;i>=0&&i>=us.length-40;i--){ if(norm(us[i].textContent).indexOf(n.slice(0,60))>=0) return true; }
    return false;
  }
  function poner(m){
    var n=nombre(m.de); if(!n) return;
    var log=document.getElementById('log'); if(!log||typeof add!=='function') return;
    var abajo=(log.scrollHeight-log.scrollTop-log.clientHeight)<150;
    var d;
    if(n==='FITO'){
      var tx=limpiar(m.texto); if(yaEnChat(tx)) return;
      d=add('user',(tx.length>1500?tx.slice(0,1500)+'…':tx));
      if(d){ d.classList.add('gt-fito'); d.dataset.skip='1'; }
    } else {
      var p=partes(m.texto);
      d=add('bot','🧑‍🏫 **'+n+'**:\n\n'+(p.corto.length>2000?p.corto.slice(0,2000)+'…':p.corto));
      if(d){ d.classList.add('gt-mentor'); d.dataset.skip='1';
        if(p.det){ var dd=document.createElement('div'); dd.className='gt-det'; dd.textContent=p.det;
          var v=document.createElement('div'); v.className='gt-ver'; v.textContent='Ver detalles';
          v.onclick=function(){ dd.classList.toggle('on'); v.textContent=dd.classList.contains('on')?'Ocultar detalles':'Ver detalles'; };
          d.appendChild(v); d.appendChild(dd); } }
    }
    if(d){ var tt=Date.parse(m.hora||''); if(tt) d.dataset.t=String(tt/1000); colocar(d); }
    if(abajo) log.scrollTop=log.scrollHeight;
  }
  function colocar(d){
    var log=document.getElementById('log'); if(!log||!d||!d.dataset.t) return; var t=+d.dataset.t;
    var ms=log.querySelectorAll('.msg'); for(var i=0;i<ms.length;i++){ var x=ms[i]; if(x===d) continue; var tx=+(x.dataset.t||0); if(tx && tx>t){ if(d.nextSibling!==x) log.insertBefore(d,x); return; } }
  }
  function ordenarTodo(){ var log=document.getElementById('log'); if(!log) return; log.querySelectorAll('.msg.gt-mentor,.msg.gt-fito').forEach(colocar); }
  (function sellar(){ var log=document.getElementById('log'); if(!log) return;
    new MutationObserver(function(ml){ ml.forEach(function(mu){ mu.addedNodes.forEach(function(n){ if(n.nodeType===1&&n.classList&&n.classList.contains('msg')&&!n.dataset.t&&!n.dataset.skip&&!(n.classList.contains('gt-mentor')||n.classList.contains('gt-fito'))) n.dataset.t=String(Date.now()/1000); }); }); }).observe(log,{childList:true});
  })();
  function revisar(){
    fetch('/api/consejo').then(function(r){return r.json();}).then(function(j){
      var ms=((j&&j.mensajes)||[]).slice(); var ahora=Date.now();
      ms.sort(function(a,b){ return (Date.parse(a.hora||'')||0)-(Date.parse(b.hora||'')||0); });
      ms.forEach(function(m){
        var k=(m.hora||'')+'|'+(m.de||''); if(vistos[k]) return; vistos[k]=1;
        if(!nombre(m.de||'')) return;
        if(primera){ var t=Date.parse(m.hora||''); if(!(t>ahora-12*3600*1000)) return; }
        poner(m);
      });
      ordenarTodo();
      if(primera){ primera=false; var log=document.getElementById('log'); if(log) log.scrollTop=log.scrollHeight; }
    }).catch(function(){});
  }
  (function esperar(n){ var listo=false; try{ listo=!!lastHistT; }catch(e){} if(listo||n>20) revisar(); else setTimeout(function(){esperar(n+1);},500); })(0);
  setTimeout(ordenarTodo,8000);
  setInterval(function(){ if(!document.hidden) revisar(); },20000);
  window.gtRevisarMentores=revisar;
})();