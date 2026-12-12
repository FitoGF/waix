import os

path = os.path.expanduser('~/waix/www/index.html')
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

old_str = "function mk(m){const d=document.createElement('div');d.className='msg '+(m.role==='user'?'user':'bot');d.innerHTML=render(m.text);return d}"

new_str = """function mk(m){
  const d=document.createElement('div');
  d.className='msg '+(m.role==='user'?'user':'bot');
  d.innerHTML=render(m.text||'');
  if (m.captcha && m.captcha.url) {
    const btn = document.createElement('button');
    btn.textContent = '🌐 Abrir en Chrome';
    btn.style.cssText = 'display:block; margin-top:8px; background:var(--accent); color:#fff; border:none; padding:6px 12px; border-radius:6px; cursor:pointer; font-size:0.85rem;';
    btn.onclick = () => {
      if (window.WaixNative && window.WaixNative.open) {
        window.WaixNative.open(m.captcha.url);
      } else {
        window.open(m.captcha.url);
      }
    };
    d.appendChild(btn);
  }
  return d;
}"""

if old_str in content:
    content = content.replace(old_str, new_str)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("REEMPLAZO OK")
else:
    print("NO ENCONTRADO")
