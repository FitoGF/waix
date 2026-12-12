
let liveMediaRecorder = null;
let liveAudioChunks = [];
let isLiveRecording = false;
let liveCamStream = null;
let liveMicStream = null;
let _liveVisionTimer=null;
let _liveVisionBusy=false;
let _liveVisionOn=false;
let _liveDet=null;
let _liveDetReady=false;
let _liveDetLoop=0;
let _liveDetRaf=0;
const _COCO_ES={
person:"persona",bicycle:"bicicleta",car:"auto",motorcycle:"moto",airplane:"avión",bus:"colectivo",train:"tren",truck:"camión",boat:"barco",
"traffic light":"semáforo","fire hydrant":"hidrante","stop sign":"pare","parking meter":"parquímetro",bench:"banco",bird:"pájaro",cat:"gato",dog:"perro",horse:"caballo",sheep:"oveja",cow:"vaca",elephant:"elefante",bear:"oso",zebra:"cebra",giraffe:"jirafa",
backpack:"mochila",umbrella:"paraguas",handbag:"bolso",tie:"corbata",suitcase:"valija",frisbee:"frisbee",skis:"esquíes",snowboard:"snowboard","sports ball":"pelota",kite:"cometa","baseball bat":"bate","baseball glove":"guante",skateboard:"skate",surfboard:"tabla","tennis racket":"raqueta",
bottle:"botella","wine glass":"copa",cup:"vaso",fork:"tenedor",knife:"cuchillo",spoon:"cuchara",bowl:"bowl",banana:"banana",apple:"manzana",sandwich:"sándwich",orange:"naranja",broccoli:"brócoli",carrot:"zanahoria","hot dog":"pancho",pizza:"pizza",donut:"dona",cake:"torta",
chair:"silla",couch:"sofá","potted plant":"maceta",bed:"cama","dining table":"mesa",toilet:"inodoro",tv:"tele",laptop:"notebook",mouse:"mouse",remote:"control",keyboard:"teclado","cell phone":"celular",microwave:"microondas",oven:"horno",toaster:"tostadora",sink:"pileta",refrigerator:"heladera",
book:"libro",clock:"reloj",vase:"jarrón",scissors:"tijera","teddy bear":"oso de peluche",hairdrier:"secador",toothbrush:"cepillo"
};
function _cocoEs(name){
  var n=(name||"").toLowerCase().replace(/_/g," ").trim();
  if(((localStorage.getItem("waix_lang")||"es-MX").split("-")[0])==="en") return name||"?";
  return _COCO_ES[n] || name || "?";
}
function _liveChromeClean(on){
  var m=document.getElementById('liveModal');
  if(m) m.classList.toggle('live-clean', !!on);
  if(!on){
    var box=document.getElementById('liveMentorBox');
    if(box){ box.style.display=''; }
  }
}
function toggleLiveMentoresPanel(){
  var box=document.getElementById('liveMentorBox');
  if(!box) return;
  var show = box.style.display==='none' || getComputedStyle(box).display==='none';
  box.style.display = show ? 'block' : 'none';
  if(show) box.style.cssText = (box.getAttribute('data-base')||box.style.cssText);
}
function _liveHudShow(on){
  var hud=document.getElementById('liveHud');
  if(hud) hud.style.display=on?'block':'none';
  var st=document.getElementById('liveHudStatus');
  if(st && !on) st.textContent='VISIÓN RV · apagada';
  if(!on){
    try{
      var c=document.getElementById('liveDetectCanvas');
      if(c){ var ctx=c.getContext('2d'); ctx.clearRect(0,0,c.width,c.height); }
    }catch(e){}
  }
}
function _liveHudSetStatus(t){
  var st=document.getElementById('liveHudStatus');
  if(st) st.textContent=t;
  var sc=document.getElementById('liveHudScan');
  if(sc) sc.style.opacity = (t && /SCAN|LOCAL/.test(t)) ? '1' : '0.2';
}
function _liveHudSetLabels(labels){
  var box=document.getElementById('liveHudLabels'); if(!box) return;
  box.innerHTML='';
  (labels||[]).slice(0,10).forEach(function(lb,i){
    var row=document.createElement('div');
    row.style.cssText='margin:0 0 4px;padding:3px 6px;background:rgba(2,6,23,.55);border-left:2px solid rgba(56,189,248,.75);';
    row.textContent=(i+1).toString().padStart(2,'0')+'  '+lb;
    box.appendChild(row);
  });
}
function _liveFitCanvas(){
  var v=document.getElementById('liveCamVideo');
  var c=document.getElementById('liveDetectCanvas');
  if(!v||!c) return;
  var w=v.clientWidth||v.videoWidth||1;
  var h=v.clientHeight||v.videoHeight||1;
  if(c.width!==w || c.height!==h){ c.width=w; c.height=h; }
}
function _liveDrawDetections(dets){
  var c=document.getElementById('liveDetectCanvas');
  var v=document.getElementById('liveCamVideo');
  if(!c||!v) return;
  _liveFitCanvas();
  var ctx=c.getContext('2d');
  ctx.clearRect(0,0,c.width,c.height);
  var labels=[];
  (dets||[]).forEach(function(d){
    var cat=(d.categories&&d.categories[0])||{};
    var name=_cocoEs(cat.categoryName||cat.displayName||'');
    var score=Math.round((cat.score||0)*100);
    var box=d.boundingBox||{};
    // MediaPipe box is in video pixel space; canvas matches element CSS size — scale
    var sx=c.width/(v.videoWidth||c.width);
    var sy=c.height/(v.videoHeight||c.height);
    var x=(box.originX||0)*sx, y=(box.originY||0)*sy, w=(box.width||0)*sx, h=(box.height||0)*sy;
    ctx.strokeStyle='rgba(56,189,248,.95)';
    ctx.lineWidth=2;
    ctx.strokeRect(x,y,w,h);
    var tag=name+(score?(' '+score+'%'):'');
    ctx.font='600 12px ui-monospace,Menlo,monospace';
    var tw=ctx.measureText(tag).width+8;
    ctx.fillStyle='rgba(2,6,23,.75)';
    ctx.fillRect(x, Math.max(0,y-18), tw, 18);
    ctx.fillStyle='#7dd3fc';
    ctx.fillText(tag, x+4, Math.max(12,y-5));
    labels.push(name+(score?(' | '+score+'%'):''));
  });
  _liveHudSetLabels(labels);
}

