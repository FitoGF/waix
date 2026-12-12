"""Usar validar_local (25/11): revisa código Swift o C++ en el teléfono antes de gastar la nube. Sin red."""
import sys, os, json, subprocess
from valida_swift import ok_swift
D = os.path.dirname(os.path.abspath(__file__))
ent = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
if not ent:
    ent = 'print("Hola desde Swift")'
es_cpp = "#include" in ent or "int main" in ent or "std::" in ent
if es_cpp:
    f = os.path.join(D, ".demo.cpp"); open(f, "w", encoding="utf-8").write(ent + "\n")
    try:
        r = subprocess.run(["sh", os.path.join(D, "valida_cpp.sh"), f], capture_output=True, text=True, timeout=50)
        local = (r.stdout or "").strip() or "error"
    except subprocess.TimeoutExpired:
        local = "error"
    leng = "C++"
else:
    local = "ok" if ok_swift(ent) else "error"
    leng = "Swift"
dec = subprocess.run(["node", os.path.join(D, "decidir.js"), local, "1"], capture_output=True, text=True, timeout=20).stdout.strip()
msg = {"nube": f"✅ El {leng} pasó la revisión local: recién ahora valdría la pena mandarlo a la nube.",
       "corregir": f"❌ El {leng} no pasó la revisión local: hay que corregirlo antes; no gasto la nube.",
       "local": f"✅ El {leng} pasó la revisión local (sin internet, se queda en el teléfono)."}.get(dec, dec)
print(json.dumps({"texto": msg}, ensure_ascii=False))
