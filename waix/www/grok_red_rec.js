/* 05/12 GROK: barra de uso de internet en tiempo real en Recursos del Backstage (pedido FitoGF 12:17) */
(function(){
  function fmt(b){ if(!(b>0)) return '0 B/s'; if(b<1024) return Math.round(b)+' B/s'; if(b<1048576) return Math.round(b/1024)+' KB/s'; return (b/1048576).toFixed(1)+' MB/s'; }
  function bar(nom,v,pico,col){ var p=Math.min(100,Math.round(100*v/pico));
    return '<div><div style="display:flex;justify-content:space-between"><span>'+nom+'</span><b>'+fmt(v)+'</b></div>'
      +'<div style="height:6px;background:var(--border);border-radius:3px;overflow:hidden"><div style="height:100%;width:'+p+'%;background:'+col+';transition:width .4s"></div></div></div>'; }
  var prev=null, pico=1048576, tot0=null;
  function caja(){ var r=document.getElementById('bsRecursos'); if(!r) return null; var b=document.getElementById('bsRed');
    if(!b){ b=document.createElement('div'); b.id='bsRed'; b.title='Internet de todo el teléfono, en vivo';
      b.style.cssText='display:grid;grid-template-columns:1fr 1fr;gap:4px 12px;padding:6px 12px 8px;background:var(--card);border-bottom:1px solid var(--border);font-size:0.75rem';
      r.parentNode.insertBefore(b,r.nextSibling); }
    return b; }
  function tick(){
    if(document.hidden) return; var bs=document.getElementById('backstage'); if(bs&&!bs.classList.contains('on')) return;
    var b=caja(); if(!b) return; var N=window.WaixNative;
    if(!(N&&N.trafico)){ b.innerHTML='<div style="grid-column:1/3;opacity:.75">🌐 Internet: '+(navigator.onLine===false?'sin conexión':'en línea')+' · para ver el uso en vivo instale Waix 1.18 (toque ↓↑ en la barra de arriba)</div>'; return; }
    try{ var a=String(N.trafico()).split(',').map(Number); if(!(a[0]>=0)){ b.innerHTML='<div style="grid-column:1/3;opacity:.7">🌐 Internet: sin dato</div>'; return; }
      if(!tot0) tot0=a;
      if(prev){ var dt=(a[2]-prev[2])/1000; if(dt>0){ var d=Math.max(0,(a[0]-prev[0])/dt), u=Math.max(0,(a[1]-prev[1])/dt);
          pico=Math.max(pico,d,u);
          var mb=((a[0]-tot0[0])+(a[1]-tot0[1]))/1048576;
          b.innerHTML='<div style="grid-column:1/3;display:flex;justify-content:space-between"><span>🌐 Internet en vivo</span><span style="opacity:.6;font-size:.68rem">'+mb.toFixed(1)+' MB desde que abrió · escala '+fmt(pico)+'</span></div>'
            +bar('↓ Bajada',d,pico,'#22c55e')+bar('↑ Subida',u,pico,'#38bdf8'); } }
      else b.innerHTML='<div style="grid-column:1/3;opacity:.7">🌐 Internet en vivo: midiendo…</div>';
      prev=a;
    }catch(e){}
  }
  setInterval(tick,1500);
})();
