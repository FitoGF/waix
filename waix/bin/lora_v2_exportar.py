"""Exporta los candidatos LoRA (activo:False) a un .md legible para revisión del usuario. No entrena ni activa nada."""
import os, json, time, sys
H = os.path.expanduser; SAL = H("~/.waix/entrenamiento/lora_local_candidatos.jsonl")
OUT = sys.argv[1] if len(sys.argv) > 1 else H("~/waix/work/lora_v2_revision.md")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lora_local as LL
rec = []
for l in open(SAL, encoding="utf-8"):
    try: rec.append(json.loads(l))
    except Exception: pass
v2 = [r for r in rec if r.get("lote") == "v2"]
hechas = {r["pregunta"] for r in v2}
o = [f"# Lote LoRA v2 — candidatos para revisar ({time.strftime('%d/%m %H:%M')})", "",
     f"Preguntas del lote: {len(LL.V2)} · con respuesta aprobada: {len(hechas)} · candidatos v2: {len(v2)} · total archivo: {len(rec)}",
     "Todos tienen activo: False (no se entrenan ni activan sin OK).", ""]
for i, r in enumerate(v2, 1):
    o += [f"## {i}. [{r.get('tipo')}] {r['pregunta']}", "", "**Respuesta (modelo local):** " + r["messages"][-1]["content"].replace("\n", " "),
          "", f"*Referencia (solo filtro):* {LL.REF.get(r['pregunta'], '')} · parecido={r.get('parecido_ref')}", ""]
o += ["## Sin respuesta aprobada todavía", ""] + [f"- {d['q']}" for d in LL.V2 if d["q"] not in hechas]
open(OUT, "w", encoding="utf-8").write("\n".join(o) + "\n"); print(OUT, len(v2))
