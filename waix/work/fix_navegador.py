with open('/data/data/com.termux/files/home/waix/bin/navegador.py', 'r') as f:
    text = f.read()

# Corregir el salto de linea partido en hf.write
text = text.replace('hf.write(json.dumps(msg, ensure_ascii=False) + "\n")', 'hf.write(json.dumps(msg, ensure_ascii=False) + "\\n")')
# Si quedó el string abierto:
import re
text = re.sub(r'hf\.write\(json\.dumps\(msg, ensure_ascii=False\) \+ "\s*"\)', 'hf.write(json.dumps(msg, ensure_ascii=False) + "\\n")', text)

with open('/data/data/com.termux/files/home/waix/bin/navegador.py', 'w') as f:
    f.write(text)
