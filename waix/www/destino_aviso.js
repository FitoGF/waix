/* 09/12 (pedido de FitoGF 09:28): al volver a la app, llevar al objetivo del último aviso
   (Consejo y su mensaje, chat de Waix, captcha). Sin APK nuevo. */
(function(){
  var VENTANA = 6*3600;          // solo avisos de las últimas 6 h
  var CLAVE = 'waix_destino_aviso_aplicado';
  function aplicado(){ try{ return parseFloat(localStorage.getItem(CLAVE)||'0')||0; }catch(e){ return 0; } }
  function marcar(t){ try{ localStorage.setItem(CLAVE, String(t)); }catch(e){} }

  function destino(it){
    var u = String(it.url||''), tipo = String(it.tipo||''), txt = String(it.texto||'');
    if (/:6087\b/.test(u)) return {tipo:'captcha', url:u};
    if (/\/api\/escuchar/.test(u) || tipo === 'mentor') {
      var m = u.match(/[?&]n=(\d+)/); return {tipo:'consejo', n: m ? parseInt(m[1],10) : null};
    }
    var mm = u.match(/^https?:\/\/(?:127\.0\.0\.1|localhost):8787(\/[^?#]*)/i);
    if (mm && mm[1] !== '/' && /\.html$/.test(mm[1])) return {tipo:'pagina', url:u};
    if (/whatsapp/i.test(txt) && /mensajes\.html/.test(u)) return {tipo:'pagina', url:u};
    return {tipo:'chat'};
  }

  function resaltar(el){
    if(!el) return;
    var antes = el.style.outline; el.style.outline = '3px solid #facc15';
    el.scrollIntoView({block:'center', behavior:'smooth'});
    setTimeout(function(){ el.style.outline = antes; }, 6000);
  }

  function irConsejo(n){
    try{ if (typeof openConsejo === 'function') openConsejo(); }catch(e){}
    if (n === null || n === undefined) return;
    var intentos = 0;
    (function buscar(){
      intentos++;
      fetch('/api/consejo', {cache:'no-store'}).then(function(r){return r.json();}).then(function(d){
        var total = d.total || (d.mensajes||[]).length, mostrados = (d.mensajes||[]).length;
        var i = n - (total - mostrados);
        var el = document.querySelector('#consejoLista .msg-c[data-i="'+i+'"]');
        if (el) resaltar(el); else if (intentos < 8) setTimeout(buscar, 700);
      }).catch(function(){ if (intentos < 8) setTimeout(buscar, 700); });
    })();
  }

  function irChat(txt){
    try{ if (typeof closeConsejo === 'function') { var p=document.getElementById('consejoPanel'); if(p && p.style.display!=='none') closeConsejo(); } }catch(e){}
    var log = document.getElementById('log'); if(!log || !txt) return;
    var frag = String(txt).replace(/\s+/g,' ').trim().slice(0,40);
    if (frag.length < 8) return;
    var msgs = log.querySelectorAll('.msg');
    for (var k = msgs.length-1; k >= 0; k--){
      var t = (msgs[k].dataset && msgs[k].dataset.src ? msgs[k].dataset.src : msgs[k].textContent).replace(/\s+/g,' ');
      if (t.indexOf(frag) >= 0){ resaltar(msgs[k]); return; }
    }
  }

  function aplicar(it){
    var d = destino(it);
    if (d.tipo === 'captcha'){
      // Solo si la pantalla del captcha sigue activa (si no, la página dice «Ya no hace falta»)
      location.href = d.url; return;
    }
    if (d.tipo === 'pagina'){ location.href = d.url; return; }
    if (d.tipo === 'consejo'){ irConsejo(d.n); return; }
    irChat(it.texto);
  }

  function revisar(){
    fetch('/api/notify?since=' + (Date.now()/1000 - VENTANA), {cache:'no-store'}).then(function(r){return r.json();}).then(function(d){
      var items = (d.items||[]).filter(function(it){ return it && it.t; });
      if (!items.length) return;
      var it = items[items.length-1];
      var ap = aplicado();
      if (!ap){ var reciente = (Date.now()/1000 - it.t) < 900; if (!reciente){ marcar(it.t); return; } }
      if (it.t <= ap) return;
      marcar(it.t);
      aplicar(it);
    }).catch(function(){});
  }

  // Al abrir la página (también cuando la notificación la abre desde cero)
  setTimeout(revisar, 1200);
  var oculto = document.hidden;
  document.addEventListener('visibilitychange', function(){
    if (document.hidden){ oculto = true; return; }
    if (oculto){ oculto = false; setTimeout(revisar, 400); }
  });
  // Enlace directo: http://127.0.0.1:8787/#ir=consejo  o  #ir=consejo&n=12  o  #ir=chat
  function porHash(){
    var h = location.hash || '';
    if (h.indexOf('ir=consejo') >= 0){ var m = h.match(/[?&]n=(\d+)/); irConsejo(m ? parseInt(m[1],10) : null); }
    else if (h.indexOf('ir=chat') >= 0){ irChat(''); }
  }
  window.addEventListener('hashchange', porHash);
  setTimeout(porHash, 800);
})();
