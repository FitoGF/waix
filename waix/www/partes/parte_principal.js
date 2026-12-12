
var _consejoT=null;
function _escC(t){return String(t).replace(/[&<>]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;"}[c];});}
function _fmtC(t){t=_escC(t);t=t.replace(/(^|\n)&gt;\s([^\n]*)/g,function(_,a,b){return a+'<div class="cita-ref">'+b+'</div>';});t=t.replace(/`~\/\.waix\/equipo\/adjuntos\/([^`]+)`/g,function(x,n){return '<a href="/api/consejo/adjunto?f='+encodeURIComponent(n)+'" target="_blank">📎 '+n+'</a>';}).replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*([^*]+)\*\*/g,'<b>$1</b>');return t.replace(/\n/g,'<br>');}
function _barraUso(n,c,u){
  if(!u||u.pct_usado==null) return '<div><b style="color:'+c+'">'+n+'</b>: '+_escC((u&&u.nota)||'sin dato')+'</div>';
  var pu=Math.max(0,Math.min(100,Number(u.pct_usado))), pl=(100-pu).toFixed(1), col=pu<70?'#4ade80':(pu<90?'#facc15':'#f87171');
  return '<div><b style="color:'+c+'">'+n+'</b>: '+pu+'% usado · <b>'+pl+'% restante</b>'+(u.reinicio_texto?' · reinicia '+_escC(u.reinicio_texto):'')
    +'<div style="height:5px; background:#334155; border-radius:3px; margin-top:2px;"><div style="height:5px; width:'+pu+'%; background:'+col+'; border-radius:3px;"></div></div></div>';
}
function _cupoResumenHtml(u){
  if(!u) return '<div class="mc-cupo-txt">cupo —</div>';
  if(u.pct_usado==null || u.pct_usado===''){
    var t=String(u.nota||u.ciclo_aparente||'sin dato');
    if(t.length>28) t=t.slice(0,26)+'…';
    return '<div class="mc-cupo-txt">'+_escC(t)+'</div>';
  }
  var pu=Math.max(0,Math.min(100,Number(u.pct_usado)));
  if(isNaN(pu)) return '<div class="mc-cupo-txt">cupo —</div>';
  var col=pu<70?'#4ade80':(pu<90?'#facc15':'#f87171');
  var tag=(u.estimado===true||u.estimado===1||u.estimado==='true')?' <span style="opacity:.75;font-size:0.65rem">est.</span>':'';
  return '<div class="mc-cupo-txt">'+pu+'%'+tag+'</div><div class="mc-bar"><i style="width:'+pu+'%;background:'+col+'"></i></div>';
}
function _cupoDetalleHtml(u){
  if(!u) return '<div><b>Cupo:</b> sin dato</div>';
  var bits=[];
  if(u.pct_usado!=null && u.pct_usado!==''){
    var pu=Math.max(0,Math.min(100,Number(u.pct_usado)));
    if(!isNaN(pu)){
      var est=(u.estimado===true||u.estimado===1||u.estimado==='true');
      bits.push('<div><b>Cupo:</b> '+pu+'% usado · '+(100-pu).toFixed(1)+'% restante'+(est?' · <b>estimado</b>':' · real')+'</div>');
      if(est && u.pct_real!=null) bits.push('<div><b>Última captura real:</b> '+_escC(String(u.pct_real))+'% ('+_escC(String(u.captura_hora||''))+')</div>');
      if(est && u.ritmo_pct_por_hora!=null) bits.push('<div><b>Ritmo:</b> ~'+_escC(String(u.ritmo_pct_por_hora))+' %/h</div>');
    }
  } else {
    bits.push('<div><b>Cupo:</b> sin %</div>');
  }
  if(u.modo_ahorro===true || u.modo_ahorro===1 || u.modo_ahorro==='true'){
    bits.push('<div><b>Modo ahorro:</b> activo'+(u.umbral_ahorro!=null?' (umbral '+_escC(String(u.umbral_ahorro))+'%)':'')+'</div>');
  }
  if(u.reinicio_texto) bits.push('<div><b>Reinicio:</b> '+_escC(u.reinicio_texto)+'</div>');
  if(u.ciclo_aparente) bits.push('<div><b>Ciclo:</b> '+_escC(String(u.ciclo_aparente))+'</div>');
  if(u.nota) bits.push('<div><b>Nota:</b> '+_escC(String(u.nota))+'</div>');
  if(u.fuente) bits.push('<div><b>Fuente:</b> '+_escC(String(u.fuente))+'</div>');
  return bits.join('')||'<div><b>Cupo:</b> —</div>';
}
function _cupoHtml(u, color){ return _cupoResumenHtml(u); }

function _aplicarVersionesMentores(d){
  try{
    function soloVer(v, fallback){
      v=String(v==null||v===''?fallback:v);
      var m=v.match(/(\d+(?:\.\d+)?)/);
      return m?m[1]:v;
    }
    var map={
      'grok-bot': soloVer(d&&d.grok_bot&&d.grok_bot.version, '4.7'),
      'cursor-waix-1': soloVer(d&&d.cursor_waix_1&&d.cursor_waix_1.version, '2.5')
    };
    ['grok-bot','cursor-waix-1'].forEach(function(id){
      var el=document.getElementById('ver-'+id); if(!el) return;
      el.textContent = map[id] ? ('· '+map[id]) : '';
    });
  }catch(e){}
}
function cargarUsoMentores(){
  fetch('/uso_mentores.json?t='+Date.now()).then(function(r){return r.json();}).then(function(d){_aplicarVersionesMentores(d);
    window._usoMent=d||{};
    try{ _pintarCuposEnChips(); }catch(e){}
    var el=document.getElementById('consejoUso');
    if(el) el.innerHTML='';
  }).catch(function(){ window._usoMent=window._usoMent||{}; });
}
function _cupoPremiumUnificado(d){
  d=d||{};
  // el dato más reciente gana (premium, grok_bot o cursor_waix_1 comparten el mismo plan)
  try{ var _c=[d.premium,d.grok_bot,d.cursor_waix_1].filter(function(x){return x&&x.pct_usado!=null&&!x.estimado&&x.actualizado;});
    _c.sort(function(a,b){return Date.parse(b.actualizado)-Date.parse(a.actualizado);});
    if(_c[0]) return _c[0]; }catch(e){}
  if(d.premium && (d.premium.pct_usado!=null || d.premium.nota)) return d.premium;
  // mismo plan Premium: preferir el que tenga reinicio semanal fresco
  var g=d.grok_bot||{}, c=d.cursor_waix_1||{};
  if(g.reinicio || g.reinicio_texto) return g;
  if(c.reinicio || c.reinicio_texto) return c;
  if(g.pct_usado!=null && !g.estimado) return g;
  if(c.pct_usado!=null && !c.estimado) return c;
  return g.pct_usado!=null?g:c;
}
function _pintarCupoPremiumBar(u){
  var el=document.getElementById('cupoPremiumBar'); if(!el) return;
  if(!u){ el.textContent='Cupo Premium: sin dato'; return; }
  var pu=(u.pct_usado==null||u.pct_usado==='')?null:Math.max(0,Math.min(100,Number(u.pct_usado)));
  var ren=String(u.reinicio_texto||'').replace(/\(pedido[^)]*\)/ig,'').trim(); if(/pedido Fito|interno/i.test(ren)) ren='';
  var col=(pu==null)?'#94a3b8':(pu<70?'#4ade80':(pu<90?'#facc15':'#f87171'));
  var pctTxt=(pu==null)?'—':(pu+'%');
  var bar=(pu==null)?'':('<div class="cp-bar"><i style="width:'+pu+'%;background:'+col+'"></i></div>');
  el.innerHTML='<div class="cp-title"><span><b>Cupo Premium</b></span><span class="cp-pct">'+pctTxt+' usado</span></div>'
    +(ren?('<div class="cp-ren">Renueva '+_escC(String(ren))+'</div>'):'')+bar;
}
function _pintarCuposEnChips(){
  var d=window._usoMent||{};
  var uni=_cupoPremiumUnificado(d);
  try{ _pintarCupoPremiumBar(uni); }catch(e){}
  var map={'grok-bot':d.grok_bot,'cursor-waix-1':d.cursor_waix_1};
  Object.keys(map).forEach(function(id){
    var el=document.getElementById('chip-'+id); if(!el) return;
    var u=map[id]||{};
    var ahorro=!!(u.modo_ahorro===true || u.modo_ahorro===1 || u.modo_ahorro==='true');
    var base=uni||u;
    var sin=!!(base.sin_cupo===true || base.sin_cupo===1 || Number(base.pct_usado)>=99.5);
    if(ahorro && !sin) el.classList.add('modo-ahorro'); else el.classList.remove('modo-ahorro');
    var badge=el.querySelector('.mc-ahorro');
    var row=el.querySelector('.mc-sub');
    if(ahorro && !sin){
      if(!badge && row){ badge=document.createElement('span'); badge.className='mc-ahorro'; badge.textContent='modo ahorro'; row.appendChild(badge); }
      else if(badge){ badge.textContent='modo ahorro'; }
    } else if(badge){ badge.remove(); }
    var cup=el.querySelector('.mc-cupo'); if(cup) cup.innerHTML='';
    var det=el.querySelector('.mc-det');
    if(det){
      if(det.getAttribute('data-base')!=null){
        det.innerHTML=det.getAttribute('data-base')+_cupoDetalleHtml(uni||u);
      }
    }
  });
}
// 15/11/2026 (pedido de FitoGF): botón 🔊 también en los mensajes de los mentores
async function speakConsejo(i,btn){
  var m=(window._consejoMsgs||[])[i]; if(!m) return;
  var t=(_nombreMentor(m.de)+' dice: '+String(m.texto).replace(/^\*\*Para:\*\*.*$/m,'')).replace(/```[\s\S]*?```/g,'').replace(/[`*#>]/g,'').replace(/~\/[\w.\/-]+/g,'').trim();
  if(btn){btn.disabled=true;btn.textContent='⏳';}
  try{
    var r=await fetch('/api/speak',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({text:t,mentor:(m.de==='grok-bot'||m.de==='cursor-waix-1')?m.de:undefined,voice:(function(){var de=m.de||''; if(de==='grok-bot'||de==='cursor-waix-1') return vozDeMentor(de); return localStorage.getItem('waix_voice')||'es-ES-AlvaroNeural';})(),rate:(function(){var de=m.de||''; if(de==='grok-bot'||de==='cursor-waix-1') return rateDeMentor(de); return rateDeWaix();})(),play:false,mode:'detallado',lang:(localStorage.getItem('waix_lang')||'es-MX')})});
    var j=await r.json();
    if(j.url){ await playSpk(j.url); if(typeof toast=='function') toast('🔊 Escuchando'); }
    else if(typeof toast=='function') toast('❌ '+(j.error||'Error al generar audio'));
  }catch(e){ if(typeof toast=='function') toast('❌ Error: '+e.message); }
  finally{ if(btn){btn.disabled=false;btn.textContent='🔊';} }
}
// 16/11/2026 (pedido de FitoGF): botón «Más detalles» en cada mensaje de mentor.
// Si el mentor escribió una parte larga después de la línea ---detalles---, se muestra/oculta;
// si no, el botón le pide al mentor que lo explique mejor en el Consejo.
function _partesC(t){var k=String(t||'').split(/\n\s*-{3}\s*detalles\s*-{3}\s*\n/i);return [k[0],k.slice(1).join('\n')];}
function _esRuidoConsejo(line){
  var L=String(line||'').trim();
  if(!L) return false;
  return /(\.bak\b|\/waix\/www\/|~\/\.waix\/|^\*\*PR:\*\*|^\*?\*?Bak:|Bak:\s*`|PR:\s*ninguno|index\.html\.bak|mensajes\.html\.bak|waix-ui-build|Build meta|content="20\d{6}|#inicio|#chat|#consejo|#mensajes|#waix|\bSPA\b|\biframe\b|waixGo|waixBottomNav|\bhash\b|build\s*`?20\d{6}|fase\s*[A-E]\b|\bPixel\b|~\/waix|validados\s+\d|\/\d+|papelera|Inventario completo)/i.test(L)
    || (/^\s*-\s/.test(L) && /(\.bak|PR:|\/waix\/|pixel|restart-api|bak-ui|SPA|iframe|hash|#inicio|waixGo)/i.test(L))
    || /^\*\*Falta:\*\*/i.test(L);
}
function _sanearCuerpoConsejo(corto, det){
  var keep=[], noise=[];
  String(corto||'').split(/\n/).forEach(function(line){
    if(_esRuidoConsejo(line)) noise.push(line);
    else if(/`[^`]+`/.test(line) && /(bak|index\.html|\/waix\/|fase |build )/i.test(line)) noise.push(line);
    else keep.push(line);
  });
  var d=String(det||'');
  if(noise.length) d=(d?d+'\n':'')+noise.join('\n');
  var k=keep.join('\n').replace(/\n{3,}/g,'\n\n').trim();
  if(!k && d) k='Listo: avancé en la interfaz. Toque «Más detalles» si quiere el detalle técnico.';
  return [k, d];
}
function editarMsgConsejo(i){
  var m=(window._consejoMsgs||[])[i]; if(!m||!m.hora){toast('Sin id de mensaje');return;}
  if(!(m.de==='FitoGF'||m.de==='dueño')){toast('Solo puede editar sus mensajes');return;}
  var actual=String(m.texto||'');
  // 22/11/2026 (pedido de FitoGF): editor grande en vez del cuadro de una sola linea.
  var vie=document.getElementById('editorConsejo'); if(vie) vie.remove();
  var ov=document.createElement('div'); ov.id='editorConsejo';
  ov.style.cssText='position:fixed;inset:0;z-index:99999;background:rgba(0,0,0,.7);display:flex;align-items:center;justify-content:center;padding:12px';
  ov.innerHTML='<div style="background:#1b1f27;border:1px solid #3a4150;border-radius:14px;width:100%;max-width:640px;max-height:92vh;display:flex;flex-direction:column;padding:12px;gap:10px">'+
    '<div style="font-weight:600;color:#e6e6e6">✏️ Editar mensaje</div>'+
    '<textarea id="editorConsejoTxt" style="flex:1;min-height:45vh;width:100%;box-sizing:border-box;resize:vertical;background:#0f1218;color:#f0f0f0;border:1px solid #3a4150;border-radius:10px;padding:10px;font-size:16px;line-height:1.4"></textarea>'+
    '<div style="display:flex;gap:10px;justify-content:flex-end">'+
    '<button id="editorConsejoNo" style="padding:10px 16px;border-radius:10px;border:1px solid #3a4150;background:transparent;color:#ccc;font-size:15px">Cancelar</button>'+
    '<button id="editorConsejoSi" style="padding:10px 16px;border-radius:10px;border:0;background:#2e7d5b;color:#fff;font-size:15px">Guardar</button></div></div>';
  document.body.appendChild(ov);
  var ta=document.getElementById('editorConsejoTxt'); ta.value=actual;
  setTimeout(function(){ta.focus();},50);
  document.getElementById('editorConsejoNo').onclick=function(){ov.remove();};
  document.getElementById('editorConsejoSi').onclick=function(){
    var txt=String(ta.value); if(!txt.trim()){toast('Texto vacío');return;}
    if(txt===actual){ov.remove();return;}
    this.disabled=true; this.textContent='⏳';
    fetch('/api/consejo/editar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({hora:m.hora,de:m.de,texto:txt})})
      .then(function(r){return r.json();}).then(function(j){
        if(!j.ok){toast('❌ '+(j.error||'no se pudo editar'));var b=document.getElementById('editorConsejoSi');if(b){b.disabled=false;b.textContent='Guardar';}return;}
        ov.remove(); window._consejoFirma=null; cargarConsejo(); toast('Mensaje editado');
      }).catch(function(e){toast('❌ '+e);var b=document.getElementById('editorConsejoSi');if(b){b.disabled=false;b.textContent='Guardar';}});
  };
}
function borrarMsgConsejo(i){
  var m=(window._consejoMsgs||[])[i]; if(!m||!m.hora){toast('Sin id de mensaje');return;}
  if(!(m.de==='FitoGF'||m.de==='dueño')){toast('Solo puede borrar sus mensajes');return;}
  if(!confirm('¿Borrar este mensaje del consejo?')) return;
  fetch('/api/consejo/borrar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({hora:m.hora,de:m.de})})
    .then(function(r){return r.json();}).then(function(j){
      if(!j.ok){toast('❌ '+(j.error||'no se pudo borrar'));return;}
      window._consejoFirma=null; cargarConsejo(); toast('Mensaje borrado');
    }).catch(function(e){toast('❌ '+e);});
}
function detallesConsejo(i,btn){
  var d=document.getElementById('detC'+i);
  if(d){var ab=d.style.display=='none';d.style.display=ab?'block':'none';btn.textContent=ab?'📖 Menos detalles':'📖 Más detalles';window._detAb=window._detAb||{};if(ab)window._detAb[i]=1;else delete window._detAb[i];return;}
  var m=(window._consejoMsgs||[])[i]; if(!m) return;
  var h=(m.hora||'').replace('T',' ').slice(11,16);
  if(!confirm('¿Pedirle a '+_nombreMentor(m.de)+' que explique mejor su mensaje de las '+h+'?')) return;
  btn.disabled=true; btn.textContent='⏳ Pidiendo…';
  fetch('/api/consejo',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texto:'📖 Más detalles, por favor: explíqueme con calma y en palabras sencillas su mensaje de las '+h+'.',para:m.de,adjuntos:[]})})
   .then(function(r){return r.json();}).then(function(j){btn.textContent=j.ok?'✅ Pedido':'❌ No se envió';cargarConsejo();})
   .catch(function(){btn.disabled=false;btn.textContent='❌ No se envió';});
}

function _nombreMentor(id){
  var m={'grok-bot':'GROK','cursor-waix-1':'COMPOSER','CURSOR':'COMPOSER','COMPOSER':'COMPOSER'};
  return m[id]||id;
}

/* 19/11 FitoGF: deslizar mensaje del Consejo para citar / responder con referencia */
window._citaConsejo=null;
window._citasConsejo=[];
function esSwipe(dx, dy, umbral){
  umbral = (umbral==null)?40:umbral;
  return Math.abs(dx) >= umbral && Math.abs(dy) < Math.abs(dx) * 0.75;
}
function textoCita(texto, max){
  max = max||120;
  var t = String(texto||'');
  // Quitar cabeceras de línea ANTES de aplastar saltos (si no, **Para:**.* se come todo el mensaje)
  t = t.replace(/^\*\*Para:\*\*[^\n]*/gim,'').replace(/^\*\*Idioma:\*\*[^\n]*/gim,'');
  t = t.replace(/^📎\s*Adjuntos:[^\n]*/gim,'');
  t = t.replace(/\n+/g,' ').replace(/\s+/g,' ').trim();
  if(t.length>max) t=t.slice(0,max)+'…';
  return t;
}
function _escHtml(s){
  return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function _keyCita(c){
  return String((c&&c.de)||'')+'|' + String((c&&c.hora)||'')+'|' + String((c&&c.texto)||'');
}
function _syncCitaAlias(){
  var arr=window._citasConsejo||[];
  window._citaConsejo=arr.length?arr[arr.length-1]:null;
}
function renderCitasConsejo(){
  var arr=window._citasConsejo||[];
  var box=document.getElementById('citaBox');
  var list=document.getElementById('citaList');
  if(!box) return;
  if(!arr.length){
    box.classList.remove('on');
    if(list) list.innerHTML='';
    _syncCitaAlias();
    return;
  }
  box.classList.add('on');
  if(list){
    list.innerHTML=arr.map(function(c,i){
      var who=_escHtml(c.who||c.de||'');
      var h=_escHtml(c.hora||'');
      var tx=_escHtml(c.texto||'(sin texto)');
      return '<div class="cita-item" data-i="'+i+'">'
        +'<div class="cita-ibar"></div>'
        +'<div class="cita-ibody"><div class="cita-who">'+who+(h?(' · '+h):'')+'</div>'
        +'<div class="cita-txt">'+tx+'</div></div>'
        +'<button type="button" class="cita-ix" title="Quitar esta cita" onclick="quitarCitaConsejo('+i+')">×</button>'
        +'</div>';
    }).join('');
  }
  _syncCitaAlias();
  try{ box.scrollIntoView({block:'nearest', behavior:'smooth'}); }catch(e){}
  box.style.outline='2px solid #60a5fa';
  setTimeout(function(){ try{ box.style.outline=''; }catch(e){} }, 700);
}
function limpiarCitaConsejo(){
  window._citasConsejo=[];
  window._citaConsejo=null;
  renderCitasConsejo();
  var w=document.getElementById('citaWho'); if(w) w.textContent='';
  var t=document.getElementById('citaTxt'); if(t) t.textContent='';
}
function quitarCitaConsejo(i){
  var arr=window._citasConsejo||[];
  if(i<0||i>=arr.length) return;
  arr.splice(i,1);
  window._citasConsejo=arr;
  renderCitasConsejo();
}
function citarMensajeConsejo(m){
  if(!m) return;
  var who=_nombreMentor(m.de||'')|| (m.de||'');
  var h=(m.hora||'').replace('T',' ').slice(11,16);
  var corto=textoCita(_partesC(m.texto||'')[0]||'');
  if(!corto){ corto=textoCita(m.texto||'')||'(sin texto)'; }
  var c={de:m.de||'', who:who, hora:h, texto:corto, i:m.i};
  window._citasConsejo=window._citasConsejo||[];
  var k=_keyCita(c);
  var dup=window._citasConsejo.some(function(x){ return _keyCita(x)===k; });
  if(!dup){
    window._citasConsejo.push(c);
    if(window._citasConsejo.length>8) window._citasConsejo=window._citasConsejo.slice(-8);
  }
  renderCitasConsejo();
  try{ if(typeof toast==='function') toast(dup?'Ya estaba citada':('Citas: '+window._citasConsejo.length)); }catch(e){}
  try{ var T=document.getElementById('consejoTexto'); if(T) T.focus(); }catch(e){}
}
function armarMensajeConsejo(citas, texto){
  texto=String(texto||'');
  // compat: objeto único o array
  var arr=[];
  if(Array.isArray(citas)) arr=citas;
  else if(citas && citas.texto) arr=[citas];
  else if(window._citasConsejo && window._citasConsejo.length) arr=window._citasConsejo;
  if(!arr.length) return texto;
  var refs=arr.map(function(cita){
    return '> '+cita.who+(cita.hora?(' · '+cita.hora):'')+': '+cita.texto;
  }).join('\n');
  return refs+'\n\n'+texto;
}
function activarSwipeConsejo(el, alCitar){
  if(!el || el._swipeOn) return; el._swipeOn=1;
  var x0=0,y0=0, tracking=false, horiz=false;
  function fromBtn(t){
    try{ return t && t.closest && t.closest('.msg-c-citar'); }catch(e){ return null; }
  }
  function pt(e){
    if(e.touches&&e.touches[0]) return e.touches[0];
    if(e.changedTouches&&e.changedTouches[0]) return e.changedTouches[0];
    return e;
  }
  function start(e){
    if(fromBtn(e.target)) return; // no capturar el botón citar
    var p=pt(e); if(!p) return;
    x0=p.clientX; y0=p.clientY; tracking=true; horiz=false;
    el.classList.add('swiping');
  }
  function move(e){
    if(!tracking) return;
    var p=pt(e); if(!p) return;
    var dx=p.clientX-x0, dy=p.clientY-y0;
    if(!horiz){
      if(Math.abs(dx)<8 && Math.abs(dy)<8) return;
      if(Math.abs(dx)<=Math.abs(dy)){ tracking=false; el.style.transform=''; el.classList.remove('swiping'); return; }
      horiz=true;
    }
    try{ e.preventDefault(); }catch(_e){}
    var limited=Math.max(-88, Math.min(88, dx));
    el.style.transform='translateX('+limited+'px)';
  }
  function end(e){
    if(!tracking && !horiz){ el.style.transform=''; el.classList.remove('swiping'); return; }
    var p=pt(e);
    var dx=p?(p.clientX-x0):0, dy=p?(p.clientY-y0):0;
    el.style.transform=''; el.classList.remove('swiping');
    var ok=horiz && esSwipe(dx,dy);
    tracking=false; horiz=false;
    if(ok){ try{ alCitar(); if(typeof toast==='function') toast('Cita lista'); }catch(_e){} }
  }
  // Un solo sistema de eventos: Pointer si existe, si no touch
  if(window.PointerEvent){
    el.addEventListener('pointerdown', start);
    el.addEventListener('pointermove', move, {passive:false});
    el.addEventListener('pointerup', end);
    el.addEventListener('pointercancel', end);
  } else {
    el.addEventListener('touchstart', start, {passive:true});
    el.addEventListener('touchmove', move, {passive:false});
    el.addEventListener('touchend', end);
    el.addEventListener('touchcancel', end);
  }
}


/* 19/11 FitoGF: timer regresivo en chip COMPOSER hasta la próxima revisión (cada 5 min) */
function _proximaRevisionMs(){
  var n=new Date();
  var m=n.getMinutes(), s=n.getSeconds(), ms=n.getMilliseconds();
  var nextMin = (Math.floor(m/5)+1)*5;
  var t=new Date(n.getTime());
  if(nextMin>=60){ t.setHours(t.getHours()+1); t.setMinutes(0,0,0); }
  else { t.setMinutes(nextMin,0,0); }
  // si estamos exactamente en el borde, mostrar 5:00 ciclo siguiente ya calculado
  return t.getTime();
}
function _fmtTimer(ms){
  if(ms<0) ms=0;
  var sec=Math.floor(ms/1000);
  var mm=Math.floor(sec/60), ss=sec%60;
  return mm+':'+String(ss).padStart(2,'0');
}
function _tickTimerComposer(){
  try{
    var el=document.getElementById('timer-cursor-waix-1'); if(!el) return;
    var left=_proximaRevisionMs()-Date.now();
    if(left<0) left=0;
    el.textContent=_fmtTimer(left);
  }catch(e){}
}
if(!window._timerComposerInt){
  window._timerComposerInt=setInterval(_tickTimerComposer, 1000);
  try{_tickTimerComposer();}catch(e){}
}

function cargarConsejo(){
  cargarUsoMentores(); if(!window._usoMentT) window._usoMentT=setInterval(function(){try{cargarUsoMentores();}catch(e){}},30000); try{cargarEstadoMentores();}catch(e){}
  fetch('/api/consejo').then(function(r){return r.json();}).then(function(d){
    var L=document.getElementById('consejoLista'); var abajo=(L.scrollHeight-L.scrollTop-L.clientHeight)<80;
    var col={'grok-bot':'#38bdf8','cursor-waix-1':'#a78bfa'};
    // 16/11 (pedido de FitoGF): no redibujar si no hay mensajes nuevos, y mantener abiertos los «Más detalles»
    var _firma=JSON.stringify(d.mensajes||[]); if(window._consejoFirma===_firma){document.getElementById('consejoPie').textContent=(d.total||0)+' mensajes · actualizado '+new Date().toLocaleTimeString(); try{window._consejoPendienteRespuesta=_msgFitoSinRespuesta(d.mensajes||window._consejoMsgs);_ajustarPollConsejo();}catch(e){} return;}
    window._consejoFirma=_firma; var _ab=window._detAb||{};
    window._consejoMsgs=d.mensajes||[];
    window._consejoPendienteRespuesta=_msgFitoSinRespuesta(window._consejoMsgs);
    try{_detectarDesdeCanal(window._consejoMsgs);}catch(e){}
    try{_ajustarPollConsejo();}catch(e){}
    L.innerHTML=(d.mensajes||[]).map(function(m,i){
      var der=(m.de=='FitoGF'||m.de=='dueño');
      var whoCls=(m.de=='grok-bot')?'msg-grok':(m.de=='cursor-waix-1'?'msg-composer':(der?'msg-fito':''));
      var c=col[m.de]||(der?'#34d399':'#94a3b8');
      var partes=_sanearCuerpoConsejo(_partesC(m.texto)[0], _partesC(m.texto)[1]);
      var corto=String(partes[0]||'').replace(/\*\*Para:\*\*\s*cursor-waix-1/gi,'**Para:** COMPOSER').replace(/\*\*Para:\*\*\s*CURSOR\b/gi,'**Para:** COMPOSER').replace(/\*\*Para:\*\*\s*grok-bot/gi,'**Para:** GROK');
      var det=partes[1]||'';
      var showDetBtn=!!det;
      return '<div class="msg-c '+whoCls+'" data-i="'+i+'" data-hora="'+_escC(m.hora||'')+'" data-de="'+_escC(m.de||'')+'" style="align-self:'+(der?'flex-end':'flex-start')+';">'
        +'<div class="msg-meta" style="color:'+c+'"><b>'+_escC(_nombreMentor(m.de))+'</b> · '+_escC((m.hora||'').replace('T',' ').slice(0,16))+'</div>'
        +'<div class="msg-body">'+_fmtC(corto)+'</div>'
        +(det?'<div class="msg-det" id="detC'+i+'" style="display:'+(_ab[i]?'block':'none')+';">'+_fmtC(det)+'</div>':'')
        +(der
          ?'<div class="msg-editbar msg-actions"><button type="button" title="Editar" onclick="editarMsgConsejo('+i+')">✎</button><button type="button" title="Borrar" onclick="borrarMsgConsejo('+i+')">🗑</button></div>'
          :'<div class="msg-actions"><button type="button" title="Escuchar" onclick="speakConsejo('+i+',this)">🔊</button>'
          +(showDetBtn?'<button type="button" title="Más detalles" onclick="detallesConsejo('+i+',this)">'+(_ab[i]?'📖 Menos':'📖 Más detalles')+'</button>':'')
          +'</div>')+'</div>';
    }).join('') || '<div style="opacity:0.6">Aún no hay mensajes.</div>';
    document.getElementById('consejoPie').textContent=(d.total||0)+' mensajes · actualizado '+new Date().toLocaleTimeString();
    
    try{
      var nodes=L.querySelectorAll('.msg-c');
      for(var k=0;k<nodes.length;k++){
        (function(el){
          var ii=parseInt(el.getAttribute('data-i'),10);
          activarSwipeConsejo(el, function(){ citarMensajeConsejo((window._consejoMsgs||[])[ii]); });
        })(nodes[k]);
      }
    }catch(e){}
    if(abajo) L.scrollTop=L.scrollHeight;
  }).catch(function(e){document.getElementById('consejoPie').textContent='Error al cargar: '+e;});
}
// 16/11 (FitoGF): se pueden sumar archivos de a uno; cada toque en 📎 agrega a la lista
window._adjC=window._adjC||[];

/* 18/11 FitoGF: recortar imagen (canvas) o video/audio (ffmpeg vía API) al pegar/adjuntar */
function _blobFromDataUrl(dataUrl, nombre, mime){
  var b64=dataUrl.split(',')[1]||''; var bin=atob(b64); var arr=new Uint8Array(bin.length);
  for(var i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i);
  try{return new File([arr], nombre,{type:mime});}catch(e){var b=new Blob([arr],{type:mime}); b.name=nombre; return b;}
}
function abrirVistaPreviaAdj(src){
  var o=document.getElementById('prevAdjO'); if(o) o.remove();
  if(window._prevAdjPop){ try{window.removeEventListener('popstate', window._prevAdjPop);}catch(e){} window._prevAdjPop=null; }
  o=document.createElement('div'); o.id='prevAdjO';
  o.style.cssText='position:fixed;inset:0;z-index:100000;background:rgba(0,0,0,.85);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:12px';
  var bar=document.createElement('div'); bar.style.cssText='position:fixed;top:10px;right:10px;z-index:100001;';
  var btn=document.createElement('button'); btn.type='button'; btn.textContent='✖ Volver';
  btn.style.cssText='padding:10px 14px;border-radius:8px;border:1px solid #94a3b8;background:#1e293b;color:#f8fafc;font-weight:600';
  bar.appendChild(btn); o.appendChild(bar);
  var img=document.createElement('img'); img.src=src; img.style.cssText='max-width:96vw;max-height:85vh;object-fit:contain;border-radius:8px';
  o.appendChild(img); document.body.appendChild(o);
  var closed=false, pushed=false, ignorePop=false;
  function cerrar(fromPop){
    if(closed) return; closed=true;
    try{ if(window._prevAdjPop){ window.removeEventListener('popstate', window._prevAdjPop); window._prevAdjPop=null; } }catch(e){}
    try{ o.remove(); }catch(e){}
    if(!fromPop && pushed){ ignorePop=true; try{ history.back(); }catch(e){ ignorePop=false; } }
  }
  window._prevAdjPop=function(){ if(ignorePop){ ignorePop=false; return; } if(document.getElementById('prevAdjO')) cerrar(true); };
  window.addEventListener('popstate', window._prevAdjPop);
  try{ history.pushState({waixPrevAdj:1}, ''); pushed=true; }catch(e){ pushed=false; }
  btn.onclick=function(){ cerrar(false); };
  o.addEventListener('click', function(ev){ if(ev.target===o) cerrar(false); });
}
function abrirEditorRecorte(origen, idx){
  var f = (origen==='chat') ? pendingFile : (window._adjC||[])[idx];
  if(!f) return;
  var ty=f.type||'';
  var o=document.getElementById('recorteO'); if(o) o.remove();
  if(window._recortePop){ try{window.removeEventListener('popstate', window._recortePop);}catch(e){} window._recortePop=null; }
  o=document.createElement('div'); o.id='recorteO';
  o.style.cssText='position:fixed;inset:0;z-index:100000;background:rgba(0,0,0,.72);display:flex;align-items:center;justify-content:center;padding:10px';
  var box=document.createElement('div');
  box.style.cssText='background:#0f172a;color:#e2e8f0;border:1px solid #475569;border-radius:12px;padding:12px;width:min(96vw,520px);max-height:92vh;overflow:auto;font:14px/1.35 sans-serif';
  var head=document.createElement('div');
  head.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:8px;position:sticky;top:0;background:#0f172a;z-index:3;padding:2px 0 8px;';
  var titulo=document.createElement('div'); titulo.innerHTML='<b>Recortar</b> · '+_escC(f.name||'archivo');
  var btnVolver=document.createElement('button'); btnVolver.type='button'; btnVolver.textContent='✖ Volver';
  btnVolver.setAttribute('aria-label','Cerrar y volver al Consejo');
  btnVolver.style.cssText='flex-shrink:0;padding:8px 12px;border-radius:8px;border:1px solid #94a3b8;background:#1e293b;color:#f8fafc;font-weight:600';
  head.appendChild(titulo); head.appendChild(btnVolver); box.appendChild(head);
  var zona=document.createElement('div'); box.appendChild(zona);
  var acciones=document.createElement('div'); acciones.style.cssText='display:flex;gap:8px;flex-wrap:wrap;margin-top:10px';
  var btnOk=document.createElement('button'); btnOk.type='button'; btnOk.textContent='Usar recorte'; btnOk.style.cssText='padding:8px 12px;border-radius:8px;border:0;background:#2563eb;color:#fff';
  var btnCancel=document.createElement('button'); btnCancel.type='button'; btnCancel.textContent='Dejar entero'; btnCancel.style.cssText='padding:8px 12px;border-radius:8px;border:1px solid #64748b;background:transparent;color:#e2e8f0';
  acciones.appendChild(btnOk); acciones.appendChild(btnCancel); box.appendChild(acciones);
  o.appendChild(box); document.body.appendChild(o);
  var closed=false, pushed=false, ignorePop=false, url=null;
  var _rm=[];
  function _on(t,ev,fn,opt){ t.addEventListener(ev,fn,opt); _rm.push(function(){try{t.removeEventListener(ev,fn,opt);}catch(e){}}); }
  function cerrar(fromPop){
    if(closed) return; closed=true;
    try{ if(window._recortePop){ window.removeEventListener('popstate', window._recortePop); window._recortePop=null; } }catch(e){}
    for(var i=0;i<_rm.length;i++) try{_rm[i]();}catch(e){}
    _rm=[];
    try{ if(url) URL.revokeObjectURL(url); }catch(e){}
    try{ o.remove(); }catch(e){}
    if(!fromPop && pushed){
      ignorePop=true;
      try{ history.back(); }catch(e){ ignorePop=false; }
    }
  }
  window._recortePop=function(){
    if(ignorePop){ ignorePop=false; return; }
    if(document.getElementById('recorteO')) cerrar(true);
  };
  window.addEventListener('popstate', window._recortePop);
  try{ history.pushState({waixRecorte:1}, ''); pushed=true; }catch(e){ pushed=false; }
  btnVolver.onclick=function(){ cerrar(false); };
  btnCancel.onclick=function(){ cerrar(false); };
  url=URL.createObjectURL(f);
  if(ty.indexOf('image/')===0){
    var tip=document.createElement('div'); tip.style.cssText='font-size:12px;opacity:.85;margin:0 0 6px';
    tip.textContent='Mueva y pellizque para encuadrar. Pulse «✂ Marcar área» solo si quiere recortar.';
    zona.appendChild(tip);
    var vp=document.createElement('div');
    vp.style.cssText='position:relative;width:100%;height:min(55vh,420px);overflow:hidden;background:#020617;border-radius:8px;touch-action:none;user-select:none';
    var stage=document.createElement('div');
    stage.style.cssText='position:absolute;left:0;top:0;transform-origin:0 0;will-change:transform';
    var img=document.createElement('img'); img.src=url; img.draggable=false;
    img.style.cssText='display:block;max-width:none;user-select:none;-webkit-user-drag:none';
    var sel=document.createElement('div');
    sel.style.cssText='position:absolute;border:2px solid #38bdf8;background:rgba(56,189,248,.22);display:none;pointer-events:none;z-index:2';
    stage.appendChild(img); vp.appendChild(stage); vp.appendChild(sel); zona.appendChild(vp);
    var mode='nav'; /* nav | crop */
    var tx=0, ty2=0, sc=1, minSc=0.15, maxSc=8;
    var pointers={}; var pinch0=null; var pan0=null; var crop0=null;
    function applyT(){ stage.style.transform='translate('+tx+'px,'+ty2+'px) scale('+sc+')'; }
    function fit(){
      var vw=vp.clientWidth||300, vh=vp.clientHeight||300;
      var nw=img.naturalWidth||vw, nh=img.naturalHeight||vh;
      sc=Math.min(vw/nw, vh/nh)*0.98; if(!(sc>0)) sc=1;
      minSc=sc*0.25; maxSc=sc*12;
      tx=(vw-nw*sc)/2; ty2=(vh-nh*sc)/2; applyT();
    }
    img.onload=function(){ fit(); };
    if(img.complete) fit();
    var btnMode=document.createElement('button'); btnMode.type='button'; btnMode.textContent='✂ Marcar área';
    btnMode.style.cssText='margin-top:8px;padding:8px 12px;border-radius:8px;border:1px solid #64748b;background:#1e293b;color:#e2e8f0';
    zona.appendChild(btnMode);
    btnMode.onclick=function(){
      if(mode==='nav'){ mode='crop'; btnMode.textContent='✋ Mover / zoom'; tip.textContent='Arrastre para marcar el recorte. «✋ Mover / zoom» vuelve al encuadre.'; sel.style.display='none'; }
      else { mode='nav'; btnMode.textContent='✂ Marcar área'; tip.textContent='Mueva y pellizque para encuadrar. Pulse «✂ Marcar área» solo si quiere recortar.'; }
    };
    function vpPos(ev, id){
      var t=null;
      if(ev.touches){ for(var i=0;i<ev.touches.length;i++){ if(ev.touches[i].identifier===id){ t=ev.touches[i]; break; } } if(!t) t=ev.touches[0]; }
      else t=ev;
      var r=vp.getBoundingClientRect();
      return {x:t.clientX-r.left, y:t.clientY-r.top};
    }
    function listPts(ev){
      var out=[];
      if(ev.touches && ev.touches.length){ for(var i=0;i<ev.touches.length;i++){ var t=ev.touches[i]; var r=vp.getBoundingClientRect(); out.push({id:t.identifier,x:t.clientX-r.left,y:t.clientY-r.top}); } }
      else if(ev.type.indexOf('mouse')===0){ if(ev.buttons||ev.type==='mousedown'){ var r=vp.getBoundingClientRect(); out.push({id:'m',x:ev.clientX-r.left,y:ev.clientY-r.top}); } }
      return out;
    }
    function onDown(ev){
      ev.preventDefault();
      var pts=listPts(ev);
      if(mode==='crop' && pts.length===1){
        crop0=pts[0]; sel.style.display='block'; sel.style.left=crop0.x+'px'; sel.style.top=crop0.y+'px'; sel.style.width='0'; sel.style.height='0';
        return;
      }
      if(pts.length>=2){
        var dx=pts[1].x-pts[0].x, dy=pts[1].y-pts[0].y;
        pinch0={dist:Math.sqrt(dx*dx+dy*dy)||1, sc:sc, cx:(pts[0].x+pts[1].x)/2, cy:(pts[0].y+pts[1].y)/2, tx:tx, ty:ty2};
        pan0=null; crop0=null;
      } else if(pts.length===1){
        pan0={x:pts[0].x, y:pts[0].y, tx:tx, ty:ty2}; pinch0=null; crop0=null;
      }
    }
    function onMove(ev){
      if(!document.getElementById('recorteO')) return;
      var pts=listPts(ev);
      if(!pts.length && !(ev.touches&&ev.touches.length)) return;
      ev.preventDefault();
      if(mode==='crop' && crop0 && pts.length===1){
        var p=pts[0]; var x=Math.min(crop0.x,p.x), y=Math.min(crop0.y,p.y), w=Math.abs(p.x-crop0.x), hh=Math.abs(p.y-crop0.y);
        sel.style.left=x+'px'; sel.style.top=y+'px'; sel.style.width=w+'px'; sel.style.height=hh+'px';
        return;
      }
      if(pts.length>=2){
        var dx=pts[1].x-pts[0].x, dy=pts[1].y-pts[0].y; var dist=Math.sqrt(dx*dx+dy*dy)||1;
        if(!pinch0){ pinch0={dist:dist, sc:sc, cx:(pts[0].x+pts[1].x)/2, cy:(pts[0].y+pts[1].y)/2, tx:tx, ty:ty2}; }
        var ns=Math.max(minSc, Math.min(maxSc, pinch0.sc * (dist/pinch0.dist)));
        var cx=(pts[0].x+pts[1].x)/2, cy=(pts[0].y+pts[1].y)/2;
        /* zoom around midpoint */
        var k=ns/pinch0.sc;
        tx=cx - (pinch0.cx - pinch0.tx)*k;
        ty2=cy - (pinch0.cy - pinch0.ty)*k;
        sc=ns; applyT(); pan0=null;
      } else if(pts.length===1 && pan0 && mode==='nav'){
        tx=pan0.tx + (pts[0].x-pan0.x); ty2=pan0.ty + (pts[0].y-pan0.y); applyT();
      }
    }
    function onUp(ev){
      if(ev.touches && ev.touches.length>=2){ /* still pinching */ return; }
      if(ev.touches && ev.touches.length===1){
        var r=vp.getBoundingClientRect(); var t=ev.touches[0];
        pan0={x:t.clientX-r.left, y:t.clientY-r.top, tx:tx, ty:ty2}; pinch0=null; return;
      }
      pan0=null; pinch0=null; crop0=null;
    }
    _on(vp,'mousedown',onDown); _on(vp,'touchstart',onDown,{passive:false});
    _on(window,'mousemove',onMove); _on(window,'touchmove',onMove,{passive:false});
    _on(window,'mouseup',onUp); _on(window,'touchend',onUp); _on(window,'touchcancel',onUp);
    btnCancel.textContent='Usar completa';
    btnOk.onclick=function(){
      if(!img.naturalWidth){alert('Imagen aún no cargó');return;}
      var sx=parseFloat(sel.style.left)||0, sy=parseFloat(sel.style.top)||0, sw=parseFloat(sel.style.width)||0, sh=parseFloat(sel.style.height)||0;
      if(sel.style.display==='none' || sw<4 || sh<4){alert('Marque un área con «✂ Marcar área», o pulse «Usar completa».');return;}
      /* mapa viewport → natural: p_img = (p_vp - t) / sc */
      var ix=(sx - tx)/sc, iy=(sy - ty2)/sc, iw=sw/sc, ih=sh/sc;
      ix=Math.max(0, Math.min(img.naturalWidth-1, ix));
      iy=Math.max(0, Math.min(img.naturalHeight-1, iy));
      iw=Math.max(1, Math.min(img.naturalWidth - ix, iw));
      ih=Math.max(1, Math.min(img.naturalHeight - iy, ih));
      var c=document.createElement('canvas'); c.width=Math.max(1,Math.round(iw)); c.height=Math.max(1,Math.round(ih));
      c.getContext('2d').drawImage(img, Math.round(ix), Math.round(iy), c.width, c.height, 0,0,c.width,c.height);
      var mime=ty||'image/png'; var nom=(f.name||'imagen').replace(/(\.[^.]+)?$/,'_recorte.png');
      c.toBlob(function(blob){
        if(!blob){alert('No pude recortar');return;}
        var nf; try{nf=new File([blob],nom,{type:mime.indexOf('jpeg')>=0?'image/jpeg':'image/png'});}catch(e){nf=blob;nf.name=nom;}
        if(origen==='chat'){pendingFile=nf; mostrarAdjChat();}
        else {window._adjC[idx]=nf; mostrarAdjC();}
        cerrar(false);
      }, mime.indexOf('jpeg')>=0?'image/jpeg':'image/png', 0.92);
    };
  } else if(ty.indexOf('video/')===0 || ty.indexOf('audio/')===0){
    var isVid=ty.indexOf('video/')===0;
    var media=document.createElement(isVid?'video':'audio'); media.src=url; media.controls=true; media.style.cssText=isVid?'max-width:100%;max-height:40vh':'width:100%';
    zona.appendChild(media);
    var row=document.createElement('div'); row.style.cssText='display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:8px';
    row.innerHTML='Desde <input id="recA" type="number" min="0" step="0.1" value="0" style="width:5em"> s · Hasta <input id="recB" type="number" min="0" step="0.1" value="0" style="width:5em"> s <span id="recDur" style="opacity:.7"></span>';
    zona.appendChild(row);
    media.onloadedmetadata=function(){ var d=media.duration||0; document.getElementById('recB').value=(Math.floor(d*10)/10)||0; document.getElementById('recDur').textContent='(duración '+d.toFixed(1)+' s)'; };
    btnOk.onclick=function(){
      var a=parseFloat(document.getElementById('recA').value)||0, b=parseFloat(document.getElementById('recB').value)||0;
      if(!(b>a)){alert('«Hasta» debe ser mayor que «Desde»');return;}
      btnOk.disabled=true; btnOk.textContent='Recortando…';
      var fd=new FormData(); fd.append('archivo', f, f.name||'media.bin'); fd.append('inicio', String(a)); fd.append('fin', String(b));
      fetch('/api/media/recortar',{method:'POST', body:fd}).then(function(r){return r.json();}).then(function(d){
        btnOk.disabled=false; btnOk.textContent='Usar recorte';
        if(!d||!d.ok){alert((d&&d.error)||'No pude recortar');return;}
        var nf=_blobFromDataUrl(d.datos, d.nombre||('recorte_'+Date.now()+'.bin'), d.mime||ty);
        if(origen==='chat'){pendingFile=nf; mostrarAdjChat();}
        else {window._adjC[idx]=nf; mostrarAdjC();}
        cerrar(false);
      }).catch(function(e){btnOk.disabled=false; btnOk.textContent='Usar recorte'; alert('Error: '+e);});
    };
  } else {
    zona.textContent='Este tipo de archivo no se puede recortar aquí.';
    btnOk.style.display='none';
  }
}
function ofrecerRecorteSiMedia(origen, idx){
  try{
    var f=(origen==='chat')?pendingFile:(window._adjC||[])[idx];
    if(!f||!f.type) return;
    if(/^(image|video|audio)\//.test(f.type)) setTimeout(function(){ abrirEditorRecorte(origen, idx); }, 50);
  }catch(e){}
}

function mostrarAdjC(){
  var I=document.getElementById('consejoArchivo'), D=document.getElementById('consejoAdjLista');
  if(I.files&&I.files.length){var _from=window._adjC.length;Array.prototype.forEach.call(I.files,function(f){window._adjC.push(f);});I.value=''; var _last=window._adjC.length-1; if(_last>=_from) setTimeout(function(){ofrecerRecorteSiMedia('consejo',_last);},80);}
  var F=window._adjC;
  if(!F.length){D.style.display='none';D.innerHTML='';return;}
  D.style.display='block';
  (window._adjCUrls||[]).forEach(function(u){try{URL.revokeObjectURL(u);}catch(e){}});window._adjCUrls=[];
  var parts=[];
  for(var i=0;i<F.length;i++){
    var f=F[i], u=URL.createObjectURL(f); window._adjCUrls.push(u); var ty=f.type||'', pv, cut='';
    var tip=_escC(f.name||'archivo')+' · '+Math.ceil(f.size/1024)+' KB';
    if(ty.indexOf('image/')===0) pv='<img src="'+u+'" alt="" title="'+tip+'" onclick="abrirVistaPreviaAdj(this.src)">';
    else if(ty.indexOf('video/')===0) pv='<video src="'+u+'" muted preload="metadata" title="'+tip+'"></video>';
    else if(ty.indexOf('audio/')===0) pv='<div class="adjC-file" title="'+tip+'">🎵</div>';
    else pv='<div class="adjC-file" title="'+tip+'">📄</div>';
    if(ty.indexOf('image/')===0||ty.indexOf('video/')===0||ty.indexOf('audio/')===0)
      cut='<button type="button" class="adjC-cut" title="Recortar" onclick="abrirEditorRecorte(\'consejo\','+i+')">✂</button>';
    parts.push('<div class="adjC-item">'+pv+cut+'<button type="button" class="adjC-x" title="Quitar" onclick="quitarAdjC('+i+')">✖</button></div>');
  }
  parts.push('<button type="button" class="adjC-btn" title="Agregar otro" onclick="document.getElementById(\'consejoArchivo\').click()">➕</button>');
  if(F.length) parts.push('<button type="button" class="adjC-btn" title="Quitar todos" onclick="quitarAdjC()">🗑</button>');
  D.innerHTML='<div class="adjC-strip">'+parts.join('')+'</div>';

  try{actualizarConsejoAccion();}catch(e){}
}
function quitarAdjC(i){var I=document.getElementById('consejoArchivo');I.value='';if(typeof i==='number')window._adjC.splice(i,1);else window._adjC=[];mostrarAdjC();}
// 17/11 (FitoGF, paste-consejo-1117): pegar una imagen copiada (portapapeles del teclado) directo en el cuadro de texto, sin abrir la galería
function _consejoVisible(){
  var P=document.getElementById('consejoPanel');
  if(!P) return false;
  try{
    var d=getComputedStyle(P).display;
    /* position:fixed → offsetParent suele ser null; no usarlo */
    return d && d!=='none';
  }catch(e){
    return !!(P.style && P.style.display && P.style.display!=='none');
  }
}
function waixRecibirCompartido(d){
  /* 18/11 FitoGF: share → Consejo/chat; forzar destino (panel fixed no usa offsetParent) */
  if(!d) return false;
  var dest=d.destino||'waix';
  window._shareDest=dest;
  window._forzarConsejoAdj=(dest==='consejo');
  var tries=0;
  function go(){
    tries++;
    try{
      if(dest==='consejo'){
        if(typeof openConsejo==='function') openConsejo();
        if(!_consejoVisible() && tries<16){ setTimeout(go, 100); return false; }
      } else {
        if(typeof closeConsejo==='function') closeConsejo();
      }
    }catch(e){}
    if(d.texto){
      var plain=String(d.texto);
      try{
        if(dest==='consejo'){
          var T=document.getElementById('consejoTexto');
          if(T){ T.focus(); try{document.execCommand('insertText',false,plain);}catch(e){T.textContent=(T.innerText||'')+(T.innerText?'\n':'')+plain;} }
        } else if(window.inp){
          var s=inp.selectionStart||inp.value.length;
          inp.value=inp.value.slice(0,s)+plain+inp.value.slice(inp.selectionEnd||s);
          inp.focus();
        }
      }catch(e){}
    }
    var arr=d.archivos||[];
    var got=0, errs=[];
    for(var i=0;i<arr.length;i++){
      var a=arr[i];
      if(!a) continue;
      if(a.ok===false || a.ok==='false'){ errs.push(a.error||'error'); continue; }
      try{
        window._skipOfrecerRecorte=true; /* no abrir editor al compartir; el usuario usa ✂ si quiere */
        if(waixRecibirPegadoNative(a)) got++;
      }catch(e){ errs.push(String(e)); }
      finally{ window._skipOfrecerRecorte=false; }
    }
    try{ if(dest==='consejo' && typeof mostrarAdjC==='function') mostrarAdjC(); }catch(e){}
    window._forzarConsejoAdj=false;
    if(!got && errs.length){ try{alert('No pude insertar lo compartido: '+errs.join('; '));}catch(e){} }
    if(!got && !arr.length && !d.texto){ try{alert('No llegó archivo ni texto al compartir');}catch(e){} }
    return got>0 || !!(d.texto);
  }
  return go();
}
function waixRecibirPegadoNative(d){
  /* 18/11 FitoGF: APK commitContent / pegar nativo → adjunto */
  if(!d){return false;}
  if(!d.ok){try{alert('No pude pegar: '+(d.error||''));}catch(e){} return false;}
  window._adjC=window._adjC||[];
  var P=document.getElementById('consejoPanel');
  var consejoOpen=false;
  try{consejoOpen=(typeof _consejoVisible==='function')?_consejoVisible():!!(P && getComputedStyle(P).display!=='none');}catch(e){consejoOpen=!!(P&&P.style&&P.style.display!=='none');}
  var ae=document.activeElement;
  var enConsejo=ae&&(ae.id==='consejoTexto'||(ae.closest&&ae.closest('#consejoPanel')));
  if(d.texto && d.mime==='text/plain'){
    try{
      var plain=d.datos&&d.datos.indexOf('base64,')>=0?atob(d.datos.split('base64,')[1]):'';
      if(window._forzarConsejoAdj||enConsejo||consejoOpen){
        var T=document.getElementById('consejoTexto'); if(T){T.focus(); document.execCommand('insertText',false,plain);}
      }else if(window.inp){var s=inp.selectionStart||inp.value.length;inp.value=inp.value.slice(0,s)+plain+inp.value.slice(inp.selectionEnd||s);inp.focus();}
    }catch(e){}
    return true;
  }
  if(!d.datos){try{alert('Pegado vacío');}catch(e){} return false;}
  var b64=(d.datos||'').split(',')[1]||'';
  var bin=atob(b64); var arr=new Uint8Array(bin.length); for(var i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i);
  var f;try{f=new File([arr], d.nombre||('pegado_'+Date.now()+'.bin'),{type:d.mime||'application/octet-stream'});}catch(x){f=new Blob([arr],{type:d.mime||'application/octet-stream'});f.name=d.nombre||'pegado.bin';}
  if(window._forzarConsejoAdj||enConsejo||consejoOpen){
    window._adjC.push(f); mostrarAdjC(); if(!window._skipOfrecerRecorte) ofrecerRecorteSiMedia('consejo', window._adjC.length-1); return true;
  }
  try{
    pendingFile=f;
    var ai=document.getElementById('attachInfo');
    mostrarAdjChat();
    if(window.inp)inp.focus(); if(!window._skipOfrecerRecorte) ofrecerRecorteSiMedia('chat', 0);
  }catch(e){window._adjC.push(f);try{mostrarAdjC();}catch(x){}}
  return true;
}
window.waixRecibirPegadoNative=waixRecibirPegadoNative;
function _consejoKey(ev){
  if(!ev) return true;
  /* Enter = salto de línea; enviar solo con ➤ (FitoGF 09:48) */
  if(ev.key==='Enter' || ev.keyCode===13){
    ev.preventDefault();
    try{
      if(document.queryCommandSupported && document.queryCommandSupported('insertLineBreak')){
        document.execCommand('insertLineBreak');
      } else if(document.execCommand){
        document.execCommand('insertHTML', false, '<br>');
      } else {
        var sel=window.getSelection();
        if(sel && sel.rangeCount){
          var r=sel.getRangeAt(0); r.deleteContents();
          var br=document.createElement('br'); r.insertNode(br);
          r.setStartAfter(br); r.collapse(true); sel.removeAllRanges(); sel.addRange(r);
        }
      }
    }catch(e){}
    return false;
  }
  return true;
}
function _consejoTextoPlano(T){
  if(!T) return '';
  /* quitar imgs del texto enviado; las imágenes van por _adjC */
  var c=T.cloneNode(true);
  Array.prototype.forEach.call(c.querySelectorAll('img'), function(im){im.remove();});
  return (c.innerText||c.textContent||'').replace(/\u00a0/g,' ').trim();
}
function _adjFromNativePegar(){
  if(!(window.WaixNative && WaixNative.pegarPortapapeles)) return false;
  try{
    var raw=WaixNative.pegarPortapapeles();
    var d=(typeof raw==='string')?JSON.parse(raw):raw;
    if(!(d && d.ok && d.datos)) return false;
    var b64=(d.datos||'').split(',')[1]||'';
    var bin=atob(b64); var arr=new Uint8Array(bin.length); for(var j=0;j<bin.length;j++) arr[j]=bin.charCodeAt(j);
    var f2;try{f2=new File([arr], d.nombre||('pegado_'+Date.now()+'.png'),{type:d.mime||'image/png'});}catch(x){f2=new Blob([arr],{type:d.mime||'image/png'});f2.name=d.nombre||'pegado.png';}
    window._adjC=window._adjC||[]; window._adjC.push(f2); mostrarAdjC(); return true;
  }catch(err){ return false; }
}
document.addEventListener('DOMContentLoaded',function(){var T=document.getElementById('consejoTexto');if(!T)return;
 /* 18/11: contenteditable acepta pegar imagen (textarea + Android = «Waix no permite pegar imágenes aquí») */
 T.addEventListener('paste',function(e){
  window._adjC=window._adjC||[];
  var it=(e.clipboardData&&e.clipboardData.items)||[], n=0, hasText=false;
  for(var i=0;i<it.length;i++){
    var iti=it[i];
    if(iti.type && iti.type.indexOf('text/')===0) hasText=true;
    if(iti.kind==='file'||(iti.type&&iti.type.indexOf('image/')===0)){
      var f=iti.getAsFile&&iti.getAsFile();
      if(f){if(!f.name||f.name==='image.png'){try{f=new File([f],'pegado_'+Date.now()+'.'+((f.type.split('/')[1])||'png'),{type:f.type||'image/png'});}catch(x){}}window._adjC.push(f);n++;}
    }
  }
  if(n){e.preventDefault();mostrarAdjC();return;}
  /* Gboard «Portapapeles»: a menudo no trae file en el evento; leer con puente APK */
  if(window.WaixNative && WaixNative.pegarPortapapeles){
    try{
      var raw=WaixNative.pegarPortapapeles();
      var d=(typeof raw==='string')?JSON.parse(raw):raw;
      if(d && d.ok){ if(window.waixRecibirPegadoNative){waixRecibirPegadoNative(d);} e.preventDefault(); return; }
    }catch(err){}
  }
  if(_adjFromNativePegar()){e.preventDefault();return;}
 });
 /* input: si el teclado insertó <img> dentro del recuadro, pasarlas a adjuntos */
 T.addEventListener('input',function(){
  var imgs=T.querySelectorAll('img'); if(!imgs.length) return;
  var js=[];
  Array.prototype.forEach.call(imgs,function(g){
    js.push(fetch(g.src).then(function(r){return r.blob();}).then(function(bl){
      var ty=bl.type||'image/png'; var ext=(ty.split('/')[1]||'png').split(';')[0];
      var f;try{f=new File([bl],'pegado_'+Date.now()+'.'+ext,{type:ty});}catch(x){f=bl;f.name='pegado_'+Date.now()+'.'+ext;}
      window._adjC=window._adjC||[]; window._adjC.push(f); g.remove();
    }).catch(function(){try{g.remove();}catch(x){}}));
  });
  Promise.all(js).then(function(){mostrarAdjC();});
 });
});
function pegarImagenPortapapeles(){
  window._adjC=window._adjC||[];
  // 17/11 14:31 (OK FitoGF opción 2): puente nativo del APK
  if(window.WaixNative && WaixNative.pegarPortapapeles){
    try{
      var raw=WaixNative.pegarPortapapeles();
      var d=(typeof raw==='string')?JSON.parse(raw):raw;
      if(d && d.ok && d.datos){
        var b64=(d.datos||'').split(',')[1]||'';
        var bin=atob(b64); var arr=new Uint8Array(bin.length); for(var i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i);
        var f;try{f=new File([arr], d.nombre||('pegado_'+Date.now()+'.png'),{type:d.mime||'image/png'});}catch(x){f=new Blob([arr],{type:d.mime||'image/png'});f.name=d.nombre||'pegado.png';}
        window._adjC.push(f); mostrarAdjC(); return;
      }
      if(d && d.error){ /* cae a zonaPegar / clipboard web */ }
    }catch(e){}
  }
  if(!navigator.clipboard||!navigator.clipboard.read){zonaPegar();return;}
  navigator.clipboard.read().then(function(items){
    var n=0, jobs=[];
    items.forEach(function(item){
      (item.types||[]).forEach(function(ty){
        if(ty.indexOf('image/')===0){
          jobs.push(item.getType(ty).then(function(blob){
            var ext=(ty.split('/')[1]||'png').split(';')[0];
            var f;try{f=new File([blob],'pegado_'+Date.now()+'.'+ext,{type:ty});}catch(x){f=blob;f.name='pegado_'+Date.now()+'.'+ext;f.lastModified=Date.now();}
            window._adjC.push(f);n++;
          }));
        }
      });
    });
    return Promise.all(jobs).then(function(){if(n){mostrarAdjC();}else{alert('No hay imagen en el portapapeles. En la captura toque Copiar y pruebe de nuevo.');}});
  }).catch(function(e){zonaPegar();});
}

/* 17/11 grok-bot: zona de pegado (contenteditable) porque el cuadro de texto no acepta imágenes de Gboard y el WebView no deja leer el portapapeles */
function _adjDesdeBlob(blob,ty){var ext=((ty||blob.type||'image/png').split('/')[1]||'png').split(';')[0];var f;try{f=new File([blob],'pegado_'+Date.now()+'.'+ext,{type:ty||blob.type||'image/png'});}catch(x){f=blob;f.name='pegado_'+Date.now()+'.'+ext;}window._adjC=window._adjC||[];window._adjC.push(f);mostrarAdjC();}
function zonaPegar(){
  var o=document.getElementById('zonaPegarO');if(o){o.style.display='flex';document.getElementById('zonaPegarZ').focus();return;}
  o=document.createElement('div');o.id='zonaPegarO';o.style.cssText='position:fixed;inset:0;z-index:99999;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;';
  o.innerHTML='<div style="background:#111827;border:1px solid #475569;border-radius:12px;padding:14px;width:85%;max-width:420px;color:#e5e7eb;font-size:.95rem">'+
   '<div style="margin-bottom:8px">Mantenga el dedo en el recuadro y elija <b>Pegar</b>, o toque la imagen en el portapapeles del teclado.</div>'+
   '<div id="zonaPegarZ" contenteditable="true" style="min-height:110px;border:2px dashed #60a5fa;border-radius:10px;padding:8px;outline:none;overflow:auto"></div>'+
   '<div style="text-align:right;margin-top:8px"><button class="btn-top" id="zonaPegarC">Cerrar</button></div></div>';
  document.body.appendChild(o);
  var Z=document.getElementById('zonaPegarZ');
  function cerrar(){o.style.display='none';Z.innerHTML='';}
  document.getElementById('zonaPegarC').onclick=cerrar;
  Z.addEventListener('paste',function(e){var it=(e.clipboardData&&e.clipboardData.items)||[],n=0;for(var i=0;i<it.length;i++){var iti=it[i];if(iti.kind==='file'||(iti.type&&iti.type.indexOf('image/')===0)){var f=iti.getAsFile&&iti.getAsFile();if(f){_adjDesdeBlob(f,f.type);n++;}}}if(n){e.preventDefault();cerrar();}});
  Z.addEventListener('input',function(){var im=Z.querySelectorAll('img');if(!im.length)return;var js=[];Array.prototype.forEach.call(im,function(g){js.push(fetch(g.src).then(function(r){return r.blob();}).then(function(bl){_adjDesdeBlob(bl,bl.type);}).catch(function(){}));});Promise.all(js).then(cerrar);});
  Z.focus();
}
function adjuntarUltimaCaptura(){
  window._adjC=window._adjC||[];
  fetch('/api/consejo/ultima_captura').then(function(r){return r.json();}).then(function(d){
    if(!d||!d.ok){alert((d&&d.error)||'No encontré capturas accesibles. Copie la captura y péguela en el cuadro, o use 📎.');return;}
    var b64=(d.datos||'').split(',')[1]||'';
    var bin=atob(b64); var arr=new Uint8Array(bin.length); for(var i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i);
    var f;try{f=new File([arr], d.nombre||('captura_'+Date.now()+'.png'),{type:d.mime||'image/png'});}catch(x){f=new Blob([arr],{type:d.mime||'image/png'});f.name=d.nombre||'captura.png';}
    window._adjC.push(f); mostrarAdjC();
  }).catch(function(e){alert('No pude traer la última captura: '+e);});
}
function _leerAdjC(f){return new Promise(function(ok,mal){var r=new FileReader();r.onload=function(){ok({nombre:f.name,datos:r.result});};r.onerror=function(){mal(r.error);};r.readAsDataURL(f);});}
function enviarConsejo(){
  var T=document.getElementById('consejoTexto'), B=document.getElementById('consejoAccion'), t=armarMensajeConsejo(window._citasConsejo||window._citaConsejo, _consejoTextoPlano(T));
  var F=(window._adjC||[]).slice();
  var para=document.getElementById('consejoPara').value;
  if(!t && !F.length) return;
  if(F.length>10){alert('Máximo 10 archivos por mensaje.');return;}
  var tot=F.reduce(function(a,f){return a+f.size;},0);
  if(tot>25*1024*1024){alert('Los adjuntos superan 25 MB en total.');return;}
  if(B) B.disabled=true;
  Promise.all(F.map(_leerAdjC)).then(function(adj){
    return fetch('/api/consejo',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texto:t,para:para,adjuntos:adj,idioma:_idiomaAlEnviar(t),idioma_auto:(localStorage.getItem('waix_consejo_idioma')||'auto')==='auto'})});
  }).then(function(r){return r.json();}).then(function(d){
    if(B) if(B) B.disabled=false; if(d.ok){try{limpiarCitaConsejo();}catch(_c){} window._consejoPendienteRespuesta=true; try{_ajustarPollConsejo();}catch(e){} try{cargarEstadoMentores();}catch(e){} T.innerHTML=''; try{actualizarConsejoAccion();}catch(e){}quitarAdjC();var L=document.getElementById('consejoLista');cargarConsejo();setTimeout(function(){L.scrollTop=L.scrollHeight;},500);} else alert('No se envió: '+(d.error||''));
  }).catch(function(e){if(B) B.disabled=false;alert('No se envió: '+e);});
}
// 16/11/2026 15:48 (pedido de FitoGF): el Consejo tiene su propio idioma; por defecto «Auto» detecta el idioma en que él escribe
var _IDC={es:'Español',en:'English',pt:'Português',fr:'Français',it:'Italiano'};
var _PALC={es:'que al así puedo puedas otra cosa ya sea la y idioma el los las del por para con una pero como más está están quiero puede tiene tener debe hola gracias también porque cuando muy sin sobre hay donde esto eso ese esta este qué cómo usted ustedes yo nosotros hacer favor ahora todo todos nada algo mejor bien sí lo de en se un es le me te su sus mi ni nos les monitoreará relevante demás aprendizaje dije hablé ningún momento',
 pt:'os do da dos das em para com uma mas como mais está estão quero pode tem ter deve olá obrigado também porque quando muito sem sobre há onde isso esse essa este você vocês eu nós fazer favor agora tudo todos nada algo melhor bem sim não então ainda já',
 en:'the and to of is it you that was for on are with as they be at have this from or by not but what all were we when your can there an which she do how their if will up about out then them these so would like him into has more my than been who its now please hello thanks want should need make',
 fr:'le les des et est pas que qui ne du dans pour ce il elle je vous nous sur avec plus par mais ou sont au aux cette ces son sa ses tout être avoir fait comme bien merci bonjour oui très doit',
 it:'il lo gli di è che non per con del della dei sono ma come anche più questo questa ho hai ha mi ti ci io tu lui lei noi voi grazie ciao sì molto perché deve fare'};
var _SETC=(function(){var cnt={},S={};Object.keys(_PALC).forEach(function(k){_PALC[k].split(' ').forEach(function(w){cnt[w]=(cnt[w]||0)+1;});});
 Object.keys(_PALC).forEach(function(k){S[k]={};_PALC[k].split(' ').forEach(function(w){if(cnt[w]==1)S[k][w]=1;});});return S;})();
function detectarIdioma(t){
  t=String(t||'').toLowerCase().replace(/`[^`]*`/g,' ');
  var ws=t.match(/[a-zà-öø-ÿ']+/g)||[]; if(ws.length<3) return null;
  var sc={es:0,pt:0,en:0,fr:0,it:0};
  ws.forEach(function(w){for(var k in _SETC){if(_SETC[k][w])sc[k]++;}});
  if(/[ñ¿¡]/.test(t))sc.es+=2; if(/[ãõ]/.test(t))sc.pt+=2; if(/ç/.test(t)){sc.pt+=1;sc.fr+=1;} if(/[èùœ]|\b(c'|l'|d'|qu')/.test(t))sc.fr+=1;
  var o=Object.keys(sc).sort(function(a,b){return sc[b]-sc[a];});
  if(sc[o[0]]<2||sc[o[0]]===sc[o[1]]) return null; if(o[0]!=='es'&&sc.es>0&&sc[o[0]]-sc.es<2) return null; return o[0];
}
function _idiomaTelefono(){var l=(navigator.language||'es').slice(0,2).toLowerCase();return _IDC[l]?l:'es';}
window.waixConsejoLang=function(){var v=localStorage.getItem('waix_consejo_idioma')||'auto';if(v!=='auto'&&_IDC[v])return v;return localStorage.getItem('waix_consejo_detectado')||_idiomaTelefono();};
function _marcarAutoC(){var s=document.getElementById('consejoIdioma');if(!s)return;var v=localStorage.getItem('waix_consejo_idioma')||'auto';s.value=v;
  s.options[0].textContent='🌐 Auto'+(v==='auto'?' · '+waixConsejoLang().toUpperCase():'');}
function _aplicarIdiomaC(){_marcarAutoC();try{if(window.waixConsejoI18n)window.waixConsejoI18n();}catch(e){}}
function cambiarIdiomaConsejo(v){localStorage.setItem('waix_consejo_idioma',v);_aplicarIdiomaC();}
function _idiomaAlEnviar(t){var v=localStorage.getItem('waix_consejo_idioma')||'auto';
  if(v==='auto'){var d=detectarIdioma(t);if(d&&d!==localStorage.getItem('waix_consejo_detectado')){localStorage.setItem('waix_consejo_detectado',d);_aplicarIdiomaC();}}
  return waixConsejoLang();}
function _detectarDesdeCanal(ms){for(var i=ms.length-1;i>=0;i--){var m=ms[i];if(m.de!=='FitoGF'&&m.de!=='dueño')continue;
  var d=detectarIdioma(String(m.texto||'').replace(/^\*\*(Para|Idioma):\*\*.*$/gm,''));if(d){if(d!==localStorage.getItem('waix_consejo_detectado')){localStorage.setItem('waix_consejo_detectado',d);_aplicarIdiomaC();}return;}}}
function _waixDictar(target){
  var SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SR){try{alert('Este teléfono no permite dictado en Waix');}catch(e){} return;}
  var btn=document.getElementById(target==='consejo'?'consejoAccion':'chatAccion');
  if(window._dictando){ try{window._dictando.abort();}catch(e){} window._dictando=null; if(btn)btn.style.opacity=''; return; }
  var r=new SR();
  var lang=(localStorage.getItem('waix_consejo_idioma')||'es');
  if(lang==='auto') lang='es';
  r.lang=(lang==='pt'?'pt-BR':lang==='en'?'en-US':lang==='fr'?'fr-FR':lang==='it'?'it-IT':'es-419');
  r.interimResults=false; r.continuous=false;
  window._dictando=r;
  if(btn){btn.style.opacity='0.5'; btn.textContent='⏹';}
  r.onresult=function(ev){
    var t=(ev.results&&ev.results[0]&&ev.results[0][0]&&ev.results[0][0].transcript)||'';
    if(!t) return;
    if(target==='consejo'){
      var T=document.getElementById('consejoTexto');
      if(T){ T.focus(); try{document.execCommand('insertText',false,t);}catch(e){T.textContent=(T.innerText?T.innerText+' ':'')+t;} }
    } else if(window.inp){
      var s=inp.selectionStart||inp.value.length;
      inp.value=inp.value.slice(0,s)+t+inp.value.slice(inp.selectionEnd||s);
      try{autoResize(inp);}catch(e){}
      inp.focus();
    }
  };
  r.onerror=function(){ if(btn)btn.style.opacity=''; window._dictando=null; try{ if(target==='consejo')actualizarConsejoAccion(); else actualizarChatAccion(); }catch(e){} };
  r.onend=function(){ if(btn)btn.style.opacity=''; window._dictando=null; try{ if(target==='consejo')actualizarConsejoAccion(); else actualizarChatAccion(); }catch(e){} };
  try{r.start();}catch(e){ if(btn){btn.style.opacity=''; btn.textContent='🎤';} window._dictando=null; try{alert('No pude iniciar el micrófono');}catch(x){} }
}
function consejoDictar(){ _waixDictar('consejo'); }
function chatDictar(){ _waixDictar('chat'); }
function mostrarAdjChat(){
  var ai=document.getElementById('attachInfo');
  if(!ai) return;
  if(!pendingFile){ ai.style.display='none'; ai.innerHTML=''; return; }
  var f=pendingFile, ty=f.type||'', u='';
  try{ u=URL.createObjectURL(f); }catch(e){}
  var tip=(f.name||'archivo')+' · '+Math.ceil((f.size||0)/1024)+' KB';
  var pv;
  if(ty.indexOf('image/')===0) pv='<img src="'+u+'" alt="" title="'+tip.replace(/"/g,'')+'" onclick="abrirVistaPreviaAdj(this.src)">';
  else if(ty.indexOf('video/')===0) pv='<video src="'+u+'" muted preload="metadata" title="'+tip.replace(/"/g,'')+'"></video>';
  else pv='<div class="adjC-file" title="'+tip.replace(/"/g,'')+'">📄</div>';
  var cut=(ty.indexOf('image/')===0||ty.indexOf('video/')===0||ty.indexOf('audio/')===0)?('<button type="button" class="adjC-cut" title="Recortar" onclick="abrirEditorRecorte(\'chat\',0)">✂</button>'):'';
  ai.style.display='flex';
  ai.innerHTML='<div class="adjC-item">'+pv+cut+'<button type="button" class="adjC-x" title="Quitar" onclick="pendingFile=null;mostrarAdjChat()">✖</button></div>';

  try{actualizarChatAccion();}catch(e){}
}

function _consejoTieneContenido(){
  try{
    var T=document.getElementById('consejoTexto');
    var t=(typeof _consejoTextoPlano==='function')?_consejoTextoPlano(T):(T&&(T.innerText||'').trim())||'';
    return !!(t || ((window._adjC||[]).length));
  }catch(e){return false;}
}
function consejoAccionClick(){
  try{
    if(_consejoTieneContenido()){ enviarConsejo(); try{actualizarConsejoAccion();}catch(e){} return; }
    if(typeof toggleLiveMode==='function') toggleLiveMode();
  }catch(e){ try{alert('No pude enviar: '+e);}catch(x){} }
}
function actualizarConsejoAccion(){
  var b=document.getElementById('consejoAccion'); if(!b) return;
  if(_consejoTieneContenido()){ b.textContent='➤'; b.title='Enviar'; b.classList.remove('mic'); }
  else { b.textContent='🎤'; b.title='Modo en vivo'; b.classList.add('mic'); }
  b.onclick=consejoAccionClick;
}




var _VOCES_LIST=[
  {v:'es-MX-JorgeNeural',l:'ES MX · Jorge ♂'},
  {v:'es-MX-DaliaNeural',l:'ES MX · Dalia ♀'},
  {v:'es-ES-AlvaroNeural',l:'ES ES · Álvaro ♂'},
  {v:'es-ES-ElviraNeural',l:'ES ES · Elvira ♀'},
  {v:'es-ES-XimenaNeural',l:'ES ES · Ximena ♀'},
  {v:'es-AR-TomasNeural',l:'ES AR · Tomás ♂'},
  {v:'es-AR-ElenaNeural',l:'ES AR · Elena ♀'},
  {v:'es-CO-GonzaloNeural',l:'ES CO · Gonzalo ♂'},
  {v:'es-CO-SalomeNeural',l:'ES CO · Salomé ♀'},
  {v:'es-US-AlonsoNeural',l:'ES US · Alonso ♂'},
  {v:'es-US-PalomaNeural',l:'ES US · Paloma ♀'},
  {v:'es-CL-LorenzoNeural',l:'ES CL · Lorenzo ♂'},
  {v:'es-CL-CatalinaNeural',l:'ES CL · Catalina ♀'},
  {v:'es-PE-AlexNeural',l:'ES PE · Alex ♂'},
  {v:'es-PE-CamilaNeural',l:'ES PE · Camila ♀'},
  {v:'en-US-AndrewNeural',l:'EN US · Andrew ♂'},
  {v:'en-US-BrianNeural',l:'EN US · Brian ♂'},
  {v:'en-US-ChristopherNeural',l:'EN US · Christopher ♂'},
  {v:'en-US-EricNeural',l:'EN US · Eric ♂'},
  {v:'en-US-GuyNeural',l:'EN US · Guy ♂'},
  {v:'en-US-RogerNeural',l:'EN US · Roger ♂'},
  {v:'en-US-SteffanNeural',l:'EN US · Steffan ♂'},
  {v:'en-US-EmmaNeural',l:'EN US · Emma ♀'},
  {v:'en-US-AvaNeural',l:'EN US · Ava ♀'},
  {v:'en-US-AriaNeural',l:'EN US · Aria ♀'},
  {v:'en-US-JennyNeural',l:'EN US · Jenny ♀'},
  {v:'en-US-MichelleNeural',l:'EN US · Michelle ♀'},
  {v:'en-US-AnaNeural',l:'EN US · Ana ♀'},
  {v:'en-GB-RyanNeural',l:'EN GB · Ryan ♂'},
  {v:'en-GB-ThomasNeural',l:'EN GB · Thomas ♂'},
  {v:'en-GB-SoniaNeural',l:'EN GB · Sonia ♀'},
  {v:'en-GB-LibbyNeural',l:'EN GB · Libby ♀'},
  {v:'en-GB-MaisieNeural',l:'EN GB · Maisie ♀'},
  {v:'pt-BR-AntonioNeural',l:'PT BR · Antônio ♂'},
  {v:'pt-BR-FranciscaNeural',l:'PT BR · Francisca ♀'},
  {v:'pt-BR-ThalitaMultilingualNeural',l:'PT BR · Thalita ♀'},
  {v:'fr-FR-HenriNeural',l:'FR · Henri ♂'},
  {v:'fr-FR-RemyMultilingualNeural',l:'FR · Rémy ♂'},
  {v:'fr-FR-DeniseNeural',l:'FR · Denise ♀'},
  {v:'fr-FR-EloiseNeural',l:'FR · Eloise ♀'},
  {v:'fr-FR-VivienneMultilingualNeural',l:'FR · Vivienne ♀'},
  {v:'it-IT-DiegoNeural',l:'IT · Diego ♂'},
  {v:'it-IT-GiuseppeMultilingualNeural',l:'IT · Giuseppe ♂'},
  {v:'it-IT-IsabellaNeural',l:'IT · Isabella ♀'},
  {v:'it-IT-ElsaNeural',l:'IT · Elsa ♀'}
];
function _llenarSelectVoces(sel, selected){
  if(!sel) return;
  var cur=selected||sel.value||'';
  sel.innerHTML='';
  _VOCES_LIST.forEach(function(o){
    var op=document.createElement('option');
    op.value=o.v; op.textContent=o.l;
    if(o.v===cur) op.selected=true;
    sel.appendChild(op);
  });
  if(cur) sel.value=cur;
}

function _syncVocesMentoresAlServidor(){ try{ ['grok-bot','cursor-waix-1'].forEach(function(id){ fetch('/api/consejo/voz_mentor',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mentor:id,voice:vozDeMentor(id),rate:rateDeMentor(id)})}).catch(function(){}); }); }catch(e){} }
try{ document.addEventListener('pageshow', function(){ try{_syncVocesMentoresAlServidor();}catch(e){} }); document.addEventListener('visibilitychange', function(){ if(!document.hidden) try{_syncVocesMentoresAlServidor();}catch(e){} }); }catch(e){}
var _VOZ_MENTOR_DEF={'grok-bot':'es-MX-JorgeNeural','cursor-waix-1':'es-MX-DaliaNeural'};
function _vozKeyMentor(id){ return 'waix_voice_mentor_'+id; }
function vozDeMentor(id){
  try{
    var v=localStorage.getItem(_vozKeyMentor(id));
    if(v) return v;
  }catch(e){}
  return _VOZ_MENTOR_DEF[id]||_VOZ_MENTOR_DEF['grok-bot']||'es-MX-JorgeNeural';
}

function _fmtRatePct(n){
  n=parseInt(n,10); if(isNaN(n)) n=-8;
  n=Math.max(-50,Math.min(50,n));
  return (n>0?'+':'')+n+'%';
}
function _normRate(s){
  var m=String(s==null?'-8%':s).trim().match(/^([+-]?\d+)%?$/);
  var n=m?parseInt(m[1],10):-8;
  if(isNaN(n)) n=-8;
  n=Math.max(-50,Math.min(50,n));
  return n+'%';
}
function _rateNum(s){
  var m=String(_normRate(s)).match(/^([+-]?\d+)/);
  return m?parseInt(m[1],10):-8;
}
function _rateKeyMentor(id){ return 'waix_speed_mentor_'+id; }
function rateDeMentor(id){
  try{
    var v=localStorage.getItem(_rateKeyMentor(id));
    if(v!=null && v!=='') return _normRate(v);
  }catch(e){}
  return '-8%';
}
function rateDeWaix(){
  try{ return _normRate(localStorage.getItem('waix_speed')||'-8%'); }catch(e){ return '-8%'; }
}
function guardarRateMentor(id, n, el){
  var r=_normRate(n);
  try{ localStorage.setItem(_rateKeyMentor(id), r); }catch(e){}
  try{ fetch('/api/consejo/voz_mentor',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mentor:id,voice:vozDeMentor(id),rate:r})}).catch(function(){}); }catch(e){}
  try{
    if(el && el.tagName==='INPUT'){ el.value=_rateNum(r); }
    var b=(el&&el.parentElement)&&el.parentElement.querySelector('b');
    if(b) b.textContent=_fmtRatePct(_rateNum(r));
  }catch(e){}
}

function guardarVozMentor(id, v){
  try{ localStorage.setItem(_vozKeyMentor(id), v); }catch(e){}
  try{ fetch('/api/consejo/voz_mentor',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mentor:id,voice:v,rate:rateDeMentor(id)})}).catch(function(){}); }catch(e){}
  try{ if(typeof toast==='function') toast('Voz de '+_nombreMentor(id)+': '+v.replace(/Neural$/,'').split('-').slice(-1)[0]); }catch(e){}
}
function abrirVozMentor(ev, id){
  try{ if(ev){ ev.stopPropagation(); ev.preventDefault(); } }catch(e){}
  var chip=document.getElementById('chip-'+id); if(!chip) return;
  var open=chip.classList.contains('voz-open');
  ['grok-bot','cursor-waix-1'].forEach(function(x){
    var c=document.getElementById('chip-'+x); if(c) c.classList.remove('voz-open');
  });
  if(!open){
    chip.classList.add('voz-open');
    var panel=chip.querySelector('.mc-voz');
    var sel=panel&&panel.querySelector('select');
    if(sel) _llenarSelectVoces(sel, vozDeMentor(id));
    var rng=panel&&panel.querySelector('input.mc-rate-num,input[type=number]');
    if(rng){ var n=_rateNum(rateDeMentor(id)); rng.value=n; var b=panel.querySelector('.mc-rate b'); if(b) b.textContent=_fmtRatePct(n); }
  }
}
function _initVocesMentores(){
  try{
    var cv=document.getElementById('cfgVoice');
    if(cv) _llenarSelectVoces(cv, localStorage.getItem('waix_voice')||'es-ES-AlvaroNeural');
  }catch(e){}
  ['grok-bot','cursor-waix-1'].forEach(function(id){
    var chip=document.getElementById('chip-'+id); if(!chip) return;
    var panel=chip.querySelector('.mc-voz');
    var sel=panel&&panel.querySelector('select');
    if(sel) _llenarSelectVoces(sel, vozDeMentor(id));
    var rng=panel&&panel.querySelector('input.mc-rate-num,input[type=number]');
    if(rng){ var n=_rateNum(rateDeMentor(id)); rng.value=n; var b=panel.querySelector('.mc-rate b'); if(b) b.textContent=_fmtRatePct(n); }
  });
}
try{_initVocesMentores();}catch(_eV){}


