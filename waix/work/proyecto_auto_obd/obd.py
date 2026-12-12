def pid_rpm(resp):
    parts = resp.strip().split()
    if len(parts) < 4:
        raise ValueError("Respuesta debe tener al menos 4 bytes hex")
    a = int(parts[2], 16)
    b = int(parts[3], 16)
    return (a * 256 + b) // 4

def pid_velocidad(resp):
    parts = resp.strip().split()
    if len(parts) < 3:
        raise ValueError("Respuesta debe tener al menos 3 bytes hex")
    a = int(parts[2], 16)
    return a

def pid_temp(resp):
    parts = resp.strip().split()
    if len(parts) < 3:
        raise ValueError("Respuesta debe tener al menos 3 bytes hex")
    a = int(parts[2], 16)
    return a - 40
