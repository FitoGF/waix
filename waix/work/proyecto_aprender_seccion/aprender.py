import json
import time
import difflib

def firma_error(traza) -> str:
    """
    Normaliza el error y devuelve una string con la firma.
    Toma la última línea con un tipo de error, elimina rutas, números de línea
    y reemplaza números por 'N'.
    """
    if not traza:
        return ''
    
    lineas = traza.strip().split('\n')
    
    # Buscar la última línea que parezca un error (contiene 'Error:' o 'Exception:' o termina con dos puntos y mayúscula)
    ultima_linea_error = None
    for linea in reversed(lineas):
        linea = linea.strip()
        if not linea:
            continue
        # Patrones típicos de líneas de error en Python
        if re.search(r'(Error|Exception):', linea) or re.match(r'^[A-Z][a-zA-Z]*Error:', linea):
            ultima_linea_error = linea
            break
    
    if not ultima_linea_error:
        # Si no encuentra patrón claro, tomar la última línea no vacía
        for linea in reversed(lineas):
            if linea.strip():
                ultima_linea_error = linea.strip()
                break
    
    if not ultima_linea_error:
        return ''
    
    # Normalizar: eliminar rutas de archivos (archivo.py:123:)
    normalizada = re.sub(r'[^\s]+\.py:\d+:', '', ultima_linea_error)
    
    # Eliminar "line N" o "línea N"
    normalizada = re.sub(r'\b(line|línea)\s+\d+\b', 'line N', normalizada, flags=re.IGNORECASE)
    
    # Reemplazar números por N
    normalizada = re.sub(r'\b\d+\b', 'N', normalizada)
    
    # Limpiar espacios extra
    normalizada = ' '.join(normalizada.split())
    
    return normalizada

def es_repetido(codigo_nuevo, codigo_previo, firma_nueva, firmas_previas, umbral=0.9) -> bool:
    """
    Devuelve True si firma_nueva (no vacía) ya está en firmas_previas,
    o si difflib.SequenceMatcher(None, codigo_nuevo, codigo_previo).ratio() >= umbral.
    Si no, False.
    """
    if firma_nueva and firma_nueva in firmas_previas:
        return True
    
    if codigo_nuevo and codigo_previo:
        ratio = difflib.SequenceMatcher(None, codigo_nuevo, codigo_previo).ratio()
        if ratio >= umbral:
            return True
    
    return False

def normalizar_codigo(codigo: str) -> str:
    """
    Normaliza el código para comparación: elimina comentarios, docstrings,
    espacios en blanco extra y normaliza saltos de línea.
    """
    if not codigo:
        return ""
    
    lineas = []
    for linea in codigo.split('\n'):
        linea = linea.strip()
        if linea and not linea.startswith('#'):
            lineas.append(linea)
    
    return '\n'.join(lineas)

def codigo_duplicado(codigo_nuevo: str, codigo_previo: str, umbral: float = 0.95) -> bool:
    """
    Detecta si el código nuevo es sustancialmente igual al previo.
    """
    if not codigo_nuevo or not codigo_previo:
        return False
    
    norm_nuevo = normalizar_codigo(codigo_nuevo)
    norm_previo = normalizar_codigo(codigo_previo)
    
    if norm_nuevo == norm_previo:
        return True
    
    if codigo_nuevo and codigo_previo:
        ratio = difflib.SequenceMatcher(None, codigo_nuevo, codigo_previo).ratio()
        if ratio >= umbral:
            return True
    
    return False

