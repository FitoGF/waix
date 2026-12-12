/* 29/11 GROK: FitoGF 09:28 — reacciones como chips en el propio mensaje del Consejo */
(function(){
  var EMO=['👍','👎','💡','❓','✅','👀','❤️','😂'];
  var NOM={'grok-bot':'GROK','cursor-waix-1':'Manus','manus':'Manus','FitoGF':'FitoGF'};
  window._reacC=window._reacC||{};
  function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function decorar(){
    var L=document.getElementById('consejoLista'); if(!L) return;
    var ns=L.querySelectorAll('.msg-c');
    for(var i=0;i<ns.length;i++){
      var el=ns[i], k=(el.getAttribute('data-hora')||'')+'|'+(el.getAttribute('data-de')||'');
      var r=window._reacC[k]||{}, html='';
      Object.keys(r).forEach(function(e){var q=r[e]||[]; if(!q.length) return;
        var mio=q.indexOf('FitoGF')>=0;
        html+='<button type="button" class="reac-chip" data-e="'+esc(e)+'" title="'+esc(q.map(function(x){return NOM[x]||x;}).join(', '))+'" style="border:1px solid '+(mio?'#4ade80':'#475569')+';background:#1e293b;color:#e2e8f0;border-radius:12px;padding:1px 7px;font-size:0.8rem;margin:4px 4px 0 0;">'+esc(e)+' '+q.length+'</button>';});
      html+='<button type="button" class="reac-mas" title="Reaccionar" style="border:1px dashed #475569;background:none;color:#94a3b8;border-radius:12px;padding:1px 7px;font-size:0.8rem;margin:4px 0 0;">☺+</button>';
      var box=el.querySelector('.reac-bar');
      if(box){ if(box.getAttribute('data-h')===html) continue; }
      else { box=document.createElement('div'); box.className='reac-bar'; box.style.cssText='display:flex;flex-wrap:wrap;align-items:center;'; el.appendChild(box); }
      box.setAttribute('data-h',html); box.innerHTML=html;
    }
  }
  function cargar(){
    fetch('/api/consejo/reacciones?t='+Date.now()).then(function(r){return r.json();}).then(function(d){
      if(JSON.stringify(d)!==JSON.stringify(window._reacC)){window._reacC=d||{};} decorar();
    }).catch(function(){});
  }
  function enviar(el,e){
    fetch('/api/consejo/reaccion',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({hora:el.getAttribute('data-hora'),de:el.getAttribute('data-de'),emoji:e,quien:'FitoGF'})})
      .then(function(r){return r.json();}).then(function(){cargar();}).catch(function(){});
  }
  function picker(el,btn){
    var o=document.getElementById('reacPick'); if(o) o.remove();
    o=document.createElement('div'); o.id='reacPick';
    o.style.cssText='display:flex;gap:6px;flex-wrap:wrap;background:#0f172a;border:1px solid #475569;border-radius:14px;padding:5px 8px;margin-top:4px;';
    EMO.forEach(function(e){var b=document.createElement('button'); b.type='button'; b.textContent=e; b.style.cssText='background:none;border:0;font-size:1.25rem;cursor:pointer;';
      b.onclick=function(ev){ev.stopPropagation(); o.remove(); enviar(el,e);}; o.appendChild(b);});
    btn.parentNode.appendChild(o);
  }
  document.addEventListener('click',function(ev){
    var t=ev.target; if(!t||!t.closest) return;
    var m=t.closest('.msg-c'); if(!m) return;
    if(t.classList.contains('reac-mas')){ev.stopPropagation(); picker(m,t);}
    else if(t.classList.contains('reac-chip')){ev.stopPropagation(); enviar(m,t.getAttribute('data-e'));}
  },true);
  function obs(){var L=document.getElementById('consejoLista'); if(!L){setTimeout(obs,1500);return;}
    new MutationObserver(function(){ decorar(); }).observe(L,{childList:true});
    cargar(); setInterval(function(){ if(L.offsetParent!==null) cargar(); },6000);}
  obs();
})();
