import re,shutil
p='/data/data/com.termux/files/home/waix/bin/reposo.py'
shutil.copy(p,p+'.bak-grok-claro1206')
s=open(p,encoding='utf-8').read()
old='''        pens=[
            f"Proyecto {slug}: paso {pid}/{tot}" + (f" ({arch})" if arch else "") + ".",
            f"Intención: {tarea}" if tarea else f"Avanzo el paso {pid}.",
        ]
        if fase: pens.append(fase)
        if det: pens.append(str(det)[:180])'''
new='''        # 06/12 GROK (FitoGF «no entiendo qué significa»): razonamiento en palabras simples
        nom=pr.get("nombre") or slug.replace("_"," ")
        pens=[
            f"Proyecto «{nom}»: paso {pid} de {tot}.",
            f"Lo que intenta: {tarea}" if tarea else f"Avanzo el paso {pid}.",
        ]
        _f={"Resultado: OK.":"Resultado: ¡lo logró! Ese paso quedó aprobado.",
            "Resultado: falló / sin paso.":"Resultado: todavía no lo logra. Lo vuelve a intentar en la próxima vuelta."}
        if fase: pens.append(_f.get(fase,fase))
        if det:
            d=str(det); _m=re.search(r"salida='(.*?)'\s*error='(.*?)'?$", d, re.S)
            if _m:
                sal=_m.group(1).strip(); er=_m.group(2).strip().strip("'")
                sal=re.sub(r"^FALLA:\s*","",sal)
                if sal: pens.append("Qué le dijo la prueba: "+sal[:170])
                if er: pens.append("Error del código: "+er[:120])
            else:
                pens.append(d[:180])'''
assert old in s, 'old no'
s=s.replace(old,new,1)
old2='esperado=str((pa.get("check") or {}).get("tipo") or ""),'
new2='esperado=({"py_func":"Que la prueba automática del paso dé OK"}.get(str((pa.get("check") or {}).get("tipo") or ""), str((pa.get("check") or {}).get("tipo") or ""))),'
assert old2 in s
s=s.replace(old2,new2,1)
if not re.search(r"^import re|^import .*\bre\b", s, re.M): s="import re\n"+s
open(p,'w',encoding='utf-8').write(s)
print('ok')