async function _ensureLocalDetector(){
  if(_liveDetReady && _liveDet) return true;
  _liveHudSetStatus('VISIÓN RV · cargando motor local…');
  try{
    var mod=await import('/vision/vision_bundle.mjs');
    var FilesetResolver=mod.FilesetResolver;
    var ObjectDetector=mod.ObjectDetector;
    var vision=await FilesetResolver.forVisionTasks('/vision/wasm');
    _liveDet=await ObjectDetector.createFromOptions(vision, {
      baseOptions: { modelAssetPath: '/vision/efficientdet_lite0.tflite', delegate: 'CPU' },
      scoreThreshold: 0.5,
      maxResults: 8,
      runningMode: 'VIDEO'
    });
    _liveDetReady=true;
    return true;
  }catch(e){
    console && console.warn && console.warn('detector local', e);
    _liveHudSetStatus('VISIÓN RV · local falló · usando nube');
    _liveDetReady=false;
    _liveDet=null;
    return false;
  }
}

function _liveDetFrame(){
  if(!_liveVisionOn || !_liveDet) return;
  var v=document.getElementById('liveCamVideo');
  if(!v || !v.videoWidth || v.readyState<2){
    _liveDetRaf=requestAnimationFrame(_liveDetFrame);
    return;
  }
  try{
    var now=performance.now();
    if(now-_liveDetLoop>=140){
      _liveDetLoop=now;
      var res=_liveDet.detectForVideo(v, now);
      _liveDrawDetections(res && res.detections ? res.detections : []);
      _liveHudSetStatus('VISIÓN RV · LOCAL · '+(res && res.detections ? res.detections.length : 0)+' objetos');
    }
  }catch(e){
    _liveHudSetStatus('VISIÓN RV · error local');
  }
  _liveDetRaf=requestAnimationFrame(_liveDetFrame);
}

