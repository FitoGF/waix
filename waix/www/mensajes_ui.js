/* Aviso en el chat de Waix cuando llega un mensaje de WhatsApp o Telegram. 27/11 FitoGF */
(function(){
  if (window.__waixMensajesUi) return;
  window.__waixMensajesUi = true;
  var last = 0;
  try { last = parseFloat(localStorage.getItem('waix_msg_since')||'0')||0; } catch(e){ last=0; }
  if (!last) last = Date.now()/1000 - 5;
  function bar(it){
    var el = document.getElementById('waixMsgBar');
    if (!el){
      el = document.createElement('div');
      el.id = 'waixMsgBar';
      el.style.cssText = 'position:fixed;top:0;left:0;right:0;z-index:9000;background:#e08a2c;color:#111;padding:10px 12px;font:14px system-ui,sans-serif;display:flex;gap:8px;align-items:center;';
      document.body.appendChild(el);
    }
    var canal = it.canal==='telegram'?'Telegram':'WhatsApp';
    var tipo = (it.tipo && it.tipo!=='texto') ? (' un '+it.tipo) : '';
    el.innerHTML = '<div style="flex:1"><b>'+esc(it.nombre||'Alguien')+'</b> le escribió por '+canal+tipo+'. Toque para ver y, si hace falta, aprobar la respuesta.</div>'
      + '<a href="/mensajes.html" style="background:#111;color:#fff;text-decoration:none;padding:6px 10px;border-radius:8px">Abrir</a>'
      + '<button type="button" style="background:transparent;border:0;font-size:18px" aria-label="cerrar">×</button>';
    el.querySelector('button').onclick = function(){ el.style.display='none'; };
    el.style.display='flex';
    var log = document.getElementById('log');
    if (log){
      var p = document.createElement('div');
      p.style.cssText='opacity:.85;font-size:12px;padding:6px 0';
      p.textContent = '📩 '+(it.nombre||'Alguien')+' le escribió por '+canal+'. Abra Mensajes para clasificarlo o aprobar una respuesta.';
      log.appendChild(p);
      try{ log.scrollTop = log.scrollHeight; }catch(e){}
    }
  }
  function esc(s){ return String(s||'').replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c];}); }
  async function poll(){
    try{
      var r = await fetch('/api/mensajes?estado=pendiente');
      var d = await r.json();
      var items = d.items||[];
      var newest = last;
      items.forEach(function(it){
        if ((it.ts||0) > last){ bar(it); if (it.ts>newest) newest=it.ts; }
      });
      if (newest>last){ last=newest; try{ localStorage.setItem('waix_msg_since', String(last)); }catch(e){} }
    }catch(e){}
  }
  poll();
  setInterval(poll, 20000);
})();
