"""Usar generador_medios (25/11): voz propia sin internet (espeak-ng) y una viñeta con el texto."""
import sys, json, os, time
import voz, vineta
ent = (sys.argv[1] if len(sys.argv) > 1 else "").strip()[:300] or "Hola, soy Waix"
ruta = voz.a_medios(ent)
svg = os.path.join(os.path.dirname(ruta), f"vineta_{int(time.time()*1000)}.svg")
vineta.vineta(ent[:40], svg)
print(json.dumps({"texto": "Hecho sin internet: voz y viñeta.", "audio": "/work/medios/" + os.path.basename(ruta),
                  "imagen": "/work/medios/" + os.path.basename(svg)}, ensure_ascii=False))