async function _liveVisionCloudTick(){
  // detalle fino opcional cada ~12s (español); no tapa el local
  if(!_liveVisionOn || _liveVisionBusy || !_liveDetReady) return;
  if(!liveCamStream) return;
  var v=document.getElementById('liveCamVideo');
  if(!v || !v.videoWidth) return;
  _liveVisionBusy=true;
  try{
    var maxW=640;
    var scale=Math.min(1, maxW/v.videoWidth);
    var c=document.createElement('canvas');
    c.width=Math.max(1, Math.round(v.videoWidth*scale));
    c.height=Math.max(1, Math.round(v.videoHeight*scale));
    c.getContext('2d').drawImage(v,0,0,c.width,c.height);
    var blob=await new Promise(function(res){ c.toBlob(res,'image/jpeg',0.55); });
    if(!blob) return;
    var r=await fetch('/api/live/vision?lang='+encodeURIComponent((localStorage.getItem('waix_lang')||'es-MX').split('-')[0]),{method:'POST',headers:{'Content-Type':'image/jpeg'},body:blob});
    var j=await r.json().catch(function(){return {};});
    if(j && j.ok && j.labels && j.labels.length){
      // fusionar como notas bajo el HUD status, sin tapar cajas locales
      var st=document.getElementById('liveHudStatus');
      if(st) st.textContent='VISIÓN RV · LOCAL+DETALLE · '+(j.labels[0]||'');
    }
  }catch(e){}
  finally{ _liveVisionBusy=false; }
}

async function startLiveVision(){
  _liveVisionOn=true;
  _liveChromeClean(true);
  _liveHudShow(true);
  _liveHudSetStatus('VISIÓN RV · ARMADO');
  var ok=await _ensureLocalDetector();
  if(ok){
    try{ if(_liveDetRaf) cancelAnimationFrame(_liveDetRaf); }catch(e){}
    _liveDetLoop=0;
    _liveDetRaf=requestAnimationFrame(_liveDetFrame);
  }
  try{ if(_liveVisionTimer) clearInterval(_liveVisionTimer); }catch(e){}
  // detalle nube menos frecuente (ahorra cupo); local es el tiempo real
  _liveVisionTimer=setInterval(_liveVisionCloudTick, 12000);
  if(!ok){
    // fallback: solo nube cada 4.5s
    clearInterval(_liveVisionTimer);
    _liveVisionTimer=setInterval(async function(){
      if(!_liveVisionOn || _liveVisionBusy) return;
      if(!liveCamStream){ _liveHudSetStatus('VISIÓN RV · encienda la cámara'); return; }
      var v=document.getElementById('liveCamVideo');
      if(!v||!v.videoWidth) return;
      _liveVisionBusy=true;
      _liveHudSetStatus('VISIÓN RV · SCAN…');
      try{
        var c=document.createElement('canvas');
        var scale=Math.min(1,720/v.videoWidth);
        c.width=Math.round(v.videoWidth*scale); c.height=Math.round(v.videoHeight*scale);
        c.getContext('2d').drawImage(v,0,0,c.width,c.height);
        var blob=await new Promise(function(res){ c.toBlob(res,'image/jpeg',0.62); });
        var r=await fetch('/api/live/vision?lang='+encodeURIComponent((localStorage.getItem('waix_lang')||'es-MX').split('-')[0]),{method:'POST',headers:{'Content-Type':'image/jpeg'},body:blob});
        var j=await r.json().catch(function(){return {};});
        if(j && j.ok){ _liveHudSetLabels(j.labels||[]); _liveHudSetStatus('VISIÓN RV · LOCK · '+(j.labels||[]).length+' etiquetas'); }
        else _liveHudSetStatus('VISIÓN RV · '+(j && j.error ? j.error : 'error').toString().slice(0,48));
      }catch(e){ _liveHudSetStatus('VISIÓN RV · error red'); }
      finally{ _liveVisionBusy=false; }
    }, 4500);
  }
}

function stopLiveVision(){
  _liveVisionOn=false;
  _liveChromeClean(false);
  try{ if(_liveVisionTimer) clearInterval(_liveVisionTimer); }catch(e){}
  _liveVisionTimer=null;
  _liveVisionBusy=false;
  try{ if(_liveDetRaf) cancelAnimationFrame(_liveDetRaf); }catch(e){}
  _liveDetRaf=0;
  _liveHudShow(false);
  try{ var box=document.getElementById('liveHudLabels'); if(box) box.innerHTML=''; }catch(e){}
  try{ var mb=document.getElementById('liveMentorBox'); if(mb) mb.style.display=''; }catch(e){}
}

