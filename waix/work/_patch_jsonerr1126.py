
import re,shutil
p='/data/data/com.termux/files/home/waix/bin/maestria.py'
s=open(p).read()
shutil.copy2(p,p+'.bak-jsonerr1126')
old='''            ok, det = N["chk"](d)
        if ok: break'''
new='''            jerr = ""
            if N["fmt"] == "json":
                try: json.loads(nuevo)
                except Exception as e:
                    ln = getattr(e, "lineno", 0); lin = nuevo.splitlines()[ln - 1][:160] if ln and ln <= len(nuevo.splitlines()) else ""
                    jerr = f"Tu JSON no es válido: {e}. Línea con el problema: {lin!r}. Dentro de un string JSON no puede haber saltos de línea reales; cada string se abre y se cierra en la misma línea."
            if jerr: ok, det = False, jerr
            else: ok, det = N["chk"](d)
        if ok: break'''
assert s.count(old)==1
s=s.replace(old,new)
open(p,'w').write(s)
print('ok')

