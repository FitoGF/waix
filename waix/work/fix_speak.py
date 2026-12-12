path = "/data/data/com.termux/files/home/waix/www/index.html"
with open(path, "r", encoding="utf-8") as f:
    c = f.read()

old_str = "const msgs = log.querySelectorAll('.msg.bot');\n  if(!msgs.length) return;\n  const last = msgs[msgs.length-1];\n  const text = last.innerText;"
new_str = "const msgs = Array.from(log.querySelectorAll('.msg.bot')).filter(m => !m.querySelector('audio') && m.innerText && m.innerText.trim());\n  if(!msgs.length) return;\n  const last = msgs[msgs.length-1];\n  const text = last.innerText.trim();"

if old_str in c:
    c = c.replace(old_str, new_str, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(c)
    print("OK")
else:
    print("FAIL")
