/* 28/11 GROK (WWAI-13): herramientas de desarrollador manual para FitoGF.
   - Aplica los cambios de diseño guardados (usuario.json / usuario.css), aparte del código base.
   - window.waixDev: editar elemento, mis cambios, deshacer, volver al original, editor de código. */
(function(){
  if(window.waixDev) return;
  var D={cambios:[]}, $=function(id){return document.getElementById(id);};
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function aviso(t){ try{ if(typeof toast==='function'){ toast(t); return; } }catch(_){} alert(t); }
  function api(url, body){
    return fetch(url, body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{cache:'no-store'})
      .then(function(r){ return r.json().catch(function(){ return {ok:false,error:'respuesta no válida ('+r.status+')'}; }); });
  }

  /* ---------- aplicar cambios guardados (texto y orden; colores/tamaños van por usuario.css) ---------- */
  setInterval(function(){ try{ aplicar(); }catch(e){} }, 3000); /* 28/11 GROK: reaplicar textos si la app los redibuja */
  function aplicar(){
    (D.cambios||[]).forEach(function(c){
      if(/^#consejoLista\s*>\s*div:nth-of-type\(/.test(c.selector||'')) return; /* 11/12 GROK: la lista del Consejo se redibuja (siempre 300 mensajes): un cambio por posición cae en el mensaje nuevo, p.ej. rotulaba «MANUS» a un mensaje de GROK */
      var els; try{ els=document.querySelectorAll(c.selector); }catch(e){ return; }
      [].forEach.call(els, function(el){
        if(el.closest && el.closest('#g3dev,#devMenuBk')) return;
        if(typeof c.texto==='string' && !el.children.length && el.textContent!==c.texto){ el.dataset.g3txt0=el.dataset.g3txt0||el.textContent; el.textContent=c.texto; }
        else if(typeof c.texto==='string' && c.parcial && el.children.length){ var tn=nodoTxt(el); if(tn && tn.nodeValue.trim()!==c.texto){ tn.nodeValue=c.texto; } }
        if(c.desp && el.style.getPropertyValue('z-index')===''){ try{ if(getComputedStyle(el).position==='static') el.style.setProperty('position','relative'); el.style.setProperty('z-index','60'); }catch(_){} } /* 28/11 GROK: movido a mano queda al frente */
        if(c.mover && el.dataset.g3mov!==String(c.id)){
          el.dataset.g3mov=String(c.id);
          var n=Math.abs(c.mover);
          for(var i=0;i<n;i++){
            if(c.mover<0 && el.previousElementSibling) el.parentNode.insertBefore(el, el.previousElementSibling);
            else if(c.mover>0 && el.nextElementSibling) el.parentNode.insertBefore(el.nextElementSibling, el);
          }
        }
      });
    });
  }
  function recargarCss(){
    var l=$('g3UsuarioCss');
    if(!l){ l=document.createElement('link'); l.rel='stylesheet'; l.id='g3UsuarioCss'; document.head.appendChild(l); }
    // al final del body para ganar a todo lo demás
    document.body.appendChild(l);
    l.href='/usuario.css?t='+Date.now();
  }
  function cargar(){
    return api('/api/dev/estilos').then(function(j){ if(j && j.ok!==false){ D.cambios=j.cambios||[]; aplicar(); } }).catch(function(){});
  }
  var _apT=null;
  new MutationObserver(function(){ if(!D.cambios.length) return; clearTimeout(_apT); _apT=setTimeout(aplicar,120); }).observe(document.body,{childList:true,subtree:true});
  cargar(); recargarCss();
  setInterval(function(){ if(!document.hidden) cargar(); }, 60000); /* 11/12 GROK: releer cambios cada minuto (un cambio borrado deja de aplicarse sin recargar la app) */

  /* ---------- selector estable para un elemento ---------- */
  function selector(el){
    if(!el || el===document.body) return 'body';
    if(el.id && !/^\d/.test(el.id)) return '#'+CSS.escape(el.id);
    var partes=[], p=el;
    while(p && p!==document.body && partes.length<6){
      if(p.id && !/^\d/.test(p.id)){ partes.unshift('#'+CSS.escape(p.id)); break; }
      var tag=p.tagName.toLowerCase(), i=1, s=p;
      while((s=s.previousElementSibling)) if(s.tagName===p.tagName) i++;
      partes.unshift(tag+':nth-of-type('+i+')');
      p=p.parentElement;
    }
    return partes.join(' > ');
  }
  function nombre(el){
    var t=(el.innerText||el.value||el.title||'').replace(/\s+/g,' ').trim();
    return t?('«'+t.slice(0,40)+(t.length>40?'…':'')+'»'):('un '+el.tagName.toLowerCase());
  }

  /* ---------- panel inferior reutilizable ---------- */
  function hoja(html, ancho){
    var h=$('g3dev');
    if(!h){ h=document.createElement('div'); h.id='g3dev'; document.body.appendChild(h);
      h.addEventListener('click', function(e){ if(e.target===h && !h.dataset.fijo) cerrarHoja(); }); }
    h.className=ancho?'g3dev-full':'';
    h.innerHTML='<div class="g3dev-caja">'+html+'</div>';
    h.style.display='flex';
    return h.firstChild;
  }
  function cerrarHoja(){ var h=$('g3dev'); if(h){ h.style.display='none'; h.innerHTML=''; delete h.dataset.fijo; } }

  /* ---------- Editar este elemento ---------- */
  function nodoTxt(el){ var n=null; [].forEach.call(el.childNodes,function(x){ if(x.nodeType===3 && x.nodeValue.trim()) n=x; }); return n; }
  function rgbHex(c){ var m=String(c||'').match(/\d+/g); if(!m||m.length<3) return ''; if(m.length>3 && +m[3]===0) return ''; return '#'+m.slice(0,3).map(function(x){return ('0'+(+x).toString(16)).slice(-2);}).join(''); }
  function editar(el){
    if(!el || !el.tagName) return;
    var sel=selector(el), cs=getComputedStyle(el);
    var orig={style:el.getAttribute('style'), texto:el.textContent, padre:el.parentNode, sig:el.nextSibling};
    var simple=!el.children.length && !/INPUT|TEXTAREA|SELECT|IMG|CANVAS|IFRAME/.test(el.tagName);
    var nodo=simple?null:nodoTxt(el), conTxt=simple||!!nodo; orig.nodo=nodo?nodo.nodeValue:null;
    /* 28/11 GROK: si tiene partes por dentro, mostrar un cuadro por cada texto interno (pedido de FitoGF 20:10) */
    var hojas=[]; if(!conTxt){ [].forEach.call(el.querySelectorAll('*'),function(x){ if(hojas.length<8 && !x.children.length && !/INPUT|TEXTAREA|SELECT|IMG|CANVAS|IFRAME|SCRIPT|STYLE|SVG/i.test(x.tagName) && x.textContent.trim()) hojas.push({el:x, orig:x.textContent, v:x.textContent}); }); }
    if(el.tagName==='SELECT'){ hojas=[]; [].forEach.call(el.options,function(o){ if(hojas.length<12) hojas.push({el:o, orig:o.textContent, v:o.textContent}); }); } /* 28/11 GROK: opciones del selector (FitoGF 20:39) */
    var v={texto:simple?el.textContent:(nodo?nodo.nodeValue.trim():null), color:rgbHex(cs.color)||'#ffffff', fondo:rgbHex(cs.backgroundColor)||'', letra:Math.round(parseFloat(cs.fontSize)||14), margen:Math.round(parseFloat(cs.marginTop)||0), oculto:false, mover:0};
    var usar={color:false,fondo:false,letra:false,margen:false};
    var c=hoja(
      '<h3>✏️ Editar '+esc(nombre(el))+'</h3>'+
      '<p class="g3dev-nota">Los cambios se ven al momento. Nada queda guardado hasta que toque «Guardar cambio».</p>'+
      (conTxt?'<label>Texto<textarea id="g3eTxt" rows="2"></textarea></label>':(hojas.length?hojas.map(function(h,i){return '<label>'+(el.tagName==='SELECT'?'Opción ':'Texto ')+(i+1)+'<textarea id="g3eTxt'+i+'" rows="2"></textarea></label>';}).join(''):'<p class="g3dev-nota">Este elemento no tiene texto para cambiar.</p>'))+
      '<div class="g3dev-fila"><label>Color de letra<input type="color" id="g3eCol"></label><label>Color de fondo<input type="color" id="g3eFon"></label></div>'+
      '<label>Tamaño de letra: <b id="g3eLetraV"></b><input type="range" id="g3eLetra" min="8" max="40"></label>'+
      '<label>Margen alrededor: <b id="g3eMarV"></b><input type="range" id="g3eMar" min="0" max="60"></label>'+
      '<button type="button" id="g3eLibre">✋ Mover con el dedo (a cualquier lugar)</button>'+
      '<div class="g3dev-fila"><button type="button" id="g3eArr">▲ Mover arriba</button><button type="button" id="g3eAba">▼ Mover abajo</button></div>'+
      '<label class="g3dev-chk"><input type="checkbox" id="g3eOcu"> Ocultar este elemento</label>'+
      '<div class="g3dev-fila"><button type="button" class="g3dev-ok" id="g3eOk">Guardar cambio</button><button type="button" id="g3eNo">Cancelar</button></div>');
    $('g3dev').dataset.fijo='1';
    if(conTxt) $('g3eTxt').value=v.texto;
    hojas.forEach(function(h,i){ var t=$('g3eTxt'+i); t.value=h.orig; t.oninput=function(){ h.v=this.value; h.el.textContent=h.v; }; });
    $('g3eCol').value=v.color; $('g3eFon').value=v.fondo||'#000000';
    $('g3eLetra').value=v.letra; $('g3eMar').value=v.margen;
    function vista(){
      $('g3eLetraV').textContent=v.letra+' px'; $('g3eMarV').textContent=v.margen+' px';
      el.style.setProperty('outline','2px dashed #22d3ee'); 
      if(simple && v.texto!=null) el.textContent=v.texto;
      else if(nodo && v.texto!=null) nodo.nodeValue=v.texto;
      if(usar.color) el.style.setProperty('color',v.color,'important');
      if(usar.fondo) el.style.setProperty('background',v.fondo,'important');
      if(usar.letra) el.style.setProperty('font-size',v.letra+'px','important');
      if(usar.margen) el.style.setProperty('margin',v.margen+'px','important');
      el.style.setProperty('opacity', v.oculto?'.25':'');
    }
    vista();
    if(conTxt) $('g3eTxt').oninput=function(){ v.texto=this.value; vista(); };
    $('g3eCol').oninput=function(){ v.color=this.value; usar.color=true; vista(); };
    $('g3eFon').oninput=function(){ v.fondo=this.value; usar.fondo=true; vista(); };
    $('g3eLetra').oninput=function(){ v.letra=+this.value; usar.letra=true; vista(); };
    $('g3eMar').oninput=function(){ v.margen=+this.value; usar.margen=true; vista(); };
    $('g3eOcu').onchange=function(){ v.oculto=this.checked; vista(); };
    $('g3eArr').onclick=function(){ if(el.previousElementSibling){ el.parentNode.insertBefore(el, el.previousElementSibling); v.mover--; } };
    $('g3eAba').onclick=function(){ if(el.nextElementSibling){ el.parentNode.insertBefore(el.nextElementSibling, el); v.mover++; } };
    function restaurar(){
      if(orig.style==null) el.removeAttribute('style'); else el.setAttribute('style',orig.style);
      if(simple) el.textContent=orig.texto;
      else if(nodo) nodo.nodeValue=orig.nodo;
      hojas.forEach(function(h){ h.el.textContent=h.orig; });
      try{ if(orig.padre && el.parentNode===orig.padre) orig.padre.insertBefore(el, orig.sig); }catch(e){}
    }
    $('g3eNo').onclick=function(){ restaurar(); cerrarHoja(); };
    $('g3eLibre').onclick=function(){ restaurar(); cerrarHoja(); moverLibre(el); };
    $('g3eOk').onclick=function(){
      var cam={id:'c'+Date.now(), hora:new Date().toLocaleString('es'), selector:sel, desc:''};
      var que=[];
      if(simple && v.texto!==orig.texto){ cam.texto=v.texto; que.push('texto'); }
      else if(nodo && v.texto!==orig.nodo.trim()){ cam.texto=v.texto; cam.parcial=true; que.push('texto'); }
      var extra=[]; hojas.forEach(function(h){ if(h.v!==h.orig){ extra.push({id:'c'+Date.now()+'_'+extra.length, hora:cam.hora, selector:selector(h.el), texto:h.v, desc:nombre(el)+': texto «'+h.v.slice(0,30)+'»'}); } }); if(extra.length) que.push('texto');
      if(usar.color){ cam.color=v.color; que.push('color de letra'); }
      if(usar.fondo){ cam.fondo=v.fondo; que.push('fondo'); }
      if(usar.letra){ cam.letra=v.letra; que.push('tamaño de letra'); }
      if(usar.margen){ cam.margen=v.margen; que.push('margen'); }
      if(v.oculto){ cam.oculto=true; que.push('ocultar'); }
      if(v.mover){ cam.mover=v.mover; que.push(v.mover<0?'mover arriba':'mover abajo'); }
      if(!que.length){ aviso('No cambió nada.'); return; }
      cam.desc=nombre(el)+': '+que.join(', ');
      // el movimiento ya está hecho en pantalla: marcarlo para no repetirlo
      if(v.mover) el.dataset.g3mov=cam.id;
      var camUtil=['texto','color','fondo','letra','margen','oculto','mover'].some(function(k){return cam[k]!=null;});
      var lista=(D.cambios||[]).concat(camUtil?[cam]:[]).concat(extra);
      api('/api/dev/estilos',{cambios:lista, motivo:cam.desc}).then(function(j){
        if(!j.ok){ aviso('❌ No se guardó: '+(j.error||'error')); return; }
        if(orig.style==null) el.removeAttribute('style'); else el.setAttribute('style',orig.style);
        D.cambios=j.cambios||lista; recargarCss(); aplicar(); cerrarHoja(); aviso('✅ Cambio guardado');
      }).catch(function(e){ aviso('❌ No se guardó: '+e); });
    };
  }

  /* ---------- 28/11 GROK: mover libremente con el dedo (pedido de FitoGF 10:43) ---------- */
  function moverLibre(el){
    /* 28/11 20:55 GROK: pedido de FitoGF (20:46) — al mover ya no queda detrás de otros elementos; ajuste inteligente (imán), simetría, rejilla, márgenes y flechas finas */
    if(!el || !el.tagName) return;
    var sel=selector(el), prev=null;
    (D.cambios||[]).forEach(function(c){ if(c.selector===sel && c.desp) prev=c.desp; });
    var cur={x:prev?prev.x:0, y:prev?prev.y:0, s:prev&&prev.s?prev.s:1, r:prev&&prev.r?prev.r:0}, st0=el.getAttribute('style'), arr=null, pinza=null; /* 28/11 21:00 GROK: pedido de FitoGF (20:54) — agrandar/achicar y girar con botones o pellizcando con dos dedos */
    var inl=getComputedStyle(el).display==='inline';
    var html=document.documentElement, ta0=html.style.touchAction;
    html.style.touchAction='none';
    el.style.setProperty('outline','2px dashed #22d3ee','important');
    if(inl) el.style.setProperty('display','inline-block','important');
    /* traer al frente: el elemento y los contenedores que lo encierran */
    var subidos=[];
    if(getComputedStyle(el).position==='static') el.style.setProperty('position','relative','important');
    el.style.setProperty('z-index','2147483000','important');
    for(var an=el.parentElement; an && an!==document.body && an!==html; an=an.parentElement){
      var cs=getComputedStyle(an);
      if(cs.position!=='static' && cs.zIndex!=='auto'){ subidos.push([an, an.style.getPropertyValue('z-index'), an.style.getPropertyPriority('z-index')]); an.style.setProperty('z-index','2147482000','important'); }
    }
    var op={}; try{ op=JSON.parse(localStorage.getItem('g3movOp')||'{}')||{}; }catch(_){}
    if(op.iman==null) op.iman=true; if(op.sim==null) op.sim=true; if(op.mar==null) op.mar=true; if(op.rej==null) op.rej=false;
    function bOp(k,t){ return '<button type="button" data-m="op" data-k="'+k+'" class="g3mv-t'+(op[k]?' on':'')+'">'+t+'</button>'; }
    var bar=document.createElement('div'); bar.id='g3movBar';
    bar.innerHTML='<div>✋ Arrastre '+esc(nombre(el))+' con un dedo · 🤏 pellizque con dos para agrandar, achicar o girar.</div><div class="g3mv-info" id="g3mvInfo"></div>'+
      '<div class="g3mv-f">'+bOp('iman','🧲 Imán')+bOp('sim','⇆ Simetría')+bOp('rej','⊞ Rejilla')+bOp('mar','📏 Márgenes')+'</div>'+
      '<div class="g3mv-f"><button type="button" data-m="fl" data-d="-1,0">◀</button><button type="button" data-m="fl" data-d="0,-1">▲</button><button type="button" data-m="fl" data-d="0,1">▼</button><button type="button" data-m="fl" data-d="1,0">▶</button><button type="button" data-m="cen">⊕ Centrar</button></div>'+
      '<div class="g3mv-f"><button type="button" data-m="esc" data-v="0.9">➖ Achicar</button><button type="button" data-m="esc" data-v="1.1">➕ Agrandar</button><button type="button" data-m="rot" data-v="-15">⟲ Girar</button><button type="button" data-m="rot" data-v="15">⟳ Girar</button><button type="button" data-m="uno" style="flex:0 0 44px">1:1</button></div>'+
      '<div class="g3mv-f"><button type="button" data-m="sube" style="flex:0 0 44px">⇅</button><button type="button" data-m="ok" class="g3mv-ok">Guardar</button><button type="button" data-m="cero">Lugar original</button><button type="button" data-m="no">Cancelar</button></div>';
    document.body.appendChild(bar);
    var capa=document.createElement('div'); capa.id='g3movGuias'; document.body.appendChild(capa);
    var barAbajo=null;
    function ponBar(abajo){ if(abajo===barAbajo) return; barAbajo=abajo; if(abajo){ bar.style.setProperty('top','auto','important'); bar.style.setProperty('bottom','calc(8px + env(safe-area-inset-bottom,0px))','important'); } else { bar.style.removeProperty('bottom'); bar.style.removeProperty('top'); } }
    function lugarBar(){ try{ var r=el.getBoundingClientRect(), h=window.innerHeight||800, b=bar.getBoundingClientRect(); var mitad=(r.top+r.bottom)/2; if(barAbajo){ if(r.bottom>b.top-6 && mitad>h/2) ponBar(false); } else { if(r.top<b.bottom+6) ponBar(true); } }catch(_){} }
    /* medidas base (sin desplazamiento) y líneas donde se puede pegar */
    el.style.setProperty('translate',cur.x+'px '+cur.y+'px','important'); el.style.setProperty('scale','1','important'); el.style.setProperty('rotate','0deg','important');
    var r1=el.getBoundingClientRect(), base={l:r1.left-cur.x, t:r1.top-cur.y, w:r1.width, h:r1.height};
    var W=window.innerWidth||400, H=window.innerHeight||800;
    var pa=el.parentElement, pr=pa?pa.getBoundingClientRect():{left:0,top:0,right:W,bottom:H,width:W,height:H};
    var lx=[], ly=[];
    function addL(v,t,arr2,fuerte){ arr2.push({v:v,t:t,f:!!fuerte}); }
    addL(W/2,'centro de pantalla',lx,1); addL(H/2,'centro de pantalla',ly,1);
    addL(12,'margen',lx); addL(W-12,'margen',lx); addL(pr.left,'contenedor',lx); addL(pr.right,'contenedor',lx); addL(pr.left+pr.width/2,'centro del contenedor',lx,1);
    addL(pr.top,'contenedor',ly); addL(pr.bottom,'contenedor',ly); addL(pr.top+pr.height/2,'centro del contenedor',ly,1);
    try{
      var todos=document.querySelectorAll('body *'), n=0;
      for(var i=0;i<todos.length && n<250;i++){
        var o=todos[i]; if(o===el || el.contains(o) || o.contains(el) || bar.contains(o) || o===capa || (o.closest && o.closest('#g3dev,#devMenuBk'))) continue;
        var q=o.getBoundingClientRect(); if(q.width<12 || q.height<12 || q.width>W*0.97 || q.bottom<0 || q.top>H || q.right<0 || q.left>W) continue;
        var cs2=getComputedStyle(o); if(cs2.visibility==='hidden' || cs2.display==='none' || +cs2.opacity===0) continue;
        n++; addL(q.left,'borde',lx); addL(q.right,'borde',lx); addL(q.left+q.width/2,'centro',lx); addL(q.top,'borde',ly); addL(q.bottom,'borde',ly); addL(q.top+q.height/2,'centro',ly);
      }
    }catch(_){}
    function guia(eje,v,f){ var g=document.createElement('div'); g.className='g3mv-g'+(f?' f':''); if(eje==='x'){ g.style.left=Math.round(v)+'px'; g.style.top='0'; g.style.bottom='0'; g.style.width='1px'; } else { g.style.top=Math.round(v)+'px'; g.style.left='0'; g.style.right='0'; g.style.height='1px'; } capa.appendChild(g); }
    function pegar(pos, tam, lineas, eje){
      var mejor=null, puntos=[[pos,0],[pos+tam/2,tam/2],[pos+tam,tam]];
      lineas.forEach(function(L){
        if(!op.sim && L.f) return; if(!op.iman && !L.f) return;
        puntos.forEach(function(p){ var d=Math.abs(p[0]-L.v), lim=L.f?10:7; if(d<=lim && (!mejor || d<mejor.d)) mejor={d:d, pos:L.v-p[1], v:L.v, f:L.f}; });
      });
      return mejor;
    }
    function ajustar(){
      capa.innerHTML='';
      var ws=base.w*cur.s, hs=base.h*cur.s, ox=(base.w-ws)/2, oy=(base.h-hs)/2; var x=base.l+ox+cur.x, y=base.t+oy+cur.y;
      if(op.rej){ x=Math.round(x/8)*8; y=Math.round(y/8)*8; }
      var mx=(op.iman||op.sim)?pegar(x,ws,lx,'x'):null, my=(op.iman||op.sim)?pegar(y,hs,ly,'y'):null;
      if(mx){ x=mx.pos; guia('x',mx.v,mx.f); } if(my){ y=my.pos; guia('y',my.v,my.f); }
      cur.x=Math.round(x-base.l-ox); cur.y=Math.round(y-base.t-oy);
    }
    function info(){
      var t=''; if(op.mar){ var r=el.getBoundingClientRect(); var iz=Math.round(r.left-pr.left), de=Math.round(pr.right-r.right), ar=Math.round(r.top-pr.top), ab=Math.round(pr.bottom-r.bottom);
        t='📏 Márgenes en su contenedor: izq '+iz+' · der '+de+' · arriba '+ar+' · abajo '+ab+' px'+(Math.abs(iz-de)<=1?' · ⇆ centrado':''); }
      t=(t?t+' · ':'')+'🔍 '+Math.round(cur.s*100)+'% · ⟳ '+Math.round(cur.r)+'°';
      var ii=$('g3mvInfo'); if(ii) ii.textContent=t;
    }
    function pinta(){ el.style.setProperty('translate',cur.x+'px '+cur.y+'px','important'); el.style.setProperty('scale',String(cur.s),'important'); el.style.setProperty('rotate',cur.r+'deg','important'); info(); lugarBar(); }
    function pt(e){ return e.touches&&e.touches[0]?e.touches[0]:(e.changedTouches&&e.changedTouches[0]?e.changedTouches[0]:e); }
    function enBar(e){ return e.target && bar.contains(e.target); }
    function esTP(e){ return /^pointer/.test(e.type) && e.pointerType==='touch'; } /* el dedo lo manejan los eventos touch */
    function dosDedos(t){ var a=t[0], b=t[1], dx=b.clientX-a.clientX, dy=b.clientY-a.clientY; return {d:Math.max(1,Math.hypot(dx,dy)), a:Math.atan2(dy,dx)*180/Math.PI, cx:(a.clientX+b.clientX)/2, cy:(a.clientY+b.clientY)/2}; }
    function limS(s){ return Math.max(0.2, Math.min(5, s)); }
    function giro(r){ while(r>180) r-=360; while(r<-180) r+=360; return r; }
    function iniPinza(t){ var g=dosDedos(t); pinza={d:g.d,a:g.a,cx:g.cx,cy:g.cy,s:cur.s,r:cur.r,bx:cur.x,by:cur.y}; arr=null; }
    function dn(e){ if(enBar(e)) return; e.stopPropagation(); if(e.cancelable) e.preventDefault(); if(esTP(e)) return;
      if(e.touches && e.touches.length>=2){ iniPinza(e.touches); return; }
      var q=pt(e); arr={x:q.clientX,y:q.clientY,bx:cur.x,by:cur.y}; }
    function mv(e){
      if(pinza && e.touches && e.touches.length>=2){ e.stopPropagation(); if(e.cancelable) e.preventDefault();
        var g=dosDedos(e.touches), s=limS(pinza.s*g.d/pinza.d), r=giro(pinza.r+giro(g.a-pinza.a));
        if(op.iman){ var r15=Math.round(r/15)*15; if(Math.abs(r-r15)<=4) r=r15; if(Math.abs(s-1)<=0.04) s=1; }
        cur.s=Math.round(s*100)/100; cur.r=Math.round(r); cur.x=Math.round(pinza.bx+g.cx-pinza.cx); cur.y=Math.round(pinza.by+g.cy-pinza.cy); pinta(); return; }
      if(esTP(e) || !arr){ if(!enBar(e)) e.stopPropagation(); if((arr||pinza) && e.cancelable) e.preventDefault(); return; } e.stopPropagation(); if(e.cancelable) e.preventDefault(); var q=pt(e); cur.x=Math.round(arr.bx+q.clientX-arr.x); cur.y=Math.round(arr.by+q.clientY-arr.y); ajustar(); pinta(); }
    function up(e){ if(!enBar(e)) e.stopPropagation(); if(esTP(e)) return;
      if(pinza){ if(e.touches && e.touches.length>=2){ iniPinza(e.touches); return; } pinza=null; if(e.touches && e.touches.length===1){ var q1=e.touches[0]; arr={x:q1.clientX,y:q1.clientY,bx:cur.x,by:cur.y}; } else arr=null; return; }
      if(arr) setTimeout(function(){ capa.innerHTML=''; }, 700); arr=null; }
    function clk(e){ if(enBar(e)) return; e.stopPropagation(); e.preventDefault(); }
    var evs=[['pointerdown',dn],['pointermove',mv],['pointerup',up],['pointercancel',up],['touchstart',dn],['touchmove',mv],['touchend',up],['mousedown',dn],['click',clk],['contextmenu',clk]];
    evs.forEach(function(p){ window.addEventListener(p[0],p[1],{capture:true,passive:false}); });
    function fin(){
      evs.forEach(function(p){ window.removeEventListener(p[0],p[1],{capture:true,passive:false}); });
      html.style.touchAction=ta0||''; if(bar.parentNode) bar.parentNode.removeChild(bar); if(capa.parentNode) capa.parentNode.removeChild(capa);
      subidos.forEach(function(s){ if(s[1]) s[0].style.setProperty('z-index',s[1],s[2]); else s[0].style.removeProperty('z-index'); });
      if(st0==null) el.removeAttribute('style'); else el.setAttribute('style',st0);
    }
    pinta();
    bar.addEventListener('click',function(e){
      var b=e.target&&e.target.closest?e.target.closest('button'):null; var m=b&&b.getAttribute('data-m'); if(!m) return;
      if(m==='sube'){ ponBar(!barAbajo); return; }
      if(m==='op'){ var k=b.getAttribute('data-k'); op[k]=!op[k]; b.classList.toggle('on',!!op[k]); try{ localStorage.setItem('g3movOp',JSON.stringify(op)); }catch(_){} pinta(); return; }
      if(m==='fl'){ var dd=b.getAttribute('data-d').split(','), paso=op.rej?8:1; cur.x+=(+dd[0])*paso; cur.y+=(+dd[1])*paso; pinta(); return; }
      if(m==='cen'){ cur.x=Math.round(pr.left+(pr.width-base.w)/2-base.l); pinta(); return; }
      if(m==='esc'){ cur.s=Math.round(limS(cur.s*(+b.getAttribute('data-v')))*100)/100; if(Math.abs(cur.s-1)<0.03) cur.s=1; pinta(); return; }
      if(m==='rot'){ cur.r=giro(cur.r+(+b.getAttribute('data-v'))); pinta(); return; }
      if(m==='uno'){ cur.s=1; cur.r=0; pinta(); return; }
      if(m==='cero'){ cur={x:0,y:0,s:1,r:0}; pinta(); return; }
      if(m==='no'){ fin(); return; }
      var lista=(D.cambios||[]).map(function(c){ if(c.selector!==sel || !c.desp) return c; var o={}; for(var k in c) if(k!=='desp') o[k]=c[k]; return o; })
        .filter(function(c){ for(var k in c) if(!/^(id|hora|selector|desc)$/.test(k)) return true; return false; });
      var desc=nombre(el)+': '+((cur.x||cur.y||cur.s!==1||cur.r)?'movido o ajustado a mano':'volvió a su lugar');
      if(cur.x||cur.y||cur.s!==1||cur.r) lista.push({id:'c'+Date.now(), hora:new Date().toLocaleString('es'), selector:sel, desc:desc, desp:{x:cur.x,y:cur.y,s:cur.s,r:cur.r}});
      guardarLista(lista, desc).then(function(){ fin(); if(inl) el.style.setProperty('display','inline-block'); aplicar(); aviso('✅ Posición guardada'); })
        .catch(function(er){ aviso('❌ No se guardó: '+er.message); });
    });
  }
  (function(){ var s=document.createElement('style'); s.textContent=
    '#g3movBar{position:fixed;left:8px;right:8px;top:calc(8px + env(safe-area-inset-top,0px));z-index:2147483200;background:#121628;color:#f1f5f9;border:1px solid #22d3ee;border-radius:14px;padding:10px;font-size:14px;box-shadow:0 8px 30px rgba(0,0,0,.6)}'+
    '#g3movBar .g3mv-f{display:flex;gap:6px;margin-top:8px}#g3movBar button{flex:1;padding:9px 6px;border-radius:10px;border:1px solid rgba(148,163,184,.3);background:#1e2438;color:#f1f5f9;font-size:13px}'+
    '#g3movBar .g3mv-info{font-size:12px;color:#94a3b8;margin-top:4px;min-height:14px}#g3movBar .g3mv-t.on{background:#0e3a46;border-color:#22d3ee;color:#a5f3fc}'+
    '#g3movGuias{position:fixed;inset:0;pointer-events:none;z-index:2147483100}#g3movGuias .g3mv-g{position:fixed;background:#f472b6;opacity:.9}#g3movGuias .g3mv-g.f{background:#facc15}'+
    '#g3movBar .g3mv-ok{background:linear-gradient(135deg,#22d3ee,#8b5cf6);border:0;color:#041018;font-weight:700}';
    document.head.appendChild(s); })();

  /* ---------- Mis cambios / deshacer / volver al original ---------- */
  function guardarLista(lista, motivo){
    return api('/api/dev/estilos',{cambios:lista, motivo:motivo}).then(function(j){
      if(!j.ok) throw new Error(j.error||'no se guardó');
      D.cambios=j.cambios||[]; recargarCss();
      return j;
    });
  }
  function recargarPronto(t){ aviso(t+' · recargando…'); setTimeout(function(){ location.reload(); }, 900); }
  function misCambios(){
    var c=hoja('<h3>🗂️ Mis cambios</h3><div id="g3mcL" class="g3dev-nota">Cargando…</div>'+
      '<div class="g3dev-fila"><button type="button" id="g3mcDes">↩️ Deshacer último cambio</button><button type="button" id="g3mcOri">🧼 Volver al diseño original</button></div>'+
      '<button type="button" id="g3mcX">Cerrar</button>');
    $('g3mcX').onclick=cerrarHoja; $('g3mcDes').onclick=deshacer; $('g3mcOri').onclick=original;
    api('/api/dev/historial').then(function(j){
      var arch=(j.historial||[]).filter(function(x){return x.tipo==='archivo' && !x.deshecho;}).reverse();
      var dis=(D.cambios||[]).slice().reverse();
      var h='';
      if(dis.length){ h+='<p class="g3dev-sub">Diseño (colores, textos, tamaños)</p>'+dis.map(function(x){
        return '<div class="g3dev-item"><div><b>'+esc(x.desc||x.selector)+'</b><small>'+esc(x.hora||'')+'</small></div><button type="button" data-rev="'+esc(x.id)+'">Revertir</button></div>';}).join(''); }
      if(arch.length){ h+='<p class="g3dev-sub">Código editado</p>'+arch.slice(0,20).map(function(x){
        return '<div class="g3dev-item"><div><b>'+esc(x.desc||x.archivo)+'</b><small>'+esc(x.hora||'')+'</small></div>'+(x.bak?'<button type="button" data-arch="'+esc(x.archivo)+'" data-bak="'+esc(x.bak)+'">Revertir</button>':'')+'</div>';}).join(''); }
      $('g3mcL').innerHTML=h||'Todavía no hizo cambios. Mantenga presionado cualquier elemento y elija «Editar este elemento».';
      $('g3mcL').onclick=function(e){
        var b=e.target.closest('button'); if(!b) return;
        if(b.dataset.rev){ var x=(D.cambios||[]).filter(function(c){return c.id===b.dataset.rev;})[0];
          guardarLista((D.cambios||[]).filter(function(c){return c.id!==b.dataset.rev;}), 'Revirtió: '+(x&&x.desc||'un cambio')).then(function(){ recargarPronto('✅ Cambio revertido'); }).catch(function(er){aviso('❌ '+er.message);}); }
        else if(b.dataset.arch){ if(!confirm('¿Volver '+b.dataset.arch+' a como estaba antes de ese cambio?')) return;
          api('/api/dev/revertir',{f:b.dataset.arch, bak:b.dataset.bak}).then(function(j){ if(!j.ok) throw new Error(j.error); recargarPronto('✅ Código revertido'); }).catch(function(er){aviso('❌ '+er.message);}); }
      };
    });
  }
  function deshacer(){
    api('/api/dev/historial').then(function(j){
      var arch=(j.historial||[]).filter(function(x){return x.tipo==='archivo' && x.bak && !x.deshecho;});
      var ua=arch[arch.length-1], dis=(D.cambios||[]), ud=dis[dis.length-1];
      var tsA=ua?(+ua.ts||0):-1, tsD=ud?(+String(ud.id).replace(/\D/g,'')||0):-1;
      if(!ua && !ud){ aviso('No hay cambios para deshacer.'); return; }
      if(ua && tsA>tsD){
        if(!confirm('El último cambio fue en el código ('+ua.archivo+'). ¿Deshacerlo?')) return;
        return api('/api/dev/revertir',{f:ua.archivo, bak:ua.bak}).then(function(r){ if(!r.ok) throw new Error(r.error); recargarPronto('✅ Deshecho'); });
      }
      return guardarLista(dis.slice(0,-1),'Deshizo: '+(ud.desc||'último cambio')).then(function(){ recargarPronto('✅ Deshecho: '+(ud.desc||'último cambio')); });
    }).catch(function(e){ aviso('❌ '+e.message); });
  }
  function original(){
    if(!confirm('¿Volver al diseño original? Se quitan todos sus cambios de colores, textos y tamaños. Queda una copia por si se arrepiente. (El código que editó a mano no se toca.)')) return;
    guardarLista([], 'Volvió al diseño original').then(function(){ recargarPronto('✅ Diseño original'); }).catch(function(e){ aviso('❌ '+e.message); });
  }

  /* ---------- Editor de código ---------- */
  function editorCodigo(){
    var c=hoja('<div class="g3ed-top"><h3>💻 Editor de código</h3><button type="button" id="g3edX">Cerrar</button></div>'+
      '<div class="g3dev-fila"><select id="g3edF"><option>Cargando…</option></select></div>'+
      '<div class="g3dev-fila"><input id="g3edQ" type="search" placeholder="Buscar en el archivo…"><button type="button" id="g3edB">Buscar</button></div>'+
      '<textarea id="g3edT" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off"></textarea>'+
      '<div id="g3edE" class="g3dev-nota"></div>'+
      '<div class="g3dev-fila"><button type="button" class="g3dev-ok" id="g3edG">💾 Guardar</button><button type="button" id="g3edP">▶️ Probar</button><button type="button" id="g3edR">↩️ Revertir</button></div>'+
      '<p class="g3dev-nota">Cada vez que guarda queda una copia. Si la app deja de abrir, entre a <b>127.0.0.1:8787/rescate.html</b> en Chrome para volver atrás.</p>', true);
    $('g3dev').dataset.fijo='1';
    var F=$('g3edF'), T=$('g3edT'), E=$('g3edE'), base='';
    $('g3edX').onclick=function(){ if(T.value!==base && !confirm('Tiene cambios sin guardar. ¿Salir igual?')) return; cerrarHoja(); };
    function abrir(f){ E.textContent='Cargando '+f+'…'; T.value='';
      api('/api/dev/leer?f='+encodeURIComponent(f)).then(function(j){ if(!j.ok){E.textContent='❌ '+j.error;return;} T.value=base=j.texto; E.textContent=f+' · '+j.texto.split('\n').length+' líneas'; }); }
    api('/api/dev/archivos').then(function(j){
      var fs=(j.archivos||[]).map(function(x){return x.f;});
      F.innerHTML=fs.map(function(f){return '<option'+(f==='usuario.css'?'':'')+'>'+esc(f)+'</option>';}).join('');
      F.value=fs.indexOf('grok_ui3.css')>=0?'grok_ui3.css':(fs[0]||''); if(F.value) abrir(F.value);
    });
    F.onchange=function(){ if(T.value!==base && !confirm('Tiene cambios sin guardar. ¿Cambiar de archivo igual?')){ return; } abrir(F.value); };
    var desde=0;
    function buscar(){ var q=$('g3edQ').value; if(!q) return; var i=T.value.toLowerCase().indexOf(q.toLowerCase(), desde); if(i<0 && desde>0){ i=T.value.toLowerCase().indexOf(q.toLowerCase()); }
      if(i<0){ E.textContent='No encontré «'+q+'».'; desde=0; return; }
      T.focus(); T.setSelectionRange(i, i+q.length); var lin=T.value.slice(0,i).split('\n').length; T.scrollTop=Math.max(0,(lin-4)*parseFloat(getComputedStyle(T).lineHeight||16)); E.textContent='Línea '+lin; desde=i+q.length; }
    $('g3edB').onclick=buscar; $('g3edQ').onkeydown=function(e){ if(e.key==='Enter'){ e.preventDefault(); buscar(); } }; $('g3edQ').oninput=function(){desde=0;};
    function guardar(forzar){
      var f=F.value, t=T.value;
      if(!t.trim()){ E.textContent='❌ El archivo quedaría vacío. No lo guardé.'; return Promise.resolve(false); }
      if(/\.json$/.test(f)){ try{ JSON.parse(t); }catch(er){ E.textContent='❌ El JSON tiene un error: '+er.message; return Promise.resolve(false); } }
      if(/\.js$/.test(f)){ try{ new Function(t); }catch(er){ E.textContent='❌ Hay un error de código: '+er.message; return Promise.resolve(false); } }
      E.textContent='Guardando y revisando…';
      return api('/api/dev/guardar',{f:f, texto:t, forzar:!!forzar, motivo:'Editó a mano '+f}).then(function(j){
        if(!j.ok){ E.innerHTML='❌ '+esc(j.error||'no se guardó')+(/Guardar igual/.test(j.error||'')?' <button type="button" id="g3edGF">Guardar igual</button>':'');
          var gf=$('g3edGF'); if(gf) gf.onclick=function(){ guardar(true); }; return false; }
        base=t; E.textContent=j.sin_cambios?'No había cambios.':'✅ Guardado. Copia: '+j.bak; return true;
      }).catch(function(er){ E.textContent='❌ '+er; return false; });
    }
    $('g3edG').onclick=function(){ guardar(false); };
    $('g3edP').onclick=function(){ (T.value!==base?guardar(false):Promise.resolve(true)).then(function(ok){ if(ok) recargarPronto('Probando'); }); };
    $('g3edR').onclick=function(){
      if(!confirm('¿Volver '+F.value+' a la copia anterior (antes de su último guardado)?')) return;
      api('/api/dev/revertir',{f:F.value}).then(function(j){ if(!j.ok){ E.textContent='❌ '+j.error; return; } E.textContent='✅ Volvió a '+j.restaurado_desde; abrir(F.value); }).catch(function(er){ E.textContent='❌ '+er; });
    };
  }

  var st=document.createElement('style'); st.textContent=
  '#g3dev{position:fixed;inset:0;z-index:2147483100;display:none;align-items:flex-end;background:rgba(0,0,0,.5)}'+
  '#g3dev .g3dev-caja{width:100%;max-height:88vh;overflow:auto;background:#121628;color:#f1f5f9;border-top:1px solid rgba(148,163,184,.25);border-radius:18px 18px 0 0;padding:14px 14px calc(16px + env(safe-area-inset-bottom,0px));font-size:15px;box-sizing:border-box}'+
  '#g3dev.g3dev-full .g3dev-caja{max-height:100vh;height:100%;border-radius:0;display:flex;flex-direction:column}'+
  '#g3dev h3{margin:0 0 8px;font-size:17px}'+
  '#g3dev label{display:block;margin:10px 0 4px;font-size:13px;color:#cbd5e1}'+
  '#g3dev textarea,#g3dev input[type=search],#g3dev select{width:100%;box-sizing:border-box;margin-top:4px;padding:9px 10px;border-radius:10px;border:1px solid rgba(148,163,184,.3);background:#0b0e1a;color:#f1f5f9;font:inherit}'+
  '#g3dev input[type=range]{width:100%;margin-top:6px}'+
  '#g3dev input[type=color]{width:100%;height:38px;border:1px solid rgba(148,163,184,.3);border-radius:10px;background:#0b0e1a;margin-top:4px}'+
  '#g3dev button{flex:1;padding:10px 12px;border:1px solid rgba(148,163,184,.3);border-radius:12px;background:#1e2438;color:#f1f5f9;font-size:14px;margin-top:8px;cursor:pointer}'+
  '#g3dev button.g3dev-ok{background:linear-gradient(135deg,#22d3ee,#8b5cf6);border:0;color:#041018;font-weight:700}'+
  '#g3dev .g3dev-fila{display:flex;gap:8px;align-items:flex-end}'+
  '#g3dev .g3dev-fila label{flex:1}'+
  '#g3dev .g3dev-chk{display:flex;gap:8px;align-items:center;font-size:14px;color:#f1f5f9}'+
  '#g3dev .g3dev-nota{font-size:12.5px;color:#94a3b8;margin:4px 0;line-height:1.4}'+
  '#g3dev .g3dev-sub{font-size:12px;letter-spacing:.05em;text-transform:uppercase;color:#94a3b8;margin:12px 0 4px}'+
  '#g3dev .g3dev-item{display:flex;gap:10px;align-items:center;padding:8px 0;border-bottom:1px solid rgba(148,163,184,.12)}'+
  '#g3dev .g3dev-item div{flex:1;min-width:0}#g3dev .g3dev-item b{display:block;font-size:13.5px;font-weight:600;word-break:break-word}#g3dev .g3dev-item small{color:#94a3b8;font-size:11.5px}'+
  '#g3dev .g3dev-item button{flex:0 0 auto;margin:0}'+
  '#g3dev .g3ed-top{display:flex;align-items:center;gap:8px}#g3dev .g3ed-top h3{flex:1;margin:0}#g3dev .g3ed-top button{flex:0 0 auto;margin:0}'+
  '#g3edT{flex:1;min-height:40vh;font-family:ui-monospace,Menlo,Consolas,monospace !important;font-size:12.5px !important;line-height:1.45;white-space:pre;overflow:auto;tab-size:2}';
  document.head.appendChild(st);

  window.waixDev={mover:moverLibre, editar:editar, cambios:misCambios, deshacer:deshacer, original:original, codigo:editorCodigo, aplicar:aplicar, recargar:cargar};
})();

/* 28/11 20:40 GROK: mientras FitoGF edita (menú dev, editor o mover), pausar los refrescos de paneles para que no borren el elemento que edita (pedido 20:35 «No me deja editar») */
(function(){
  function editando(){
    var g=document.getElementById('g3dev'), m=document.getElementById('devMenuBk');
    return (g&&g.style.display==='flex')||(m&&m.style.display==='flex')||!!document.getElementById('g3movBar');
  }
  window.waixDevEditando=editando;
  ['cargarEnCursoPanel','cargarTareasPanel','cargarEntrenoPanel','cargarConsejo','cargarEstadoMentores','cargarUsoMentores'].forEach(function(n){
    var f=window[n]; if(typeof f!=='function'||f._g3pausa) return;
    var w=function(){ if(editando()) return; return f.apply(this,arguments); }; w._g3pausa=1; window[n]=w;
  });
})();
