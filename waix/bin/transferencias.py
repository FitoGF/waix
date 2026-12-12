#!/data/data/com.termux/files/usr/bin/python
# GROK 05/12: progreso de subidas/descargas (rclone, curl, wget...) -> ~/waix/www/transferencias.json (pedido FitoGF 12:41)
# rclone con --stats 3s --stats-one-line --stats-log-level NOTICE da % exacto (lo lee del log de errores del proceso);
# sin eso se muestra solo archivo + velocidad. Se apaga creando ~/waix/work/transferencias.off
import os, re, json, time, sys
OUT = os.path.expanduser('~/waix/www/transferencias.json')
OFF = os.path.expanduser('~/waix/work/transferencias.off')
PROGS = {'rclone','curl','wget','aria2c','scp','rsync','git-remote-http','git-remote-https'}
STAT = re.compile(r'([\d.]+ ?[KMGT]?i?B) / ([\d.]+ ?[KMGT]?i?B), (\d+)%, ([\d.]+ ?[KMGT]?i?B/s), ETA (\S+)')
U = {'B':1,'KiB':1024,'MiB':1024**2,'GiB':1024**3,'TiB':1024**4,'KB':1000,'MB':1000**2,'GB':1000**3}
prev = {}
def nb(s):
    m = re.match(r'([\d.]+) ?(\w+)', s)
    return int(float(m.group(1)) * U.get(m.group(2).replace('/s',''), 1)) if m else 0
def leer(p, n):
    try: return open('/proc/%s/%s' % (p, n)).read()
    except Exception: return ''
def proc(p):
    raw = open('/proc/%s/cmdline' % p, 'rb').read().split(b'\0')
    args = [a.decode('utf-8','replace') for a in raw if a]
    if not args: return None
    if 'linker' in os.path.basename(args[0]) and len(args) > 1: args = args[1:]
    while len(args) > 1 and os.path.basename(args[1]) == os.path.basename(args[0]): args = args[1:]
    prog = os.path.basename(args[0])
    if prog not in PROGS: return None
    pos = [a for a in args[1:] if not a.startswith('-')]
    tipo = 'sube'
    if prog == 'rclone':
        if len(pos) < 3 or pos[0] not in ('copy','sync','copyto','move','moveto','copyurl','bisync'): return None
        tipo = 'baja' if (':' in pos[1] and not pos[1].startswith('/')) else 'sube'
    elif prog in ('curl','wget','aria2c','git-remote-http','git-remote-https'):
        tipo = 'baja' if not any(a in ('-T','--upload-file','-F','--data-binary') for a in args) else 'sube'
    nombre, size, fpos = None, None, None
    try: fds = os.listdir('/proc/%s/fd' % p)
    except Exception: fds = []
    errlog = None
    for fd in fds:
        try: path = os.readlink('/proc/%s/fd/%s' % (p, fd))
        except Exception: continue
        if fd == '2' and path.startswith('/') and os.path.isfile(path): errlog = path
        if fd in ('0', '1', '2'): continue
        if not path.startswith('/') or path.startswith(('/proc','/dev','/sys','/apex','/system')): continue
        if path.endswith(('.so','.json','.conf','.lock','.log','.txt','.tmp')) or not os.path.isfile(path): continue
        try: s = os.path.getsize(path)
        except Exception: continue
        if size is None or s > size:
            nombre, size = os.path.basename(path), s
            try: fpos = int(leer(p, 'fdinfo/%s' % fd).split('pos:')[1].split()[0])
            except Exception: fpos = None
    r = {'pid': int(p), 'prog': prog, 'tipo': tipo, 'nombre': nombre or (pos[1] if len(pos) > 1 else prog),
         'hecho': None, 'total': None, 'pct': None, 'vel': 0, 'eta': None}
    if errlog:
        try:
            if time.time() - os.path.getmtime(errlog) < 20:
                f = open(errlog, 'rb'); f.seek(max(0, os.path.getsize(errlog) - 6000)); t = f.read().decode('utf-8','replace')
                m = None
                for m in STAT.finditer(t): pass
                if m:
                    r.update(hecho=nb(m.group(1)), total=nb(m.group(2)), pct=int(m.group(3)), vel=nb(m.group(4)), eta=m.group(5))
                    return r
        except Exception: pass
    io = leer(p, 'io'); campo = 'wchar' if tipo == 'sube' else 'rchar'
    try: c = int(io.split(campo + ':')[1].split()[0])
    except Exception: c = None
    if c is not None:
        t = time.time(); k = p
        if k in prev and t > prev[k][1]: r['vel'] = int(max(0, (c - prev[k][0]) / (t - prev[k][1])))
        prev[k] = (c, t)
    if tipo == 'baja' and size: r['hecho'] = size
    elif size and fpos is not None:
        # GROK 06/12 (FitoGF 11:11 «por qué no muestra %»): rclone tambien da % por lo leido del archivo local
        r.update(hecho=min(fpos, size), total=size, pct=min(100, int(100 * fpos / size)))
        if fpos >= size: r['estado'] = 'esperando respuesta del destino'
    if r['pct'] is None and prog == 'rclone' and not size: r['estado'] = 'comparando con Drive (todavía sin datos que medir)'
    return r
def scan():
    act = []
    for p in os.listdir('/proc'):
        if not p.isdigit(): continue
        try:
            r = proc(p)
            if r and not any(x['nombre'] == r['nombre'] and x['tipo'] == r['tipo'] for x in act): act.append(r)
        except Exception: pass
    return act
def main():
    vacio = False
    while True:
        a = [] if os.path.exists(OFF) else scan()
        if a or not vacio:
            tmp = OUT + '.tmp'
            with open(tmp, 'w') as f: json.dump({'actualizado': int(time.time()), 'activos': a}, f, ensure_ascii=False)
            os.replace(tmp, OUT)
        vacio = not a
        time.sleep(2 if a else 5)
if __name__ == '__main__':
    if '--una' in sys.argv:
        scan(); time.sleep(3); print(json.dumps(scan(), ensure_ascii=False))
    else:
        open(os.path.expanduser('~/waix/work/transferencias.pid'), 'w').write(str(os.getpid()))
        main()
