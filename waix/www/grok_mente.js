/* grok-mente 28/11 (FitoGF 18:34): la barra de trabajo habla en palabras simples y, al tocarla, abre «Mente de Waix» (el tablero que antes se llamó Inicio). */
(function(){
 if(window._menteWaix) return; window._menteWaix=1;
 function $(i){return document.getElementById(i)}
 function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
 function simple(t){
  t=String(t||'').replace(/^⚙️\s*/,'').replace(/\s+/g,' ').trim();
  t=t.replace(/^\d{1,2}:\d{2}(:\d{2})?\s*/,'');
  if(!t || /^trabajando/i.test(t)) return 'Estoy trabajando';
  var m;
  if(/ImportError/.test(t) && (m=t.match(/from\s+\w+\s+import\s+(\w+)/))) return 'Probé mi código: busco la parte «'+m[1]+'» y todavía no la encuentro. Lo estoy arreglando.';
  if((m=t.match(/cannot import name \\?['"]?(\w+)/i))) return 'Probé mi código: busco la parte «'+m[1]+'» y todavía no la encuentro. Lo estoy arreglando.';
  if(/ImportError|ModuleNotFoundError|No module named/i.test(t)) return 'Probé mi código y me falta una pieza. Lo estoy arreglando.';
  if(/SyntaxError|IndentationError/i.test(t)) return 'Escribí algo mal en mi código. Lo estoy corrigiendo.';
  if((m=t.match(/NameError: name \\?['"]?(\w+)/i))) return 'Usé «'+m[1]+'» antes de crearlo. Lo estoy corrigiendo.';
  if(/TypeError|AttributeError|KeyError|IndexError|ValueError|ZeroDivision/i.test(t)) return 'Probé mi código y algo no encajó. Estoy buscando por qué.';
  if(/Traceback|Exception|ok=False|File\s*["']/i.test(t) || (/error=/.test(t) && !/error=(''|"")/.test(t))) return 'Tuve un tropiezo al probar mi código. Lo estoy revisando.';
  if(/salida=/.test(t)) return 'Probé mi código y funcionó.';
  if(/check fall|esperado/i.test(t)) return 'La prueba no dio lo esperado. Lo intento de nuevo.';
  if((m=t.match(/paso\s+(\d+)\s*\/\s*(\d+)/i))) return 'Voy en el paso '+m[1]+' de '+m[2]+'.';
  if(/sin_calor|no arranc/i.test(t)) return 'Descanso un momento.';
  if(/sandbox|juez|pido c[oó]digo|plano_final|a_mano|bloques|python|ejecut/i.test(t)) return 'Estoy escribiendo y probando mi código.';
  if(/pens|llama|modelo/i.test(t)) return 'Estoy pensando.';
  if(/[{}=_\/\\|<>\[\]]/.test(t) || t.length>60) return 'Estoy trabajando en mi ejercicio.';
  return t;
 }
 window.waixMenteSimple=simple;
 var raw='';
 var css=document.createElement('style');
 css.textContent='#work{cursor:pointer}#work.on #workLabel::after{content:"  · toque para ver mi mente";opacity:.65;font-size:.78em}'
  +'#menteWaix{position:fixed;inset:0;z-index:9500;display:none;flex-direction:column;background:radial-gradient(900px 420px at 50% -10%,rgba(139,92,246,.22),transparent),#0b1020;color:#f1f5f9;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:0 14px calc(18px + env(safe-area-inset-bottom,0px))}'
  +'#menteWaix .mw-top{position:sticky;top:0;display:flex;align-items:center;justify-content:space-between;padding:12px 2px;background:rgba(11,16,32,.92);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);z-index:1}'
  +'#menteWaix .mw-top b{font-size:1.05rem;letter-spacing:.03em}#menteWaix .mw-x{border:0;background:rgba(148,163,184,.18);color:inherit;border-radius:12px;padding:6px 12px;font-size:1rem}'
  +'#menteWaix .mw-hero{display:flex;flex-direction:column;align-items:center;gap:6px;padding:6px 0 14px}'
  +'#menteWaix .mw-core{position:relative;width:150px;height:170px;border-radius:24px;background:radial-gradient(circle at 50% 60%,rgba(103,232,249,.18),rgba(139,92,246,.10) 55%,transparent 72%);box-shadow:0 0 28px rgba(34,211,238,.25);animation:mwPulse 2.8s ease-in-out infinite;overflow:hidden}#menteWaix .mw-core iframe{position:absolute;inset:0;width:100%;height:100%;border:0;background:transparent;pointer-events:none}'
  +'#menteWaix .mw-core.thinking{animation-duration:1.1s}'
  +'@keyframes mwPulse{0%,100%{box-shadow:0 0 18px rgba(34,211,238,.22)}50%{box-shadow:0 0 38px rgba(139,92,246,.5)}}'
  +'#menteWaix .mw-lab{font-size:.85rem;opacity:.75}'
  +'#menteWaix .mw-card{background:rgba(18,22,40,.75);border:1px solid rgba(148,163,184,.22);border-radius:16px;padding:13px 14px;margin-bottom:10px}'
  +'#menteWaix .mw-k{font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;opacity:.7;font-weight:600}'
  +'#menteWaix .mw-v{margin-top:6px;font-size:.98rem;line-height:1.4}#menteWaix .mw-s{margin-top:4px;font-size:.8rem;opacity:.72;line-height:1.3}'
  +'#menteWaix .mw-bar{margin-top:8px;height:7px;background:rgba(148,163,184,.18);border-radius:4px;overflow:hidden}#menteWaix .mw-bar>i{display:block;height:100%;width:0;border-radius:4px;background:linear-gradient(90deg,#22d3ee,#8b5cf6);transition:width .35s}'
  +'#menteWaix details{margin-top:8px;font-size:.78rem;opacity:.8}#menteWaix pre{white-space:pre-wrap;word-break:break-word;max-height:30vh;overflow:auto;background:rgba(0,0,0,.3);padding:8px;border-radius:10px;margin:6px 0 0}'
  +'@media (prefers-reduced-motion:reduce){#menteWaix .mw-core{animation:none}}';
 document.head.appendChild(css);
 var HTML='<div class="mw-top"><b>🧠 Mente de Waix</b><button class="mw-x" id="mwCerrar" type="button">✕</button></div>'
  +'<div class="mw-hero"><div class="mw-core" id="mwCore"></div><div class="mw-lab" id="mwLab">en calma</div></div>'
  +'<div class="mw-card"><div class="mw-k">Qué está haciendo</div><div class="mw-v" id="mwAhora">Cargando…</div><div class="mw-s" id="mwPaso"></div><details><summary>Ver lo técnico</summary><pre id="mwRaw">—</pre></details></div>'
  +'<div class="mw-card"><div class="mw-k">Progreso</div><div class="mw-v" id="mwProg">—</div><div class="mw-bar"><i id="mwProgBar"></i></div></div>'
  +'<div class="mw-card"><div class="mw-k">Su cerebro</div><div class="mw-v" id="mwModelo">—</div><div class="mw-s" id="mwRec"></div></div>'
  +'<div class="mw-card"><div class="mw-k">Cupo de los mentores</div><div class="mw-v" id="mwCupo">—</div><div class="mw-bar"><i id="mwCupoBar"></i></div></div>';
 var tm=0;
 function J(u){return fetch(u,{cache:'no-store'}).then(function(r){return r.json()})}
 function set(id,t){var e=$(id); if(e) e.textContent=t}
 function refrescar(){
  J('/api/busy').then(function(j){
   var busy=!!(j&&j.busy), c=$('mwCore');
   if(c) c.classList.toggle('thinking',busy); set('mwLab',busy?'pensando…':'en calma');
   var d=(j&&(j.detail||j.fuente))||raw||'';
   set('mwAhora',busy?simple(d):'En reposo, listo para usted.');
   set('mwRaw',(d||'—')+((j&&j.lines&&j.lines.length)?('\n\n'+j.lines.slice(-8).join('\n')):''));
   var L=(j&&j.lines)||[];
   for(var i=L.length-1;i>=0;i--){var sm=String(L[i]).match(/Proyecto\s+([\w_]+).*paso\s+(\d+)\s*\/\s*(\d+)/i); if(sm){ set('mwPaso','Proyecto '+sm[1].replace(/_/g,' ')+' · paso '+sm[2]+' de '+sm[3]); break; }}
  }).catch(function(){ set('mwAhora','No pude leer qué está haciendo.'); });
  J('/api/tareas').then(function(j){
   var cur=(j&&j.en_curso&&j.en_curso[0])||(j&&j.en_progreso&&j.en_progreso[0])||null, b=$('mwProgBar');
   if(cur&&cur.pasos_total){ var h=cur.pasos_hechos!=null?cur.pasos_hechos:Math.max(0,(cur.paso||1)-1); var p=Math.max(0,Math.min(100,Math.round(100*h/cur.pasos_total)));
    set('mwProg',String(cur.slug||'proyecto').replace(/_/g,' ')+': '+h+' de '+cur.pasos_total+' pasos ('+p+'%)'+(cur.trabado?' · trabado':'')); if(b) b.style.width=p+'%';
    if(!$('mwPaso').textContent) set('mwPaso','Paso '+(cur.paso||'?')+' de '+cur.pasos_total);
   } else { set('mwProg','Sin proyecto en curso'); if(b) b.style.width='0%'; }
  }).catch(function(){ set('mwProg','Progreso no disponible'); });
  J('/api/status').then(function(j){ var m=String((j&&j.model)||'');
   set('mwModelo', m?(/^nube:/i.test(m)?'En la nube · '+m.replace(/^nube:\s*/i,'').split('/').pop():'En el teléfono · '+m.replace(/^local:\s*/i,'')):((j&&j.online)?'En línea':'Sin conexión'));
  }).catch(function(){ set('mwModelo','No responde'); });
  J('/api/recursos').then(function(j){ if(j&&(j.ram_pct!=null||j.cpu_pct!=null)) set('mwRec',(j.ram_pct!=null?'Memoria '+j.ram_pct+'%':'')+(j.cpu_pct!=null?' · Procesador '+j.cpu_pct+'%':'')+(j.temp?' · '+Math.round(j.temp)+' °C':'')); }).catch(function(){});
  J('/api/uso_mentores?t='+Date.now()).catch(function(){return J('/uso_mentores.json?t='+Date.now());}).then(function(d){ var u=null; try{u=_cupoPremiumUnificado(d)}catch(e){u=(d&&(d.premium||d.grok_bot))||null}
   var b=$('mwCupoBar'); if(u&&typeof _cupoDatoVencido==='function'&&_cupoDatoVencido(u,d)){ set('mwCupo','renovado, dato pendiente'); if(b) b.style.width='0%'; } else if(u&&u.pct_usado!=null){ var p=Number(u.pct_usado)||0; var r=String(u.reinicio_texto||'').replace(/\(pedido[^)]*\)/ig,'').trim(); set('mwCupo',p.toFixed(1)+'% usado'+(r?' · se renueva '+r:'')); if(b) b.style.width=Math.min(100,p)+'%'; } else set('mwCupo','Sin dato');
  }).catch(function(){ set('mwCupo','Sin dato'); });
 }
 function cerrar(){ var o=$('menteWaix'); if(o) o.style.display='none'; clearInterval(tm); tm=0; var f=$('mwAvatarFr'); if(f) f.src='about:blank'; }
 function abrir(){
  var o=$('menteWaix');
  if(!o){ o=document.createElement('div'); o.id='menteWaix'; o.innerHTML=HTML; document.body.appendChild(o); $('mwCerrar').onclick=cerrar; }
  set('mwPaso',''); o.style.display='flex'; var c=$('mwCore'); if(c&&!$('mwAvatarFr')){ c.innerHTML='<iframe id="mwAvatarFr" title="Avatar de Waix" allowtransparency="true"></iframe>'; c.onclick=function(){ try{ $('mwAvatarFr').contentWindow.avatarSaludar(); }catch(e){} }; } var f=$('mwAvatarFr'); if(f&&(!f.src||/about:blank/.test(f.src))) f.src='/work/avatar_3d/index.html'; refrescar(); clearInterval(tm); tm=setInterval(refrescar,5000);
 }
 window.abrirMenteWaix=abrir; window.cerrarMenteWaix=cerrar;
 function init(){
  var wl=$('workLabel'), w=$('work'); if(!wl||!w) return;
  function fix(){ var tx=wl.textContent||''; if(wl.dataset.simple===tx) return;
   if(/^⚙️/.test(tx)){ raw=tx.replace(/^⚙️\s*/,''); var s='⚙️ '+simple(tx); wl.dataset.simple=s; wl.title=tx; wl.textContent=s; } else wl.dataset.simple=tx; }
  new MutationObserver(fix).observe(wl,{childList:true,characterData:true,subtree:true}); fix();
  w.addEventListener('click',function(e){ if(window._dmActivo||document.body.classList.contains('dm-on')) return; abrir(); });
 }
 if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();