function toggleLiveVision(){
  var ck=document.getElementById('visionMode');
  if(ck && ck.checked){
    if(!liveCamStream) toast('Encienda la cámara para Visión RV');
    startLiveVision();
  } else {
    stopLiveVision();
  }
}

let liveScreenStream=null;
let _liveScreenTimer=null;
let _liveScreenBusy=false;

function _liveScreenUI(on){
  var btn=document.getElementById('btnLiveScreen');
  var badge=document.getElementById('liveShareBadge');
  if(btn) btn.textContent=on?'🖥️ Dejar de compartir':'🖥️ Compartir pantalla';
  if(badge){
    if(on){ badge.style.display='inline-block'; badge.textContent='● Compartiendo pantalla'; }
    else if(!liveCamStream){ badge.style.display='none'; }
    else { badge.style.display='inline-block'; badge.textContent='● Compartiendo cámara'; }
  }
}

async function _pushLiveScreenFrame(){
  if(!liveScreenStream || _liveScreenBusy) return;
  var v=document.getElementById('liveCamVideo');
  if(!v || !v.videoWidth) return;
  _liveScreenBusy=true;
  try{
    var maxW=900;
    var scale=Math.min(1, maxW/v.videoWidth);
    var c=document.createElement('canvas');
    c.width=Math.max(1, Math.round(v.videoWidth*scale));
    c.height=Math.max(1, Math.round(v.videoHeight*scale));
    c.getContext('2d').drawImage(v,0,0,c.width,c.height);
    var blob=await new Promise(function(res){ c.toBlob(res,'image/jpeg',0.7); });
    if(!blob) return;
    await fetch('/api/live/screen',{method:'POST',headers:{'Content-Type':'image/jpeg'},body:blob});
  }catch(e){}
  finally{ _liveScreenBusy=false; }
}

window.waixScreenShareNativeState=function(on){
  try{
    if(on){
      _liveScreenUI(true);
      document.getElementById('liveStatus').innerText='Pantalla nativa activa — mentores reciben frames';
      toast('🖥️ Pantalla (app)');
    } else {
      _liveScreenUI(false);
      document.getElementById('liveStatus').innerText='Pantalla detenida';
    }
  }catch(e){}
};
function _hasWaixNativeScreen(){
  try{ return !!(window.WaixNative && typeof WaixNative.compartirPantalla==='function'); }catch(e){ return false; }
}
async function toggleLiveScreenShare(){
  try{
    if(_hasWaixNativeScreen()){
      // App Waix: MediaProjection nativo (el diálogo del sistema)
      if(document.getElementById('btnLiveScreen') && document.getElementById('btnLiveScreen').textContent.indexOf('Dejar')>=0){
        try{ WaixNative.detenerPantalla(); }catch(e){}
        _liveScreenUI(false);
        document.getElementById('liveStatus').innerText='Pantalla detenida';
        return;
      }
      document.getElementById('liveStatus').innerText='Espere el permiso del sistema…';
      try{ WaixNative.compartirPantalla(); }catch(e){ toast('❌ '+e); }
      return;
    }
    if(liveScreenStream){
      try{ liveScreenStream.getTracks().forEach(function(tr){ tr.stop(); }); }catch(e){}
      liveScreenStream=null;
      try{ if(_liveScreenTimer) clearInterval(_liveScreenTimer); }catch(e){}
      _liveScreenTimer=null;
      var v=document.getElementById('liveCamVideo');
      if(v){
        if(liveCamStream){ v.srcObject=liveCamStream; try{ await v.play(); }catch(e){} _liveCamUI(true); }
        else { v.srcObject=null; _liveCamUI(false); }
      }
      _liveScreenUI(false);
      document.getElementById('liveStatus').innerText='Pantalla dejada de compartir';
      toast('🖥️ Pantalla detenida');
      return;
    }
    if(!navigator.mediaDevices || !navigator.mediaDevices.getDisplayMedia){
      toast('❌ Este WebView no permite compartir pantalla. Pruebe abrir Waix en Chrome.');
      document.getElementById('liveStatus').innerText='Compartir pantalla no disponible aquí';
      return;
    }
    // si hay cámara, pausarla visualmente (mantener stream opcionalmente apagado)
    if(liveCamStream){
      try{ liveCamStream.getTracks().forEach(function(tr){ tr.stop(); }); }catch(e){}
      liveCamStream=null;
    }
    liveScreenStream = await navigator.mediaDevices.getDisplayMedia({
      video: { frameRate: { ideal: 5, max: 10 } },
      audio: false
    });
    try{
      liveScreenStream.getVideoTracks().forEach(function(tr){
        tr.addEventListener('ended', function(){
          if(liveScreenStream){ try{ toggleLiveScreenShare(); }catch(e){} }
        });
      });
    }catch(e){}
    var v=document.getElementById('liveCamVideo');
    if(v){ v.srcObject=liveScreenStream; try{ await v.play(); }catch(e){} v.style.display='block'; }
    var ph=document.getElementById('liveCamPlaceholder'); if(ph) ph.style.display='none';
    _liveScreenUI(true);
    document.getElementById('liveStatus').innerText='Pantalla en vivo — los mentores reciben frames para guiarlo';
    toast('🖥️ Compartiendo pantalla');
    _pushLiveScreenFrame();
    try{ if(_liveScreenTimer) clearInterval(_liveScreenTimer); }catch(e){}
    _liveScreenTimer=setInterval(_pushLiveScreenFrame, 2500);
  }catch(e){
    liveScreenStream=null;
    _liveScreenUI(false);
    toast('❌ Pantalla: '+(e && e.message ? e.message : e));
  }
}


