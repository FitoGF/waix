s=open("lora_lote.py").read()
old1="""    def add(ms, fuente):
        k ="""
new1="""    def add(ms, fuente):
        if _pobre(ms): return
        k ="""
old2='(r.get("parecido_ref") or 0) >= 0.5)'
new2='(r.get("parecido_ref") or 0) >= 0.6)'
old3="def juntar():"
new3='''# 09/11: filtro de ejemplos pobres (auto-generados con datos inventados o código que no hace la tarea)
import re as _re
_MALAS = ("nvidia", "gtx", "waixgf", "verifero", "reinoco", "paquets", "进", "bóxers", "neural core", "pkill", "(FitoGF), el asistente y cuerpo digital de fitogf (FitoGF)")
def _pobre(ms):
    try:
        q = ms[-2]["content"]; a = ms[-1]["content"]; al = a.lower()
        if any(m in al for m in _MALAS) and "sin pkill" not in al: return True
        f = _re.search(r"archivo\\s+([\\w.\\-]+\\.\\w+)", q)
        if "```" in a and f and f.group(1) not in a: return True  # pide un archivo y el código ni lo nombra
    except Exception: return False
    return False
def juntar():'''
assert old1 in s and old2 in s and old3 in s
s=s.replace(old1,new1).replace(old2,new2).replace(old3,new3,1)
open("lora_lote.py","w").write(s)
print("parcheado")
