import sys, os, json, time
sys.path.insert(0, os.path.expanduser('~/waix/bin'))
import maestria as M
P = os.path.expanduser('~/.waix/entrenamiento/progreso.json')
res = []
for k in range(3):
    p = json.load(open(P))
    m = p.setdefault('maestria_waixos', {})
    if k == 0: m['racha'] = max(m.get('racha', 0), 3)  # acompañado: pistas desde ya
    r = M.intento(p)
    q = json.load(open(P)); q['maestria_waixos'] = p['maestria_waixos']
    open(P + '.tmp', 'w').write(json.dumps(q, ensure_ascii=False)); os.replace(P + '.tmp', P)
    res.append(dict(ok=r.get('ok'), nivel=r.get('nivel'), det=str(r.get('det'))[:200]))
    print(json.dumps(res[-1], ensure_ascii=False), flush=True)
    if r.get('ok') or r.get('ok') is None: break
print('FIN', flush=True)
