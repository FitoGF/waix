"""Usar el proyecto auto_obd (25/11): prueba sin auto con el simulador. Solo lectura (modo 04 bloqueado)."""
import sys, json, re
from seguro import comando_seguro
from simulador import responder
from obd import pid_rpm, pid_velocidad, pid_temp
from dtc import decodificar_dtc
ent = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
out = []
if re.fullmatch(r"[0-9A-Fa-f]{2}\s+[0-9A-Fa-f]{2}", ent):
    out.append(f"Código de falla {ent.upper()} → {decodificar_dtc(ent)}")
else:
    cmds = [c for c in re.split(r"[,\s]+", ent) if c] or ["ATZ", "010C", "010D", "0105"]
    for c in cmds[:8]:
        if not comando_seguro(c):
            out.append(f"{c}: bloqueado (solo se permite leer, nunca borrar fallas)"); continue
        r = responder(c)
        t = r
        try:
            cu = c.replace(" ", "").upper()
            if cu == "010C": t = f"{r} → motor a {pid_rpm(r)} rpm"
            elif cu == "010D": t = f"{r} → velocidad {pid_velocidad(r)} km/h"
            elif cu == "0105": t = f"{r} → temperatura {pid_temp(r)} °C"
        except Exception as e:
            t = f"{r} ({e})"
        out.append(f"{c}: {t}")
print(json.dumps({"texto": "\n".join(out) + "\n\n(Simulador: todavía sin adaptador real)"}, ensure_ascii=False))
