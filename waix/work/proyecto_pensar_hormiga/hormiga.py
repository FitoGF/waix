import re
import json
import os

def dividir(tarea):
    if not isinstance(tarea, str):
        return []
    
    parts = re.split(r';| and | then |\.', tarea)
    
    result = []
    for part in parts:
        p = part.strip()
        
        if p.startswith('then '):
            p = p[len('then '):].strip()
            
        if p:
            result.append(p)
            
    return result

def claves(err, n=2):
    if not isinstance(err, str):
        return []
    
    keywords = []
    
    exc_matches = re.findall(r'\b\w+(?:Error|Exception)\b', err)
    for m in exc_matches:
        if m not in keywords:
            keywords.append(m)
            
    quote_matches = re.findall(r"'([^']*)'", err)
    for m in quote_matches:
        if m not in keywords:
            keywords.append(m)
            
    return keywords[:n]

def buscar(cl, dic='diccionario.json', errs='errores.json'):
    # Load errors
    errs_data = []
    if os.path.exists(errs):
        try:
            with open(errs, 'r', encoding='utf-8') as f:
                errs_data = json.load(f)
        except (json.JSONDecodeError, IOError):
            errs_data = []
    if not isinstance(errs_data, list):
        errs_data = []

    # Load dictionary
    dic_data = []
    if os.path.exists(dic):
        try:
            with open(dic, 'r', encoding='utf-8') as f:
                dic_data = json.load(f)
        except (json.JSONDecodeError, IOError):
            dic_data = []
    if not isinstance(dic_data, list):
        dic_data = []

    # Check errors first
    if cl:
        text_to_search = ' '.join(cl).lower()
        for entry in errs_data:
            if not isinstance(entry, dict):
                continue
            pattern = entry.get('pattern', '')
            if pattern:
                try:
                    if re.search(pattern, text_to_search, re.IGNORECASE):
                        cause = entry.get('cause', '')
                        fix = entry.get('fix', '')
                        return (cause + ' ' + fix, 'errores')
                except re.error:
                    pass

    # Check dictionary
    if cl:
        cl_lower = [c.lower() for c in cl]
        for entry in dic_data:
            if not isinstance(entry, dict):
                continue
            name = entry.get('name', '')
            keywords = entry.get('keywords', [])
            if not isinstance(keywords, list):
                keywords = []
            
            # Check if name matches any key in cl
            if name and name.lower() in cl_lower:
                does = entry.get('does', '')
                return (name + ': ' + does, 'diccionario')
            
            # Check if any keyword matches any key in cl
            for kw in keywords:
                if isinstance(kw, str) and kw.lower() in cl_lower:
                    does = entry.get('does', '')
                    return (name + ': ' + does, 'diccionario')

    return ('', '')

def anotar(tipo, cl, fuente, ruta='rastro.json'):
    data = {}
    if os.path.exists(ruta):
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            data = {}
    
    if not isinstance(data, dict):
        data = {}
    
    if tipo not in data or not isinstance(data[tipo], list):
        data[tipo] = []
    
    data[tipo].append({'claves': cl, 'fuente': fuente})
    
    with open(ruta, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def mejor(tipo, ruta='rastro.json'):
    data = {}
    if os.path.exists(ruta):
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            data = {}
    
    if not isinstance(data, dict):
        data = {}
    
    registros = data.get(tipo, [])
    if not isinstance(registros, list):
        return None
    
    if not registros:
        return None
    
    min_len = float('inf')
    best_claves = None
    
    for reg in registros:
        if not isinstance(reg, dict):
            continue
        cl = reg.get('claves', [])
        if not isinstance(cl, list):
            continue
        if len(cl) < min_len:
            min_len = len(cl)
            best_claves = cl
    
    return best_claves


def pensar(err, dic='diccionario.json', errs='errores.json', ruta='rastro.json'):
    k = claves(err)
    tipo = k[0] if k else 'desconocido'
    
    paths = []
    m = mejor(tipo, ruta)
    if m is not None:
        paths.append(m)
    if k:
        paths.append(k[:1])
        if len(k) >= 2:
            paths.append(k[:2])
    
    for path in paths:
        texto, fuente = buscar(path, dic, errs)
        if texto:
            anotar(tipo, path, fuente, ruta)
            return {'texto': texto, 'fuente': fuente, 'claves': path}
    
    return {'texto': '', 'fuente': '', 'claves': []}
