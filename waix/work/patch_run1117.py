import os, py_compile, shutil, time
f=os.path.expanduser("~/waix/bin/proyectos.py")
s=open(f,encoding="utf-8").read()
old='''def _run(cmd, cwd, to=20):
    try: r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=to); return r.returncode, r.stdout, _RT.resumir(r.stderr, 400)
    except subprocess.TimeoutExpired: return 1, "", "timeout"
'''
new='''def _run(cmd, cwd, to=20):
    # huerfanos 17/11 21h (grok-bot): grupo de procesos propio; al vencer el tiempo se mata el grupo entero.
    # Antes solo moría el hijo y el nieto quedaba vivo (aplicar_ahorro2.py corrió 7 h al 95 % de CPU).
    import signal as _sig
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = p.communicate(timeout=to); return p.returncode, out, _RT.resumir(err, 400)
    except subprocess.TimeoutExpired:
        try: os.killpg(p.pid, _sig.SIGKILL)
        except Exception: p.kill()
        try: p.communicate(timeout=5)
        except Exception: pass
        return 1, "", "timeout"
'''
assert s.count(old)==1
shutil.copy2(f, f+".bak-huerfanos-"+time.strftime("%Y%m%d%H%M%S"))
s=s.replace(old,new,1); open(f,"w",encoding="utf-8").write(s); py_compile.compile(f,doraise=True); print("ok")