def lecciones_relevantes(firma, lecciones) -> list:
    """
    Filtra las lecciones relevantes basándose en palabras clave de la firma.
    """
    if not firma:
        return []
    
    # Palabras vacías comunes en español
    palabras_vacias = {
        'de', 'la', 'que', 'el', 'en', 'y', 'a', 'los', 'las', 'un', 'una',
        'es', 'por', 'con', 'para', 'del', 'al', 'se', 'su', 'sus', 'lo',
        'le', 'les', 'me', 'te', 'nos', 'os', 'mi', 'tu', 'su', 'nuestro',
        'vuestro', 'este', 'esta', 'esto', 'ese', 'esa', 'eso', 'aquel',
        'aquella', 'aquello', 'aqui', 'alli', 'mas', 'menos', 'muy', 'tambien',
        'pero', 'si', 'no', 'o', 'u', 'ni', 'sino', 'como', 'cuando', 'donde',
        'quien', 'cual', 'cuanto', 'pues', 'pues', 'bien', 'mal', 'asi',
        'cada', 'todo', 'toda', 'todos', 'todas', 'otro', 'otra', 'otros',
        'otras', 'mismo', 'misma', 'mismos', 'mismas', 'tal', 'tan', 'casi',
        'basta', 'suficiente', 'necesario', 'importante', 'posible', 'imposible',
        'real', 'falso', 'verdadero', 'falso', 'nuevo', 'nueva', 'nuevos',
        'nuevas', 'viejo', 'vieja', 'viejos', 'viejas', 'grande', 'pequeño',
        'largo', 'corto', 'alto', 'bajo', 'fuerte', 'débil', 'rápido', 'lento'
    }
    
    # Extraer palabras clave de la firma
    firma_min = firma.lower()
    
    # Extraer códigos como 'u+2026'
    codigos = re.findall(r'u\+\d+', firma_min)
    
    # Extraer palabras normales (3 letras o más)
    palabras = re.findall(r'\b[a-záéíóúüñ]{3,}\b', firma_min)
    
    # Filtrar palabras vacías
    palabras_clave = [p for p in palabras if p not in palabras_vacias]
    
    # Combinar códigos y palabras clave
    todas_claves = set(codigos + palabras_clave)
    
    if not todas_claves:
        return []
    
    # Filtrar lecciones que compartan al menos una palabra clave
    relevantes = []
    for leccion in lecciones:
        leccion_min = str(leccion).lower()
        for clave in todas_claves:
            if clave in leccion_min:
                relevantes.append(leccion)
                break
    
    return relevantes


import ast
import re

# ... (código existente del paso 3, incluyendo es_repetido y otras funciones) ...

def decidir(historial) -> str:
    """
    Decide la siguiente acción basada en el historial de intentos.
    
    Args:
        historial: Lista de dicts {'codigo', 'firma'}. El último es el intento actual.
        
    Returns:
        'cambiar_enfoque' si el código es repetido o la firma ya apareció antes (< 3 veces).
        'pedir_ayuda' si la misma firma aparece 3 veces o más.
        'seguir' en otro caso o si la lista está vacía.
    """
    if not historial:
        return 'seguir'
    
    # Contar apariciones de la firma actual
    firma_actual = historial[-1]['firma']
    conteo_firmas = 0
    for intento in historial:
        if intento['firma'] == firma_actual:
            conteo_firmas += 1
    
    # Si la firma aparece 3 o más veces, pedir ayuda
    if conteo_firmas >= 3:
        return 'pedir_ayuda'
    
    # Si hay al menos 2 intentos, comparar el último con el anterior
    if len(historial) >= 2:
        codigo_anterior = historial[-2]['codigo']
        codigo_actual = historial[-1]['codigo']
        firma_anterior = historial[-2]['firma']
        firma_actual = historial[-1]['firma']
        
        # Usar es_repetido para comparar códigos
        if es_repetido(codigo_anterior, codigo_actual, firma_anterior, firma_actual):
            return 'cambiar_enfoque'
    
    # Si la firma ya apareció antes (pero menos de 3 veces)
    if conteo_firmas > 1:
        return 'cambiar_enfoque'
    
    return 'seguir'

