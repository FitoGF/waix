def registrar(e,p,h):
    if e.get('dia')!=h: e.update(dia=h,uso={},agot=[])
    e['uso'][p]=e['uso'].get(p,0)+1; return e['uso'][p]
def puede_usar(e,p,u,lim,reserva=0.25):
    if p in e.get('agot',[]): return False
    x=e.get('uso',{}).get(p,0)
    return x < (lim if u else int(lim*(1-reserva)))
def senal(e,p,c):
    if c in (429,402): e.setdefault('agot',[]).append(p)
