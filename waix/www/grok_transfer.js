/* 05/12 GROK: subidas/descargas (respaldos, rclone, curl...) en el Backstage, debajo de Recursos (pedido FitoGF 12:41; movido al Backstage 12:55). Datos: /transferencias.json (bin/transferencias.py) */
(function(){
  function fmt(b){ if(!(b>0)) return '0 B'; if(b<1024) return b+' B'; if(b<1048576) return Math.round(b/1024)+' KB'; if(b<1073741824) return (b/1048576).toFixed(1)+' MB'; return (b/1073741824).toFixed(2)+' GB'; }
  function corto(n){ n=String(n||''); return n.length>34? n.slice(0,22)+'…'+n.slice(-10) : n; }
  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  function caja(){ var r=document.getElementById('bsRecursos'); if(!r) return null; var b=document.getElementById('bsTrf');
    if(!b){ b=document.createElement('div'); b.id='bsTrf'; b.title='Subidas y descargas en curso';
      b.style.cssText='padding:6px 12px 8px;background:var(--card);border-bottom:1px solid var(--border);font-size:0.75rem';
      r.parentNode.insertBefore(b,r.nextSibling); }
    return b; }
  var ultH='';
  function pintar(a){
    var b=caja(); if(!b) return; a=a||[]; var h;
    if(!a.length){ h='<div style="opacity:.6">⇅ Sin subidas ni descargas en curso</div>'; }
    else h='<div style="opacity:.7;margin-bottom:2px">⇅ Subidas y descargas</div>'+a.slice(0,4).map(function(x){
      var baja=x.tipo==='baja', ic=baja?'⬇️':'⬆️', col=baja?'#22c55e':'#38bdf8';
      var p=x.pct!=null? x.pct : 100;
      var barra='<div style="height:6px;background:var(--border);border-radius:3px;overflow:hidden;margin:2px 0"><div style="height:100%;width:'+p+'%;background:'+col+';opacity:'+(x.pct!=null?1:.35)+';transition:width .8s"></div></div>';
      var d=(x.pct==null&&x.estado)? esc(x.estado)+(x.vel>0?' · '+fmt(x.vel)+'/s':'') : (x.pct!=null? x.pct+'% · '+fmt(x.hecho)+' / '+fmt(x.total) : (x.hecho? fmt(x.hecho)+' · ' : '')+'sin %')+' · '+fmt(x.vel)+'/s'+(x.eta&&x.eta!=='-'&&x.eta!=='0s'? ' · faltan '+esc(x.eta):'')+(x.estado? ' · '+esc(x.estado):''); /* GROK 06/12 pct */
      return '<div style="margin:3px 0"><div>'+ic+' <b>'+esc(corto(x.nombre))+'</b></div>'+barra+'<div style="opacity:.75">'+d+'</div></div>';
    }).join('');
    if(h!==ultH){ ultH=h; b.innerHTML=h; }
  }
  function tick(){
    if(document.hidden) return; var bs=document.getElementById('backstage'); if(bs&&!bs.classList.contains('on')) return;
    fetch('/transferencias.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.ok?r.json():null;}).then(function(j){
      if(!j){ pintar([]); return; }
      if(Date.now()/1000-(j.actualizado||0)>30) j.activos=[];
      pintar(j.activos);
    }).catch(function(){});
  }
  function init(){ tick(); setInterval(tick,2000); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();
