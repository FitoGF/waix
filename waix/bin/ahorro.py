import json
import os
from datetime import datetime

def activar(ruta_flag, apagar_modelo, reposo_off):
    with open(ruta_flag, 'w') as f:
        json.dump({"on": True, "t": datetime.now().isoformat()}, f)
    reposo_off()
    apagar_modelo()

def desactivar(ruta_flag, reposo_on):
    with open(ruta_flag, 'w') as f:
        json.dump({"on": False}, f)
    reposo_on()

def activo(ruta_flag) -> bool:
    if not os.path.exists(ruta_flag):
        return False
    try:
        with open(ruta_flag, 'r') as f:
            data = json.load(f)
        return data.get("on", False)
    except (json.JSONDecodeError, IOError):
        return False
