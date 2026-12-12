def viabilidad(ruta='/proc/meminfo', modelo_mb=1500):
    mem_available_kb = 0
    swap_free_kb = 0
    with open(ruta, 'r') as f:
        for line in f:
            if line.startswith('MemAvailable:'):
                mem_available_kb = int(line.split()[1])
            elif line.startswith('SwapFree:'):
                swap_free_kb = int(line.split()[1])
    ram_libre_mb = mem_available_kb // 1024
    swap_libre_mb = swap_free_kb // 1024
    return {
        'ram_libre_mb': ram_libre_mb,
        'swap_libre_mb': swap_libre_mb,
        'modelo_mb': modelo_mb,
        'alcanza': ram_libre_mb >= modelo_mb
    }