function toggleLiveMode() {
  document.getElementById('liveModal').style.display = 'flex';
  document.getElementById('liveStatus').innerText = 'Listo: cámara a pantalla completa, micrófono y chat en vivo';
  toast("🎙️ Modo Live activado");
  try{ startLiveBubbles(); }catch(e){}
}

function _liveCamUI(on){
  var v=document.getElementById('liveCamVideo');
  var ph=document.getElementById('liveCamPlaceholder');
  var badge=document.getElementById('liveShareBadge');
  var btn=document.getElementById('btnLiveCam');
  var snap=document.getElementById('btnLiveSnap');
  if(v) v.style.display=on?'block':'none';
  if(ph) ph.style.display=on?'none':'flex';
  if(badge) badge.style.display=on?'inline-block':'none';
  if(btn) btn.textContent=on?'📷 Apagar cámara':'📷 Encender cámara';
  if(snap) snap.style.display=on?'inline-block':'none';
}

async function toggleLiveCamera(){
  try{
    if(liveCamStream){
      try{ liveCamStream.getTracks().forEach(function(tr){tr.stop();}); }catch(e){}
      liveCamStream=null;
      var v=document.getElementById('liveCamVideo'); if(v) v.srcObject=null;
      _liveCamUI(false);
      document.getElementById('liveStatus').innerText='Cámara apagada';
      return;
    }
    if(!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia){
      toast('❌ Este WebView no permite cámara'); return;
    }
    liveCamStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } },
      audio: false
    });
    var v=document.getElementById('liveCamVideo');
    if(v){ v.srcObject=liveCamStream; try{ await v.play(); }catch(e){} }
    _liveCamUI(true);
    document.getElementById('liveStatus').innerText='Cámara en vivo (solo en este teléfono hasta que envíe foto)';
    toast('📷 Cámara encendida');
  }catch(e){
    liveCamStream=null; _liveCamUI(false);
    toast('❌ Cámara: '+(e && e.message ? e.message : e));
  }
}