def conservar_lo_aprobado(archivo_previo, archivo_nuevo, funciones_aprobadas) -> str:
    """
    Recupera funciones aprobadas que faltan en archivo_nuevo desde archivo_previo.
    
    Args:
        archivo_previo: Contenido del archivo anterior (str).
        archivo_nuevo: Contenido del archivo nuevo (str).
        funciones_aprobadas: Lista de nombres de funciones aprobadas.
        
    Returns:
        El contenido de archivo_nuevo con las funciones faltantes agregadas al principio.
    """
    # Parsear ambos archivos
    try:
        arbol_previo = ast.parse(archivo_previo)
        arbol_nuevo = ast.parse(archivo_nuevo)
    except SyntaxError:
        # Si no se puede parsear, devolver archivo_nuevo sin cambios
        return archivo_nuevo
    
    # Extraer funciones del archivo nuevo
    funciones_nuevas = {}
    for nodo in arbol_nuevo.body:
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funciones_nuevas[nodo.name] = nodo
    
    # Extraer funciones del archivo previo
    funciones_previas = {}
    for nodo in arbol_previo.body:
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funciones_previas[nodo.name] = nodo
    
    # Identificar funciones aprobadas que faltan en el nuevo
    funciones_faltantes = []
    for nombre in funciones_aprobadas:
        if nombre in funciones_previas and nombre not in funciones_nuevas:
            funciones_faltantes.append(nombre)
    
    if not funciones_faltantes:
        return archivo_nuevo
    
    # Generar el código de las funciones faltantes
    lineas_faltantes = []
    for nombre in funciones_faltantes:
        nodo = funciones_previas[nombre]
        # Usar ast.unparse si está disponible (Python 3.9+)
        try:
            codigo_funcion = ast.unparse(nodo)
            lineas_faltantes.append(codigo_funcion)
        except AttributeError:
            # Fallback para versiones anteriores
            import ast as ast_module
            # En versiones anteriores, necesitaríamos un unparser manual
            # Por ahora, omitimos esta función si no hay unparse
            pass
    
    if not lineas_faltantes:
        return archivo_nuevo
    
    # Agregar las funciones faltantes al principio del archivo nuevo
    codigo_faltante = '\n\n'.join(lineas_faltantes)
    
    # Insertar al principio, antes del primer import o def
    lineas_nuevas = archivo_nuevo.split('\n')
    
    # Encontrar la primera línea que no sea comentario o vacío
    indice_inicio = 0
    for i, linea in enumerate(lineas_nuevas):
        if linea.strip() and not linea.strip().startswith('#'):
            indice_inicio = i
            break
    
    # Insertar las funciones faltantes
    lineas_faltantes_lista = codigo_faltante.split('\n')
    lineas_nuevas[indice_inicio:indice_inicio] = lineas_faltantes_lista + ['']
    
    return '\n'.join(lineas_nuevas)


def tokens(s):
    return len(s) // 4


def ajustar_pedido(usuario, lecciones, err, max_tok=1800):
    todas = '\n'.join(lecciones)
    candidato = usuario + '\n\n' + todas
    if tokens(candidato) <= max_tok:
        return candidato
    
    # Encontrar la lección que comparte más palabras con err (case-insensitive)
    err_words = set(err.lower().split())
    mejor_leccion = ''
    max_comunes = -1
    for lec in lecciones:
        lec_words = set(lec.lower().split())
        comunes = len(err_words & lec_words)
        if comunes > max_comunes:
            max_comunes = comunes
            mejor_leccion = lec
    
    # Usar solo la mejor lección
    candidato = usuario + '\n\n' + mejor_leccion
    
    # Si no cabe, recortar la lección
    if tokens(candidato) > max_tok:
        # Calcular cuántos tokens disponibles para la lección
        # usuario + '\n\n' tiene tokens fijos
        prefijo = usuario + '\n\n'
        prefijo_tokens = tokens(prefijo)
        max_leccion_tokens = max_tok - prefijo_tokens
        if max_leccion_tokens <= 0:
            # No hay espacio para la lección, recortar usuario
            max_usuario_chars = max_tok * 4
            usuario_recortado = usuario[:max_usuario_chars]
            return usuario_recortado
        
        # Recortar la lección a max_leccion_tokens
        max_leccion_chars = max_leccion_tokens * 4
        mejor_leccion = mejor_leccion[:max_leccion_chars]
        candidato = prefijo + mejor_leccion
    
    # Si aún no cabe, recortar el final de usuario
    if tokens(candidato) > max_tok:
        # Calcular cuánto recortar de usuario
        # El candidato es usuario + '\n\n' + leccion
        # Necesitamos que tokens(usuario + '\n\n' + leccion) <= max_tok
        # tokens = len(s) // 4
        # len(usuario + '\n\n' + leccion) // 4 <= max_tok
        # len(usuario + '\n\n' + leccion) <= max_tok * 4
        
        max_total_chars = max_tok * 4
        sufijo = '\n\n' + mejor_leccion
        max_usuario_len = max_total_chars - len(sufijo)
        if max_usuario_len < 0:
            max_usuario_len = 0
        usuario = usuario[:max_usuario_len]
        candidato = usuario + '\n\n' + mejor_leccion
    
    return candidato


