/* grok_sugerencias 28/11 (FitoGF 21:14 «respuestas inteligentes encima del recuadro de escritura, generadas por WAIX, así aprende»).
   Chips sobre #inp: primero ideas rápidas sin modelo; luego Waix las genera con su modelo local (llama-server 127.0.0.1:8080) y se marcan 🧠.
   Tocar un chip lo pone en el cuadro (no envía). Lo elegido se guarda en localStorage 'waixSugUso' para aprender. */
(function(){
  if(window.__gsug) return; window.__gsug=true;
  var LLM='http://127.0.0.1:8080/v1/chat/completions';
  var css=document.createElement('style');
  css.textContent='#gsugBar{display:flex;gap:6px;overflow-x:auto;padding:4px 6px 6px;scrollbar-width:none;align-items:center}'
   +'#gsugBar::-webkit-scrollbar{display:none}'
   +'#gsugBar .gsug{flex:0 0 auto;max-width:78vw;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;border:1px solid var(--border,#334155);background:rgba(15,23,42,.6);color:var(--text,#e2e8f0);border-radius:16px;padding:6px 11px;font-size:.84rem;cursor:pointer}'
   +'#gsugBar .gsug.ia{border-color:rgba(96,165,250,.55)}'
   +'#gsugBar .gsugE{flex:0 0 auto;font-size:.75rem;opacity:.6;padding:0 2px}';
  document.head.appendChild(css);
  function $(id){return document.getElementById(id);}
  var bar=null, ultimo='', ctrl=null, tmr=null, cache={};
  function asegurar(){
    if(bar&&document.body.contains(bar)) return bar;
    var ib=document.querySelector('#chat-view .input-bar'); if(!ib) return null;
    bar=document.createElement('div'); bar.id='gsugBar';
    ib.parentNode.insertBefore(bar, ib); return bar;
  }
  function limpiar(s){return String(s||'').replace(/^[\s\-\*•·\d\.\)\]"«“']+/,'').replace(/["»”']+$/,'').replace(/\*\*/g,'').trim();}
  function rapidas(m){
    if(!m) return ['¿Cómo vas?','¿Qué aprendiste hoy?','Muéstrame tu progreso'];
    if(/\?\s*$/.test(m)||/¿/.test(m.slice(-160))) return ['Sí, hazlo','No, gracias','Explícame más simple'];
    if(/error|fall[óo]|no pude|no puedo/i.test(m)) return ['Inténtalo de nuevo','¿Qué causó el error?','Pide una pista'];
    return ['Gracias 👍','¿Qué sigue?','Explícame más simple'];
  }
  function pintar(lista, ia){
    var b=asegurar(); if(!b) return;
    b.innerHTML='';
    var e=document.createElement('span'); e.className='gsugE'; e.textContent=ia?'🧠':'💡'; e.title=ia?'Sugerencias creadas por Waix':'Sugerencias rápidas (estoy pensando…)'; b.appendChild(e);
    lista.forEach(function(t){
      var c=document.createElement('button'); c.type='button'; c.className='gsug'+(ia?' ia':''); c.textContent=t;
      c.onclick=function(){
        var inp=$('inp'); if(!inp) return;
        inp.value=t; try{autoResize(inp);}catch(x){} try{actualizarChatAccion();}catch(x){} inp.focus();
        try{var u=JSON.parse(localStorage.getItem('waixSugUso')||'[]'); u.push({t:t,ia:!!ia,a:ultimo.slice(0,200),h:new Date().toISOString()}); localStorage.setItem('waixSugUso',JSON.stringify(u.slice(-200)));}catch(x){}
      };
      b.appendChild(c);
    });
  }
  function ultimoBot(){
    var log=$('log'); if(!log) return '';
    var ms=log.querySelectorAll('.msg.bot');
    for(var i=ms.length-1;i>=0;i--){
      var t=(ms[i].dataset.src||ms[i].textContent||'').trim();
      if(!t||/^(✅ Recibido|⏳ En cola|🐝 Consultando)/.test(t)||ms[i].style.opacity==='0.7') return null;
      return t;
    }
    return '';
  }
  function pedirWaix(m){
    if(cache[m]){pintar(cache[m],true);return;}
    if(ctrl) try{ctrl.abort();}catch(x){}
    ctrl=new AbortController(); var mio=ctrl; var to=setTimeout(function(){try{mio.abort();}catch(x){}},120000);
    var msgs=[{role:'system',content:'Eres Waix. Escribe 3 respuestas MUY cortas y distintas (máximo 6 palabras) que FitoGF podría contestarte. Una por línea, sin numerar. Escribe SOLO en español, sin palabras de otros idiomas. No repitas tu mensaje.\nEjemplo, si dijiste «Aprobé el paso 3»:\n¡Bien hecho!\n¿Qué sigue?\nMuéstrame el resultado'},
      {role:'user',content:'Tu último mensaje fue: "'+m.slice(-500)+'"\nEscribe las 3 respuestas de FitoGF:'}];
    fetch(LLM,{method:'POST',headers:{'Content-Type':'application/json'},signal:mio.signal,body:JSON.stringify({messages:msgs,max_tokens:45,temperature:0.7,cache_prompt:false})})
    .then(function(r){return r.json();}).then(function(j){
      clearTimeout(to); if(mio!==ctrl||m!==ultimo) return;
      var tx=(((j||{}).choices||[])[0]||{}).message; tx=tx?tx.content:'';
      var vistos={}, out=[];
      String(tx||'').split(/\n|\|/).map(limpiar).filter(function(s){return s&&!/[Ѐ-ӿ؀-ۿ぀-ヿ㐀-鿿가-힯＀-￯]/.test(s);}).forEach(function(s){if(s.length>40){var c=s.lastIndexOf(' ',38);s=s.slice(0,c>12?c:38).replace(/[,;:.]+$/,'')+'…';}
        var k=s.toLowerCase(); if(s.length>=2&&s.length<=40&&!vistos[k]&&!/^(fitogf|respuesta)/i.test(s)){vistos[k]=1;out.push(s);}
      });
      if(out.length){var rq=rapidas(m);for(var i=0;out.length<3&&i<rq.length;i++){if(!vistos[rq[i].toLowerCase()])out.push(rq[i]);}out=out.slice(0,3);cache[m]=out;pintar(out,true);}
    }).catch(function(){clearTimeout(to);});
  }
  function revisar(){
    var m=ultimoBot(); if(m===null) return;
    if(m===ultimo&&bar&&bar.childNodes.length) return;
    ultimo=m; pintar(rapidas(m),false); if(m) pedirWaix(m);
  }
  function iniciar(){
    var log=$('log'); if(!log||!asegurar()){setTimeout(iniciar,1500);return;}
    new MutationObserver(function(){clearTimeout(tmr);tmr=setTimeout(revisar,1800);}).observe(log,{childList:true,subtree:true,characterData:true});
    revisar();
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',iniciar); else iniciar();
})();