async function snapLiveCamera(){
  try{
    var v=document.getElementById('liveCamVideo');
    if(!liveCamStream || !v || !v.videoWidth){ toast('Encienda la cámara primero'); return; }
    var c=document.createElement('canvas'); c.width=v.videoWidth; c.height=v.videoHeight;
    c.getContext('2d').drawImage(v,0,0);
    var blob=await new Promise(function(res){ c.toBlob(res,'image/jpeg',0.85); });
    if(!blob){ toast('❌ No se pudo capturar'); return; }
    var fd=new FormData();
    fd.append('file', blob, 'live_cam_'+Date.now()+'.jpg');
    fd.append('text', '📷 Foto desde cámara en vivo (OK FitoGF 22/11)');
    document.getElementById('liveStatus').innerText='Enviando foto a Waix…';
    var r=await fetch('/api/upload',{method:'POST',body:fd});
    var j=await r.json().catch(function(){return {};});
    if(!r.ok || (j && j.ok===false)){ toast('❌ '+(j.error||j.detail||'falló envío')); document.getElementById('liveStatus').innerText='Error al enviar'; return; }
    document.getElementById('liveStatus').innerText='Foto enviada a Waix';
    toast('📸 Foto enviada');
    try{ if(typeof loadHistory==='function') loadHistory(); }catch(e){}
  }catch(e){ toast('❌ '+e.message); }
}


async function enviarLiveConsejo(){
  try{
    var T=document.getElementById('liveConsejoTexto');
    var txt=(T && (T.innerText||'').trim()) || '';
    var para='grok-bot';
    try{
      var r=document.querySelector('input[name="livePara"]:checked');
      if(r) para=r.value;
    }catch(e){}
    var adj=[];
    // Si la cámara está encendida, adjuntar el fotograma actual (pedido FitoGF 11:53)
    if(liveCamStream){
      try{
        var v=document.getElementById('liveCamVideo');
        if(v && v.videoWidth){
          var c=document.createElement('canvas'); c.width=v.videoWidth; c.height=v.videoHeight;
          c.getContext('2d').drawImage(v,0,0);
          var blob=await new Promise(function(res){ c.toBlob(res,'image/jpeg',0.85); });
          if(blob){
            var f; try{ f=new File([blob],'live_frame_'+Date.now()+'.jpg',{type:'image/jpeg'}); }
            catch(x){ f=blob; f.name='live_frame_'+Date.now()+'.jpg'; }
            if(typeof _leerAdjC==='function'){ adj=[await _leerAdjC(f)]; }
            else {
              var dataUrl=await new Promise(function(ok,mal){ var r=new FileReader(); r.onload=function(){ok(r.result);}; r.onerror=mal; r.readAsDataURL(f); });
              adj=[{nombre:f.name||('live_frame_'+Date.now()+'.jpg'), datos:dataUrl}];
            }
          }
        }
      }catch(e){ console.log('live frame', e); }
    }
    if(!txt && !adj.length){ toast('Escriba un mensaje o encienda la cámara'); return; }
    if(!txt && adj.length) txt='(desde Live con cámara)';
    var st=document.getElementById('liveStatus');
    if(st) st.innerText=adj.length?'Enviando texto + foto al Consejo…':'Enviando al Consejo…';
    var res=await fetch('/api/consejo',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texto:txt,para:para,adjuntos:adj})});
    var j=await res.json().catch(function(){return {};});
    if(!res.ok || (j && j.ok===false)){ toast('❌ '+(j.error||'no se envió')); if(st) st.innerText='Error al enviar'; return; }
    if(T){ T.innerHTML=''; }
    if(st) st.innerText=adj.length?'Enviado con foto de la cámara':'Mensaje en el Consejo — mentores avisados';
    toast(adj.length?'Enviado con foto':'Enviado al Consejo');
    try{ if(typeof cargarConsejo==='function') cargarConsejo(); }catch(e){}
  }catch(e){ toast('❌ '+e.message); }
}


let _liveBubbleTimer=null;
let _liveBubbleSeen={};
let _liveBubbleBoot=true;

function _liveCorto(texto){
  var t=String(texto||'');
  t=t.replace(/\n\s*-{3}\s*detalles\s*-{3}[\s\S]*$/i,'');
  t=t.replace(/^\*\*Para:\*\*[^\n]*/gim,'').replace(/^\*\*Asunto:\*\*[^\n]*/gim,'').replace(/^\*\*Idioma:\*\*[^\n]*/gim,'');
  t=t.replace(/^📎\s*Adjuntos:[^\n]*/gim,'');
  t=t.replace(/\n+/g,' ').replace(/\s+/g,' ').trim();
  if(t.length>160) t=t.slice(0,160)+'…';
  return t;
}

