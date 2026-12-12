path = '/data/data/com.termux/files/home/waix/www/index.html'
with open(path, 'r', encoding='utf-8') as f:
    c = f.read()

old_share = "navigator.share?navigator.share({title:'Audio Waix',url:location.origin+j.url}):alert('Compartir no soportado')"
new_share = "navigator.share?navigator.share({title:'Audio Waix',url:location.origin+j.url}):alert('Compartir no soportado')"

# Vamos a corregir la ruta para que use fetch + blob para descarga real en WebViews y URL absoluta en share:
old_html = '''        <audio controls src="${j.url}"></audio><br>
        <a href="${j.url}" download="audio.mp3" style="color:#4da6ff; font-size:13px; text-decoration:none; margin-right:12px;">📥 Descargar</a>
        <button onclick="navigator.share?navigator.share({title:'Audio Waix',url:location.origin+j.url}):alert('Compartir no soportado')" style="background:none; border:none; color:#4da6ff; font-size:13px; cursor:pointer; padding:0;">🔗 Compartir</button>'''

new_html = '''        <audio controls src="${j.url}"></audio><br>
        <a href="#" onclick="event.preventDefault(); fetch('${j.url}').then(r=>r.blob()).then(b=>{const u=URL.createObjectURL(b);const a=document.createElement('a');a.href=u;a.download='audio.mp3';a.click();URL.revokeObjectURL(u);}).catch(()=>alert('Error al descargar'));" style="color:#4da6ff; font-size:13px; text-decoration:none; margin-right:12px;">📥 Descargar</a>
        <button onclick="navigator.share?navigator.share({title:'Audio Waix',url:location.origin+'${j.url}'}):alert('Compartir no soportado')" style="background:none; border:none; color:#4da6ff; font-size:13px; cursor:pointer; padding:0;">🔗 Compartir</button>'''

if old_html in c:
    c = c.replace(old_html, new_html, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(c)
    print('MODIFICADO OK')
else:
    print('NO SE ENCONTRO EL BLOQUE')
