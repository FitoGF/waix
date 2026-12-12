import subprocess
import time
import json
import os
import sys


def tailscale_arriba(run=subprocess.run) -> bool:
    try:
        res = run(
            ["ping", "-c1", "-W2", "100.100.100.100"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=10
        )
        if res.returncode == 0:
            return True
    except Exception:
        pass

    try:
        res = run(
            ["ip", "addr"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=10
        )
        out = res.stdout
        if isinstance(out, bytes):
            out = out.decode("utf-8", errors="ignore")
        if "tun" in out or "inet 100." in out:
            return True
    except Exception:
        pass

    return False



def decidir_aviso(estado, ahora_ts, hora_local) -> str:
    if "caido_desde" not in estado:
        return "nada"
    try:
        caido = float(estado["caido_desde"])
        ahora_n = float(ahora_ts)
        hora = int(hora_local)
    except (TypeError, ValueError):
        return "nada"
    if ahora_n - caido < 600:
        return "nada"
    if estado.get("aviso_pendiente"):
        if 7 <= hora <= 22:
            estado.pop("aviso_pendiente", None)
            estado["avisado"] = True
            return "enviar"
        return "nada"
    if estado.get("avisado"):
        return "nada"
    if hora >= 23 or hora < 7:
        estado["aviso_pendiente"] = True
        return "guardar"
    estado["avisado"] = True
    return "enviar"

def chequeo(estado_path):
    estado = open(estado_path, 'r').read().strip()
    
    if len(estado) == 0:
        return "nada"
    
    caido_desde = int(time.time()) - float(len(estado)) / 60
    
    if caido_desde >= 1200: 
        return "guardar" # Si está caído hace más de una hora y se ha avisado, guardo el aviso.
    
    if estado.startswith("madrugada"):
        return "enviar"
    
    if len(estado) > 7 and (len(estado) >= 23 or len(estado) <= 6):
        return "enviar" # Si hay 'aviso_pendiente' y la hora_local está entre 7 y 22, envío.
    
    return "nada"


if __name__ == '__main__':
    estado_path = os.path.expanduser('~/.waix/tailscale_estado.json')
    resultado = chequeo(estado_path)
    print(resultado)
