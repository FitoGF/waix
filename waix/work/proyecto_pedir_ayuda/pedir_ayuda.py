import time
import uuid
import json
import os
from datetime import datetime

TIPOS_VALIDOS = {'trabado', 'pausa', 'aprobacion', 'duda'}

def armar_pedido(tipo, intente, error, necesito, ahora=None) -> dict:
    if tipo not in TIPOS_VALIDOS:
        raise ValueError(f"tipo inválido: {tipo}")
    
    if ahora is None:
        hora = datetime.now().isoformat()
        ts = time.time()
    else:
        hora = datetime.fromtimestamp(ahora).isoformat()
        ts = ahora

    error_str = str(error)[:500]

    return {
        "hora": hora,
        "de": "waix",
        "tipo": tipo,
        "intente": intente,
        "error": error_str,
        "necesito": necesito,
        "id": str(uuid.uuid4()),
        "ts": ts
    }


def cuando_pedir(paso) -> bool:
    if paso.get('racha', 0) >= 3:
        return True

    if paso.get('pistas_dadas', 0) >= 3:
        return True

    return False


def pedir(pedido, ruta_jsonl, enviar=None):
    ts_actual = pedido.get("ts", time.time())
    tipo_actual = pedido.get("tipo")
    error_actual = pedido.get("error")

    # Leer archivo existente si existe
    if os.path.exists(ruta_jsonl):
        with open(ruta_jsonl, 'r', encoding='utf-8') as f:
            for linea in f:
                linea = linea.strip()
                if not linea:
                    continue

                try:
                    reg = json.loads(linea)
                except json.JSONDecodeError:
                    continue
                
                # Verificar si es el mismo tipo y error
                if reg.get("tipo") == tipo_actual and reg.get("error") == error_actual:

                    ts_previo = reg.get("ts", 0)

                    # Si es de hace menos de 1 hora (3600 segundos)
                    if ts_actual - ts_previo < 3600:
                        return False

    # Es nuevo: agregar al archivo
    with open(ruta_jsonl, 'a', encoding='utf-8') as f:
        f.write(json.dumps(pedido, ensure_ascii=False) + "\n")

    # Si enviar no es None, llamarlo con texto corto
    if enviar is not None:
        texto = f"🆘 {pedido.get('tipo', 'ayuda')}: {pedido.get('intente', '')} | Error: {str(pedido.get('error', ''))[:100]}"
        if len(texto) > 400:
            texto = texto[:397] + "..."
        enviar(texto)

