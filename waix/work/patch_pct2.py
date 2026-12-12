import os
p=os.path.expanduser('~/waix/bin/transferencias.py')
s=open(p).read()
old="""        if fd == '2' and path.startswith('/') and os.path.isfile(path): errlog = path
"""
new=old+"""        if fd in ('0', '1', '2'): continue
"""
if "if fd in ('0', '1', '2')" not in s:
    assert old in s; s=s.replace(old,new); open(p,'w').write(s)
print('ok2')
