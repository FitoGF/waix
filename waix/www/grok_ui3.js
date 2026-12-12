/* grok-ui3 28/11 (FitoGF: "mal acabado"): acabado final de la interfaz. */
(function(){
  if(window.__g3) return; window.__g3=true;
  var R=document.documentElement;
  function $(id){return document.getElementById(id);}
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}

  /* 1. medidas reales de cabecera y barra inferior (cambian con fuente grande y gestos) */
  var baseH=window.innerHeight;
  function medir(){
    var h=document.querySelector('body > header'), n=$('waixBottomNav');
    if(h) R.style.setProperty('--g3-head-h', Math.round(h.getBoundingClientRect().bottom)+'px');
    if(n && !document.body.classList.contains('g3-kb') && n.offsetHeight) R.style.setProperty('--waix-nav-h', n.offsetHeight+'px');
    var vv=window.visualViewport, alto=vv?vv.height:window.innerHeight;
    if(alto>baseH) baseH=alto;
    var kb=(baseH-alto)>150 && document.activeElement && /TEXTAREA|INPUT/.test(document.activeElement.tagName)||((baseH-alto)>150 && document.activeElement && document.activeElement.isContentEditable);
    document.body.classList.toggle('g3-kb', !!kb);
  }
  window.addEventListener('resize', medir);
  if(window.visualViewport) window.visualViewport.addEventListener('resize', medir);
  document.addEventListener('focusin', function(){setTimeout(medir,350);});
  document.addEventListener('focusout', function(){setTimeout(medir,350);});
  setTimeout(medir,0); setTimeout(medir,800); setInterval(medir,3000);

  /* 2. cambiar de pestaña cierra los paneles abiertos (Actividades, Backstage, etc.) */
  var _go=window.waixGo;
  if(typeof _go==='function'){
    window.waixGo=function(tab,opt){
      try{
        if($('actividadesPanel') && $('actividadesPanel').style.display!=='none' && typeof closeActividadesPanel==='function') closeActividadesPanel();
        ['misProyPanel','bibPanel','cuentasModal'].forEach(function(id){var e=$(id); if(e) e.style.display='none';});
        var bs=$('backstage'); if(bs && bs.classList.contains('on') && typeof toggleBackstage==='function') toggleBackstage();
      }catch(e){}
      var r=_go.apply(this, arguments);
      setTimeout(medir,50);
      return r;
    };
  }

  /* 3. Backstage: barra con título y vuelta a WAIX */
  var bs=$('backstage');
  if(bs && !$('g3BsBar')){
    var b=document.createElement('div'); b.id='g3BsBar'; b.className='g3-secbar';
    b.innerHTML='<button type="button" class="g3-back" aria-label="Volver">‹</button><b>🎭 Backstage</b><span style="flex:1"></span><small style="color:var(--muted)">lo que Waix hace por dentro</small>';
    b.querySelector('button').onclick=function(){ waixGo('waix'); };
    bs.insertBefore(b, bs.firstChild);
  }

  /* 4. Chat: ejercicios automáticos plegados, avisos de límite agrupados */
  var reTrain=/^\s*\[ENTRENAMIENTO\s*(\d+)\s*\/\s*(\d+)\]/i;
  var reTrain2=/Trabaja SOLO dentro de .*sandbox/i;
  var reLim=/L[íi]mite gratuito de las IAs alcanzado/i;
  function tipo(el){
    var s=el.dataset.src||el.textContent||'';
    if(el.classList.contains('user') && (reTrain.test(s)||reTrain2.test(s))) return 'train';
    if(!el.classList.contains('user') && reLim.test(s)) return 'lim';
    return '';
  }
  function plegarChat(){
    var log=$('log'); if(!log) return;
    var hijos=[].slice.call(log.children), grupo=[];
    function cerrar(){
      if(!grupo.length) return;
      var trains=grupo.filter(function(x){return x.t==='train';}), lims=grupo.filter(function(x){return x.t==='lim';});
      var firma=grupo.map(function(x){return (x.el.dataset.t||'')+x.t;}).join(',');
      var resumen=grupo[0].el.previousElementSibling;
      if(!(resumen && resumen.classList.contains('g3-auto'))){
        resumen=document.createElement('div'); resumen.className='g3-auto'; resumen.dataset.skip='1';
        log.insertBefore(resumen, grupo[0].el);
      }
      if(resumen.dataset.firma!==firma){
        resumen.dataset.firma=firma;
        var txt=trains.length?('🏋️ Waix practicó solo: '+trains.length+(trains.length>1?' ejercicios':' ejercicio')):'';
        if(lims.length) txt+=(txt?' · ':'')+'⚠️ la IA gratuita llegó a su límite'+(lims.length>1?(' '+lims.length+' veces'):'')+'; Waix vuelve a intentar solo';
        var det=grupo.map(function(x){
          var s=String(x.el.dataset.src||x.el.textContent||'').replace(/\/data\/data\/com\.termux\/files\/home\//g,'~/');
          return (x.t==='train'?'Ejercicio: ':(x.t==='resp'?'Respuesta de Waix: ':'Aviso: '))+s;}).join('\n\n');
        resumen.innerHTML='<div class="g3-l"><span>'+esc(txt)+'</span><button type="button" class="g3-mas">Más detalles</button></div><div class="g3-det">'+esc(det)+'</div>';
        resumen.querySelector('.g3-mas').onclick=function(){var ab=resumen.classList.toggle('abierto');this.textContent=ab?'Menos':'Más detalles';};
      }
      grupo.forEach(function(x){x.el.classList.add('g3-oculto');});
      grupo=[];
    }
    hijos.forEach(function(el){
      if(!el.classList || !el.classList.contains('msg')) return;
      if(el.classList.contains('g3-auto')) return;
      var t=tipo(el);
      if(!t && grupo.length && grupo[grupo.length-1].t==='train' && !el.classList.contains('user')) t='resp';
      if(t){ grupo.push({el:el,t:t}); }
      else if(el.style.display!=='none'){ cerrar(); }
    });
    cerrar();
    // saludo de bienvenida: solo si el chat está vacío
    try{ var W=(typeof WELCOME!=='undefined')?WELCOME:''; var reales=[].filter.call(log.children,function(n){return n.classList&&(n.classList.contains('msg')||n.classList.contains('g3-auto'))&&n.textContent.trim()!==W&&!(n.textContent.indexOf(W)===0);});
      if(W && reales.length) [].forEach.call(log.querySelectorAll('.msg.bot'),function(n){ if(n.textContent.indexOf(W)===0) n.remove(); }); }catch(e){}
    // resúmenes que quedaron sin mensajes (p. ej. tras limpiar el chat)
    [].slice.call(log.querySelectorAll('.g3-auto')).forEach(function(r){var n=r.nextElementSibling; if(!n||!n.classList.contains('g3-oculto')) r.remove();});
  }
  window.g3PlegarChat=plegarChat;
  var _plT=null;
  function plegarLuego(){ clearTimeout(_plT); _plT=setTimeout(function(){ var log=$('log'); var abajo=log&&(log.scrollHeight-log.scrollTop-log.clientHeight)<120; plegarChat(); if(abajo) log.scrollTop=log.scrollHeight; },60); }
  var lg=$('log');
  if(lg){ new MutationObserver(plegarLuego).observe(lg,{childList:true}); plegarChat(); setTimeout(function(){plegarChat(); lg.scrollTop=lg.scrollHeight;},1500); }

  /* 5. Consejo: muestra "Cargando…" y un error visible con Reintentar */
  var _cc=window.cargarConsejo;
  if(typeof _cc==='function'){
    window.cargarConsejo=function(){
      var L=$('consejoLista');
      if(L && !L.querySelector('.msg-c')) L.innerHTML='<div class="g3-cargando">Cargando los mensajes del Consejo…</div>';
      var r=_cc.apply(this, arguments);
      clearTimeout(window._g3CT);
      window._g3CT=setTimeout(function(){
        var L=$('consejoLista'), pie=$('consejoPie');
        if(L && !L.querySelector('.msg-c')){
          var err=pie && /Error/i.test(pie.textContent);
          if(err || L.querySelector('.g3-cargando')){
            L.innerHTML='<div class="g3-error">No pude cargar los mensajes del Consejo. Puede que Waix esté muy ocupado.<br><button type="button" class="chip">Reintentar</button></div>';
            L.querySelector('button').onclick=function(){ window.cargarConsejo(); };
          }
        }
      }, 15000);
      return r;
    };
  }

  /* 6. Backstage > Código: selector agrupado por carpeta, con buscador */
  var sel=$('codeFileSelect');
  if(sel && !$('g3FileBtn')){
    var btn=document.createElement('button'); btn.type='button'; btn.id='g3FileBtn'; btn.className='g3-filebtn'; btn.textContent='📄 Elegir archivo…';
    sel.parentNode.insertBefore(btn, sel);
    var pk=document.createElement('div'); pk.id='g3Pick';
    pk.innerHTML='<div class="g3p-caja"><div class="g3p-top"><input type="search" placeholder="Buscar archivo…" aria-label="Buscar archivo"><button type="button" class="chip">Cerrar</button></div><div class="g3p-lista"></div></div>';
    document.body.appendChild(pk);
    var inp=pk.querySelector('input'), lista=pk.querySelector('.g3p-lista');
    pk.querySelector('.g3p-top button').onclick=function(){pk.classList.remove('on');};
    pk.addEventListener('click', function(e){ if(e.target===pk) pk.classList.remove('on'); });
    var NOMBRES={'bin':'Programas de Waix','www':'Pantallas de la app','modulos':'Módulos y conocimientos'};
    function pintar(){
      var q=inp.value.trim().toLowerCase(), grupos={};
      [].forEach.call(sel.options, function(o){ if(!o.value) return; if(q && o.value.toLowerCase().indexOf(q)<0) return;
        var k=o.value.indexOf('/')>0?o.value.split('/')[0]:'otros'; (grupos[k]=grupos[k]||[]).push(o.value); });
      var ks=Object.keys(grupos).sort(function(a,b){var o=['www','bin','modulos'];var ia=o.indexOf(a),ib=o.indexOf(b);return (ia<0?9:ia)-(ib<0?9:ib)||a.localeCompare(b);});
      if(!ks.length){ lista.innerHTML='<div class="g3-cargando" style="animation:none">No hay archivos con ese nombre.</div>'; return; }
      lista.innerHTML=ks.map(function(k){
        return '<details'+(q||ks.length===1||grupos[k].indexOf(sel.value)>=0?' open':'')+'><summary>📁 '+esc(NOMBRES[k]||k)+' <small>('+grupos[k].length+')</small></summary>'+
          grupos[k].map(function(v){return '<button type="button" class="g3p-f'+(v===sel.value?' sel':'')+'" data-v="'+esc(v)+'">'+esc(v.split('/').slice(1).join('/')||v)+'</button>';}).join('')+'</details>';
      }).join('');
    }
    lista.addEventListener('click', function(e){ var f=e.target.closest('.g3p-f'); if(!f) return; sel.value=f.dataset.v; pk.classList.remove('on'); actualizarBtn(); try{loadCodeFile();}catch(_){} });
    inp.addEventListener('input', pintar);
    function actualizarBtn(){ btn.textContent='📄 '+(sel.value||'Elegir archivo…')+'  ▾'; }
    btn.onclick=function(){ inp.value=''; pintar(); pk.classList.add('on'); };
    new MutationObserver(actualizarBtn).observe(sel,{childList:true});
    sel.addEventListener('change', actualizarBtn);
    var _lcl=window.loadCodeList; if(typeof _lcl==='function') window.loadCodeList=function(){ return Promise.resolve(_lcl.apply(this,arguments)).then(function(x){actualizarBtn();return x;}); };
  }

  /* 6b. Actividades: el título de "En curso" sin texto técnico (el original queda en "Ver texto técnico") */
  function suavizar(){
    var hd=document.querySelector('#hiloCerebro > div:first-child'); if(!hd || hd.id) return;
    var t=hd.textContent||''; if(hd.dataset.g3===t) return;
    var nuevo='';
    if(/check fall|stdout|≠esperado/i.test(t)) nuevo='El intento no dio el resultado esperado. Waix prepara otro intento.';
    else if(/error=|File\s*"|Traceback|line \d+, in|Error\b.*\|/i.test(t)) nuevo='Hubo un error en el intento. Lo estoy corrigiendo.';
    if(!nuevo){ hd.dataset.g3=t; return; }
    hd.textContent=nuevo; hd.dataset.g3=nuevo;
    var d=document.createElement('details'); d.style.cssText='margin-top:6px;font-size:.75rem;opacity:.85';
    d.innerHTML='<summary style="cursor:pointer">Ver texto técnico</summary><pre style="white-space:pre-wrap;word-break:break-word;font-size:.72rem;margin-top:6px">'+esc(t)+'</pre>';
    hd.insertAdjacentElement('afterend', d);
  }
  var pant=$('enCursoPantalla');
  if(pant){ new MutationObserver(function(){ clearTimeout(window._g3sv); window._g3sv=setTimeout(suavizar,30); }).observe(pant,{childList:true,subtree:true,characterData:true}); }

  /* 7. Aviso de mensaje nuevo: abrir dentro de la app, sin salir */
  document.addEventListener('click', function(e){
    var a=e.target.closest && e.target.closest('#waixMsgBar a[href="/mensajes.html"]');
    if(a && typeof waixGo==='function'){ e.preventDefault(); waixGo('mensajes'); var b=$('waixMsgBar'); if(b) b.style.display='none'; }
  }, true);
})();

/* grok-unif 28/11 (FitoGF 09:55): cupo dentro del chip de estado, un solo menú y un solo chat con selector de contacto */
(function(){
  if(window.__gu) return; window.__gu=true;
  function $(id){return document.getElementById(id);}
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}

  /* 1. Cupo Premium dentro del chip de estado, en una línea; detalles técnicos detrás de "Más detalles" */
  window._pintarCupoPremiumBar=function(u){
    var el=$('cupoPremiumBar'); if(!el) return;
    if(!u){ el.innerHTML='<div class="cp-title"><span>Cupo Premium</span><span class="cp-pct">sin dato</span></div>'; return; }
    var pu=(u.pct_usado==null||u.pct_usado==='')?null:Math.max(0,Math.min(100,Number(u.pct_usado)));
    var ren=String(u.reinicio_texto||'').replace(/\(pedido[^)]*\)/ig,'').trim(); if(/pedido Fito|interno/i.test(ren)) ren='';
    var col=(pu==null)?'#94a3b8':(pu<70?'#4ade80':(pu<90?'#facc15':'#f87171'));
    el.innerHTML='<div class="cp-title"><span>Cupo Premium</span><span class="cp-pct">'+(pu==null?'—':pu+'% usado')+(ren?' · renueva '+esc(ren.replace(/\s+\d{1,2}:\d{2}$/,'')):'')+'</span></div>'
      +(pu==null?'':'<div class="cp-bar"><i style="width:'+pu+'%;background:'+col+'"></i></div>');
  };
  function armarChip(){
    var chip=$('chip-mentores'), cp=$('cupoPremiumBar'), body=chip&&chip.querySelector('.mc-mentores-body');
    if(!chip||!body) return;
    if(cp && cp.parentNode!==chip){ chip.insertBefore(cp, body); }
    if(!$('guMasDet')){
      var b=document.createElement('button'); b.type='button'; b.id='guMasDet'; b.className='gu-masdet'; b.textContent='Más detalles';
      b.onclick=function(e){ e.stopPropagation(); var ab=chip.classList.toggle('gu-det'); b.textContent=ab?'Menos detalles':'Más detalles'; };
      body.appendChild(b);
      var idi=$('consejoIdioma');
      if(idi){ var fila=document.createElement('div'); fila.className='gu-idioma'; fila.innerHTML='<span>Idioma del Consejo</span>'; fila.addEventListener('click',function(e){e.stopPropagation();}); fila.appendChild(idi); body.appendChild(fila); }
    }
  }
  armarChip();
  try{ if(window._usoMent && typeof _pintarCuposEnChips==='function') _pintarCuposEnChips(); }catch(e){}

  /* 3. Un solo chat: elijo con quién hablo (Waix, GROK, COMPOSER o ambos mentores) */
  var CONTACTOS=[['waix','🤖 Waix'],['grok-bot','GROK'],['cursor-waix-1','COMPOSER'],['ambos','👥 Ambos']];
  var PH={'grok-bot':'Escriba a GROK…','cursor-waix-1':'Escriba a COMPOSER…','ambos':'Escriba a los dos mentores…'};
  function actual(){
    if(window._waixTab!=='consejo') return 'waix';
    var s=$('consejoPara'); return (s&&s.value)||'grok-bot';
  }
  function crearSel(){
    var d=document.createElement('div'); d.className='gu-sel'; d.setAttribute('role','tablist'); d.setAttribute('aria-label','¿Con quién quiere conversar?');
    d.innerHTML=CONTACTOS.map(function(c){return '<button type="button" role="tab" data-c="'+c[0]+'">'+c[1]+'</button>';}).join('');
    d.addEventListener('click',function(e){ var b=e.target.closest('button[data-c]'); if(b) elegir(b.dataset.c); });
    return d;
  }
  var selChat=crearSel(), selCons=crearSel();
  var cv=$('chat-view'); if(cv) cv.insertBefore(selChat, cv.firstChild);
  var cpTop=$('consejoPanel') && $('consejoPanel').firstElementChild;
  if(cpTop){ cpTop.classList.add('gu-top'); cpTop.insertBefore(selCons, cpTop.firstChild); }
  function pintarSel(){
    var a=actual();
    [selChat,selCons].forEach(function(s){ [].forEach.call(s.children,function(b){ var on=b.dataset.c===a; b.classList.toggle('on',on); b.setAttribute('aria-selected',on?'true':'false'); }); });
    var t=$('consejoTexto'); if(t && a!=='waix') t.setAttribute('data-placeholder', PH[a]||PH['grok-bot']);
  }
  function quien(m){
    var de=String(m&&m.de||'');
    if(/grok-bot/i.test(de)) return 'g';
    if(/cursor-waix-1/i.test(de)) return 'c';
    if(de==='FitoGF'||de==='dueño'){
      var p=(String(m.texto||'').match(/\*\*Para:\*\*\s*([^\n]*)/i)||[])[1]||'';
      var g=/grok/i.test(p), c=/composer|cursor/i.test(p);
      if(g&&!c) return 'fg'; if(c&&!g) return 'fc'; return 'fa';
    }
    return 'o';
  }
  var VER={'grok-bot':{g:1,fg:1,fa:1,o:1},'cursor-waix-1':{c:1,fc:1,fa:1,o:1}};
  function filtrar(bajar){
    var L=$('consejoLista'); if(!L) return;
    var a=actual(), v=VER[a], msgs=window._consejoMsgs||[], vis=0;
    [].forEach.call(L.querySelectorAll('.msg-c'),function(el){
      var m=msgs[parseInt(el.getAttribute('data-i'),10)];
      var ok=!v || !m || !!v[quien(m)];
      el.classList.toggle('gu-oculto',!ok); if(ok) vis++;
    });
    var vac=L.querySelector('.gu-vacio');
    if(L.querySelector('.msg-c') && !vis){ if(!vac){ vac=document.createElement('div'); vac.className='gu-vacio g3-cargando'; vac.style.animation='none'; L.appendChild(vac);} vac.textContent='Todavía no hay mensajes con '+(a==='cursor-waix-1'?'COMPOSER':'GROK')+'. Escriba abajo para empezar.'; }
    else if(vac) vac.remove();
    if(bajar) L.scrollTop=L.scrollHeight;
  }
  window.guFiltrarConsejo=filtrar;
  var Lc=$('consejoLista');
  if(Lc) new MutationObserver(function(m){ if(m.some(function(x){return [].some.call(x.addedNodes,function(n){return n.classList&&n.classList.contains('msg-c');});})) filtrar(false); }).observe(Lc,{childList:true});
  function elegir(c){
    if(c==='waix'){ waixGo('chat'); pintarSel(); return; }
    var s=$('consejoPara');
    if(s && s.value!==c){ s.value=c; try{ s.dispatchEvent(new Event('change',{bubbles:true})); }catch(e){} }
    if(window._waixTab!=='consejo') waixGo('consejo'); 
    pintarSel(); filtrar(true);
    setTimeout(function(){ var t=$('consejoTexto'); if(t && !('ontouchstart' in window)) t.focus(); },50);
  }
  window.guElegirContacto=elegir;

  /* barra inferior: "Chat" queda encendido también cuando hablo con los mentores */
  var _go=window.waixGo;
  if(typeof _go==='function'){
    window.waixGo=function(tab){
      var r=_go.apply(this, arguments);
      try{
        if(window._waixTab==='consejo'){ var b=document.querySelector('#waixBottomNav button[data-tab="chat"]'); if(b) b.classList.add('on'); }
        armarChip(); pintarSel(); if(window._waixTab==='consejo') filtrar(false);
      }catch(e){}
      return r;
    };
  }
  pintarSel();
  if(window._waixTab==='consejo'){ var b0=document.querySelector('#waixBottomNav button[data-tab="chat"]'); if(b0) b0.classList.add('on'); }
})();

/* grok-cupo 28/11 20:55 (FitoGF: «No se está actualizando en tiempo real»): usar el dato más reciente y refrescar solo */
(function(){
  if(window.__gcupo) return; window.__gcupo=true;
  function t(u){ var x=Date.parse((u&&u.actualizado)||''); return isNaN(x)?0:x; }
  window._cupoPremiumUnificado=function(d){
    d=d||{}; var c=[d.premium,d.grok_bot,d.cursor_waix_1].filter(function(u){return u&&u.pct_usado!=null&&u.pct_usado!==''&&!u.estimado;});
    if(!c.length) return d.premium||d.grok_bot||d.cursor_waix_1||null;
    c.sort(function(a,b){return t(b)-t(a);}); return c[0];
  };
  try{ if(window._usoMent && typeof _pintarCuposEnChips==='function') _pintarCuposEnChips(); }catch(e){}
  setInterval(function(){ if(document.hidden) return; try{ if(typeof cargarUsoMentores==='function') cargarUsoMentores(); }catch(e){} }, 20000);
})();
