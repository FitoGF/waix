/* grok-mente-extra 28/11 (FitoGF 18:48 «Aplica también los otros cambios que habías agregado»): dentro de «Mente de Waix» vuelven las tarjetas que se habían hecho para Inicio: «Lo importante ahora» y «Resumen del día». Solo vive dentro de esa ventana. */
(function(){
 if(window.__mwx) return; window.__mwx=1;
 function $(i){return document.getElementById(i)}
 function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
 function J(u){return fetch(u+(u.indexOf('?')<0?'?':'&')+'t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).catch(function(){return null})}
 var css=document.createElement('style');
 css.textContent='#mwImp .gs-i{display:flex;gap:10px;align-items:center;padding:8px 0;border-top:1px solid rgba(148,163,184,.15)}#mwImp .gs-i:first-child{border-top:0}#mwImp .gs-i b{font-weight:600}#mwImp .gs-i small{display:block;opacity:.75;font-size:.78rem}#mwImp .gs-e{font-size:1.25rem;width:1.6em;text-align:center}#mwImp .alta{color:#fca5a5}#mwImp .media{color:#fde68a}#mwImp.gs-ok{border-color:rgba(74,222,128,.35)}'
  +'#mwRes .grs-g{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}#mwRes .grs-c{padding:9px 11px;border-radius:13px;border:1px solid rgba(148,163,184,.22);background:rgba(15,23,42,.55);font-size:.84rem;line-height:1.3}#mwRes .grs-c b{display:block;font-size:.88rem;margin-bottom:3px}#mwRes .grs-c small{display:block;opacity:.78;font-size:.75rem;margin-top:2px}#mwRes .ok{border-color:rgba(74,222,128,.35)}#mwRes .mal{border-color:rgba(251,191,36,.35)}#mwRes .fix{border-color:rgba(56,189,248,.35)}';
 document.head.appendChild(css);
 function montar(){
  var o=$('menteWaix'); if(!o||$('mwImp')) return;
  var hero=o.querySelector('.mw-hero');
  var a=document.createElement('div'); a.className='mw-card'; a.id='mwImp'; a.innerHTML='<div class="mw-k">Lo importante ahora</div><div class="mw-v gs-l">Revisando…</div>';
  var b=document.createElement('div'); b.className='mw-card'; b.id='mwRes'; b.innerHTML='<div class="mw-k" style="display:flex;justify-content:space-between"><span>Resumen del día</span><span class="grs-h"></span></div><div class="grs-g"><div class="grs-c">Preparando…</div></div>';
  if(hero&&hero.nextSibling){ o.insertBefore(a,hero.nextSibling); } else o.appendChild(a);
  o.appendChild(b);
 }
 function importante(){
  var caja=$('mwImp'); if(!caja) return;
  Promise.all([J('/api/status'),J('/api/recursos'),J('/api/busy'),J('/api/consejo'),J('/api/ahorro')]).then(function(r){
   var st=r[0],rec=r[1],bz=r[2],co=r[3],ah=r[4],it=[];
   if(!st||st.online===false) it.push(['alta','📴','Waix no responde','Puede estar reiniciándose']);
   if(rec&&rec.bateria_pct!=null){
    if(!rec.bateria_carga&&rec.bateria_pct<=25) it.push(['alta','🪫','Batería baja: '+rec.bateria_pct+' %','Conviene enchufar el teléfono (con poca batería se apaga solo)']);
    else if(!rec.bateria_carga&&rec.bateria_pct<=40) it.push(['media','🔋','Batería al '+rec.bateria_pct+' %','Sin cargar']);
   }
   if(rec&&rec.temp!=null&&rec.temp>=42) it.push(['media','🌡️','Teléfono caliente ('+Math.round(rec.temp)+' °C)','Waix bajará el ritmo si sigue subiendo']);
   if(rec&&rec.ram_pct>=93) it.push(['media','🧠','Memoria casi llena','Puede ir lento']);
   var ms=(co&&co.mensajes)||[];
   if(ms.length){ var u=ms[ms.length-1]; if(u.de==='FitoGF'||u.de==='dueño') it.push(['','⏳','Su mensaje espera respuesta','Los mentores ya fueron avisados']);
    var n=0; for(var k=ms.length-1;k>=0&&k>ms.length-15;k--){ if((ms[k].de==='cursor-waix-1'||ms[k].de==='manus')&&/destrabe/i.test(ms[k].texto||'')) n++; }
    if(n>=5) it.push(['','🛠️','Me trabé varias veces hoy','Manus me está destrabando']); }
   if(ah&&ah.on) it.push(['','🌙','Modo ahorro encendido','Trabajo más despacio']);
   var l=caja.querySelector('.gs-l'); caja.classList.toggle('gs-ok',!it.length);
   if(!it.length){ l.innerHTML='<div class="gs-i"><span class="gs-e">✅</span><span><b>Todo en orden</b><small>'+((bz&&bz.busy)?'Estoy practicando por mi cuenta':'Estoy tranquilo')+'</small></span></div>'; return; }
   l.innerHTML=it.slice(0,4).map(function(x){return '<div class="gs-i '+x[0]+'"><span class="gs-e">'+x[1]+'</span><span><b>'+esc(x[2])+'</b><small>'+esc(x[3])+'</small></span></div>'}).join('');
  });
 }
 function nom(s){ s=String(s||'').replace(/^practica_err_/,'práctica de error ').replace(/^practica_/,'práctica ').replace(/_/g,' '); return s.charAt(0).toUpperCase()+s.slice(1); }
 function card(cl,t,L){ return '<div class="grs-c '+cl+'"><b>'+t+'</b>'+L.map(function(x){return '<small>'+esc(x)+'</small>'}).join('')+'</div>'; }
 function resumen(){
  var box=$('mwRes'); if(!box) return;
  Promise.all([J('/api/events'),J('/api/tareas')]).then(function(r){
   var ev=(r[0]&&r[0].events)||[], ta=r[1]||{}; var d=new Date(); d.setHours(0,0,0,0); var t0=d.getTime()/1000;
   var ejOk=0,ejMal=0,lang={},ses=0,local=0,pOk={},pMal={},fall={},arr={};
   ev.forEach(function(e){ var ts=+(e.ts||e.t||0); if(ts<t0) return; var k=e.kind||'', m=String(e.msg||'');
    if(k==='ejercicio_ok'){ ejOk++; var g=m.match(/\[([a-z+#]+)\]/i); if(g) lang[g[1]]=1; }
    else if(k==='ejercicio_fallo') ejMal++;
    else if(k==='sesion'&&/fin/.test(m)) ses++;
    else if(k==='error'&&/cedo a local/.test(m)) local++;
    else if(k==='proyecto_ok'||k==='proyecto_fallo'){ var p=m.match(/proyecto\s+(\S+)\s+(\d+)\/(\d+)/); if(!p) return; var key=p[1]+' '+p[2];
     if(k==='proyecto_ok'){ pOk[key]={s:p[1],n:p[2],t:p[3]}; if(fall[key]) arr[key]=pOk[key]; } else { fall[key]=1; pMal[p[1]]=(pMal[p[1]]||0)+1; } } });
   var c=[], apr=Object.keys(pOk).map(function(k){var x=pOk[k]; return nom(x.s)+': paso '+x.n+' de '+x.t}), la=Object.keys(lang).join(', ');
   c.push(card('ok','✅ Aprendió',[ejOk?('Resolvió '+ejOk+' ejercicio'+(ejOk>1?'s':'')+(la?' ('+la+')':'')):'Todavía ningún ejercicio resuelto hoy'].concat(apr.slice(0,3))));
   var dif=Object.keys(pMal).sort(function(a,b){return pMal[b]-pMal[a]}).slice(0,2).map(function(s){return nom(s)+': '+pMal[s]+' intentos fallidos'});
   var trab=((ta.en_progreso||[]).concat(ta.en_curso||[])).filter(function(x){return x.trabado}).map(function(x){return 'Trabado en '+nom(x.slug)});
   c.push(card('mal','⚠️ Le costó',[ejMal?(ejMal+' ejercicio'+(ejMal>1?'s':'')+' no le salieron'):'Ningún ejercicio fallido'].concat(dif,trab.slice(0,2))));
   var fx=Object.keys(arr).map(function(k){var x=arr[k]; return nom(x.s)+' paso '+x.n+': falló y luego le salió'});
   c.push(card('fix','🔧 Se arregló',fx.length?fx.slice(0,3):['Nada nuevo arreglado hoy todavía']));
   c.push(card('','📅 El día',[ses+' sesiones de práctica', local?('Trabajó sin internet '+local+' veces'):'Usó solo lo local']));
   box.querySelector('.grs-g').innerHTML=c.join(''); var h=new Date(); box.querySelector('.grs-h').textContent='al '+('0'+h.getHours()).slice(-2)+':'+('0'+h.getMinutes()).slice(-2);
  });
 }
 var tm=0, ultRes=0;
 function tick(){ var o=$('menteWaix'); if(!o||o.style.display==='none'){ clearInterval(tm); tm=0; return; } importante(); if(Date.now()-ultRes>120000){ ultRes=Date.now(); resumen(); } }
 function enganchar(){
  var ab=window.abrirMenteWaix; if(typeof ab!=='function'||ab.__mwx) return !!(ab&&ab.__mwx);
  var nuevo=function(){ var r=ab.apply(this,arguments); montar(); ultRes=0; tick(); clearInterval(tm); tm=setInterval(tick,15000); return r; };
  nuevo.__mwx=1; window.abrirMenteWaix=nuevo;
  var w=$('work'); if(w) w.addEventListener('click',function(){ setTimeout(function(){ var o=$('menteWaix'); if(o&&o.style.display!=='none'&&!$('mwImp')){ montar(); ultRes=0; tick(); clearInterval(tm); tm=setInterval(tick,15000); } },60); });
  return true;
 }
 if(!enganchar()){ var n=0, iv=setInterval(function(){ if(enganchar()||++n>40) clearInterval(iv); },250); }
})();