function _pushLiveBubble(m){
  try{
    var box=document.getElementById('liveBubbles'); if(!box) return;
    var who=(typeof _nombreMentor==='function')?_nombreMentor(m.de):(m.de||'mentor');
    var corto=_liveCorto(m.texto);
    if(!corto) return;
    var el=document.createElement('div');
    el.style.cssText='pointer-events:auto;align-self:'+(m.de==='cursor-waix-1'?'flex-start':'flex-end')+';max-width:92%;background:rgba(15,23,42,.82);border:1px solid rgba(148,163,184,.45);border-radius:14px;padding:8px 10px;color:#f8fafc;font-size:13px;line-height:1.35;box-shadow:0 6px 18px rgba(0,0,0,.35);opacity:0;transition:opacity .35s;';
    el.innerHTML='<div style="font-size:11px;font-weight:700;opacity:.85;margin-bottom:3px;color:'+(m.de==='grok-bot'?'#38bdf8':'#a78bfa')+';">'+who+'</div><div></div>';
    el.lastChild.textContent=corto;
    el.title='Toque para ver en el Consejo';
    el.onclick=function(){ try{ if(typeof openConsejo==='function') openConsejo(); }catch(e){} };
    box.appendChild(el);
    requestAnimationFrame(function(){ el.style.opacity='1'; });
    setTimeout(function(){
      try{ el.style.opacity='0'; setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); },400); }catch(e){}
    }, 12000);
    while(box.children.length>6){ try{ box.removeChild(box.firstChild); }catch(e){ break; } }
  }catch(e){}
}

function _pollLiveBubbles(){
  fetch('/api/consejo').then(function(r){return r.json();}).then(function(d){
    var msgs=d.mensajes||[];
    var mentores={'grok-bot':1,'cursor-waix-1':1};
    for(var i=0;i<msgs.length;i++){
      var m=msgs[i]||{};
      if(!mentores[m.de]) continue;
      var key=String(m.hora||'')+'|'+String(m.de||'');
      if(_liveBubbleSeen[key]) continue;
      _liveBubbleSeen[key]=1;
      if(_liveBubbleBoot) continue; // no inundar con historial al abrir
      _pushLiveBubble(m);
    }
    _liveBubbleBoot=false;
  }).catch(function(){});
}

function startLiveBubbles(){
  stopLiveBubbles();
  _liveBubbleBoot=true;
  _liveBubbleSeen={};
  _pollLiveBubbles();
  _liveBubbleTimer=setInterval(_pollLiveBubbles, 2500);
}

function stopLiveBubbles(){
  if(_liveBubbleTimer){ try{ clearInterval(_liveBubbleTimer); }catch(e){} _liveBubbleTimer=null; }
  try{ var box=document.getElementById('liveBubbles'); if(box) box.innerHTML=''; }catch(e){}
}

function _killMicTracks(){
  if(liveMicStream){
    try{ liveMicStream.getTracks().forEach(function(tr){ try{ tr.stop(); }catch(e){} }); }catch(e){}
    liveMicStream=null;
  }
}

function _stopLiveMic(){
  var rec=liveMediaRecorder;
  liveMediaRecorder=null;
  isLiveRecording=false;
  try{ if(rec && rec.state && rec.state!=='inactive') rec.stop(); }catch(e){}
  _killMicTracks();
  try{
    var w=document.getElementById('liveWave');
    if(w){ w.style.background='#2196F3'; w.style.transform='scale(1)'; }
  }catch(e){}
}

function closeLiveMode() {
  document.getElementById('liveModal').style.display = 'none';
  try{ stopLiveBubbles(); }catch(e){}
  try{ if(liveScreenStream){ liveScreenStream.getTracks().forEach(function(tr){tr.stop();}); liveScreenStream=null; } if(_liveScreenTimer){ clearInterval(_liveScreenTimer); _liveScreenTimer=null; } _liveScreenUI(false); }catch(e){}
  _stopLiveMic();
  try{
    var st=document.getElementById('liveStatus');
    if(st) st.innerText='Live cerrado';
  }catch(e){}
  if(liveCamStream){
    try{ liveCamStream.getTracks().forEach(function(tr){tr.stop();}); }catch(e){}
    liveCamStream=null;
    var v=document.getElementById('liveCamVideo'); if(v) v.srcObject=null;
    _liveCamUI(false);
  }
}

