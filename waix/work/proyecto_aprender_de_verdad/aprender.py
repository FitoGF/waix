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
