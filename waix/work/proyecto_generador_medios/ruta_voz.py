import voz

def responder(texto):
    if texto.startswith('/voz '):
        resto = texto[5:]
        ruta = voz.a_medios(resto)
        return {'ok': True, 'ruta': ruta, 'texto': resto}
    return None

def api_voz(cuerpo):
    if not cuerpo or 'texto' not in cuerpo or not cuerpo['texto']:
        return {'ok': False, 'error': 'falta texto'}
    ruta = voz.a_medios(cuerpo['texto'])
    nombre = ruta.split('/')[-1]
    return {'ok': True, 'url': '/work/medios/' + nombre}
