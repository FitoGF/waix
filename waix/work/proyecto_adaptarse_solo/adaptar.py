import re
import socket

def mem_mb(texto):
    m = re.search(r'MemAvailable:\s+(\d+)', texto)
    return int(m.group(1)) // 1024 if m else 0

def hay_red(host='1.1.1.1', puerto=53, timeout=2):
    try:
        s = socket.create_connection((host, puerto), timeout)
        s.close()
        return True
    except Exception:
        return False

def modo(ram_mb, red):
    if ram_mb < 500:
        return 'minimo'
    elif not red:
        return 'local'
    else:
        return 'normal'

def reintentar(f, veces=3):
    for _ in range(veces):
        try:
            return f()
        except Exception:
            continue
    return None

def plan(ram_mb, red, fallos):
    return {
        'modo': modo(ram_mb, red),
        'ctx': 1024 if ram_mb < 800 else 2048,
        'ayuda': True if fallos >= 3 and red else False
    }