function toggleMentorChip(el){ if(!el) return; el.classList.toggle('open'); }
function _fmtHoraCorta(s){
  if(!s) return '';
  try{
    var m=String(s).match(/T(\d{2}:\d{2})/);
    if(m) return m[1];
    var d=new Date(s); if(!isNaN(d)) return d.toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'});
  }catch(e){}
  return String(s).slice(11,16)||s;
}
function _parseTsMentor(s){
  if(!s) return null;
  try{
    var x=String(s).replace(' ','T');
    var d=new Date(x);
    if(!isNaN(d)) return d.getTime();
  }catch(e){}
  return null;
}
function _etiquetaEstadoMentor(est){
  if(est==='trabajando') return 'trabajando';
  if(est==='esperando_ok') return 'esperando OK / conexión';
  return 'en espera';
}
function renderEstadoMentores(d){
  var box=document.getElementById('consejoEstadoBar'); if(!box) return;
  var ment=d&&d.mentores||{};
  var ahora=_parseTsMentor(d&&d.ahora) || Date.now();
  var uso=window._usoMent||{};
  function _sinCupo(id){
    var uso=window._usoMent||uso||{};
    var u=_cupoPremiumUnificado(uso)||((id==='grok-bot')?(uso.grok_bot||{}):(uso.cursor_waix_1||{}));
    if(u.sin_cupo===true || u.sin_cupo===1 || u.sin_cupo==='true') return true;
    if(u.modo_ahorro===true || u.modo_ahorro===1 || u.modo_ahorro==='true'){
      var pu=Number(u.pct_usado); if(!isNaN(pu) && pu>=99) return true;
    }
    var pu=Number(u.pct_usado); return (!isNaN(pu) && pu>=99.5);
  }
  ['grok-bot','cursor-waix-1'].forEach(function(id){
    var el=document.getElementById('chip-'+id); if(!el) return;
    var st=ment[id]||{};
    var est=st.estado||'espera';
    var sin=_sinCupo(id);
    el.classList.remove('trabajando','espera','esperando_ok','sin-cupo');
    if(sin){
      el.classList.add('sin-cupo','espera');
      est='espera';
    } else {
      el.classList.add(est);
    }
    var sub=el.querySelector('.mc-sub-txt')||el.querySelector('.mc-sub');
    var det=el.querySelector('.mc-det');
    var act=_parseTsMentor(st.actualizado);
    var stale=(!act) || ((ahora-act)>30*60*1000);
    // 25/11 FitoGF: acuse de recibo verificado (canal + aviso)
    var resp=st.respondio||'', fito=st.ultimo_fito||'', ac=st.acuse||'';
    var acTxt='', acTit='';
    if(resp && fito){ acTxt='✅ respondió '+(resp.slice(11,16)||''); acTit='Respondió en el canal ('+resp+') después de su último mensaje ('+fito+')';
      if(est==='trabajando'){ var _rt=_parseTsMentor(resp); if(_rt && act && _rt>=act){ est='espera'; el.classList.remove('trabajando'); el.classList.add('espera'); } } // 25/11 FitoGF: al responder, el chip vuelve solo
      if(est==='esperando_ok'){ est='espera'; el.classList.remove('esperando_ok'); el.classList.add('espera'); } }
    else if(est==='trabajando' && fito){ acTxt='👀 leído'; acTit='El mentor ya está trabajando en su mensaje'; }
    else if(ac==='entregado'){ acTxt='✓✓ recibido'; acTit='El aviso le llegó al mentor ('+(st.acuse_hora||'')+')'; }
    else if(ac==='sondeo'){ acTxt='✓ guardado'; acTit='Mensaje guardado; el mentor lo verá en su próxima revisión'; }
    else if(ac==='fallo'){ acTxt='⚠ no llegó'; acTit='El aviso al mentor falló ('+(st.acuse_hora||'')+'); el mensaje quedó guardado en el canal'; }
    else if(ac==='enviado'){ acTxt='✓ enviado'; acTit='Mensaje enviado; verificando que llegue'; }
    var label=_etiquetaEstadoMentor(est);
    if(sin){
      sub.textContent='sin cupo';
      label='sin cupo';
    } else if(stale && est!=='trabajando'){
      sub.textContent='en espera';
    } else if(est==='trabajando'){
      var t=(st.ultimo_paso&&st.ultimo_paso!=='mensaje de FitoGF')?('⚙ '+st.ultimo_paso):(st.tarea||'trabajando'); // 25/11 FitoGF: muestra el paso en vivo
      if(t.length>26) t=t.slice(0,25)+'…'; // 25/11 FitoGF 09:11: solo la acción; el resto al tocar el chip
      sub.textContent=t;
    } else if(est==='esperando_ok'){
      sub.textContent='en cola';
    } else {
      sub.textContent=label;
    }
    if(acTxt && fito){ if(est!=='trabajando' && !sin){ sub.textContent=acTxt; } sub.title=acTit; } // 25/11 FitoGF 09:11: el acuse va en el detalle
    var ahoraTxt=(est==='trabajando' && !sin)?('<div><b>Haciendo ahora:</b> '+_escC(st.ultimo_paso||st.tarea||'trabajando')+'</div>'):'';
    var base=ahoraTxt+'<div><b>Acuse:</b> '+_escC(acTxt?(acTxt+' — '+acTit):'—')+'</div>'+'<div><b>Estado:</b> '+_escC(label)+(sin?'':'')+(stale && !sin?' (stale)':'')+'</div>'
      +'<div><b>Tarea:</b> '+_escC(sin?(st.ultimo_paso||st.tarea||'Sin cupo'):(st.tarea||'—'))+'</div>'
      +'<div><b>Inicio:</b> '+_escC(st.inicio||'—')+'</div>'
      +'<div><b>Último paso:</b> '+_escC(st.ultimo_paso||'—')+'</div>'
      +'<div><b>Actualizado:</b> '+_escC(st.actualizado||'—')+'</div>';
    det.setAttribute('data-base', base);
    det.innerHTML=base;
  });
  try{
    var outer=document.getElementById('chip-mentores');
    var subU=document.getElementById('mentores-sub-txt');
    if(outer){
      var ids=['chip-grok-bot','chip-cursor-waix-1'];
      var rank={trabajando:3,esperando_ok:2,espera:1,'sin-cupo':0};
      var best='espera', bits=[];
      ids.forEach(function(cid){
        var el=document.getElementById(cid); if(!el) return;
        var est='espera';
        if(el.classList.contains('trabajando')) est='trabajando';
        else if(el.classList.contains('esperando_ok')) est='esperando_ok';
        else if(el.classList.contains('sin-cupo')) est='sin-cupo';
        var name=cid==='chip-grok-bot'?'GROK':'COMPOSER';
        var stxt=(el.querySelector('.mc-sub-txt')||{}).textContent||est;
        bits.push(name+': '+stxt);
        if((rank[est]||0)>(rank[best]||0)) best=est;
      });
      outer.classList.remove('trabajando','espera','esperando_ok','sin-cupo');
      outer.classList.add(best==='sin-cupo'?'espera':best);
      if(best==='sin-cupo') outer.classList.add('sin-cupo');
      if(subU) subU.textContent=bits.length?bits.join(' · '):_etiquetaEstadoMentor(best==='sin-cupo'?'espera':best);
    }
  }catch(e){}
  try{_pintarCuposEnChips();}catch(e){}
  try{_ajustarPollConsejo();}catch(e){}
}
var _estadoMentT=null;
function cargarEstadoMentores(){
  fetch('/api/consejo/estado_mentores').then(function(r){return r.json();}).then(function(d){
    renderEstadoMentores(d||{});
  }).catch(function(){});
}
function _hayChipNoEspera(){
  try{
    var ids=['chip-mentores','chip-grok-bot','chip-cursor-waix-1'];
    for(var i=0;i<ids.length;i++){
      var el=document.getElementById(ids[i]); if(!el) continue;
      if(el.classList.contains('trabajando')||el.classList.contains('esperando_ok')) return true;
      if(!el.classList.contains('espera') && !el.classList.contains('sin-cupo')) return true;
    }
  }catch(e){}
  return false;
}
function _msgFitoSinRespuesta(msgs){
  msgs=msgs||window._consejoMsgs||[];
  var lastF=-1;
  for(var i=msgs.length-1;i>=0;i--){
    var d=msgs[i]&&msgs[i].de;
    if(d==='FitoGF'||d==='dueño'){ lastF=i; break; }
  }
  if(lastF<0) return false;
  for(var j=lastF+1;j<msgs.length;j++){
    var dd=msgs[j]&&msgs[j].de;
    if(dd==='grok-bot'||dd==='cursor-waix-1') return false;
  }
  return true;
}
function _consejoQuiereRefreshRapido(){
  return _hayChipNoEspera() || window._consejoPendienteRespuesta || _msgFitoSinRespuesta();
}
function _ajustarPollConsejo(){
  try{
    if(!_consejoVisible()) return;
    var rapido=_consejoQuiereRefreshRapido();
    var ms=rapido?5000:60000;
    if(window._consejoPollMs===ms && _consejoT) return;
    window._consejoPollMs=ms;
    if(_consejoT){clearInterval(_consejoT);_consejoT=null;}
    if(_estadoMentT){clearInterval(_estadoMentT);_estadoMentT=null;}
    _consejoT=setInterval(function(){
      try{ if(!_consejoVisible()) return; cargarConsejo(); }catch(e){}
    }, ms);
  }catch(e){}
}


