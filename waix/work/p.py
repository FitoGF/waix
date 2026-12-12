import json,urllib.request
t=("Ejecuta limpieza y mantenimiento de tu software, acotado y seguro, AHORA y sin preguntar: "
"1) en ~/waix/bin, ~/waix/www y ~/.waix (sin entrar a vault/), borrá solo archivos *.bak* con más de 3 días, dejando SIEMPRE el más reciente de cada archivo original; "
"2) compactá logs >1MB (*.log y ~/.waix/events.jsonl) dejando las últimas 2000 líneas, con copia .gz antes; no toques history.jsonl ni casos.jsonl; "
"3) verificá con curl 127.0.0.1:8787/api/status que seguís en línea; 4) reportá la salida REAL de cada comando (qué borraste, tamaños antes/después).")
d=json.dumps({"text":t,"src":"entrenamiento"}).encode()
r=urllib.request.Request("http://127.0.0.1:8787/api/chat",d,{"Content-Type":"application/json"})
print(json.loads(urllib.request.urlopen(r,timeout=700).read().decode()).get("reply","?")[:3500])
