import os, shutil, py_compile
H = os.path.expanduser
r = H("~/waix/bin/reposo.py"); s = open(r, encoding="utf-8").read()
if "provocar_errores" in s: print("ya"); raise SystemExit
a = ('            _SP4.Popen([sys.executable, H("~/waix/bin/practica_bloques.py"), "--auto"], stdout=open(H("~/waix/work/practica_bloques.out"), "a"),\n'
     '                       stderr=_SP4.STDOUT, stdin=_SP4.DEVNULL, start_new_session=True)\n    except Exception: pass\n')
assert s.count(a) == 1
n = a + ('    try:  # 27/11 GROK (pedido FitoGF 27/11 10:43: diccionarios hasta 1000 entradas): lote diario de errores REALES\n'
         '        # provocados en el teléfono + funciones con ejemplo que corre. El script se salta solo si hoy ya corrió (marca .ok),\n'
         '        # si falta RAM o si ya llegó a 1000; aquí solo se intenta como mucho cada 2 h y con Waix ocioso, en prioridad baja.\n'
         '        _pe = H("~/waix/work/provocar_errores.intento")\n'
         '        if os.path.exists(H("~/waix/bin/provocar_errores.py")) and (not os.path.exists(_pe) or now() - os.path.getmtime(_pe) >= 7200) \\\n'
         '           and now() - ultima_actividad_usuario() > INACT_MIN * 60 and not api_ocupada():\n'
         '            open(_pe, "a").close(); os.utime(_pe, None)\n'
         '            import subprocess as _SP5\n'
         '            _SP5.Popen(["nice", "-n", "19", sys.executable, H("~/waix/bin/provocar_errores.py"), "--diario"], stdout=open(H("~/waix/work/provocar_errores.out"), "a"),\n'
         '                       stderr=_SP5.STDOUT, stdin=_SP5.DEVNULL, start_new_session=True, cwd=H("~/waix/bin"))\n'
         '    except Exception: pass\n')
b = r + ".bak-1000_1127"
if not os.path.exists(b): shutil.copy2(r, b)
s = s.replace(a, n); open(r + ".tmp", "w", encoding="utf-8").write(s)
py_compile.compile(r + ".tmp", doraise=True); os.replace(r + ".tmp", r); print("OK")
