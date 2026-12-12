import re,sys
p=sys.argv[1]; s=open(p,encoding="utf-8").read()
a1='''         "ps1": "powershell", "pwsh": "powershell", "macos": "zsh", "mac": "zsh"}'''
b1='''         "ps1": "powershell", "pwsh": "powershell", "macos": "zsh", "mac": "zsh",
         "py": "python", "python3": "python"}
# 15/11 21h (grok-bot): los errores de Python (.py, Traceback, NameError...) se detectan PRIMERO;
# antes «SyntaxError» los mandaba a javascript y sin lenguaje ganaban cpp/bash/zsh por palabras sueltas.
LANGS = {"bash", "javascript", "cpp", "powershell", "zsh", "python"}
_PY = r"traceback \\(most recent|\\.py\\b|\\bpython3?\\b|nameerror|indentationerror|modulenotfounderror|attributeerror|keyerror|\\bdef \\w+\\(|^\\s*import \\w+"'''
assert a1 in s; s=s.replace(a1,b1,1)
a2='''    if l: return l
    for k, rx in _SENAL.items():'''
b2='''    if l: return l
    if re.search(_PY, texto or "", re.I | re.M) and not re.search(r"\\.(sh|js|cpp|ps1|zsh)\\b|#include|std::", texto or "", re.I): return "python"
    for k, rx in _SENAL.items():'''
assert a2 in s; s=s.replace(a2,b2,1)
a3='''        if l and suf == l: s += 3
        if not suf: s += 0.5  # el general como respaldo'''
b3='''        if l and suf in LANGS - {l}: continue  # 15/11: no mezclar módulos de otro lenguaje
        if l and suf == l: s += 3
        if l == "python" and not suf: s += 3  # Python usa los módulos generales
        if not suf: s += 0.5  # el general como respaldo'''
assert a3 in s; s=s.replace(a3,b3,1)
open(p,"w",encoding="utf-8").write(s); print("ok")
