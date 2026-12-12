"""Usar android_auto (25/11): acorta una respuesta para leerla al manejar y dice si una acción es segura."""
import sys, json
from modo_auto import respuesta_corta
from seguro_auto import es_seguro_en_auto
ent = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
acc = ent.lower().split()[0] if ent and len(ent.split()) == 1 else ""
if acc:
    t = f"Acción «{acc}»: " + ("segura al manejar ✅" if es_seguro_en_auto(acc) else "mejor no al manejar ⛔ (seguras: musica, llamar, navegar, responder_voz)")
else:
    t = "Respuesta corta para el auto:\n" + (respuesta_corta(ent) or "(escriba un texto)")
print(json.dumps({"texto": t}, ensure_ascii=False))