window._tareasFiltro = window._tareasFiltro || 'todas';
function setTareasFiltro(f, btn){
  window._tareasFiltro = f || 'todas';
  var box=document.getElementById('tareasFiltros');
  if(box){ Array.prototype.forEach.call(box.querySelectorAll('[data-filtro]'), function(b){ b.classList.toggle('active', b.getAttribute('data-filtro')===window._tareasFiltro); }); }
  cargarTareasPanel();
}
window._entrenoFiltro = window._entrenoFiltro || 'todas';
function setEntrenoFiltro(f, btn){
  window._entrenoFiltro = f || 'todas';
  var box=document.getElementById('entrenoFiltros');
  if(box){ Array.prototype.forEach.call(box.querySelectorAll('[data-filtro]'), function(b){ b.classList.toggle('active', b.getAttribute('data-filtro')===window._entrenoFiltro); }); }
  cargarEntrenoPanel();
}
function openActividadesPanel(tab){
  var p=document.getElementById('actividadesPanel'); if(!p) return;
  p.style.display='flex';
  setActividadesTab(tab||'en_curso');
}
function closeActividadesPanel(){
  var p=document.getElementById('actividadesPanel'); if(p) p.style.display='none';
  if(window._tareasT){ clearInterval(window._tareasT); window._tareasT=null; }
  if(window._entrenoT){ clearInterval(window._entrenoT); window._entrenoT=null; }
  if(window._enCursoT){ clearInterval(window._enCursoT); window._enCursoT=null; }
}
function setActividadesTab(tab, btn){
  window._actTab = tab || 'en_curso';
  var tabs=document.getElementById('actividadesTabs');
  if(tabs){ Array.prototype.forEach.call(tabs.querySelectorAll('[data-act-tab]'), function(b){ b.classList.toggle('active', b.getAttribute('data-act-tab')===window._actTab); }); }
  var cp=document.getElementById('enCursoPane');
  var tp=document.getElementById('tareasPane');
  var ep=document.getElementById('entrenoPane');
  if(cp) cp.style.display = (window._actTab==='en_curso') ? 'flex' : 'none';
  if(tp) tp.style.display = (window._actTab==='tareas') ? 'flex' : 'none';
  if(ep) ep.style.display = (window._actTab==='entreno') ? 'flex' : 'none';
  if(window._tareasT){ clearInterval(window._tareasT); window._tareasT=null; }
  if(window._entrenoT){ clearInterval(window._entrenoT); window._entrenoT=null; }
  if(window._enCursoT){ clearInterval(window._enCursoT); window._enCursoT=null; }
  if(window._actTab==='en_curso'){
    cargarEnCursoPanel();
    // 21/11 FitoGF OK: 6s (antes 2s × 4 APIs ahogaba el teléfono)
    window._enCursoT=setInterval(cargarEnCursoPanel, 6000);
  } else if(window._actTab==='tareas'){
    cargarTareasPanel();
    window._tareasT=setInterval(cargarTareasPanel, 12000);
  } else {
    cargarEntrenoPanel();
    window._entrenoT=setInterval(cargarEntrenoPanel, 12000);
  }
}
async function cargarEnCursoPanel(){
  var body=document.getElementById('enCursoBody'); if(!body) return;
  var pant=document.getElementById('enCursoPantalla');
  if(document.hidden) return;
  if(window._enCursoInflight) return;
  window._enCursoInflight=true;
  try{
    var _ts=Date.now();
    var _res=await Promise.all([
      fetch('/api/tareas?t='+_ts).catch(function(){return null;}),
      fetch('/api/entrenamientos?t='+_ts).catch(function(){return null;}),
      fetch('/api/busy?t='+_ts).catch(function(){return null;}),
      fetch('/api/status?t='+_ts).catch(function(){return null;})
    ]);
    var rt=_res[0], re=_res[1], rb=_res[2], rs=_res[3];
    var dt=(rt && rt.ok)? await rt.json() : {};
    var de=(re && re.ok)? await re.json() : {};
    var busy=(rb && rb.ok)? await rb.json() : {};
    var st=(rs && rs.ok)? await rs.json() : {};
    var usando=busy.usando || {};
    if(st.model && !usando.modelo) usando.modelo = st.model;
    var items=[];
    function add(arr, origen){
      (arr||[]).forEach(function(t){ var x=Object.assign({}, t); x._origen=origen; items.push(x); });
    }
    add(dt.en_curso, 'tarea');
    add(de.en_curso, 'entrenamiento');
    // 20/11: mismo slug no debe verse 2 veces (proyecto + entrenamiento sintético)
    (function(){
      var seen={};
      var out=[];
      items.forEach(function(t){
        var s=String(t.slug||'');
        if(!s){ out.push(t); return; }
        if(seen[s]){
          // preferir proyecto/tarea sobre entrenamiento duplicado
          var prev=seen[s];
          var pref=(t._origen==='tarea' || t.tipo==='proyecto') && (prev._origen==='entrenamiento' || prev.tipo==='entrenamiento');
          if(pref){ out[out.indexOf(prev)]=t; seen[s]=t; }
          return;
        }
        seen[s]=t; out.push(t);
      });
      items=out;
    })();
    // 21/11 FitoGF: no mezclar slug de /api/tareas con título de /api/busy (contradicciones)
    var ahora=dt.ahora || de.ahora || '';
    var ahoraTitulo='';
    if(busy && busy.ahora && busy.ahora.slug && (busy.busy || busy.reposo_busy)){
      ahora=String(busy.ahora.slug);
      ahoraTitulo=String(busy.ahora.titulo||busy.ahora.enunciado||'').trim();
    }
    if(ahora && !items.length){
      ['en_progreso','hechas','en_revision','archivado','pendientes'].forEach(function(k){
        (dt[k]||[]).forEach(function(t){ if(t.slug===ahora){ var x=Object.assign({},t); x.bucket='en_curso'; x._origen='tarea'; items.push(x); }});
        (de[k]||[]).forEach(function(t){ if(t.slug===ahora){ var x=Object.assign({},t); x.bucket='en_curso'; x._origen='entrenamiento'; items.push(x); }});
      });
    }
    function bloqueUsando(){
      var lines=[];
      if(usando.modelo) lines.push('Modelo: '+usando.modelo);
      if(usando.paso || busy.step || busy.detail) lines.push('Intención actual: '+(usando.paso||busy.step||busy.detail||'—'));
      if((usando.herramientas||[]).length) lines.push('Herramientas que está tocando:\n- '+(usando.herramientas||[]).join('\n- '));
      if((usando.modulos||[]).length) lines.push('Módulos a mano:\n- '+(usando.modulos||[]).slice(0,12).join('\n- '));
      if((usando.diccionarios||[]).length) lines.push('Diccionarios:\n- '+(usando.diccionarios||[]).slice(0,10).join('\n- '));
      if((usando.complementos||[]).length) lines.push('Complementos:\n- '+(usando.complementos||[]).slice(0,10).join('\n- '));
      if(!lines.length) lines.push('En reposo: todavía no hay cadena de pensamiento.');
      return lines.join('\n\n');
    }
    // 21/11: tarjeta coherente con lo que busy está ejecutando
    (function(){
      var liveSlug=(busy && busy.ahora && busy.ahora.slug) ? String(busy.ahora.slug) : '';
      if(busy && busy.busy && liveSlug){
        var found=null;
        items.forEach(function(t){ if(String(t.slug||'')===liveSlug) found=t; });
        if(!found){
          var _oriLive=(busy.ahora && busy.ahora.origen) || 'reposo';
          var _esEnt=/entrenamiento|reposo/i.test(String(_oriLive)) || /^(ejercicio_local|ciclo_reposo)$/.test(liveSlug) || liveSlug.indexOf('practica_')===0;
          items.unshift({
            slug: liveSlug,
            nombre: (busy.ahora && (busy.ahora.titulo||busy.ahora.enunciado)) || liveSlug,
            titulo: (busy.ahora && busy.ahora.titulo) || '',
            tarea: (busy.ahora && (busy.ahora.enunciado||busy.ahora.paso)) || (busy.detail||''),
            estado: 'trabajando',
            bucket: 'en_curso',
            tipo: _esEnt ? 'entrenamiento' : 'proyecto',
            _origen: _esEnt ? 'entrenamiento' : (_oriLive || 'tarea'),
            _live: true,
            paso: (busy.ahora && (busy.ahora.paso_n!=null?busy.ahora.paso_n:null)),
            pasos_total: busy.ahora && busy.ahora.pasos_total
          });
        } else {
          found._live=true;
          found.estado='trabajando';
          if(/entrenamiento|reposo/i.test(String((busy.ahora&&busy.ahora.origen)||'')) || /^(ejercicio_local|ciclo_reposo)$/.test(liveSlug) || liveSlug.indexOf('practica_')===0){
            found.tipo='entrenamiento';
            found._origen='entrenamiento';
          }
          if(busy.ahora && busy.ahora.titulo) found.titulo=busy.ahora.titulo;
        }
        items.forEach(function(t){
          if(String(t.slug||'')!==liveSlug && t.bucket==='en_curso'){
            t._live=false;
            if(!t.estado || t.estado==='pendiente' || t.estado==='trabajando'){
              t.estado='en_cola';
            }
            t._nota_ui='En cola (Waix está en otra actividad ahora)';
          }
        });
      }
    })();
    // 05/12 18:21 FitoGF: en «En curso» solo lo que se ejecuta ahora; lo que espera turno va en una línea aparte
    var _enEspera=[];
    if(items.some(function(t){return t._live;})){
      _enEspera=items.filter(function(t){return !t._live && t._nota_ui;});
      items=items.filter(function(t){return t._live || !t._nota_ui;});
    }
    body.innerHTML='';
    var note=document.createElement('div');
    note.style.cssText='opacity:.75;font-size:0.8rem;margin-bottom:4px;';
    if(!ahora && busy && busy.ahora && busy.ahora.slug){ ahora=busy.ahora.slug; }
    if(!ahoraTitulo && busy && busy.ahora && busy.ahora.titulo){ ahoraTitulo=String(busy.ahora.titulo||''); }
    // título solo si pertenece al mismo slug (evita «finanzas · piano_apk»)
    var _tit=ahoraTitulo;
    if(_tit && busy && busy.ahora && busy.ahora.slug && String(busy.ahora.slug)!==String(ahora)){
      _tit='';
    }
    if(!_tit && busy && busy.ahora && String(busy.ahora.slug||'')===String(ahora||'')){
      _tit=String(busy.ahora.titulo||'');
    }
    note.textContent = ahora
      ? ('Ahora: '+(_tit?(_tit+' · '):'')+ahora+((busy && (busy.solo_manual || busy.detenido || /detenid/i.test(String((busy.usando&&busy.usando.paso)||busy.step||busy.detail||''))))?' · detenido':(busy.busy?' · trabajando':' · en espera')))
      : (busy && busy.busy ? 'Waix trabajando…' : 'Waix en espera (nada en curso)');
    body.appendChild(note);
    if(_enEspera.length){
      var _ne=document.createElement('div');
      _ne.style.cssText='opacity:.75;font-size:0.8rem;margin:2px 0 6px;';
      _ne.textContent='⏳ Esperando turno (lo retomo al terminar): '+_enEspera.map(function(t){return t.titulo||t.nombre||_slugBonito(t.slug);}).join(', ');
      body.appendChild(_ne);
    }
    if(!items.length){
      var empty=document.createElement('div');
      empty.style.cssText='opacity:.7;padding:12px 0;';
      // 20/11: no contradecir el banner "Ahora … trabajando" (p.ej. ciclo_reposo sin tarjeta)
      if(busy && busy.busy){
        var _paso=String((busy.usando&&busy.usando.paso)||busy.step||busy.detail||busy.fuente||'reposo');
        empty.textContent='Waix está en un ciclo interno ('+_paso.replace(/[<>]/g,'').slice(0,80)+'), sin tarjeta de proyecto/entrenamiento.';
      } else if(ahora){
        empty.textContent='Referencia «'+String(ahora).replace(/[<>]/g,'').slice(0,60)+'», pero sin actividad con tarjeta en curso.';
      } else {
        empty.textContent='No hay una actividad ejecutándose en este momento.';
      }
      body.appendChild(empty);
      var info=document.createElement('div');
      info.style.cssText='background:var(--card);border:1px solid var(--border);border-radius:10px;padding:10px 12px;white-space:pre-wrap;font-size:0.82rem;line-height:1.4;max-height:9.5em;overflow:auto;-webkit-overflow-scrolling:touch;';
      info.textContent=bloqueUsando();
      body.appendChild(info);
    } else {
      items.forEach(function(t){
        if(!t._origen) t._origen = t.tipo==='entrenamiento' || t.tipo==='maestria' ? (t.tipo==='maestria'?'tarea':'entrenamiento') : (String(t.slug||'').indexOf('practica_')===0?'entrenamiento':'tarea');
        if(String(t.slug)==='ejercicio_local') t._origen='entrenamiento';
        t._extraDetalle = 'Qué está usando ahora:\n'+bloqueUsando();
        body.appendChild(_tareaCard(t));
      });
    }
    if(pant){
      // SOLO pensamiento narrativo — NUNCA el feed de eventos del Backstage
      pant.innerHTML='';
      // sin título/explicación (pedido FitoGF 17:38): el cerebro habla solo

      function bubble(label, text, tone){
        var row=document.createElement('div');
        row.style.cssText='margin:0 0 12px;padding:10px 12px;border-radius:14px;background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.06);';
        if(tone==='now') row.style.borderColor='rgba(251,191,36,.45)';
        var lab=document.createElement('div');
        lab.style.cssText='font-size:0.7rem;letter-spacing:.04em;text-transform:uppercase;opacity:.55;margin-bottom:4px;';
        lab.textContent=label;
        var tx=document.createElement('div');
        tx.textContent=text;
        row.appendChild(lab); row.appendChild(tx);
        pant.appendChild(row);
      }

      // Pantalla de razonamiento: enunciado → análisis → herramientas/dicts/módulos → ahora
      var enunciado = (busy.enunciado || (busy.ahora && busy.ahora.enunciado) || (usando && usando.enunciado) || '').trim();
      // 21/11: enunciado solo si pertenece al slug que se muestra como Ahora
      try{
        var _bs=(busy.ahora && busy.ahora.slug)?String(busy.ahora.slug):'';
        if(enunciado && ahora && _bs && String(ahora)!==_bs){ enunciado=''; }
      }catch(_e){}
      var analisis = (usando && usando.analisis) || busy.pensamiento || [];
      if(!Array.isArray(analisis)) analisis = [String(analisis||'')];
      // 20/11 FitoGF: si el hilo quedó en frases fijas de "tomo reposo", usar lines/detalle vivos
      var _gate=function(a){
        var s=(Array.isArray(a)?a.join(' '):String(a||'')).toLowerCase();
        return /reviso si puedo entrenar|tomo el turno de reposo|reposo omitido/.test(s);
      };
      if(_gate(analisis) || _gate(busy.pensamiento)){
        var live=[];
        var _softAdorno=/con calma|contento|me concentro|cierro este ejercicio contento/i;
        if(busy.detail && !_softAdorno.test(String(busy.detail))) live.push(String(busy.detail));
        (busy.lines||[]).forEach(function(x){
          x=String(x||'').trim();
          if(!x) return;
          if(/llama-server|pgrep|^\d+ /.test(x)) return;
          if(_softAdorno.test(x)) return;
          if(live.indexOf(x)>=0) return;
          live.push(x);
        });
        var _st=(busy.step || (usando&&usando.paso) || '').trim();
        if(_st && !_softAdorno.test(_st)) live.push(_st);
        if(live.length) analisis=live.slice(0,8);
      }
      var herr = (usando && usando.herramientas) || [];
      var dics = (usando && usando.diccionarios) || [];
      var mods = (usando && usando.modulos) || [];
      var lecs = (usando && usando.lecciones) || '';
      var esp = (usando && usando.esperado) || (busy.ahora && busy.ahora.esperado) || '';
      var paso=(busy.step || (usando&&usando.paso) || busy.detail || '').trim();
      var rich = !!(enunciado || analisis.length || herr.length || dics.length);
      var hilo=busy.hilo || [];
      if(hilo.length){
        // Cerebro vivo: pensamiento ACTUAL arriba + razonamiento profundo legible abajo (FitoGF 20:07)
        var vivos=hilo.slice(-24);
        var actual=vivos[vivos.length-1]||{};
        var prev=vivos.slice(0,-1).reverse();
        var brain=document.createElement('div');
        brain.id='hiloCerebro';
        brain.style.cssText='position:relative;display:block;margin:0;padding:12px 10px 14px;border-radius:14px;background:radial-gradient(600px 220px at 50% 0%, rgba(251,191,36,.12), transparent 60%), rgba(0,0,0,.22);border:1px solid rgba(251,191,36,.26);overflow:visible;';
        if(!document.getElementById('hiloPulseStyle')){
          var st=document.createElement('style'); st.id='hiloPulseStyle';
          st.textContent='@keyframes hiloIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}';
          document.head.appendChild(st);
        }
        // — zona superior: pensamiento actual —
        var nowTx=document.createElement('div');
        nowTx.style.cssText='font-size:1.05rem;line-height:1.45;font-weight:650;letter-spacing:.01em;white-space:pre-wrap;word-break:break-word;animation:hiloIn .3s ease;color:#fff7ed;';
        // 21/11 FitoGF: el pensamiento ACTUAL tampoco puede ser adorno («contento», etc.)
        (function(){
          var soft=/con calma|contento|me concentro|cierro este ejercicio contento/i;
          var cand=String(actual.yo || actual.texto || '').trim();
          if(soft.test(cand)){
            cand='';
            for(var _k=vivos.length-1;_k>=0;_k--){
              var _tx=String(vivos[_k].yo||vivos[_k].texto||'').trim();
              if(_tx && !soft.test(_tx)){ cand=_tx; break; }
            }
            if(!cand){
              cand=String(paso||(usando&&usando.paso)||(busy.ahora&&busy.ahora.paso)||'').trim();
            }
            if(!cand) cand='Trabajando el paso actual (sin narrativa de adorno).';
          }
          nowTx.textContent=cand || '…';
        })();
        brain.appendChild(nowTx);

        // — zona inferior: razonamiento profundo (aprovecha el espacio vacío) —
        var deep=document.createElement('div');
        deep.id='hiloProfundo';
        deep.style.cssText='margin-top:14px;padding-top:12px;padding-bottom:8px;border-top:1px solid rgba(251,191,36,.22);display:block;';

        function deepBlock(titulo, cuerpo, opt){
          if(!cuerpo) return;
          var b=document.createElement('div');
          b.style.cssText='padding:8px 10px;margin:0 0 10px;border-radius:10px;background:rgba(255,255,255,0.045);border:1px solid rgba(255,255,255,0.07);';
          if(opt && opt.hl) b.style.borderColor='rgba(251,191,36,.35)';
          var t=document.createElement('div');
          t.style.cssText='font-size:0.68rem;letter-spacing:.05em;text-transform:uppercase;color:#fde68a;opacity:.9;margin-bottom:4px;';
          t.textContent=titulo;
          var c=document.createElement('div');
          c.style.cssText='font-size:0.9rem;line-height:1.5;color:#f1f5f9;opacity:.98;white-space:pre-wrap;word-break:break-word;';
          c.textContent=cuerpo;
          b.appendChild(t); b.appendChild(c);
          deep.appendChild(b);
        }

        // Racha del ejercicio actual (desde la última «situacion»), no mezclar con ejercicios viejos
        var startIdx=0;
        for(var si=vivos.length-1; si>=0; si--){
          if(String(vivos[si].tipo||'')==='situacion'){ startIdx=si; break; }
        }
        var streak=vivos.slice(startIdx);

        // Enunciado completo: preferir busy/ahora (sin corte corto del monólogo)
        var _enu=(enunciado||'').trim();
        if(!_enu){
          for(var _i=streak.length-1;_i>=0;_i--){
            var _h=streak[_i];
            if((_h.tipo==='enunciado' || /^Enunciado:/i.test(String(_h.yo||_h.texto||''))) && (_h.yo||_h.texto)){
              _enu=String(_h.yo||_h.texto||'').replace(/^Enunciado:\s*/i,''); break;
            }
          }
        }
        if(_enu) deepBlock('Enunciado', _enu, {hl:true});
        if(esp) deepBlock('Resultado esperado', String(esp));

        // Razonamiento cronológico completo de la racha (legible, sin opacidad baja)
        var cadena=[];
        // 21/11 FitoGF: razonamiento lógico (qué/cómo), no monólogo de adorno
        var _prio={resultado:1,accion:1,fallo:1,exito:1,plan:1,herramienta:1,meta:1,analisis:2,situacion:3,piensa:3};
        var _hasHard=streak.some(function(h){ var t=String(h.tipo||''); return _prio[t]===1; });
        streak.forEach(function(h){
          var tip=String(h.tipo||'');
          if(tip==='enunciado') return;
          if(_hasHard && (_prio[tip]||9)>=3) return; // omitir situacion/piensa blandos si hay pasos duros
          var tx=String(h.yo||h.texto||'').trim();
          if(!tx) return;
          if(h===actual) return; // el actual ya está arriba
          if(/^Enunciado:/i.test(tx)) return;
          if(/con calma|contento|me concentro/i.test(tx)) return;
          if(esp && tx===('Lo que espero imprimir: '+String(esp))) return;
          if(cadena.length && cadena[cadena.length-1]===tx) return;
          cadena.push(tx);
        });
        // si la racha es corta, completar con análisis/herramientas vivos
        if(cadena.length<3 && analisis.length){
          analisis.filter(Boolean).forEach(function(x){
            x=String(x||'').trim();
            if(x && cadena.indexOf(x)<0) cadena.push(x);
          });
        }
        if(cadena.length){
          deepBlock('Razonamiento', cadena.slice(0,10).map(function(x,i){ return (i+1)+'. '+x; }).join('\n\n'));
        }

        if(herr.length || dics.length){
          var det=document.createElement('details');
          det.style.cssText='margin:0 0 10px;padding:8px 10px;border-radius:10px;background:rgba(255,255,255,0.045);border:1px solid rgba(255,255,255,0.07);';
          var sum=document.createElement('summary');
          sum.textContent='Más detalles';
          sum.style.cssText='cursor:pointer;color:#93c5fd;font-size:0.85rem;';
          det.appendChild(sum);
          var body=document.createElement('div');
          body.style.cssText='margin-top:8px;font-size:0.8rem;opacity:.9;white-space:pre-wrap;';
          var parts=[];
          if(herr.length) parts.push('Herramientas:\n'+herr.slice(0,10).map(function(x){return '· '+String(x);}).join('\n'));
          if(dics.length) parts.push('Diccionarios:\n'+dics.slice(0,8).map(function(x){return '· '+String(x);}).join('\n'));
          body.textContent=parts.join('\n\n');
          det.appendChild(body);
          deep.appendChild(det);
        }

        if(!deep.childNodes.length){
          var tip=document.createElement('div');
          tip.style.cssText='opacity:.7;font-size:0.82rem;padding:6px 2px;';
          tip.textContent='Esperando más detalle del razonamiento…';
          deep.appendChild(tip);
        }
        brain.appendChild(deep);
        pant.appendChild(brain);
        rich = true;
      }

      // Con cerebro activo no apilar tarjetas tipo historial
      if(!hilo.length){
        if(enunciado){
          bubble('Enunciado del ejercicio', enunciado, hilo.length?'':'now');
        }
        if(analisis.length){
          bubble('Qué analiza', analisis.filter(Boolean).slice(0,6).join('\n'), enunciado?'':'now');
        } else if((busy.pensamiento||[]).length){
          bubble('Qué analiza', (busy.pensamiento||[]).slice(0,6).join('\n'), '');
        }
        if(herr.length){
          bubble('Herramientas', herr.slice(0,10).map(function(x){return '· '+String(x);}).join('\n'), '');
        }
        if(dics.length){
          bubble('Diccionarios', dics.slice(0,10).map(function(x){return '· '+String(x);}).join('\n'), '');
        }
        if(mods.length){
          bubble('Módulos', mods.slice(0,10).map(function(x){return '· '+String(x);}).join('\n'), '');
        }
        if(lecs){
          bubble('Lecciones a mano', String(lecs).slice(0,300), '');
        }
        if(esp){
          bubble('Resultado esperado', String(esp).slice(0,200), '');
        }
      }

      var chain=[];
      if(hilo.length){
        // cerebro ya cubre el flujo; no apilar "Reciente/Siguiente"
      } else {
      // Cadena reciente desde lines (intención→prueba→resultado)
      (busy.lines||[]).slice(-8).forEach(function(x){
        x=String(x||'').trim().replace(/^Waix\s+/,'');
        if(!x || /llama-server|pgrep|^\d+ /.test(x)) return;
        if(/Arrancando sesión de reposo/.test(x) && (busy.lines||[]).length>2) return;
        chain.push(['Reciente', x.slice(0,220)]);
      });
      if(paso){
        var human=paso
          .replace(/^Waix\s+/,'')
          .replace(/^paso\s+(\d+)\/(\d+):\s*pensando.*/i,'Estoy pensando el paso $1 de $2…')
          .replace(/^paso\s+(\d+)\/(\d+):\s*/i,'En el paso $1 de $2: ')
          .replace(/^paso\s+(\d+):\s*/i,'Paso $1: ');
        chain.push(['Ahora', human]);
      }
      (busy.lines||[]).forEach(function(x){
        x=String(x||'').trim().replace(/^Waix\s+/,'');
        if(!x || x===paso) return;
        if(/llama-server|pgrep|reposo:\s*reposo/i.test(x)) return;
        if(/consultando|esperando límite|juez:|tool:/i.test(x)){
          x=x.replace(/consultando/i,'Consulto')
             .replace(/esperando límite/i,'Espero el límite')
             .replace(/juez:\s*/i,'Reviso el resultado: ')
             .replace(/tool:\s*/i,'Pruebo la herramienta ');
          chain.push(['Siguiente', x]);
        } else if(!rich && x.length>8 && !/^\d+ /.test(x)){
          chain.push(['Nota', x.slice(0,180)]);
        }
      });
      if(chain.length){
        chain.slice(0,6).forEach(function(pair, i){
          bubble(pair[0], pair[1], (!rich && i===0)?'now':'');
        });
      }
      if(!rich && !chain.length){
        bubble('Estado', busy.busy ? 'Está ocupado, pero aún no narró el paso.' : 'En reposo. Cuando retome un proyecto verá aquí su razonamiento, no la bitácora técnica.', 'now');
      }
      } // fin else !hilo.length
      if(pant && !pant.childNodes.length){
        var empty=document.createElement('div');
        empty.style.cssText='opacity:.55;font-size:0.85rem;padding:8px;';
        empty.textContent='Esperando el próximo pensamiento…';
        pant.appendChild(empty);
      }

    }
  }catch(e){
    body.textContent='No se pudo cargar lo en curso';
    if(pant) pant.textContent=String(e);
  }finally{
    window._enCursoInflight=false;
  }
}
function openTareasPanel(){ openActividadesPanel('en_curso'); }
function closeTareasPanel(){ closeActividadesPanel(); }
function openEntrenoPanel(){ openActividadesPanel('entreno'); }
function closeEntrenoPanel(){ closeActividadesPanel(); }
function _tareasMsg(txt, ok){
  var ids=['enCursoStatus','tareasStatus','entrenoStatus'];
  var nodes=ids.map(function(id){ return document.getElementById(id); }).filter(Boolean);
  if(!nodes.length) return;
  nodes.forEach(function(s){
    s.style.display='block';
    s.style.color= ok===false ? '#f87171' : (ok===true ? '#4ade80' : 'inherit');
    s.textContent=txt||'';
  });
  if(window._tareasMsgT) clearTimeout(window._tareasMsgT);
  if(txt){ window._tareasMsgT=setTimeout(function(){ nodes.forEach(function(s){ s.style.display='none'; }); }, 4000); }
}
function _slugBonito(slug){
  return String(slug||'').replace(/^practica_/,'').replace(/^proyecto_/,'').replace(/_/g,' ').replace(/\b\w/g,function(c){return c.toUpperCase();});
}
function _estadoClaro(t){
  if(t.detenido_manual || t.bucket==='detenido') return 'Detenida';
  if(t.bucket==='archivado') return 'Archivado';
  // 21/11 FitoGF: distinguir ejecutando ahora vs en cola (evita contradicción con el pensamiento)
  if(t._live) return 'Ejecutando ahora';
  if(t.estado==='en_cola' || t._nota_ui) return (t.trabado?'Trabado · en cola':'En cola');
  if(t.bucket==='en_curso') return (t.trabado?'Trabado':'En curso');
  if(t.forzado || t.ignorapausa) return (t.trabado?'Trabado':'En progreso');
  // Hechas primero: motivo_espera=ya_completado no debe pintar «En espera»
  if(t.bucket==='hechas' || t.estado==='ok') return 'Hecha';
  if(t.bucket==='en_revision') return 'En revisión';
  if(t.pausa || (t.motivo_espera && String(t.motivo_espera).indexOf('pausa_hasta')===0 && !t.forzado)) return 'Pausada';
  if(t.motivo_espera && !t.forzado) return 'En espera';
  if(t.bucket==='en_progreso' || t.bucket==='pendientes') return (t.trabado?'Trabado':'En progreso');
  return String(t.estado||'');
}
function _implEtiqueta(t){
  if(t.bucket!=='hechas' && t.bucket!=='en_revision' && t.bucket!=='archivado') return '';
  return t.implementado ? 'implementado' : 'no implementado';
}
var _RESW={};function _cargarResW(){fetch('/resumenes_waix.json?t='+Date.now()).then(function(r){return r.ok?r.json():{};}).then(function(d){_RESW=d||{};}).catch(function(){});}
_cargarResW();setInterval(_cargarResW,60000);
function _resumenSimple(t){
  var slug=String(t.slug||'');
  /* 24/11 FitoGF: primero el texto que escribió Waix con sus palabras */
  var _pn=String(t.paso==null?'':t.paso).match(/\d+/);
  if(_pn && _RESW[slug+':'+_pn[0]] && _RESW[slug+':'+_pn[0]]!=='-') return _RESW[slug+':'+_pn[0]];
  var raw=String(t.tarea||'').replace(/\s+/g,' ').trim();
  if(/^BLOQUEADO/i.test(raw) || /bloqueado/i.test(String(t.estado||''))){
    return 'En pausa: necesita su OK o un aparato conectado para continuar.';
  }
  var porSlug={
    avatar_3d:'Está armando un avatar en 3D para verse en pantalla (cámara, luces y figura).',
    windows_scripts:'Practica rutas de archivos en C++ que funcionen igual en Windows y Linux.',
    piano_apk:'Revisa que el piano para Android se construya bien y deje el archivo APK listo.',
    titiritero:'Proyecto de aparatos conectados; ahora mismo está esperando autorización.',
    verificar_acciones:'Anota en un registro si cada acción salió bien o falló, con un motivo claro.',
    voz_garganta:'Prueba la voz de Waix desde la línea de comandos, una frase por vez.',
    maestria_waixos:'Práctica guiada del cuerpo local de Waix (maestría WaixOS).',
    motor_estudio:'Mide qué tan rápido corre una función (tokens por segundo).',
    bases_3d:'Ejercicios base de animación y suavizado en 3D.',
    cuenta_existente:'Permite marcar “ya tengo cuenta” e ingresar usuario y contraseña.',
    generador_medios:'Crea una viñeta simple en SVG a partir de un texto.',
    github_waix:'Lista en un archivo la historia de cambios de un script clave en GitHub.',
    razonamiento:'Responde preguntas de análisis en español, breves y directas.',
    deslizar_para_citar:'Permite deslizar un mensaje para citarlo en la respuesta.',
    apple_basico:'Un saludo mínimo para probar scripts en entorno Apple/macOS.',
    detector_vr:'Recordar objetos: guardar cómo es cada uno y después reconocer cuál se parece más.'
  };
  if(porSlug[slug]) return porSlug[slug];
  if(!raw) return 'Actividad en curso; abra “Más detalles” para ver el paso técnico.';
  var s=raw
    .replace(/```[\s\S]*?```/g,' ')
    .replace(/`[^`]+`/g,' ')
    .replace(/\b[\w.-]+\.(js|py|cpp|ts|tsx|java|kt|gradle|sh|zsh|md|html|json|jsonl|svg|apk)\b/gi,' ')
    .replace(/\b(THREE|WebGL|PerspectiveCamera|SphereGeometry|DirectionalLight|HemisphereLight|Group|Scene|antialias)\b/g,' ')
    .replace(/\b(std::\w+|filesystem|subprocess|sys\.argv|JSON|fetch|POST|GET)\b/gi,' ')
    .replace(/\b(function|const|let|var|return|import|from|def|class|async|await)\b/gi,' ')
    .replace(/\([^)]*\)/g,' ')
    .replace(/\{[^}]*\}/g,' ')
    .replace(/[<>]/g,' ')
    .replace(/\s+/g,' ')
    .trim();
  s=s.replace(/^(Crea|Create|Escribe|Write|Agrega|Add|En la COPIA[^.]*|In \w+\.?\w* add)\s+/i,'Se trata de ')
     .replace(/\bMust compile\b/ig,'debe funcionar')
     .replace(/\bprints?\b/ig,'muestra')
     .replace(/\bportable\b/ig,'portable');
  var cut=s.split(/(?<=[.!?])\s+/)[0] || s;
  // 25/11 FitoGF: si al quitar código quedaron palabras cortadas, no mostrar frases rotas
  if(/\s[,.;:]|\s-\s|\b(de|a|un|una|con|y|el|la)\s+(con|que|y|a|un|,)\b/i.test(cut)){
    return 'Paso actual de '+String(slug||'la tarea').replace(/_/g,' ')+'; abra “Más detalles” para ver qué hace.';
  }
  if(cut.length<28){
    cut='Paso actual de '+String(slug||'la tarea').replace(/_/g,' ')+': '+cut;
  }
  if(!/^(Se trata|Está|Practica|Revisa|Anota|Proyecto|En pausa|Paso|Actividad|Maestría|Permite|Lista|Responde|Un |De qué)/i.test(cut)){
    cut='De qué trata: '+cut.charAt(0).toLowerCase()+cut.slice(1);
  }
  if(cut.length>140) cut=cut.slice(0,137)+'…';
  return cut;
}
function _pasoLabel(t){
  var s=String(t.slug||'');
  var ori=String(t._origen||t.origen||t.tipo||'');
  var cur=t.paso;
  var tot=t.pasos_total;
  // 21/11 FitoGF: reposo/ejercicio_local no son pasos N/M de proyecto → no mentir con ?/?
  if((cur==null || cur==='' || (typeof cur==='string' && !/^\d+$/.test(cur))) && (tot==null || tot==='')){
    if(s==='ciclo_reposo' || s==='ejercicio_local' || /reposo|entrenamiento/i.test(ori)) return 'Ciclo interno';
  }
  if(typeof cur==='string' && !/^\d+$/.test(cur)) cur='?';
  if(cur==null) cur='?';
  if(tot==null || tot==='') tot='?';
  return 'Paso '+cur+'/'+tot;
}
function _endpointActividad(slug, extra){
  var ori=(extra&&extra._origen)||'';
  var s=String(slug||'');
  if(window._actTab==='entreno') return '/api/entrenamientos';
  if(ori==='entrenamiento' || s==='ejercicio_local' || s.indexOf('practica_')===0 || s.indexOf('emergencia')>=0) return '/api/entrenamientos';
  return '/api/tareas';
}
function recargarActividades(){
  try{
    if(window._actTab==='en_curso') return cargarEnCursoPanel();
    if(window._actTab==='entreno') return cargarEntrenoPanel();
    return cargarTareasPanel();
  }catch(e){ console.error(e); }
}
async function _tareaAccion(slug, accion, extra){
  extra=extra||{};
  _tareasMsg('Aplicando '+accion+'…');
  var body=Object.assign({slug:slug, accion:accion}, extra);
  delete body._origen;
  var endpoint=_endpointActividad(slug, extra);
  try{
    var res=await fetch(endpoint, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
    var data=await res.json().catch(function(){ return {}; });
    // si falló por endpoint, reintentar el otro (en curso mezcla orígenes)
    if((!res.ok || data.ok===false) && (data.error==='slug no encontrado' || res.status===404)){
      var alt=(endpoint.indexOf('entrenamientos')>=0)?'/api/tareas':'/api/entrenamientos';
      res=await fetch(alt, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
      data=await res.json().catch(function(){ return {}; });
    }
    if(!res.ok || data.ok===false){
      _tareasMsg('Error: '+(data.error||('HTTP '+res.status)), false);
      return;
    }
    var msg='Listo';
    if(accion==='pausar') msg='Pausada (efecto inmediato)';
    else if(accion==='continuar') msg='Reanudada';
    else if(accion==='detener') msg='Detenida — solo ▶️ la reanuda';
    else if(accion==='prioridad') msg='Prioridad actualizada';
    _tareasMsg(msg+': '+slug, true);
    // refresco inmediato de la pestaña visible
    if(window._actTab==='en_curso') await cargarEnCursoPanel();
    else if(window._actTab==='entreno') await cargarEntrenoPanel();
    else await cargarTareasPanel();
  }catch(e){
    _tareasMsg('No se pudo contactar la API — pulse 🔄', false);
  }
}
function _tareaCard(t){
  const div=document.createElement('div');
  div.style.cssText='background:var(--card); border:1px solid var(--border); border-radius:10px; padding:10px 12px;';
  const pausa=!!t.pausa;
  const nombre=(function(){
    var n=String(t.nombre||t.titulo||'').trim();
    if(n && n!==String(t.slug||'')) return n.replace(/[<>]/g,'');
    return _slugBonito(t.slug);
  })();
  // 21/11 FitoGF: ciclo_reposo / ejercicio_local / origen entrenamiento ≠ «Proyecto»
  const tipo=(function(){
    if(t.tipo==='maestria') return 'Maestría';
    var s=String(t.slug||'');
    var ori=String(t._origen||t.origen||'');
    if(t.tipo==='entrenamiento' || ori==='entrenamiento' || ori==='reposo' || s==='ejercicio_local' || s==='ciclo_reposo' || s.indexOf('practica_')===0) return 'Entrenamiento';
    return 'Proyecto';
  })();
  const est=_estadoClaro(t);
  const resumen=_resumenSimple(t);
  let detalle=String(t.tarea||'').replace(/[<>]/g,'');
  if(t.bucket==='archivado' && !t.implementado){
    const mot=String(t.motivo_no_implementado||t.motivo_archivo||'').replace(/[<>]/g,'');
    detalle += (detalle?'\n\n':'') + 'Por qué no se implementó:\n' + (mot || 'Sin nota de motivo en el proyecto.');
  } else if(t.bucket==='archivado' && t.motivo_archivo){
    detalle += (detalle?'\n\n':'') + 'Nota de archivo:\n' + String(t.motivo_archivo).replace(/[<>]/g,'');
  }
  if(t._extraDetalle){ detalle += (detalle?'\n\n':'') + String(t._extraDetalle).replace(/[<>]/g,''); }

  const err=t.error?('<div style="color:#f87171;font-size:0.8rem;margin-top:4px;">'+String(t.error).replace(/[<>]/g,'')+'</div>'):'';
  const pri=t.prioridad!=null?t.prioridad:0;
  const btns=document.createElement('div');
  btns.style.cssText='display:flex;flex-direction:column;gap:4px;flex-shrink:0;';
  function mkBtn(label, title, fn){
    const b=document.createElement('button');
    b.type='button'; b.className='chip'; b.title=title; b.textContent=label; b.style.minWidth='44px';
    b.addEventListener('click', function(ev){ ev.preventDefault(); ev.stopPropagation(); fn(); });
    return b;
  }
  var _ori=t._origen||(t.tipo==='entrenamiento'?'entrenamiento':'tarea');
  btns.appendChild(mkBtn(pausa?'▶️':'⏸️', pausa?'Continuar':'Pausar', function(){ _tareaAccion(t.slug, pausa?'continuar':'pausar', {_origen:_ori}); }));
  btns.appendChild(mkBtn('⏹️', 'Detener (solo usted reanuda con ▶️)', function(){ _tareaAccion(t.slug,'detener',{_origen:_ori}); }));
  btns.appendChild(mkBtn('▲', 'Subir prioridad', function(){ _tareaAccion(t.slug,'prioridad',{prioridad:Number(pri)+1, _origen:_ori}); }));
  btns.appendChild(mkBtn('▼', 'Bajar prioridad', function(){ _tareaAccion(t.slug,'prioridad',{prioridad:Number(pri)-1, _origen:_ori}); }));
  const left=document.createElement('div');
  left.style.cssText='flex:1;min-width:0;';
  const detId='det-'+Math.random().toString(36).slice(2,9);
  left.innerHTML='<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;">'
    +'<b style="font-size:0.95rem;">'+nombre+'</b>'
    +'<span style="opacity:.7;font-size:0.72rem;border:1px solid var(--border);border-radius:6px;padding:1px 6px;">'+tipo+'</span>'
    +'<span style="opacity:.85;font-size:0.72rem;border:1px solid var(--border);border-radius:6px;padding:1px 6px;">'+est+'</span>'
    +(_implEtiqueta(t)?('<span style="opacity:.9;font-size:0.72rem;border:1px solid var(--border);border-radius:6px;padding:1px 6px;">'+_implEtiqueta(t)+'</span>'):'')
    +'</div>'
    +'<div style="opacity:.7;font-size:0.78rem;margin-top:4px;"><b>'+_pasoLabel(t)+'</b> · prioridad '+pri+(t.racha?(' · racha '+t.racha):'')+(t.trabado?(' · trabado'):'')+(t.motivo_espera?(' · '+String(t.motivo_espera).replace(/[<>]/g,'')):'')+'</div>'
    +'<div style="margin-top:8px;font-size:0.9rem;line-height:1.4;">'+resumen.replace(/[<>]/g,'')+'</div>'
    +'<button type="button" class="chip" data-det-toggle="'+detId+'" style="margin-top:8px;font-size:0.75rem;">Más detalles</button>'
    +'<div id="'+detId+'" style="display:none;margin-top:8px;font-size:0.8rem;line-height:1.4;opacity:.85;white-space:pre-wrap;border-top:1px solid var(--border);padding-top:8px;"><div style="opacity:.65;font-size:0.72rem;margin-bottom:6px;">Detalle técnico del paso (puede incluir código):</div>'+detalle+'</div>'
    +err;
  const tog=left.querySelector('[data-det-toggle]');
  if(tog){
    if(!window._detAbiertos) window._detAbiertos={};
    const slugKey=String(t.slug||detId);
    const box0=document.getElementById(detId);
    if(box0 && window._detAbiertos[slugKey]){
      box0.style.display='block';
      tog.textContent='Ocultar detalles';
    }
    tog.addEventListener('click', function(ev){
      ev.preventDefault(); ev.stopPropagation();
      const box=document.getElementById(detId);
      if(!box) return;
      const open=box.style.display!=='none';
      box.style.display=open?'none':'block';
      tog.textContent=open?'Más detalles':'Ocultar detalles';
      if(!window._detAbiertos) window._detAbiertos={};
      if(open) delete window._detAbiertos[slugKey];
      else window._detAbiertos[slugKey]=1;
    });
  }
  const row=document.createElement('div');
  row.style.cssText='display:flex;justify-content:space-between;gap:8px;align-items:flex-start;';
  row.appendChild(left); row.appendChild(btns);
  div.appendChild(row);
  return div;
}
async function cargarEntrenoPanel(){
  const body=document.getElementById('entrenoBody'); if(!body) return;
  const filtro=window._entrenoFiltro || 'todas';
  try{
    const res=await fetch('/api/entrenamientos?t='+Date.now());
    if(!res.ok){ body.textContent='Error HTTP '+res.status; return; }
    const data=await res.json();
    body.innerHTML='';
    // 21/11: rama muerta corregida (antes 'cargarEntrenoPanel'==='cargarTareasPanel' siempre false)
    if(data.ahora){
      const note=document.createElement('div');
      note.style.cssText='opacity:.7;font-size:0.78rem;margin-bottom:6px;';
      note.textContent = data.ahora ? ('Waix ahora: '+data.ahora) : 'Waix ahora: (en espera)';
      if(filtro==='todas' || filtro==='en_curso') body.appendChild(note);
    }
    function matchFiltro(t, bucket){
      var _esperaPausa=!!t.pausa || (!!t.motivo_espera && String(t.motivo_espera).indexOf('pausa_hasta')===0 && !t.forzado);
      if(filtro==='todas' && bucket==='en_progreso') return !_esperaPausa && !t.detenido_manual;
      if(filtro==='todas' && bucket==='pausadas') return _esperaPausa && !t.detenido_manual;
      if(filtro==='pausadas') return _esperaPausa && !t.detenido_manual;
      if(filtro==='detenido') return !!t.detenido_manual || bucket==='detenido';
      if(filtro==='trabados') return !!t.trabado;
      if(filtro==='en_curso') return bucket==='en_curso' && !_esperaPausa;
      if(filtro==='en_progreso' || filtro==='pendientes') return bucket==='en_progreso' && !_esperaPausa;
      if(filtro==='hechas') return bucket==='hechas';
      if(filtro==='en_revision') return bucket==='en_revision';
      if(filtro==='archivado') return bucket==='archivado';
      return true;
    }
    function sec(title, arr, bucket){
      const list=(arr||[]).filter(function(t){ return matchFiltro(t, bucket); });
      if(filtro==='pausadas') return;
      if(filtro!=='todas' && filtro!==bucket && !(filtro==='pendientes' && bucket==='en_progreso')) return;
      const h=document.createElement('div');
      h.innerHTML='<b style="opacity:.9;">'+title+'</b> <span style="opacity:.6;font-size:0.8rem;">('+list.length+')</span>';
      body.appendChild(h);
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;flex-direction:column;gap:8px;';
      list.forEach(function(t){ wrap.appendChild(_tareaCard(t)); });
      if(!list.length){ const e=document.createElement('div'); e.style.opacity='.6'; e.textContent=(bucket==='en_curso'?'(Waix no está en una actividad ahora)':'(vacío)'); wrap.appendChild(e); }
      body.appendChild(wrap);
    }
    if(filtro==='pausadas'){
      const all=[].concat(data.en_curso||[], data.en_progreso||[], data.detenido||data.detenidas||[]).filter(function(t){ return (!!t.pausa || (!!t.motivo_espera && String(t.motivo_espera).indexOf('pausa_hasta')===0 && !t.forzado)) && !t.detenido_manual; });
      const h=document.createElement('div');
      h.innerHTML='<b style="opacity:.9;">Pausadas</b> <span style="opacity:.6;font-size:0.8rem;">('+all.length+')</span>';
      body.appendChild(h);
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;flex-direction:column;gap:8px;';
      all.forEach(function(t){ wrap.appendChild(_tareaCard(t)); });
      if(!all.length){ const e=document.createElement('div'); e.style.opacity='.6'; e.textContent='(vacío)'; wrap.appendChild(e); }
      body.appendChild(wrap);
    } else if(filtro==='detenido'){
      const all=[].concat(data.detenido||data.detenidas||[], data.en_curso||[], data.en_progreso||[]).filter(function(t){ return !!t.detenido_manual; });
      const h=document.createElement('div');
      h.innerHTML='<b style="opacity:.9;">Detenidas ⏹️</b> <span style="opacity:.6;font-size:0.8rem;">('+all.length+')</span>';
      body.appendChild(h);
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;flex-direction:column;gap:8px;';
      all.forEach(function(t){ wrap.appendChild(_tareaCard(t)); });
      if(!all.length){ const e=document.createElement('div'); e.style.opacity='.6'; e.textContent='(vacío)'; wrap.appendChild(e); }
      body.appendChild(wrap);
    } else if(filtro==='trabados'){
      const seen={};
      const all=[].concat(data.en_curso||[], data.en_progreso||[], data.detenido||[], data.hechas||[], data.archivado||[], data.en_revision||[]).filter(function(t){
        if(!t.trabado) return false;
        const k=String(t.slug||'');
        if(seen[k]) return false;
        seen[k]=1;
        return true;
      });
      const h=document.createElement('div');
      h.innerHTML='<b style="opacity:.9;">Trabados</b> <span style="opacity:.6;font-size:0.8rem;">('+all.length+')</span>';
      body.appendChild(h);
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;flex-direction:column;gap:8px;';
      all.forEach(function(t){ wrap.appendChild(_tareaCard(t)); });
      if(!all.length){ const e=document.createElement('div'); e.style.opacity='.6'; e.textContent='(vacío)'; wrap.appendChild(e); }
      body.appendChild(wrap);
    } else {
        sec('En progreso', data.en_progreso||data.pendientes, 'en_progreso');
      sec('Pausadas', [].concat(data.en_curso||[], data.en_progreso||[]), 'pausadas');
      sec('Detenidas ⏹️', data.detenido||data.detenidas, 'detenido');
      sec('Hechas', data.hechas, 'hechas');
    sec('En revisión', data.en_revision, 'en_revision');
    sec('Archivado', data.archivado, 'archivado');
    }
  }catch(e){ body.textContent='No se pudo cargar /api/entrenamientos'; }
}
async function cargarTareasPanel(){
  const body=document.getElementById('tareasBody'); if(!body) return;
  const filtro=window._tareasFiltro || 'todas';
  try{
    const res=await fetch('/api/tareas?t='+Date.now());
    if(!res.ok){ body.textContent='Error HTTP '+res.status; return; }
    const data=await res.json();
    body.innerHTML='';
    if(data.ahora){
      const note=document.createElement('div');
      note.style.cssText='opacity:.7;font-size:0.78rem;margin-bottom:6px;';
      note.textContent = data.ahora ? ('Waix ahora: '+data.ahora) : 'Waix ahora: (en espera)';
      if(filtro==='todas' || filtro==='en_curso') body.appendChild(note);
    }
    function matchFiltro(t, bucket){
      var _esperaPausa=!!t.pausa || (!!t.motivo_espera && String(t.motivo_espera).indexOf('pausa_hasta')===0 && !t.forzado);
      if(filtro==='todas' && bucket==='en_progreso') return !_esperaPausa && !t.detenido_manual;
      if(filtro==='todas' && bucket==='pausadas') return _esperaPausa && !t.detenido_manual;
      if(filtro==='pausadas') return _esperaPausa && !t.detenido_manual;
      if(filtro==='detenido') return !!t.detenido_manual || bucket==='detenido';
      if(filtro==='trabados') return !!t.trabado;
      if(filtro==='en_curso') return bucket==='en_curso' && !_esperaPausa;
      if(filtro==='en_progreso' || filtro==='pendientes') return bucket==='en_progreso' && !_esperaPausa;
      if(filtro==='hechas') return bucket==='hechas';
      if(filtro==='en_revision') return bucket==='en_revision';
      if(filtro==='archivado') return bucket==='archivado';
      return true;
    }
    function sec(title, arr, bucket){
      const list=(arr||[]).filter(function(t){ return matchFiltro(t, bucket); });
      if(filtro==='pausadas') return;
      if(filtro!=='todas' && filtro!==bucket && !(filtro==='pendientes' && bucket==='en_progreso')) return;
      const h=document.createElement('div');
      h.innerHTML='<b style="opacity:.9;">'+title+'</b> <span style="opacity:.6;font-size:0.8rem;">('+list.length+')</span>';
      body.appendChild(h);
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;flex-direction:column;gap:8px;';
      list.forEach(function(t){ wrap.appendChild(_tareaCard(t)); });
      if(!list.length){ const e=document.createElement('div'); e.style.opacity='.6'; e.textContent=(bucket==='en_curso'?'(Waix no está en una actividad ahora)':'(vacío)'); wrap.appendChild(e); }
      body.appendChild(wrap);
    }
    if(filtro==='pausadas'){
      const all=[].concat(data.en_curso||[], data.en_progreso||[], data.detenido||data.detenidas||[]).filter(function(t){ return (!!t.pausa || (!!t.motivo_espera && String(t.motivo_espera).indexOf('pausa_hasta')===0 && !t.forzado)) && !t.detenido_manual; });
      const h=document.createElement('div');
      h.innerHTML='<b style="opacity:.9;">Pausadas</b> <span style="opacity:.6;font-size:0.8rem;">('+all.length+')</span>';
      body.appendChild(h);
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;flex-direction:column;gap:8px;';
      all.forEach(function(t){ wrap.appendChild(_tareaCard(t)); });
      if(!all.length){ const e=document.createElement('div'); e.style.opacity='.6'; e.textContent='(vacío)'; wrap.appendChild(e); }
      body.appendChild(wrap);
    } else if(filtro==='detenido'){
      const all=[].concat(data.detenido||data.detenidas||[], data.en_curso||[], data.en_progreso||[]).filter(function(t){ return !!t.detenido_manual; });
      const h=document.createElement('div');
      h.innerHTML='<b style="opacity:.9;">Detenidas ⏹️</b> <span style="opacity:.6;font-size:0.8rem;">('+all.length+')</span>';
      body.appendChild(h);
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;flex-direction:column;gap:8px;';
      all.forEach(function(t){ wrap.appendChild(_tareaCard(t)); });
      if(!all.length){ const e=document.createElement('div'); e.style.opacity='.6'; e.textContent='(vacío)'; wrap.appendChild(e); }
      body.appendChild(wrap);
    } else if(filtro==='trabados'){
      const seen={};
      const all=[].concat(data.en_curso||[], data.en_progreso||[], data.detenido||[], data.hechas||[], data.archivado||[], data.en_revision||[]).filter(function(t){
        if(!t.trabado) return false;
        const k=String(t.slug||'');
        if(seen[k]) return false;
        seen[k]=1;
        return true;
      });
      const h=document.createElement('div');
      h.innerHTML='<b style="opacity:.9;">Trabados</b> <span style="opacity:.6;font-size:0.8rem;">('+all.length+')</span>';
      body.appendChild(h);
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;flex-direction:column;gap:8px;';
      all.forEach(function(t){ wrap.appendChild(_tareaCard(t)); });
      if(!all.length){ const e=document.createElement('div'); e.style.opacity='.6'; e.textContent='(vacío)'; wrap.appendChild(e); }
      body.appendChild(wrap);
    } else {
        sec('En progreso', data.en_progreso||data.pendientes, 'en_progreso');
      sec('Pausadas', [].concat(data.en_curso||[], data.en_progreso||[]), 'pausadas');
      sec('Detenidas ⏹️', data.detenido||data.detenidas, 'detenido');
      sec('Hechas', data.hechas, 'hechas');
    sec('En revisión', data.en_revision, 'en_revision');
    sec('Archivado', data.archivado, 'archivado');
    }
  }catch(e){ body.textContent='No se pudo cargar /api/tareas'; }
}



function openConsejo(){try{waixGo('consejo',{keepConsejo:true});}catch(e){} try{_tickTimerComposer();}catch(e){} var p=document.getElementById('consejoPanel');p.classList.add('waix-tab');p.style.display='flex';_aplicarIdiomaC();try{actualizarConsejoAccion();}catch(e){}var L=document.getElementById('consejoLista');L.scrollTop=L.scrollHeight;cargarConsejo();setTimeout(function(){L.scrollTop=L.scrollHeight;},400);try{_ajustarPollConsejo();}catch(e){}}
function closeConsejo(){var _p=document.getElementById('consejoPanel');if(_p){_p.style.display='none';_p.classList.remove('waix-tab');} if(window._waixTab==='consejo'){try{waixGo('chat',{skipHash:false});}catch(e){}}  /*nav*/ if(_consejoT){clearInterval(_consejoT);_consejoT=null;}if(_estadoMentT){clearInterval(_estadoMentT);_estadoMentT=null;}window._consejoPollMs=0;}
