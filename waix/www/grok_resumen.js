/* grok-resumen 28/11 (FitoGF 13:12 «Sí, hazlo»): idea 5, «Resumen del día» en tarjetas en Inicio.
   Qué aprendió Waix, qué le costó y qué se arregló hoy, en palabras simples. Sin internet ni modelo: lee /api/events y /api/tareas. */
(function(){
  if(window.__grs) return; window.__grs=true;
  function $(id){return document.getElementById(id);}
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function J(u){return fetch(u+(u.indexOf('?')<0?'?':'&')+'t='+Date.now()).then(function(r){return r.json();}).catch(function(){return null;});}
  var iv=$('inicio-view'); if(!iv) return;
  var css=document.createElement('style');
  css.textContent='#grsBox{margin:0 4px 12px}#grsBox .grs-t{font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;opacity:.75;margin:0 2px 6px;display:flex;justify-content:space-between}'
   +'#grsBox .grs-g{display:grid;grid-template-columns:1fr 1fr;gap:8px}'
   +'#grsBox .grs-c{padding:10px 12px;border-radius:14px;border:1px solid var(--border,#334);background:rgba(15,23,42,.55);font-size:.85rem;line-height:1.3}'
   +'#grsBox .grs-c b{display:block;font-size:.9rem;margin-bottom:3px}#grsBox .grs-c small{display:block;opacity:.78;font-size:.76rem;margin-top:2px}'
   +'#grsBox .ok{border-color:rgba(74,222,128,.35)}#grsBox .mal{border-color:rgba(251,191,36,.35)}#grsBox .fix{border-color:rgba(56,189,248,.35)}';
  document.head.appendChild(css);
  var box=document.createElement('div'); box.id='grsBox';
  box.innerHTML='<div class="grs-t"><span>Resumen del día</span><span class="grs-h"></span></div><div class="grs-g"><div class="grs-c">Preparando…</div></div>';
  var imp=$('gsImp'), grid=iv.querySelector('.hi-grid');
  if(imp && imp.parentNode===iv) iv.insertBefore(box, imp.nextSibling); else iv.insertBefore(box, grid||null);
  function nom(s){ s=String(s||'').replace(/^practica_err_/,'práctica de error ').replace(/^practica_/,'práctica ').replace(/_/g,' '); return s.charAt(0).toUpperCase()+s.slice(1); }
  function card(cl,tit,lineas){ return '<div class="grs-c '+cl+'"><b>'+tit+'</b>'+lineas.map(function(l){return '<small>'+esc(l)+'</small>';}).join('')+'</div>'; }
  function armar(){
    Promise.all([J('/api/events'),J('/api/tareas')]).then(function(r){
      var ev=(r[0]&&r[0].events)||[], ta=r[1]||{};
      var d=new Date(); d.setHours(0,0,0,0); var t0=d.getTime()/1000;
      var ejOk=0, ejMal=0, lang={}, ses=0, local=0, pOk={}, pMal={}, fallado={}, arreglo={};
      ev.forEach(function(e){
        var ts=+(e.ts||e.t||0); if(ts<t0) return; var k=e.kind||'', m=String(e.msg||'');
        if(k==='ejercicio_ok'){ ejOk++; var g=m.match(/\[([a-z+#]+)\]/i); if(g) lang[g[1]]=1; }
        else if(k==='ejercicio_fallo') ejMal++;
        else if(k==='sesion' && /fin/.test(m)) ses++;
        else if(k==='error' && /cedo a local/.test(m)) local++;
        else if(k==='proyecto_ok'||k==='proyecto_fallo'){
          var p=m.match(/proyecto\s+(\S+)\s+(\d+)\/(\d+)/); if(!p) return; var key=p[1]+' '+p[2];
          if(k==='proyecto_ok'){ pOk[key]={s:p[1],n:p[2],t:p[3]}; if(fallado[key]) arreglo[key]=pOk[key]; }
          else { fallado[key]=1; pMal[p[1]]=(pMal[p[1]]||0)+1; }
        }
      });
      var c=[];
      var apr=[]; Object.keys(pOk).forEach(function(k){ var x=pOk[k]; apr.push(nom(x.s)+': paso '+x.n+' de '+x.t); });
      var la=Object.keys(lang).join(', ');
      c.push(card('ok','✅ Aprendió', [ejOk?('Resolvió '+ejOk+' ejercicio'+(ejOk>1?'s':'')+(la?' ('+la+')':'')):'Todavía ningún ejercicio resuelto hoy'].concat(apr.slice(0,3))));
      var dif=Object.keys(pMal).sort(function(a,b){return pMal[b]-pMal[a];}).slice(0,2).map(function(s){return nom(s)+': '+pMal[s]+' intentos fallidos';});
      var trab=((ta.en_progreso||[]).concat(ta.en_curso||[])).filter(function(x){return x.trabado;}).map(function(x){return 'Trabado en '+nom(x.slug);});
      c.push(card('mal','⚠️ Le costó', [ejMal?(ejMal+' ejercicio'+(ejMal>1?'s':'')+' no le salieron'):'Ningún ejercicio fallido'].concat(dif, trab.slice(0,2))));
      var fx=Object.keys(arreglo).map(function(k){var x=arreglo[k]; return nom(x.s)+' paso '+x.n+': falló y luego le salió';});
      c.push(card('fix','🔧 Se arregló', fx.length?fx.slice(0,3):['Nada nuevo arreglado hoy todavía']));
      c.push(card('','📅 El día', [ses+' sesiones de práctica', local?('Trabajó sin internet '+local+' veces (bien: así ahorra)'):'Usó solo lo local']));
      box.querySelector('.grs-g').innerHTML=c.join('');
      var h=new Date(); box.querySelector('.grs-h').textContent='al '+('0'+h.getHours()).slice(-2)+':'+('0'+h.getMinutes()).slice(-2);
    }).catch(function(){ box.querySelector('.grs-g').innerHTML=card('','Resumen del día',['No pude leerlo ahora; se reintenta solo.']); });
  }
  setTimeout(armar, 3000);
  setInterval(function(){ if(iv.offsetParent!==null) armar(); }, 600000);
})();
