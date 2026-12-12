import json
import os

def progreso(carpeta):
    proyectos = []
    for nombre_archivo in os.listdir(carpeta):
        if not nombre_archivo.endswith('.json'):
            continue
        ruta = os.path.join(carpeta, nombre_archivo)
        try:
            with open(ruta, 'r', encoding='utf-8') as f:
                datos = json.load(f)
        except (json.JSONDecodeError, OSError):
            continue
        
        if datos.get('estado') != 'activo':
            continue
            
        slug = datos.get('slug')
        pasos = datos.get('pasos', [])
        total = len(pasos)
        
        # Encontrar el primer paso pendiente o el último id
        paso_actual_id = None
        for p in pasos:
            if p.get('estado') == 'pendiente':
                paso_actual_id = p.get('id')
                break
        if paso_actual_id is None:
            if pasos:
                paso_actual_id = pasos[-1].get('id')
            else:
                paso_actual_id = 0
                
        # Determinar estado
        espera_usuario = datos.get('espera_usuario', False)
        if espera_usuario:
            estado = 'esperando'
        else:
            # Buscar el paso actual para verificar racha
            racha = 0
            for p in pasos:
                if p.get('id') == paso_actual_id:
                    racha = p.get('racha', 0)
                    break
            if racha >= 3:
                estado = 'trabado'
            else:
                estado = 'en curso'
                
        # Encontrar ultimo paso con ult_t
        ultimo_info = None
        pasos_con_ult_t = [p for p in pasos if 'ult_t' in p and p['ult_t'] is not None]
        if pasos_con_ult_t:
            ultimo_paso = max(pasos_con_ult_t, key=lambda x: x['ult_t'])
            ultimo_info = {
                'paso': ultimo_paso.get('id'),
                'res': ultimo_paso.get('ult_res')
            }
            
        proyectos.append({
            'nombre': slug,
            'paso': paso_actual_id,
            'total': total,
            'estado': estado,
            'ultimo': ultimo_info
        })
        
    return sorted(proyectos, key=lambda x: x['nombre'])

def lecciones_dia(texto_md, fecha):
    verificadas = 0
    sin_verificar = 0
    prefijo = f'- [{fecha}'
    for linea in texto_md.splitlines():
        if linea.startswith(prefijo):
            if '[verificada]' in linea:
                verificadas += 1
            elif '[sin verificar]' in linea:
                sin_verificar += 1
    return {'verificadas': verificadas, 'sin_verificar': sin_verificar}
