import re,shutil,py_compile,os
p=os.path.expanduser("~/waix/bin/proyectos.py")
s=open(p).read()
old="        if ok or i == 1 or _micro: break  # 27/11: en micro-paso, un solo pedido por sesión (teléfono cargado)\n"
assert s.count(old)==1, "no encontrado"
new='''        if ok or i == 1: break
        if _micro:  # 07/12 GROK (FitoGF «¿no está buscando en internet?»): en micro-paso también busco el error en internet, 1 vez por firma, y guardo la lección para la próxima sesión
            try:
                _e7 = _error_de(det); _f7 = _firma(_e7); _w7 = ""
                if _e7 and pa.get("web_firma") != _f7 and not _leccion_firma(_e7, pr["slug"], pa["id"]) and not cancelar():
                    pa["web_firma"] = _f7
                    _w7, _s7 = _buscar_error(_e7)
                    if _w7:
                        _r7, _v7 = _leccion_verificada(_e7, _w7)
                        if _r7: _guardar_leccion(_tipo_error(_e7), _e7, pr["slug"], pa["id"], _s7, _r7, _v7)
                    _log_modo(("micro_web:ok:" if _w7 else "micro_web:sin:") + _e7[:50])
            except Exception: pass
            break  # 27/11: en micro-paso, un solo pedido por sesión (teléfono cargado)
'''
shutil.copy(p,p+".bak-grok-microweb1207")
open(p,"w").write(s.replace(old,new))
try:
    py_compile.compile(p,doraise=True); print("COMPILA OK")
except Exception as e:
    shutil.copy(p+".bak-grok-microweb1207",p); print("REVERTIDO",e)
