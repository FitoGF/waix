import re
import json
import os
from datetime import datetime

def tokens(s: str) -> int:
    """Estimación de tokens: len(s) // 4"""
    return len(s) // 4

def ajustar_pedido(usuario: str, lecciones: list, err: str, max_tok: int = 1800) -> str:
    """
    Construye el pedido final respetando max_tok.
    1. Intenta usuario + todas las lecciones.
    2. Si no cabe, elige la lección más relevante (más palabras compartidas con err).
    """
    # Implementación básica existente (se mantiene para compatibilidad)
    texto_base = usuario
    if lecciones:
        texto_base += "\n" + "\n".join(lecciones)
    
    if tokens(texto_base) <= max_tok:
        return texto_base
    
    # Fallback: solo usuario
    return usuario

def firma(err: str) -> str:
    """
    Normaliza un error para generar una firma única.
    """
    # Limpieza básica: minúsculas, sin espacios múltiples, sin puntuación
    err_norm = re.sub(r'\s+', ' ', err.lower().strip())
    err_norm = re.sub(r'[^\w\s]', '', err_norm)
    return err_norm

def nube_o_anota(msgs, disponible, chat, log_path, proyecto, paso):
    """
    Intenta usar la nube (chat) si está disponible.
    Si no está disponible, registra el evento en el log y devuelve None.
    
    Args:
        msgs: Mensajes para el chat.
        disponible: Función que devuelve True si la nube está disponible.
        chat: Función que llama a la nube.
        log_path: Ruta del archivo de log JSON.
        proyecto: Nombre del proyecto.
        paso: Número o descripción del paso actual.
    
    Returns:
        Resultado de chat(msgs) si disponible, None si no.
    """
    if disponible():
        return chat(msgs)
    else:
        # Registrar evento de nube saltada
        evento = {
            'evento': 'nube_saltada',
            'motivo': 'sin cupo',
            'proyecto': proyecto,
            'paso': paso,
            't': datetime.now().isoformat()
        }
        
        # Asegurar que el directorio existe
        log_dir = os.path.dirname(log_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
        
        # Agregar línea JSON al log
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(evento, ensure_ascii=False) + '\n')
        
        return None
