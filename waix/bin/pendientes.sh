#!/usr/bin/env bash
python3 - <<'PYEOF'
import json, os, re

hist_path = os.path.expanduser('~/.waix/history.jsonl')
if not os.path.exists(hist_path):
    print("No existe el archivo de historial.")
    exit(0)

with open(hist_path, 'r', encoding='utf-8') as f:
    lines = [line.strip() for line in f if line.strip()]

last_lines = lines[-40:]
records = []
for l in last_lines:
    try:
        records.append(json.loads(l))
    except Exception:
        pass

# Buscamos pares de interacción (usuario seguido de waix / asistente)
# O estructura típica: {role: 'user'/'assistant', text/content: '...'}
# Veamos las claves típicas del historial:
# Podrían ser {role, text, src, ...} o {user, bot}
keywords = ["prometo", "procedo", "próxima orden", "proxima orden", "no pude", "me pongo a", "voy a"]
regex = re.compile(r'(' + '|'.join(re.escape(k) for k in keywords) + ')', re.IGNORECASE)

pendientes = []
for i in range(len(records) - 1):
    curr = records[i]
    nxt = records[i+1]
    
    # Si es formato role/content o role/text
    u_text = curr.get('text') or curr.get('content') or (curr.get('user') if isinstance(curr, dict) else '')
    w_text = nxt.get('text') or nxt.get('content') or (nxt.get('bot') if isinstance(nxt, dict) else '')
    
    c_role = curr.get('role', '')
    n_role = nxt.get('role', '')
    
    # Validar si curr es de usuario y nxt de waix/asistente
    is_user = c_role in ('user', 'usuario') or 'user' in curr
    is_bot = n_role in ('assistant', 'waix', 'bot') or 'bot' in nxt
    
    if (is_user and is_bot) or (not c_role and not n_role):
        if w_text and regex.search(w_text):
            pendientes.append((u_text, w_text))

if not pendientes:
    print("No se detectaron pedidos pendientes con esas frases en las últimas 40 líneas.")
else:
    print(f"Se encontraron {len(pendientes)} pedidos pendientes:")
    for idx, (req, resp) in enumerate(pendientes, 1):
        req_clean = req.strip().replace('\n', ' ') if req else ''
        resp_preview = resp.strip().replace('\n', ' ')[:100] if resp else ''
        print(f"{idx}. Pedido: {req_clean}")
        print(f"   Respuesta: {resp_preview}...")
PYEOF
