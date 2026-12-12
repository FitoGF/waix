import io,re,shutil,os
p=os.path.expanduser('~/waix/bin/transferencias.py')
shutil.copy(p,p+'.bak-grok-pct1206')
s=open(p).read()
old="""    elif prog != 'rclone' and size and fpos is not None and fpos < size:
        r.update(hecho=fpos, total=size, pct=int(100 * fpos / size))"""
new="""    elif size and fpos is not None:
        # GROK 06/12 (FitoGF 11:11 «por qué no muestra %»): rclone tambien da % por lo leido del archivo local
        r.update(hecho=min(fpos, size), total=size, pct=min(100, int(100 * fpos / size)))
        if fpos >= size: r['eta'] = 'esperando a Drive'"""
assert old in s
s=s.replace(old,new)
old2="""            if r: act.append(r)"""
new2="""            if r and not any(x['nombre'] == r['nombre'] and x['tipo'] == r['tipo'] for x in act): act.append(r)"""
assert old2 in s
s=s.replace(old2,new2)
open(p,'w').write(s)
q=os.path.expanduser('~/.waix/equipo/sync_consejo.sh')
shutil.copy(q,q+'.bak-grok-pct1206')
t=open(q).read()
t=t.replace('--timeout 60s >/dev/null 2>&1','--timeout 60s --stats 2s --stats-one-line --stats-log-level NOTICE >/dev/null 2>>$HOME/waix/work/rclone_consejo.err')
open(q,'w').write(t)
print('ok')
