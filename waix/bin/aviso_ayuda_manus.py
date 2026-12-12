import os
os.sched_setaffinity(0,set(range(7)))
import os, hashlib, time, threading, urllib.request, urllib.error
from pathlib import Path
_d=Path.home()/'.waix/equipo/manus-avisos'
_lock=threading.Lock(); _en_curso=set()
def avisar(hora, autor='fitogf'):
    if not hora:return
    k=hashlib.sha256((str(hora)+'|'+str(autor).lower()).encode()).hexdigest()
    with _lock:
        if k in _en_curso or (_d/('ok-'+k)).is_file():return
        _en_curso.add(k)
    def enviar():
        try:
            url=(_d/'destino').read_text().strip()
            if not url.startswith('https://api.manus.im/api/webhook/triggers/'):return
            class NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self,*args,**kwargs):return None
            opener=urllib.request.build_opener(NoRedirect())
            for demora in (0,3,15,60):
                if demora:time.sleep(demora)
                try:
                    req=urllib.request.Request(url,data=b'waix-ayuda-nueva-v1',method='POST',headers={'Content-Type':'text/plain','Idempotency-Key':k})
                    with opener.open(req,timeout=15) as r:
                        if not 200<=r.status<300:continue
                    try:
                        with (_d/('ok-'+k)).open('x') as f:f.write(str(int(time.time())))
                    except FileExistsError:pass
                    return
                except urllib.error.HTTPError as e:
                    if 400<=e.code<500 and e.code!=429:return
                except OSError:pass
        finally:
            with _lock:_en_curso.discard(k)
    threading.Thread(target=enviar,daemon=True,name='waix-aviso-manus').start()

if __name__ == '__main__':
    import sys,json,re
    if len(sys.argv)!=2 or not re.fullmatch(r'[\w-]{1,100}',sys.argv[1]): raise SystemExit(2)
    ident=sys.argv[1]; p=Path.home()/'.waix/entrenamiento/pide_mentor.jsonl'
    assert p==p.resolve() and p.is_file()
    with p.open('rb') as f:
        f.seek(0,2); start=max(0,f.tell()-262144);f.seek(start)
        if start:f.readline()
        lines=f.read().splitlines()
    for line in reversed(lines):
        try:r=json.loads(line)
        except (ValueError,UnicodeError):continue
        if r.get('id')==ident and r.get('de')=='waix' and r.get('tipo')=='ayuda' and r.get('estado')=='pendiente':break
    else:raise SystemExit(3)
    # La identificación queda en el Pixel. El cuerpo del POST siempre es el literal fijo.
    lab='ayuda:'+hashlib.sha256(line).hexdigest();k=hashlib.sha256((lab+'|waix').encode()).hexdigest();ok=_d/('ok-'+k)
    if not ok.is_file():
        avisar(lab,'waix')
        for t in threading.enumerate():
            if t.name=='waix-aviso-manus':t.join(150)
    raise SystemExit(0 if ok.is_file() else 4)
