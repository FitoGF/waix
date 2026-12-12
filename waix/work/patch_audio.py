path = '/data/data/com.termux/files/home/waix/www/index.html'
with open(path, 'r', encoding='utf-8') as f:
    c = f.read()

old_part = '''      const b = document.createElement('div');
      b.className = 'msg bot';
      b.innerHTML = '<audio controls src="' + j.url + '"></audio>';'''

new_part = '''      const b = document.createElement('div');
      b.className = 'msg bot';
      b.innerHTML = `
        <audio controls src="${j.url}"></audio><br>
        <a href="${j.url}" download="audio.mp3" style="color:#4da6ff; font-size:13px; text-decoration:none; margin-right:12px;">📥 Descargar</a>
        <button onclick="navigator.share?navigator.share({title:'Audio Waix',url:location.origin+j.url}):alert('Compartir no soportado')" style="background:none; border:none; color:#4da6ff; font-size:13px; cursor:pointer; padding:0;">🔗 Compartir</button>
      `;'''

if old_part in c:
    c = c.replace(old_part, new_part, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(c)
    print('Parche aplicado correctamente.')
else:
    print('No se encontró el texto exacto.')
