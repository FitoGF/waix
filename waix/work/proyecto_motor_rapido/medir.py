import requests
import json

def aprobar(gen_antes, gen_despues, ram_libre_mb) -> bool:
    """
    Devuelve True solo si gen_despues >= gen_antes * 0.95 y ram_libre_mb > 500.
    """
    return gen_despues >= gen_antes * 0.95 and ram_libre_mb > 500

def medir(url):
    """
    Realiza un pedido fijo (max_tokens=64, temperature=0) a la URL dada
    y devuelve timings['predicted_per_second'].
    """
    payload = {
        "prompt": "Hola",
        "max_tokens": 64,
        "temperature": 0
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        # Extraer predicted_per_second de los timings
        timings = data.get('timings', {})
        predicted_per_second = timings.get('predicted_per_second', 0.0)
        
        return predicted_per_second
    except Exception as e:
        # Si hay error, devolver 0.0 o lanzar excepción según convenga
        # Para robustez, devolvemos 0.0 en caso de fallo
        return 0.0
