/* grok-portal 28/11 17:05 (FitoGF 16:58: «en todo momento el chat de waix sea el portal de comunicación global»):
   1) Todo lo que llevaba al Consejo (botones, ❔, «Lo importante ahora», cupo) ahora abre el Chat.
   2) Si lo último en el Chat es una respuesta de GROK o COMPOSER, lo que FitoGF escriba enseguida le llega a ese mentor (sin tener que nombrarlo). */
(function(){
  if(window.__gportal) return; window.__gportal=true;
  var st=document.createElement('style');
  st.textContent='#waixBottomNav button[data-tab="consejo"]{display:none!important}.gp-hint{font-size:.75rem;color:#a78bfa;padding:2px 10px}';
  document.head.appendChild(st);
  function alChat(){ try{ var log=document.getElementById('log'); if(log) log.scrollTop=log.scrollHeight; }catch(e){} try{ if(window.gtRevisarMentores) window.gtRevisarMentores(); }catch(e){} }
  if(typeof window.waixGo==='function'){
    var _go=window.waixGo;
    window.waixGo=function(tab){
      if(tab==='consejo'){ var r=_go.call(this,'chat'); setTimeout(alChat,80); return r; }
      return _go.apply(this,arguments);
    };
    if(window._waixTab==='consejo'){ try{ _go('chat'); }catch(e){} }
  }
  function ultimoMentor(){
    var ms=document.querySelectorAll('#log .msg'); if(!ms.length) return null;
    var u=ms[ms.length-1]; if(!u.classList.contains('gt-mentor')) return null;
    var tx=u.textContent||''; if(/COMPOSER/.test(tx.slice(0,40))) return 'cursor-waix-1'; if(/GROK/.test(tx.slice(0,40))) return 'grok-bot'; return null;
  }
  if(typeof window.submitText==='function'){
    var _st=window.submitText;
    window.submitText=async function(){
      try{
        var I=(typeof inp!=='undefined')?inp:document.getElementById('inp'); var t=((I&&I.value)||'').trim();
        var nombra=(typeof window.guParaDe==='function')?window.guParaDe(t):null;
        var p=(!nombra)?ultimoMentor():null;
        if(t && p && !(typeof pendingFile!=='undefined' && pendingFile)){
          I.value=''; try{autoResize(I);}catch(e){} try{actualizarChatAccion();}catch(e){}
          try{ add('user',t); }catch(e){}
          var nom=p==='grok-bot'?'GROK':'COMPOSER';
          var ack=null; try{ ack=add('bot','📨 Respondiendo a '+nom+'…'); }catch(e){}
          var lang='es'; try{ lang=_idiomaAlEnviar(t); }catch(e){}
          var r=await fetch('/api/consejo',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texto:t,para:p,adjuntos:[],idioma:lang})});
          var d=await r.json().catch(function(){return {};});
          try{ add('bot',d&&d.ok?('📨 Enviado a '+nom+'. Su respuesta aparecerá aquí mismo.'):('⚠️ No pude enviarlo a '+nom+'.'),ack); }catch(e){}
          try{ window._consejoPendienteRespuesta=true; _ajustarPollConsejo(); }catch(e){}
          return;
        }
      }catch(e){}
      return _st.apply(this,arguments);
    };
  }
})();
