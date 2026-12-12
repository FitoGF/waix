with open('/data/data/com.termux/files/home/waix/www/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

old_share = 'async function shareAudio(url){\n  try {'
new_share = '''function openAudio(url){
  if(window.WaixNative){WaixNative.open(url,"audio/mpeg");return;}
  toast("❌ Actualizá la app para Abrir");
}
async function shareAudio(url){
  if(window.WaixNative){WaixNative.share(url,"audio/mpeg");toast("🔗 Abriendo compartir…");return;}
  try {'''

assert old_share in html, 'old_share not found'
html = html.replace(old_share, new_share, 1)

old_btn = '''<button onclick="shareAudio('${j.url}')" style="background:none; border:none; color:#4da6ff; font-size:13px; cursor:pointer; padding:0;">🔗 Compartir</button>'''
new_btn = '''<button onclick="openAudio('${j.url}')" style="background:none; border:none; color:#4da6ff; font-size:13px; cursor:pointer; padding:0; margin-right:12px;">📂 Abrir</button>\n        <button onclick="shareAudio('${j.url}')" style="background:none; border:none; color:#4da6ff; font-size:13px; cursor:pointer; padding:0;">🔗 Compartir</button>'''

assert old_btn in html, 'old_btn not found'
html = html.replace(old_btn, new_btn, 1)

with open('/data/data/com.termux/files/home/waix/www/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('OK')
