/* grok_sugerencias_consejo 28/11 (FitoGF 21:20 «también deben salir acá en el chat de mentores»).
   Chips sobre #consejoTexto: rápidas (💡) y luego Waix las genera con su modelo local (🧠). Tocar copia al cuadro (no envía). */
(function(){
  if(window.__gsugC) return; window.__gsugC=true;
  var LLM='http://127.0.0.1:8080/v1/chat/completions';
  var css=document.createElement('style');
  css.textContent='#gsugBarC{display:flex;gap:6px;overflow-x:auto;padding:4px 6px 6px;scrollbar-width:none;align-items:center}'
   +'#gsugBarC::-webkit-scrollbar{display:none}'
   +'#gsugBarC .gsug{flex:0 0 auto;max-width:78vw;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;border:1px solid var(--border,#334155);background:rgba(15,23,42,.6);color:var(--text,#e2e8f0);border-radius:16px;padding:6px 11px;font-size:.84rem;cursor:pointer}'
   +'#gsugBarC .gsug.ia{border-color:rgba(96,165,250,.55)}'
   +'#gsugBarC .gsugE{flex:0 0 auto;font-size:.75rem;opacity:.6;padding:0 2px}';
  document.head.appendChild(css);
  var bar=null, ultimo=null, ctrl=null, cache={};
  function asegurar(){
    if(bar&&document.body.contains(bar)) return bar;
    var row=document.querySelector('#consejoPanel .compose-row'); if(!row) return null;
    bar=document.createElement('div'); bar.id='gsugBarC'; row.parentNode.insertBefore(bar,row); return bar;
  }
  function limpiar(s){return String(s||'').replace(/^[\s\-\*•·\d\.\)\]"«“']+/,'').replace(/["»”']+$/,'').replace(/\*\*/g,'').trim();}
  function rapidas(m){
    if(!m) return ['¿Cómo va Waix?','¿Qué hicieron hoy?','¿Qué sigue?'];
    if(/\?\s*$/.test(m)||/¿/.test(m.slice(-200))) return ['Sí, hazlo','No, gracias','Explícame más simple'];
    if(/error|fall[óo]|no pude|no puedo|no funcion/i.test(m)) return ['Inténtalo de nuevo','¿Qué lo causó?','Explícame más simple'];
    return ['Gracias 👍','Ya lo probé, funciona','No funcionó'];
  }
  function pintar(lista, ia){
    var b=asegurar(); if(!b) return; b.innerHTML='';
    var e=document.createElement('span'); e.className='gsugE'; e.textContent=ia?'🧠':'💡'; e.title=ia?'Sugerencias creadas por Waix':'Sugerencias rápidas'; b.appendChild(e);
    lista.forEach(function(t){
      var c=document.createElement('button'); c.type='button'; c.className='gsug'+(ia?' ia':''); c.textContent=t;
      c.onclick=function(){
        var T=document.getElementById('consejoTexto'); if(!T) return;
        T.textContent=t; try{actualizarConsejoAccion();}catch(x){} T.focus();
        try{var r=document.createRange(); r.selectNodeContents(T); r.collapse(false); var s=getSelection(); s.removeAllRanges(); s.addRange(r);}catch(x){}
        try{var u=JSON.parse(localStorage.getItem('waixSugUso')||'[]'); u.push({t:t,ia:!!ia,c:1,a:String(ultimo||'').slice(0,200),h:new Date().toISOString()}); localStorage.setItem('waixSugUso',JSON.stringify(u.slice(-200)));}catch(x){}
      };
      b.appendChild(c);
    });
  }
  function ultimoMentor(){
    var ms=window._consejoMsgs||[]; if(!ms.length) return '';
    var m=ms[ms.length-1]; if(!m) return '';
    if(m.de=='FitoGF'||m.de=='dueño') return '';
    var t=String(m.texto||''); var p=t.indexOf('---detalles---'); if(p>=0) t=t.slice(0,p);
    return t.replace(/\*\*Para:\*\*[^\n]*\n?/i,'').trim();
  }
  function pedirWaix(m){
    if(cache[m]){pintar(cache[m],true);return;}
    if(ctrl) try{ctrl.abort();}catch(x){}
    ctrl=new AbortController(); var mio=ctrl; var to=setTimeout(function(){try{mio.abort();}catch(x){}},120000);
    var msgs=[{role:'system',content:'Un mentor le escribió a FitoGF. Escribe 3 respuestas MUY cortas y distintas (máximo 6 palabras) que FitoGF podría contestarle. Una por línea, sin numerar. Escribe SOLO en español, sin palabras de otros idiomas.\nEjemplo, si el mentor dijo «Listo, cierre y abra la app para probarlo»:\nGracias, ya lo pruebo\nFunciona bien\nNo veo el cambio'},
      {role:'user',content:'Mensaje del mentor: "'+m.slice(-500)+'"\nEscribe las 3 respuestas de FitoGF:'}];
    fetch(LLM,{method:'POST',headers:{'Content-Type':'application/json'},signal:mio.signal,body:JSON.stringify({messages:msgs,max_tokens:45,temperature:0.7,cache_prompt:false})})
    .then(function(r){return r.json();}).then(function(j){
      clearTimeout(to); if(mio!==ctrl||m!==ultimo) return;
      var tx=(((j||{}).choices||[])[0]||{}).message; tx=tx?tx.content:'';
      var vistos={}, out=[];
      String(tx||'').split(/\n|\|/).map(limpiar).filter(function(s){return s&&!/[Ѐ-ӿ؀-ۿ぀-ヿ㐀-鿿가-힯＀-￯]/.test(s);}).forEach(function(s){if(s.length>40){var c=s.lastIndexOf(' ',38);s=s.slice(0,c>12?c:38).replace(/[,;:.]+$/,'')+'…';}
        var k=s.toLowerCase(); if(s.length>=2&&s.length<=40&&!vistos[k]&&!/^(fitogf|respuesta|mentor)/i.test(s)){vistos[k]=1;out.push(s);}
      });
      if(out.length){var rq=rapidas(m);for(var i=0;out.length<3&&i<rq.length;i++){if(!vistos[rq[i].toLowerCase()])out.push(rq[i]);}out=out.slice(0,3);cache[m]=out;pintar(out,true);}
    }).catch(function(){clearTimeout(to);});
  }
  function revisar(){
    var p=document.getElementById('consejoPanel'); if(!p||p.style.display==='none') return;
    if(!asegurar()) return;
    var m=ultimoMentor();
    if(m===ultimo&&bar.childNodes.length) return;
    ultimo=m; pintar(rapidas(m),false); if(m) pedirWaix(m);
  }
  setInterval(revisar,3000);
})();
