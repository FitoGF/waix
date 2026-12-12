import os,shutil
p=os.path.expanduser('~/waix/bin/transferencias.py')
s=open(p).read()
s=s.replace("if fpos >= size: r['eta'] = 'esperando a Drive'","if fpos >= size: r['estado'] = 'esperando respuesta del destino'")
old="""    return r
def scan():"""
new="""    if r['pct'] is None and prog == 'rclone' and not size: r['estado'] = 'comparando con Drive (todavía sin datos que medir)'
    return r
def scan():"""
if "comparando con Drive" not in s:
    assert old in s; s=s.replace(old,new)
open(p,'w').write(s)
j=os.path.expanduser('~/waix/www/grok_transfer.js')
shutil.copy(j,j+'.bak-grok-pct1206')
t=open(j).read()
old="      var d=(x.pct!=null?"
new="      var d=(x.pct==null&&x.estado)? esc(x.estado)+(x.vel>0?' · '+fmt(x.vel)+'/s':'') : (x.pct!=null?"
assert old in t
t=t.replace(old,new,1)
old2="(x.eta&&x.eta!=='-'&&x.eta!=='0s'? ' · faltan '+esc(x.eta):'');"
new2="(x.eta&&x.eta!=='-'&&x.eta!=='0s'? ' · faltan '+esc(x.eta):'')+(x.estado? ' · '+esc(x.estado):''); /* GROK 06/12 pct */"
assert old2 in t
t=t.replace(old2,new2,1)
open(j,'w').write(t)
print('ok3')
