def leer_proc(ruta_rel):
    try:
        with open(f"/proc/{ruta_rel}", "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""

def leer_sys(ruta_rel):
    try:
        with open(f"/sys/{ruta_rel}", "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""

def resumen_memoria():
    contenido = leer_proc("meminfo")
    resultado = {"MemTotal": 0, "MemAvailable": 0}
    for linea in contenido.splitlines():
        if linea.startswith("MemTotal:"):
            partes = linea.split()
            if len(partes) >= 2:
                resultado["MemTotal"] = int(partes[1])
        elif linea.startswith("MemAvailable:"):
            partes = linea.split()
            if len(partes) >= 2:
                resultado["MemAvailable"] = int(partes[1])
    return resultado

def listar_cpuinfo_campos():
    contenido = leer_proc("cpuinfo")
    claves = set()
    for linea in contenido.splitlines():
        if ":" in linea:
            clave = linea.split(":", 1)[0].strip()
            if clave:
                claves.add(clave)
    return sorted(claves)
