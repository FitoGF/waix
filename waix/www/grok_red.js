/* 05/12 GROK: indicador de bajada/subida de internet en la barra (pedido FitoGF 12:16) */
(function(){
  var APK='/apk/waix-1.18.apk';
  function init(){
    var h1=document.querySelector('header h1'); if(!h1||document.getElementById('redInd')) return;
    var s=document.createElement('span'); s.id='redInd';
    s.style.cssText='display:inline-flex;flex-direction:column;justify-content:center;margin-left:8px;font:600 .6rem/1.1 monospace;white-space:nowrap;opacity:.9;cursor:pointer;min-width:58px';
    h1.appendChild(s);
    function fmt(b){ if(!(b>0)) return '0 B/s'; if(b<1024) return Math.round(b)+' B/s'; if(b<1048576) return Math.round(b/1024)+' KB/s'; return (b/1048576).toFixed(1)+' MB/s'; }
    var prev=null;
    function tick(){
      if(document.hidden) return;
      var N=window.WaixNative;
      if(N&&N.trafico){
        try{
          var a=String(N.trafico()).split(',').map(Number);
          if(!(a[0]>=0)){ s.textContent='red ?'; return; }
          if(prev){ var dt=(a[2]-prev[2])/1000; if(dt>0){ var d=Math.max(0,(a[0]-prev[0])/dt), u=Math.max(0,(a[1]-prev[1])/dt);
            s.innerHTML='<span style="color:'+(d>2048?'#22c55e':'inherit')+'">↓ '+fmt(d)+'</span><span style="color:'+(u>2048?'#38bdf8':'inherit')+'">↑ '+fmt(u)+'</span>'; } }
          else s.innerHTML='<span>↓ …</span><span>↑ …</span>';
          prev=a; s.title='Internet de todo el teléfono: ↓ bajada / ↑ subida';
        }catch(e){ s.textContent='red ?'; }
        return;
      }
      if(navigator.onLine===false){ s.textContent='📵 sin red'; return; }
      var c=navigator.connection;
      s.innerHTML=(c&&c.downlink)?'<span>↓ ~'+c.downlink+' Mb/s</span><span style="opacity:.7">⬆️ app 1.18</span>':'<span>🌐 en línea</span><span style="opacity:.7">⬆️ app 1.18</span>';
      s.title='Estimación. Para ver la velocidad real, toque aquí e instale Waix 1.18';
    }
    s.onclick=function(ev){ ev.stopPropagation(); var N=window.WaixNative; if(N&&N.trafico) return;
      fetch(APK,{method:'HEAD'}).then(function(r){ if(!r.ok) throw 0;
        if(N&&N.instalarApk){ N.instalarApk(APK); } else location.href=APK; })
      .catch(function(){ alert('La actualización 1.18 todavía no está lista.'); }); };
    tick(); setInterval(tick,1500);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();
