import re,io
p='/data/data/com.termux/files/home/waix/bin/waix-api.py'
s=open(p,encoding='utf-8').read()
old='''    limpio = "\\n".join(clean_lines).strip()
    if not limpio:
        return text[:300]'''
new='''    limpio = "\\n".join(clean_lines).strip()
    # 16/11 (FitoGF: «se corta el audio»): sin emojis ni viñetas (la voz los leía como palabras) y corte limpio
    limpio = _voz_limpia(limpio)
    if not limpio:
        return _voz_corte(_voz_limpia(text))'''
assert old in s; s=s.replace(old,new)
old2='''    return limpio[:300]


def _avisar_consejo'''
new2='''    return _voz_corte(limpio)


def _voz_limpia(t):
    import re
    t = re.sub(r'[\\U0001F000-\\U0001FAFF\\u2600-\\u27BF\\u2B00-\\u2BFF\\u2190-\\u21FF\\uFE0F\\u200D\\u20E3]', '', t or "")
    t = re.sub(r'(?m)^\\s*[•·▪◦\\-–]\\s*', '', t)
    t = re.sub(r'[ \\t]+', ' ', t)
    return t.strip()


def _voz_corte(t, lim=1200):
    """Si el texto es largo, corta al final de una línea u oración (nunca a mitad de palabra) y avisa que sigue en el chat."""
    t = (t or "").strip()
    if len(t) <= lim:
        return t
    c = t[:lim]
    k = max(c.rfind("\\n"), c.rfind(". "), c.rfind("? "), c.rfind("! "))
    if k < lim // 2:
        k = c.rfind(" ")
    return c[:k].rstrip(" ,;:") + ". El resto está escrito en el chat."


def _avisar_consejo'''
assert old2 in s; s=s.replace(old2,new2)
old3='''                text = spoken_text(text, body.get("lang", "es-MX"))
            voice'''
new3='''                text = spoken_text(text, body.get("lang", "es-MX"))
            else:
                text = _voz_limpia(text)  # 16/11: también sin emojis en modo detallado
            voice'''
assert old3 in s; s=s.replace(old3,new3)
open(p,'w',encoding='utf-8').write(s)
print("ok")