async function toggleLiveRecord() {
  if (isLiveRecording) {
    var rec=liveMediaRecorder;
    isLiveRecording=false;
    try{
      var st=document.getElementById('liveStatus');
      if(st) st.innerText='Apagando micrófono…';
      var w=document.getElementById('liveWave');
      if(w){ w.style.background='#2196F3'; w.style.transform='scale(1)'; }
    }catch(e){}
    try{ if(rec && rec.state && rec.state!=='inactive') rec.stop(); }catch(e){}
    setTimeout(_killMicTracks, 50);
    setTimeout(_killMicTracks, 400);
    return;
  }
  try {
    if(!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia){
      toast('❌ Este WebView no permite micrófono'); return;
    }
    _killMicTracks();
    liveMicStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    var mime='';
    try{
      if(window.MediaRecorder && MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported('audio/webm')) mime='audio/webm';
    }catch(e){}
    liveMediaRecorder = mime ? new MediaRecorder(liveMicStream, {mimeType:mime}) : new MediaRecorder(liveMicStream);
    liveAudioChunks = [];
    liveMediaRecorder.ondataavailable = function(e){ if(e && e.data && e.data.size) liveAudioChunks.push(e.data); };
    liveMediaRecorder.onstop = async function() {
      _killMicTracks();
      isLiveRecording=false;
      try{
        var w=document.getElementById('liveWave');
        if(w){ w.style.background='#2196F3'; w.style.transform='scale(1)'; }
      }catch(e){}
      var blob = new Blob(liveAudioChunks, { type: (liveAudioChunks[0] && liveAudioChunks[0].type) || 'audio/webm' });
      liveAudioChunks=[];
      var wantCont = function(){
        try{
          return document.getElementById("continuousMode").checked && document.getElementById("liveModal").style.display === "flex";
        }catch(e){ return false; }
      };
      var markReady = function(){
        try{ document.getElementById('liveStatus').innerText = wantCont() ? 'Reescuchando…' : 'Micrófono apagado — listo'; }catch(e){}
      };
      if(!blob || !blob.size){
        markReady();
        toast('Sin audio capturado');
        return;
      }
      try { document.getElementById('liveStatus').innerText = 'Procesando con Waix...'; }catch(e){}
      try {
        var res = await fetch('/api/upload?src=ui&name=live_audio.webm&text=' + encodeURIComponent('(modo Live: respondé corto)'), {
          method: 'POST', headers: {'Content-Type': 'audio/webm'}, body: blob });
        var json = await res.json();
        try{ document.getElementById('liveTranscript').innerText = json.reply || json.error || 'Respuesta lista'; }catch(e){}
        markReady();
        if (json.audio_url) {
          var audio = new Audio(json.audio_url);
          audio.onended = function() {
            markReady();
            if (wantCont()) setTimeout(function(){ toggleLiveRecord(); }, 500);
          };
          audio.play().catch(function() {
            markReady();
            if (wantCont()) setTimeout(function(){ toggleLiveRecord(); }, 1000);
          });
        } else if (json.reply) {
          fetch("/api/speak", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({text: json.reply, play: true, lang: localStorage.getItem("waix_lang") || "es-MX"})
          }).then(function() {
            markReady();
            if (wantCont()) setTimeout(function(){ toggleLiveRecord(); }, 3000);
          }).catch(markReady);
        }
      } catch(err) {
        try{ document.getElementById('liveStatus').innerText = 'Error de red — micrófono apagado'; }catch(e){}
      }
    };
    liveMediaRecorder.start(250);
    isLiveRecording = true;
    document.getElementById('liveStatus').innerText = 'Escuchando… (toque otra vez para enviar y apagar mic)';
    document.getElementById('liveWave').style.transform = 'scale(1.2)';
    document.getElementById('liveWave').style.background = '#f44336';
  } catch(err) {
    _stopLiveMic();
    toast("❌ Error de micrófono: " + (err && err.message ? err.message : err));
    try{ document.getElementById('liveStatus').innerText = 'Micrófono no disponible'; }catch(e){}
  }
}

