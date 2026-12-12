/* grok-sinchips 28/11 14:58 (pedido de FitoGF): sin chips Waix/GROK/COMPOSER/Ambos; los mentores se eligen nombrándolos en el texto.
   Se ocultan también el ❔ y el 🔄 repetidos de la barra del Consejo (quedan los de la barra de arriba). */
(function(){
  if(window.__gsc) return; window.__gsc=true;
  var css=document.createElement('style');
  css.textContent='.gu-sel{display:none!important}#gqhBtn2{display:none!important}#consejoPanel button[onclick="cargarConsejo()"]{display:none!important}#consejoPara{display:none!important}';
  document.head.appendChild(css);
  function paraDe(t){
    t=String(t||'');
    var g=/\bgrok\b/i.test(t), c=/\b(composer|cursor)\b/i.test(t), m=/\b(mentores|ambos)\b/i.test(t);
    if(g&&!c&&!m) return 'grok-bot'; if(c&&!g&&!m) return 'cursor-waix-1'; if(g||c||m) return 'ambos'; return null;
  }
  window.guParaDe=paraDe;
  var s=document.getElementById('consejoPara');
  function ponerAmbos(){ if(s && s.value!=='ambos'){ s.value='ambos'; try{ s.dispatchEvent(new Event('change',{bubbles:true})); }catch(e){} } }
  ponerAmbos();
  var ct=document.getElementById('consejoTexto');
  if(ct) ct.setAttribute('data-placeholder','Escriba a los mentores (ponga GROK o COMPOSER en el texto para uno solo)…');
  /* Consejo: el destinatario sale del texto; sin nombres va a los dos */
  if(typeof window.enviarConsejo==='function'){
    var _ec=window.enviarConsejo;
    window.enviarConsejo=function(){
      var txt=ct?(ct.innerText||ct.textContent||''):'';
      if(s){ s.value=paraDe(txt)||'ambos'; }
      try{ return _ec.apply(this,arguments); } finally { if(s) s.value='ambos'; }
    };
  }
  /* Chat con Waix: si nombra a GROK o COMPOSER, el mensaje va al Consejo */
  if(typeof window.submitText==='function'){
    var _st=window.submitText;
    window.submitText=async function(){
      try{
        var I=(typeof inp!=='undefined')?inp:document.getElementById('inp'); var t=((I&&I.value)||'').trim(), p=paraDe(t);
        if(t && p && !(typeof pendingFile!=='undefined' && pendingFile)){
          I.value=''; try{autoResize(I);}catch(e){} try{actualizarChatAccion();}catch(e){}
          try{ add('user',t); }catch(e){}
          var nom={'grok-bot':'GROK','cursor-waix-1':'COMPOSER','ambos':'GROK y COMPOSER'}[p];
          var ack=null; try{ ack=add('bot','📨 Enviando a '+nom+'…'); }catch(e){}
          var lang='es'; try{ lang=_idiomaAlEnviar(t); }catch(e){}
          var r=await fetch('/api/consejo',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texto:t,para:p,adjuntos:[],idioma:lang})});
          var d=await r.json().catch(function(){return {};});
          var msg=d&&d.ok?('📨 Enviado a '+nom+'. La respuesta aparecerá aquí en el chat.'):('⚠️ No pude enviarlo a '+nom+'. Pruebe desde Consejo.');
          try{ add('bot',msg,ack); }catch(e){}
          try{ window._consejoPendienteRespuesta=true; _ajustarPollConsejo(); }catch(e){}
          return;
        }
      }catch(e){ try{ add('bot','⚠️ No pude enviarlo a los mentores: '+e.message); }catch(x){} return; }
      return _st.apply(this,arguments);
    };
  }
})();
