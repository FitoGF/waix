path = '/data/data/com.termux/files/home/waix/www/index.html'
with open(path, 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Agregar función toast antes de speakLastMessage
toast_code = '''function toast(m){
  let t = document.getElementById("toast");
  if(!t){
    t = document.createElement("div");
    t.id = "toast";
    t.style.cssText = "position:fixed;top:12px;left:50%;transform:translateX(-50%);background:#222;color:#fff;padding:8px 14px;border-radius:8px;z-index:9999";
    document.body.appendChild(t);
  }
  t.textContent = m;
  t.style.display = "block";
  clearTimeout(t._h);
  t._h = setTimeout(() => t.style.display = "none", 4000);
}

async function speakLastMessage()'''

c = c.replace('async function speakLastMessage()', toast_code, 1)

# 2. Reemplazar cuerpo de speakLastMessage
old_speak = '''async function speakLastMessage(){
  const a = new Audio();
  const msgs = Array.from(log.querySelectorAll('.msg.bot')).filter(m => !m.querySelector('audio') && m.innerText && m.innerText.trim());
  if(!msgs.length) return;
  const last = msgs[msgs.length-1];
  const text = last.innerText.trim();
  const voice = localStorage.getItem('waix_voice') || 'es-MX-JorgeNeural';
  const rate = localStorage.getItem('waix_speed') || '-8%';
  try {
    const r = await fetch('/api/speak', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text: text, voice: voice, rate: rate, play: true})
    });
    const j = await r.json();
    if(j.url) {
      a.src = j.url;
      try { await a.play(); } catch(e) {}
      const b = document.createElement('div');
      b.className = 'msg bot';
      b.innerHTML = '<audio controls src="' + j.url + '"></audio>';
      log.appendChild(b);
      log.scrollTop = log.scrollHeight;
    } else alert(j.error || 'Error al generar audio');
  } catch(e) { alert('Error: ' + e.message); }
}'''

new_speak = '''async function speakLastMessage(){
  const a = new Audio();
  const msgs = Array.from(log.querySelectorAll('.msg.bot')).filter(m => !m.querySelector('audio') && m.innerText && m.innerText.trim());
  if(!msgs.length) return;
  const last = msgs[msgs.length-1];
  const text = last.innerText.trim();
  const voice = localStorage.getItem('waix_voice') || 'es-MX-JorgeNeural';
  const rate = localStorage.getItem('waix_speed') || '-8%';
  toast("⏳ Generando voz…");
  try {
    const r = await fetch('/api/speak', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text: text, voice: voice, rate: rate, play: true})
    });
    const j = await r.json();
    if(j.url) {
      a.src = j.url;
      toast("🔊 Reproduciendo en el teléfono");
      const b = document.createElement('div');
      b.className = 'msg bot';
      b.innerHTML = '<audio controls src="' + j.url + '"></audio>';
      log.appendChild(b);
      log.scrollTop = log.scrollHeight;
    } else toast("❌ " + (j.error || 'Error al generar audio'));
  } catch(e) { toast("❌ Error: " + e.message); }
}'''

if old_speak in c:
    c = c.replace(old_speak, new_speak, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(c)
    print("SUCCESS")
else:
    print("NOT FOUND")