def firma(err):
    """
    Genera una firma normalizada para un error.
    Elimina nombres entre comillas y dígitos, convierte a minúsculas y colapsa espacios.
    """
    # Eliminar nombres entre comillas (simples o dobles)
    err = re.sub(r"['\"][^'\"]*['\"]", '', err)
    # Eliminar dígitos
    err = re.sub(r'\d+', '', err)
    # Convertir a minúsculas
    err = err.lower()
    # Colapsar espacios múltiples en uno solo
    err = re.sub(r'\s+', ' ', err)
    # Quitar espacios al inicio y final
    err = err.strip()
    return err


def puede_preguntar_causa(estado, firma, dia, tope=5):
    """
    Verifica si se puede preguntar la causa de un error, con un cupo diario separado.
    
    Args:
        estado: dict, estado global que contiene la clave 'causas'
        firma: str, la firma del error
        dia: str, el día actual
        tope: int, máximo de preguntas de causa por día (default 5)
    
    Returns:
        bool: True si se puede preguntar, False si no
    """
    # Inicializar estructura si no existe
    if 'causas' not in estado:
        estado['causas'] = {'dia': dia, 'usadas': [], 'cont': 0}
    
    causas = estado['causas']
    
    # Si cambió el día, reiniciar el contador pero mantener las firmas usadas
    if causas.get('dia') != dia:
        causas['dia'] = dia
        causas['cont'] = 0
        # No se limpia 'usadas' porque "keeps used firmas"
    
    # Verificar si la firma ya fue usada
    if firma in causas.get('usadas', []):
        return False
    
    # Verificar si se alcanzó el tope diario
    if causas.get('cont', 0) >= tope:
        return False
    
    # Marcar la firma como usada y aumentar el contador
    causas.setdefault('usadas', []).append(firma)
    causas['cont'] = causas.get('cont', 0) + 1
    
    return True


def repetido(historial, err):
    """
    Verifica si los últimos 3 errores en el historial son iguales a err.
    
    Args:
        historial: list, lista de errores anteriores
        err: str, el error actual
    
    Returns:
        bool: True si los últimos 3 errores son iguales a err, False si no
    """
    if not historial:
        return False
    
    # Verificar los últimos 3 errores
    ultimos = historial[-3:]
    return ultimos == [err] * 3


def nube_o_anota(msgs, disponible, chat, log_path, proyecto, paso):
    if disponible():
        return chat(msgs)
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(json.dumps({
            "evento": "nube_saltada",
            "motivo": "sin cupo",
            "proyecto": proyecto,
            "paso": paso,
            "t": time.time()
        }, ensure_ascii=False) + "\n")
    return None


def repetidos(f, historial):
    """
    Verifica si los últimos 3 errores en el historial son iguales a f.
    
    Args:
        f: str, el error actual
    
    Returns:
        bool: True si los últimos 3 errores son iguales a f, False si no
    """

    if not historial:
        return False

    # Verificar los últimos 3 errores
    ultimos = historial[-3:]
    
    for i in range(len(ultimos) - 2):
        if ultimos[i] == f and ultimos[i + 1] == f and ultimos[i + 2] == f:
            return True

    # Verificar si el error es igual a la última
    if ultimos[-1] != f:
        return False
    
    # Verificar si los últimos 3 errores son iguales a f
    for i in range(len(ultimos) - 2):
        if ultimos[i] == f and ultimos[i + 1] == f and ultimos[i + 2] == f:
            return True


def tras_fallo_local(ex, error_de, buscar_error, leccion_verificada) -> dict:
    det = ('local trabado: ' + str(ex))[:200]
    err = error_de(det)
    try:
        texto, fuente = buscar_error(err)
    except Exception:
        texto, fuente = '', ''
    if texto:
        leccion, ok = leccion_verificada(err, texto)
    else:
        leccion, ok = '', None
    return {'det': det, 'err': err, 'fuente': fuente, 'leccion': leccion, 'ok': ok}
