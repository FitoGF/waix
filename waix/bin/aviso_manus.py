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
                    req=urllib.request.Request(url,data=b'waix-consejo-nuevo-v1',method='POST',headers={'Content-Type':'text/plain','Idempotency-Key':k})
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
