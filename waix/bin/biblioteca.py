#!/usr/bin/env python3
# 24/11 grok-bot: biblioteca = repositorio de TODOS los manuales y diccionarios de Waix.
# Uso: biblioteca.py listar | donde <palabra> | agregar <ruta> <tema> [indispensable|complementario] | quitar <ruta> | nivel <ruta> <nivel> | actualizar
import json, os, sys, glob, time
W = os.path.expanduser('~/waix'); CAT = os.path.join(W, 'modulos', 'biblioteca.json')
def nentr(p):
    try:
        if p.endswith('.json'):
            d = json.load(open(p)); return len(d) if not isinstance(d, dict) else len(d.get('entradas', d))
        if os.path.isdir(p): return len([f for f in os.listdir(p) if not '.bak' in f])
        return sum(1 for l in open(p, errors='ignore') if l.startswith('#'))
    except Exception: return None
def propuesta():
    E = []
    def add(r, tipo, tema, nivel):
        if os.path.exists(os.path.join(W, r)): E.append(dict(ruta=r, tipo=tipo, tema=tema, nivel=nivel, activo=True))
    add('bin/diccionario_normas.json','normas','identidad y normas','indispensable')
    add('bin/diccionario_manual.json','manual','capacidades: cuando y como usarlas','indispensable')
    add('bin/diccionario.json','diccionario','funciones y herramientas propias','indispensable')
    add('bin/errores.json','errores','errores generales','indispensable')
    add('conocimiento/lecciones.md','lecciones','lecciones aprendidas','indispensable')
    add('modulos/razonamiento','manual','logica, interiorizacion, concordancia, analitica','indispensable')
    for f in sorted(glob.glob(W+'/bin/*.json')):
        b = os.path.basename(f)
        if '.bak' in b: continue
        for pre, tipo in (('diccionario_','diccionario'),('errores_','errores'),('buenas_practicas_','buenas_practicas')):
            if b.startswith(pre):
                lang = b[len(pre):-5]
                if lang in ('normas','manual'): break
                if lang == 'arquitectura': add('bin/'+b, tipo, 'arquitectura de proyectos', 'complementario'); break
                add('bin/'+b, tipo, 'lenguaje '+lang, 'indispensable_por_lenguaje'); break
        if b.startswith('biblioteca_'): add('bin/'+b, 'tema', b[11:-5], 'complementario')
    add('modulos/arquitectura_proyectos.md','manual','arquitectura de proyectos','complementario')
    add('modulos/bases_3d','manual','3D: proyeccion, luz, textura, animacion','complementario')
    add('modulos/guia_dibujo_capas.md','manual','dibujo por capas','complementario')
    add('modulos/siluetas','diccionario','siluetas de referencia','complementario')
    add('modulos/dibujo','manual','dibujo','complementario')
    return E
def cargar():
    return json.load(open(CAT)) if os.path.exists(CAT) else None
def guardar(c):
    if os.path.exists(CAT): os.replace(CAT, CAT + '.bak-' + time.strftime('%m%d%H%M'))
    for e in c['estantes']: e['entradas'] = nentr(os.path.join(W, e['ruta']))
    c['actualizado'] = time.strftime('%Y-%m-%dT%H:%M'); json.dump(c, open(CAT,'w'), ensure_ascii=False, indent=1)
a = sys.argv[1:] or ['listar']; c = cargar()
if c is None or a[0] == 'actualizar':
    old = {e['ruta']: e for e in (c or {}).get('estantes', [])}
    nuevos = [old.get(e['ruta'], e) for e in propuesta()]
    rutas = {e['ruta'] for e in nuevos}; nuevos += [e for r, e in old.items() if r not in rutas]
    c = dict(descripcion='Biblioteca de Waix: lugar unico para ubicar, modificar, agregar y quitar sus conocimientos externos (manuales y diccionarios).',
             niveles=dict(indispensable='se consulta siempre; sin esto Waix no funciona bien',
                          indispensable_por_lenguaje='indispensable solo cuando trabaja en ese lenguaje',
                          complementario='se consulta solo si el tema lo pide'),
             estado='propuesta, falta confirmar con FitoGF', estantes=nuevos); guardar(c)
if a[0] == 'listar':
    for n in ('indispensable','indispensable_por_lenguaje','complementario'):
        es = [e for e in c['estantes'] if e['nivel'] == n]; print('==', n, len(es))
        for e in es: print(' ', 'x' if not e.get('activo', True) else '-', e['ruta'], '|', e['tema'], '|', e.get('entradas'))
elif a[0] == 'donde':
    p = a[1].lower()
    for e in c['estantes']:
        q = os.path.join(W, e['ruta']); fs = [q] if os.path.isfile(q) else glob.glob(q + '/*')
        for f in fs:
            try:
                if p in open(f, errors='ignore').read().lower(): print(e['ruta'], '->', os.path.relpath(f, W))
            except Exception: pass
elif a[0] == 'agregar':
    c['estantes'].append(dict(ruta=a[1], tipo='tema', tema=a[2], nivel=a[3] if len(a) > 3 else 'complementario', activo=True)); guardar(c); print('agregado')
elif a[0] == 'quitar':  # no borra el archivo: solo lo deja inactivo
    for e in c['estantes']:
        if e['ruta'] == a[1]: e['activo'] = False
    guardar(c); print('inactivo (archivo intacto)')
elif a[0] == 'nivel':
    for e in c['estantes']:
        if e['ruta'] == a[1]: e['nivel'] = a[2]
    guardar(c); print('nivel cambiado')
