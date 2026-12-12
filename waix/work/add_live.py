import re

path = '/data/data/com.termux/files/home/waix/www/index.html'
with open(path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Agregar botón de Live en la barra superior o controles
# Buscamos dónde está el botón de config o el header
if 'id="btnLive"' not in html:
    # Lo insertamos cerca del botón de configuración o en el header
    target = '<button onclick="openConfigModal()"'
    replacement = '<button onclick="toggleLiveMode()" id="btnLive" style="background:none; border:none; color:var(--text); font-size:18px; cursor:pointer; margin-right:8px;" title="Modo Live 🎙️">🎙️</button>\n    <button onclick="openConfigModal()"'
    if target in html:
        html = html.replace(target, replacement, 1)
        print("Botón Live agregado.")
    else:
        print("No se encontró el target para el botón.")

# 2. Agregar modal / interfaz flotante de Modo Live y su lógica JS
if 'function toggleLiveMode()' not in html:
    live_html = '''
<!-- Modo Live Modal / Overlay -->
<div id="liveModal" style="display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.85); z-index:9999; flex-direction:column; align-items:center; justify-content:center; color:white; font-family:sans-serif; padding:20px; box-sizing:border-box;">
  <div style="font-size:24px; font-weight:bold; margin-bottom:10px;">🎙️ Waix Live</div>
  <div id="liveStatus" style="font-size:15px; color:#aaa; margin-bottom:30px; text-align:center;">Tocá el micrófono para hablar y soltá (o usá el modo continuo)</div>
  
  <div id="liveWave" style="width:100px; height:100px; border-radius:50%; background:#2196F3; display:flex; align-items:center; justify-content:center; font-size:40px; cursor:pointer; box-shadow: 0 0 20px #2196F3; transition: transform 0.2s; margin-bottom:30px;" onclick="toggleLiveRecord()">
    🎙️
  </div>
  
  <div id="liveTranscript" style="max-width:400px; width:100%; max-height:150px; overflow-y:auto; background:rgba(255,255,255,0.1); padding:10px; border-radius:8px; font-size:14px; margin-bottom:20px; text-align:center;">...</div>
  
  <button onclick="closeLiveMode()" style="background:#f44336; color:white; border:none; padding:10px 24px; border-radius:20px; font-size:16px; cursor:pointer;">Cerrar Live</button>
</div>

<script>
let liveMediaRecorder = null;
let liveAudioChunks = [];
let isLiveRecording = false;

function toggleLiveMode() {
  document.getElementById('liveModal').style.display = 'flex';
  document.getElementById('liveStatus').innerText = 'Listo para escuchar...';
  toast("🎙️ Modo Live activado");
}

function closeLiveMode() {
  document.getElementById('liveModal').style.display = 'none';
  if(isLiveRecording && liveMediaRecorder) {
    liveMediaRecorder.stop();
  }
  isLiveRecording = false;
}

async function toggleLiveRecord() {
  if (!isLiveRecording) {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      liveMediaRecorder = new MediaRecorder(stream);
      liveAudioChunks = [];
      
      liveMediaRecorder.ondataavailable = e => liveAudioChunks.push(e.data);
      liveMediaRecorder.onstop = async () => {
        const blob = new Blob(liveAudioChunks, { type: 'audio/webm' });
        document.getElementById('liveStatus').innerText = 'Procesando con Waix...';
        document.getElementById('liveWave').style.transform = 'scale(1)';
        
        const formData = new FormData();
        formData.append('file', blob, 'live_audio.webm');
        formData.append('mode', 'live');
        
        try {
          const res = await fetch('/api/chat', {
            method: 'POST',
            body: formData
          });
          const json = await res.json();
          document.getElementById('liveTranscript').innerText = json.reply || json.error || 'Respuesta lista';
          document.getElementById('liveStatus').innerText = 'Escuchando...';
          
          if (json.audio_url) {
            const audio = new Audio(json.audio_url);
            audio.play();
          } else if (json.reply) {
            // Si no hay audio directo, invocar /api/speak
            fetch('/api/speak', {
              method: 'POST',
              headers: {'Content-Type': 'application/json'},
              body: JSON.stringify({text: json.reply, play: true, lang: localStorage.getItem("waix_lang") || "es-MX"})
            });
          }
        } catch(err) {
          document.getElementById('liveStatus').innerText = 'Error de red';
        }
      };
      
      liveMediaRecorder.start();
      isLiveRecording = true;
      document.getElementById('liveStatus').innerText = 'Escuchando... (Tocá de nuevo para enviar)';
      document.getElementById('liveWave').style.transform = 'scale(1.2)';
      document.getElementById('liveWave').style.background = '#f44336';
    } catch(err) {
      toast("❌ Error de micrófono: " + err.message);
    }
  } else {
    liveMediaRecorder.stop();
    isLiveRecording = false;
    document.getElementById('liveWave').style.background = '#2196F3';
  }
}
</script>
'''
    html = html.replace('</body>', live_html + '\n</body>')
    print("Código Live agregado al HTML.")

with open(path, 'w', encoding='utf-8') as f:
    f.write(html)
print("Actualización completada con éxito.")
