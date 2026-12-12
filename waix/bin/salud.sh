#!/usr/bin/env bash

echo "=== SALUD DEL SISTEMA ==="
echo ""

# 1. RAM
echo "--- Memoria RAM ---"
free -h 2>/dev/null || free -m
echo ""

# 2. Batería
echo "--- Batería ---"
if command -v termux-battery-status >/dev/null 2>&1; then
    termux-battery-status 2>/dev/null || echo "termux-battery-status falló o sin permisos"
else
    echo "termux-battery-status no disponible"
fi
echo ""

# 3. Servicios
echo "--- Estado de Servicios ---"

# llama-server (puerto 8080)
if curl -s -o /dev/null -w "%{http_code}" --connect-timeout 2 http://127.0.0.1:8080/health 2>/dev/null | grep -q "200"; then
    echo "[OK] llama-server (puerto 8080): Activo (HTTP 200)"
elif pgrep -f "llama-server" >/dev/null; then
    echo "[WARN] llama-server: Proceso corriendo pero puerto 8080 no responde HTTP 200"
else
    echo "[DOWN] llama-server (puerto 8080): Inactivo"
fi

# waix-api (puerto 8787)
if curl -s -o /dev/null -w "%{http_code}" --connect-timeout 2 http://127.0.0.1:8787/api/busy 2>/dev/null | grep -q "200"; then
    echo "[OK] waix-api (puerto 8787): Activo (HTTP 200)"
elif pgrep -f "waix-api.py" >/dev/null; then
    echo "[WARN] waix-api: Proceso corriendo pero puerto 8787 no responde"
else
    echo "[DOWN] waix-api (puerto 8787): Inactivo"
fi

# telegram.py
if pgrep -f "telegram.py" >/dev/null; then
    pid=$(pgrep -f "telegram.py" | head -n1)
    echo "[OK] telegram.py: Activo (PID $pid)"
else
    echo "[DOWN] telegram.py: Inactivo"
fi
