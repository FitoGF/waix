
(function(){
  if(window._waixDevMenu) return; window._waixDevMenu=true;
  var errs=[];
  window.addEventListener('error',function(e){ try{ errs.push(new Date().toLocaleTimeString()+' '+(e.message||'error')+(e.filename?' @'+e.filename.split('/').pop()+':'+e.lineno:'')); if(errs.length>15) errs.shift(); }catch(_){} });
  window.addEventListener('unhandledrejection',function(e){ try{ errs.push(new Date().toLocaleTimeString()+' promesa: '+String(e.reason&&e.reason.message||e.reason)); if(errs.length>15) errs.shift(); }catch(_){} });
  var timer=null,x0=0,y0=0,target=null,abierto=false,justOpened=0;
  function desc(el){
    if(!el||!el.tagName) return '';
    var s=el.tagName.toLowerCase(); if(el.id) s+='#'+el.id;
    if(el.className&&typeof el.className==='string') s+='.'+el.className.trim().split(/\s+/).slice(0,3).join('.');
    return s;
  }
  function panel(el){
    var cam=[]; var p=el;
    while(p&&p!==document.body){ if(p.id) cam.push(p.id); p=p.parentElement; }
    return cam.slice(0,4).join(' < ')||'(pantalla principal)';
  }
  function info(el){
    var t=((el&&(el.innerText||el.value||el.alt||el.title))||'').replace(/\s+/g,' ').trim().slice(0,240);
    var r=el&&el.getBoundingClientRect?el.getBoundingClientRect():null;
    return {elemento:desc(el), donde:panel(el), texto:t,
      pos:r?Math.round(r.left)+','+Math.round(r.top)+' '+Math.round(r.width)+'x'+Math.round(r.height):'',
      pantalla:window.innerWidth+'x'+window.innerHeight, hora:new Date().toLocaleString(), url:location.pathname+location.hash};
  }
  function infoTxt(i){ return 'Elemento: '+i.elemento+'\nDónde: '+i.donde+'\nTexto: '+(i.texto||'(sin texto)')+'\nPosición: '+i.pos+'\nPantalla: '+i.pantalla+'\nHora: '+i.hora; }
  function msg(t){ try{ if(typeof toast==='function'){ toast(t); return; } }catch(_){} alert(t); }
  function bk(){ var b=document.getElementById('devMenuBk'); if(!b){ b=document.createElement('div'); b.id='devMenuBk'; b.innerHTML='<div id="devMenu"></div>'; b.addEventListener('click',function(e){ if(e.target===b) cerrar(); }); document.body.appendChild(b); } return b; }
  function cerrar(){ abierto=false; var b=document.getElementById('devMenuBk'); if(b) b.style.display='none'; if(target) target.classList.remove('dm-mark'); }
  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  function abrir(el){
    target=el; abierto=true; justOpened=Date.now();
    try{ if(navigator.vibrate) navigator.vibrate(40); }catch(_){}
    if(el&&el.classList) el.classList.add('dm-mark');
    var i=info(el), b=bk(), m=document.getElementById('devMenu');
    m.innerHTML='<h3>🛠️ Menú de desarrollador</h3><div class="dm-info">'+esc(i.elemento)+' — '+esc(i.donde)+'</div>'+
      (window.waixDev?'<button data-a="editar">✏️ Editar este elemento</button>'+
      '<button data-a="mover">✋ Mover libremente</button>'+
      '<button data-a="cambios">🗂️ Mis cambios</button>'+
      '<button data-a="deshacer">↩️ Deshacer último cambio</button>'+
      '<button data-a="original">🧼 Volver al diseño original</button>'+
      '<button data-a="codigo">💻 Editor de código</button>':'')+
      '<button data-a="rev">📝 Enviar para revisión</button>'+
      '<button data-a="copiar">📋 Copiar datos del elemento</button>'+
      '<button data-a="errores">🐞 Ver errores recientes ('+errs.length+')</button>'+
      '<button data-a="recargar">🔄 Recargar la app</button>'+
      '<button data-a="cerrar">✖ Cerrar</button>';
    m.onclick=function(e){ var a=e.target&&e.target.getAttribute('data-a'); if(!a) return;
      if(a==='cerrar') cerrar();
      else if(window.waixDev && /^(editar|mover|cambios|deshacer|original|codigo)$/.test(a)){ var _el=target; cerrar(); window.waixDev[a](_el); }
      else if(a==='recargar') location.reload();
      else if(a==='copiar'){ var t=infoTxt(i); (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){msg('Copiado');},function(){prompt('Copie:',t);}); }
      else if(a==='errores'){ m.innerHTML='<h3>🐞 Errores recientes</h3><div class="dm-info" style="white-space:pre-wrap">'+esc(errs.join('\n')||'Sin errores desde que abrió la app.')+'</div><button data-a="cerrar">✖ Cerrar</button>'; }
      else if(a==='rev') formRev(i,m);
      else if(a==='enviar') enviar(i,m);
    };
    b.style.display='flex';
  }
  function formRev(i,m){
    m.innerHTML='<h3>📝 Enviar para revisión</h3><div class="dm-info">'+esc(i.elemento)+' — '+esc((i.texto||'').slice(0,80))+'</div>'+
      '<textarea id="dmNota" placeholder="¿Qué está mal o qué quiere cambiar? (opcional)"></textarea>'+
      '<select id="dmPara"><option value="grok-bot" selected>Para: Mentor GROK</option><option value="manus">Para: Manus</option><option value="ambos">Para: Ambos</option></select>'+
      '<button class="dm-ok" data-a="enviar">Enviar</button><button data-a="cerrar">Cancelar</button>';
  }
  function enviar(i,m){
    var nota=(document.getElementById('dmNota')||{}).value||'';
    var para=(document.getElementById('dmPara')||{}).value||'grok-bot';
    var t='🛠️ Revisión desde el menú de desarrollador\n'+(nota.trim()?nota.trim()+'\n':'(sin comentario)\n')+'\n'+infoTxt(i)+(errs.length?'\nÚltimos errores: '+errs.slice(-3).join(' | '):'');
    fetch('/api/consejo',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texto:t,para:para,adjuntos:[],idioma:'es'})})
      .then(function(r){return r.json().catch(function(){return {};}).then(function(j){ if(!r.ok||j.ok===false) throw new Error(j.error||'no se envió'); });})
      .then(function(){ cerrar(); msg('✅ Enviado al Consejo para revisión'); })
      .catch(function(e){ msg('❌ '+e.message); });
  }
  function pt(e){ return e.touches&&e.touches[0]?e.touches[0]:e; }
  function down(e){
    if(abierto) return;
    if(e.target&&e.target.closest&&e.target.closest('#devMenuBk')) return;
    var p=pt(e); x0=p.clientX; y0=p.clientY; var el=e.target;
    if(editable(el) && !(el.closest&&el.closest('select'))) return; /* 28/11 GROK: el selector de opciones tambien abre el menu dev (FitoGF 20:39) */
    tDown=Date.now(); document.documentElement.classList.add('dm-nosel');
    clearTimeout(timer); timer=setTimeout(function(){ timer=null; quitaNosel(); if(!el.isConnected){ el=document.elementFromPoint(x0,y0)||el; } abrir(el); },2000);
  }
  /* 28/11 GROK: evitar que Android abra 'copiar texto' antes de los 2 s (pedido FitoGF 19:55) */
  var tDown=0;
  function editable(el){ return !!(el&&el.closest&&el.closest('input,textarea,select,[contenteditable],[contenteditable=true]')); }
  function quitaNosel(){ document.documentElement.classList.remove('dm-nosel'); }
  (function(){ var st=document.createElement('style'); st.textContent='html.dm-nosel,html.dm-nosel *{-webkit-user-select:none!important;user-select:none!important;-webkit-touch-callout:none!important}'; document.head.appendChild(st); })();
  function mv(e){ if(!timer) return; var p=pt(e); if(Math.abs(p.clientX-x0)>12||Math.abs(p.clientY-y0)>12){ clearTimeout(timer); timer=null; quitaNosel(); } }
  function up(){ if(timer){ clearTimeout(timer); timer=null; } quitaNosel(); }
  function cancela(){ /* pointercancel: Android lo manda al mantener apretado; el fin real lo marca touchend */ }
  var ev=window.PointerEvent?['pointerdown','pointermove','pointerup','pointercancel']:['touchstart','touchmove','touchend','touchcancel'];
  document.addEventListener(ev[0],down,{capture:true,passive:true});
  document.addEventListener(ev[1],mv,{capture:true,passive:true});
  document.addEventListener(ev[2],up,{capture:true,passive:true});
  document.addEventListener(ev[3],ev[3]==='pointercancel'?cancela:up,{capture:true,passive:true});
  if(ev[0]==='pointerdown'){ document.addEventListener('touchmove',mv,{capture:true,passive:true}); document.addEventListener('touchend',up,{capture:true,passive:true}); document.addEventListener('touchcancel',up,{capture:true,passive:true}); }
  // tras abrir el menú, evitar el clic/menú nativo que dispara el mismo toque
  document.addEventListener('click',function(e){ if(Date.now()-justOpened<600 && !(e.target.closest&&e.target.closest('#devMenuBk'))){ e.preventDefault(); e.stopPropagation(); } },true);
  document.addEventListener('contextmenu',function(e){ if(timer||Date.now()-justOpened<1500||(!editable(e.target)&&Date.now()-tDown<2300)) e.preventDefault(); },true);
})();
