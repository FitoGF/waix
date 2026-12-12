import json, os, re
from collections import Counter

BASE = os.path.expanduser('~/waix/modulos')
idx_path = os.path.join(BASE, 'indice.json')

with open(idx_path, encoding='utf-8') as f:
    indice = json.load(f)

def extract_names(data):
    """Extrae nombres reales de un diccionario (campo name o pattern)."""
    names = []
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                n = item.get('name') or item.get('pattern') or ''
                if n:
                    names.append(str(n))
    elif isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, dict):
                n = v.get('name') or v.get('pattern') or k
                if n:
                    names.append(str(n))
            else:
                names.append(str(k))
    return names

def top_words(names, n=10):
    """Toma las n palabras más frecuentes de los nombres, sin stopwords."""
    stop = set('a e en el la los las de del y o u que para con sin por al a la lo se su sus es son era eran fue fueron ha he han hay ser estar tener puede puede puede not is the of to an as on was has in at by be it or and for are this with no vac'.split())
    words = []
    for nm in names:
        # separar por no-alphanum
        parts = re.split(r'[^a-zA-Z0-9_]+', nm.lower())
        for p in parts:
            if p and p not in stop and len(p) > 1:
                words.append(p)
    c = Counter(words)
    return [w for w, _ in c.most_common(n)]

def make_desc(archivo, tipo, lang):
    if tipo == 'errores':
        return f'Errores frecuentes de {lang} con causa y solución.'
    elif tipo == 'buenas':
        return f'Buenas prácticas de programación en {lang}: sintaxis y prevención de errores.'
    elif tipo == 'manual':
        return 'Manual de capacidades de Waix: herramientas y cómo usarlas.'
    elif lang == 'normas':
        return 'Normas e identidad de Waix: permisos y reglas.'
    else:
        return f'Diccionario de {lang}: comandos y patrones.'

# 17/11 cursor-waix-1: descubrir buenas_practicas_*.json que falten en el índice
_exist = {os.path.abspath(e.get('archivo','')) for e in indice}
for _bp in sorted(os.listdir(os.path.expanduser('~/waix/bin'))):
    if not (_bp.startswith('buenas_practicas_') and _bp.endswith('.json')): continue
    _abs = os.path.abspath(os.path.join(os.path.expanduser('~/waix/bin'), _bp))
    if _abs in _exist: continue
    indice.append({'nombre': os.path.splitext(_bp)[0], 'archivo': _abs, 'palabras_clave': [], 'descripcion': ''})
    _exist.add(_abs)

# 24/11 grok-bot: descubrir también los estantes biblioteca_*.json (complementarios) que falten en el índice
for _bb in sorted(os.listdir(os.path.expanduser('~/waix/bin'))):
    if not (_bb.startswith('biblioteca_') and _bb.endswith('.json')) or '.bak' in _bb: continue
    _abs = os.path.abspath(os.path.join(os.path.expanduser('~/waix/bin'), _bb))
    if _abs in _exist: continue
    indice.append({'nombre': os.path.splitext(_bb)[0], 'archivo': _abs, 'palabras_clave': [], 'descripcion': 'Biblioteca (complementario): ' + _bb[11:-5].replace('_', ' ') + '.'})
    _exist.add(_abs)

nuevos = []
for entrada in indice:
    archivo = entrada['archivo']
    nombre = entrada['nombre']
    # determinar tipo y lenguaje
    base = os.path.basename(archivo)
    tipo = 'errores' if base.startswith('errores') else ('buenas' if base.startswith('buenas_practicas') else ('manual' if 'manual' in base else 'diccionario'))
    stem = os.path.splitext(base)[0]  # 08/11: sin .json, para no confundir con js
    partes = stem.split('_', 1)
    lang = partes[1] if len(partes) > 1 else 'general'
    nombre = stem  # nombre único: diccionario_bash, errores_bash

    try:
        with open(archivo, encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f'AVISO: no pude leer {archivo}: {e}')
        data = []

    names = extract_names(data)
    words = top_words(names, 10)
    if not words:
        words = ['general']

    # 27/11 grok-bot: conectores_grok usa sus propias palabras clave
    if stem == 'conectores_grok' or base == 'conectores_grok.json':
        words = []
        for _e in data if isinstance(data, list) else []:
            for _k in (_e.get('keywords') or []) if isinstance(_e, dict) else []:
                if isinstance(_k, str) and _k.lower() not in {w.lower() for w in words}:
                    words.append(_k)
        words = words or ['conector', 'consejo']
        desc = entrada.get('descripcion') or 'Conectores del mentor GROK: cuándo pedirlos por el Consejo y sus límites.'
        nombre = 'conectores_grok'


    desc = make_desc(archivo, tipo, lang)
    if base.startswith('biblioteca_') and isinstance(data, list):  # 24/11 grok-bot: la biblioteca usa sus propias palabras clave
        words = []
        for _e in data:
            for _k in (_e.get('keywords') or []) if isinstance(_e, dict) else []:
                if isinstance(_k, str) and _k not in words: words.append(_k)
        words = words or ['biblioteca']
        desc = entrada.get('descripcion') or desc
    nuevos.append({
        'nombre': nombre,
        'archivo': archivo,
        'palabras_clave': words,
        'descripcion': desc
    })
    print(f'{base}: {len(names)} nombres -> {words}')

import shutil; shutil.copy2(idx_path, idx_path + '.bak')
with open(idx_path, 'w', encoding='utf-8') as f:
    json.dump(nuevos, f, ensure_ascii=False, indent=2)

print(f'\nTotal entradas: {len(nuevos)}')
