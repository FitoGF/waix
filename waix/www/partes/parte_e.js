
(function(){
  var datos=[], vista='lista', cat='proyecto', filtro='todas';
  var CATS=[['proyecto','🛠️ Proyectos'],['maestria','🎓 Maestrías'],['entrenamiento','🏋️ Entrenamientos']];
  var FILTROS=[['todas','Todas'],['usar','Se pueden usar'],['app','Dentro de la app'],['sin','Sin forma de uso']];
  function tipoUso(p){ var u=p.uso; if(!u) return 'sin'; return u.tipo==='app'?'app':'usar'; }
  function esc(t){ return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  function fecha(t){ try{ var d=new Date(t*1000); return d.toLocaleDateString(); }catch(e){ return ''; } }
  function card(p,i){
    var u=p.uso, b='';
    if(u&&u.tipo==='web') b='<button class="chip" onclick="mpAbrir('+i+')">▶️ '+esc(u.texto&&u.texto!=='Abrir'?u.texto:'Usar')+'</button>';
    else if(u&&u.tipo==='apk') b='<button class="chip" onclick="mpInstalar('+i+')">⬇️ '+esc(u.texto||'Bajar e instalar')+'</button>';
    else if(u&&u.tipo==='demo') b='<button class="chip" onclick="mpProbar('+i+')">▶️ '+esc(u.texto||'Probar')+'</button>';
    else if(u&&u.tipo==='app') b='<span style="font-size:.8rem;opacity:.8">✅ '+esc(u.texto)+'</span>';
    else b='<span style="font-size:.8rem;opacity:.7">⏳ Aún sin forma de usarlo'+(p.sin_uso?' · el mentor le buscará uno':'')+'</span>';
    if(p.recategorizado) b+='<span style="font-size:.75rem;opacity:.65">🏋️ Pasó a práctica: era un ejercicio</span>';
    var ver=p.archivos&&p.archivos.length?' <button class="chip" onclick="mpArchivos('+i+')">📄 Ver archivos ('+p.archivos.length+')</button>':'';
    return '<div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:10px;margin-bottom:10px">'+
      '<div style="font-weight:600">'+esc(p.nombre)+'</div>'+
      '<div style="font-size:.78rem;opacity:.7;margin:2px 0 6px">'+(p.t?'Terminado '+fecha(p.t)+' · ':'')+p.pasos+' pasos</div>'+
      '<div style="font-size:.82rem;opacity:.85;margin-bottom:8px">'+esc(p.pedido.replace(/^(Pedido del usuario|FitoGF)[^:]*:\s*/i,''))+'</div>'+
      '<div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">'+b+ver+'</div></div>';
  }
  function pintar(){
    vista='lista'; document.getElementById('mpFrame').style.display='none'; var L=document.getElementById('mpLista'); L.style.display='block';
    document.getElementById('mpTitulo').textContent='📦 Mis proyectos';
    if(!datos.length){ L.innerHTML='<p style="opacity:.7">Todavía no hay proyectos terminados.</p>'; return; }
    var cuenta={}; datos.forEach(function(p){ cuenta[p.categoria||'proyecto']=(cuenta[p.categoria||'proyecto']||0)+1; });
    var delCat=datos.map(function(p,i){return {p:p,i:i};}).filter(function(x){ return (x.p.categoria||'proyecto')===cat; });
    var cf={}; delCat.forEach(function(x){ var t=tipoUso(x.p); cf[t]=(cf[t]||0)+1; });
    var chip=function(act,txt,fn){ return '<button type="button" class="chip" style="'+(act?'background:#3b82f6;color:#fff;':'')+'" onclick="'+fn+'">'+txt+'</button>'; };
    var h1=CATS.filter(function(c){return cuenta[c[0]]||c[0]===cat;}).map(function(c){ return chip(c[0]===cat, c[1]+' ('+(cuenta[c[0]]||0)+')', "mpCat('"+c[0]+"')"); }).join(' ');
    var h2=FILTROS.map(function(f){ return chip(f[0]===filtro, f[1]+(f[0]==='todas'?'':' ('+(cf[f[0]]||0)+')'), "mpFiltro('"+f[0]+"')"); }).join(' ');
    var lista=delCat.filter(function(x){ return filtro==='todas'||tipoUso(x.p)===filtro; });
    L.innerHTML='<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px">'+h1+'</div>'+
      '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px">'+h2+'</div>'+
      '<p style="font-size:.85rem;opacity:.8;margin:0 0 10px">'+lista.length+' terminados en esta categoría.</p>'+
      (lista.length?lista.map(function(x){return card(x.p,x.i);}).join(''):'<p style="opacity:.7">Nada aquí todavía.</p>');
  }
  window.mpCat=function(c){ cat=c; filtro='todas'; pintar(); };
  window.mpFiltro=function(f){ filtro=f; pintar(); };
  window.mpInstalar=function(i){
    var u=datos[i].uso.url, MIME='application/vnd.android.package-archive';
    try{
      if(window.WaixNative && WaixNative.instalarApk){ WaixNative.instalarApk(u); return; }
      if(window.WaixNative && WaixNative.open){ WaixNative.open(u, MIME); alert('Se abrirá el instalador. Si Android pide permiso, active «Instalar apps desconocidas» para Waix y toque de nuevo.'); return; }
    }catch(e){}
    location.href=u;
  };
  window.openMisProyectos=function(){
    var P=document.getElementById('misProyPanel'); P.style.display='flex';
    var L=document.getElementById('mpLista'); L.innerHTML='<p style="opacity:.7">Cargando…</p>';
    fetch('/api/mis_proyectos').then(function(r){return r.json();}).then(function(j){ datos=j.proyectos||[]; pintar(); })
      .catch(function(e){ L.innerHTML='<p>No se pudo cargar: '+esc(e)+'</p>'; });
  };
  window.mpAbrir=function(i){ var p=datos[i]; vista='frame'; document.getElementById('mpLista').style.display='none';
    var F=document.getElementById('mpFrame'); F.src=p.uso.url; F.style.display='block'; document.getElementById('mpTitulo').textContent='▶️ '+p.nombre; };
  window.mpArchivos=function(i){ var p=datos[i]; vista='archivos'; var L=document.getElementById('mpLista');
    document.getElementById('mpTitulo').textContent='📄 '+p.nombre;
    L.innerHTML=p.archivos.map(function(f){ return '<button class="chip" style="display:block;width:100%;text-align:left;margin-bottom:6px" onclick="mpVer('+i+',\''+esc(f).replace(/'/g,"\\'")+'\')">'+esc(f)+'</button>'; }).join(''); };
  window.mpVer=function(i,f){ var p=datos[i]; vista='archivo'; mpVer._i=i; var L=document.getElementById('mpLista'); L.innerHTML='<p style="opacity:.7">Cargando…</p>';
    fetch('/api/mis_proyectos/archivo?slug='+encodeURIComponent(p.slug)+'&f='+encodeURIComponent(f)).then(function(r){return r.json();})
      .then(function(j){ L.innerHTML='<div style="font-weight:600;margin-bottom:6px">'+esc(f)+'</div><pre style="white-space:pre-wrap;font-size:.75rem;background:var(--card);padding:8px;border-radius:8px">'+esc(j.texto||'(no se pudo leer)')+'</pre>'; }); };
  /* 25/11 GROK: probar un proyecto terminado (demo anotada por el mentor) */
  window.mpProbar=function(i){ var p=datos[i], u=p.uso||{}; vista='demo'; mpProbar._i=i; var L=document.getElementById('mpLista');
    document.getElementById('mpTitulo').textContent='▶️ '+p.nombre;
    L.innerHTML='<p style="font-size:.9rem;opacity:.85">'+esc(u.ayuda||'')+'</p>'+
      '<textarea id="mpEnt" rows="3" style="width:100%;box-sizing:border-box;border-radius:8px;padding:8px;background:var(--card);color:inherit;border:1px solid var(--border)">'+esc(u.ejemplo||'')+'</textarea>'+
      '<div style="margin:8px 0"><button class="chip" id="mpGo" onclick="mpProbarGo()">▶️ Probar</button></div><div id="mpRes"></div>'; };
  window.mpProbarGo=function(){ var p=datos[mpProbar._i], R=document.getElementById('mpRes'), g=document.getElementById('mpGo'); R.innerHTML='<p style="opacity:.7">Probando…</p>'; g.disabled=true;
    fetch('/api/mis_proyectos/probar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({slug:p.slug,entrada:document.getElementById('mpEnt').value})})
      .then(function(r){return r.json();}).then(function(j){ var h='';
        if(j.error) h='<p>❌ '+esc(j.error)+'</p>';
        if(j.texto) h+='<pre style="white-space:pre-wrap;font-size:.85rem;background:var(--card);padding:8px;border-radius:8px">'+esc(j.texto)+'</pre>';
        if(j.audio) h+='<audio controls autoplay style="width:100%;margin-top:6px" src="'+esc(j.audio)+'"></audio>';
        if(j.imagen) h+='<img style="max-width:100%;margin-top:6px;border-radius:8px;background:#fff" src="'+esc(j.imagen)+'">';
        R.innerHTML=h||'<p>(sin resultado)</p>'; }).catch(function(e){ R.innerHTML='<p>❌ '+esc(e)+'</p>'; }).finally(function(){ g.disabled=false; }); };
  window.mpAtras=function(){
    if(vista==='demo') return pintar();
    if(vista==='archivo') return mpArchivos(mpVer._i);
    if(vista==='frame'){ document.getElementById('mpFrame').src='about:blank'; return pintar(); }
    if(vista==='archivos') return pintar();
    document.getElementById('misProyPanel').style.display='none';
  };
})();
