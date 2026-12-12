/* grok_adivina 28/11 (FitoGF 13:07 «Sí, hazlo», idea 3): el chat adivina a quién va el mensaje y lo propone; nunca cambia solo */
(function(){
  if(window.__gAdiv) return; window.__gAdiv=true;
  function $(id){return document.getElementById(id);}
  var NOM={'waix':'Waix','grok-bot':'GROK','cursor-waix-1':'COMPOSER','ambos':'los dos mentores'};
  var R_AMBOS=/\b(los dos|ambos mentores|a los dos|ustedes dos)\b/i;
  var R_COMP=/\bcomposer\b/i;
  var R_GROK=/\bgrok\b/i;
  var R_CODIGO=/(c[oó]digo|programa|arregl|error|falla|no funciona|no anda|bot[oó]n|pantalla|apk|instal|app\b|aplicaci[oó]n|men[uú]|tapa|se trab|bug|script|archivo|python|javascript|html|servidor|actualiz|cambia(r|le)? (el|la|los|las)|mueve|agrega|quita|pon(er|le)? )/i;
  var R_CHARLA=/^(hola|buen(os|as)|qu[eé] tal|c[oó]mo est[aá]s|gracias)|(\bpractic|ejercicio|entren|cu[eé]ntame|chiste|adivinanza|juguemos|conversa|platica|qu[eé] (sabes|aprendiste)|c[oó]mo te sientes)/i;
  function adivina(t){
    t=String(t||'').trim(); if(t.length<6) return null;
    if(R_AMBOS.test(t)) return 'ambos';
    if(R_COMP.test(t)&&!R_GROK.test(t)) return 'cursor-waix-1';
    if(R_GROK.test(t)&&!R_COMP.test(t)) return 'grok-bot';
    if(/(\bpractic|ejercicio|entren)/i.test(t)) return 'waix';
    if(R_CODIGO.test(t)) return 'grok-bot';
    if(R_CHARLA.test(t)) return 'waix';
    return null;
  }
  function actual(){ if(window._waixTab!=='consejo') return 'waix'; var s=$('consejoPara'); return (s&&s.value)||'grok-bot'; }
  function texto(){
    if(actual()==='waix'){ var i=$('inp'); return i?i.value:''; }
    var T=$('consejoTexto'); return T?(typeof _consejoTextoPlano==='function'?_consejoTextoPlano(T):(T.innerText||'')):'';
  }
  var ignorado={}; // texto -> no volver a proponer para ese mensaje
  var chip=document.createElement('div'); chip.id='gAdivChip';
  chip.style.cssText='display:none;position:relative;margin:4px 10px;padding:6px 10px;border-radius:12px;background:#1e293b;border:1px solid #38bdf8;color:#e2e8f0;font-size:14px;align-items:center;gap:8px;flex-wrap:wrap';
  document.addEventListener('DOMContentLoaded',function(){},false);
  function colocar(){
    var anc=(actual()==='waix')?$('inp'):$('consejoTexto'); if(!anc) return false;
    var caja=anc.closest('form')||anc.parentNode; if(!caja||!caja.parentNode) return false;
    if(chip.nextSibling!==caja) caja.parentNode.insertBefore(chip, caja);
    return true;
  }
  function ocultar(){ chip.style.display='none'; chip._d=null; }
  function cambiar(d){
    var t=texto(); var desde=actual();
    if(desde==='waix'){ var i=$('inp'); if(i){ i.value=''; try{autoResize(i);actualizarChatAccion();}catch(e){} } }
    else { var T=$('consejoTexto'); if(T){ T.innerHTML=''; try{actualizarConsejoAccion();}catch(e){} } }
    ocultar();
    if(typeof window.guElegirContacto==='function') window.guElegirContacto(d);
    setTimeout(function(){
      if(d==='waix'){ var i=$('inp'); if(i){ i.value=t; try{autoResize(i);actualizarChatAccion();}catch(e){} i.focus(); } }
      else { var T=$('consejoTexto'); if(T){ T.textContent=t; try{actualizarConsejoAccion();}catch(e){} } }
    },120);
  }
  var tm=null;
  function revisar(){
    clearTimeout(tm); tm=setTimeout(function(){
      var t=texto(), a=actual(), d=adivina(t);
      if(!d || d===a || ignorado[t.slice(0,40)] || (a==='ambos'&&(d==='grok-bot'||d==='cursor-waix-1'))){ ocultar(); return; }
      if(!colocar()) return;
      if(chip._d!==d){
        chip.innerHTML='<span>💡 Esto parece para <b>'+NOM[d]+'</b>.</span>';
        var b1=document.createElement('button'); b1.type='button'; b1.textContent='Enviar a '+NOM[d].replace('los dos mentores','Ambos');
        b1.style.cssText='background:#38bdf8;color:#0f172a;border:0;border-radius:10px;padding:4px 10px;font-weight:600';
        b1.onclick=function(){ cambiar(d); };
        var b2=document.createElement('button'); b2.type='button'; b2.textContent='Dejar en '+(a==='waix'?'Waix':NOM[a].replace('los dos mentores','Ambos'));
        b2.style.cssText='background:transparent;color:#94a3b8;border:1px solid #475569;border-radius:10px;padding:4px 10px';
        b2.onclick=function(){ ignorado[texto().slice(0,40)]=1; ocultar(); };
        chip.appendChild(b1); chip.appendChild(b2); chip._d=d;
      }
      chip.style.display='flex';
    },700);
  }
  document.addEventListener('input',function(e){ var id=e.target&&e.target.id; if(id==='inp'||id==='consejoTexto') revisar(); },true);
  document.addEventListener('keyup',function(e){ if(e.target&&e.target.id==='consejoTexto') revisar(); },true);
  setInterval(function(){ if(chip.style.display!=='none' && !String(texto()).trim()) ocultar(); },1500);
  window.gAdivina=adivina;
})();
