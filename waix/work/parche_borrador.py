#!/data/data/com.termux/files/usr/bin/python3
import os
path = os.path.expanduser("~/waix/bin/agente_mensajes.py")
src = open(path, encoding="utf-8").read()
old = '''    # 1) modelo local (lo levanta solo si hay memoria suficiente)
    if _modelo_vivo() or _mem_libre_mb() >= 600:
        try:
            sys.path.insert(0, BIN)
            import local_llm
            out, _dt = local_llm.chat(messages, maxt=280, temp=0.2, to=120)
            ok, motivo = _borrador_seguro(out, tasas)
            if ok:
                texto, fuente = out.strip(), "local"
            else:
                intentos.append("local: " + motivo)
        except Exception as e:
            intentos.append("local: " + type(e).__name__)
    else:
        intentos.append("local: poca memoria")
    # 2) nube (Gemini, luego Groq) si el local falló
    if fuente == "plantilla":
        try:
            out = _borrador_nube(prompt_sys, user)
            ok, motivo = _borrador_seguro(out, tasas)
            if ok:
                texto, fuente = out.strip(), "nube"
            else:
                intentos.append("nube: " + motivo)
        except Exception as e:
            intentos.append("nube: " + type(e).__name__)
    # 3) si nada sirvió, queda la plantilla segura
    # no arrancar el modelo si hay poca memoria; la plantilla basta
'''
new = '''    # 1) modelo local solo si ya está en marcha (tope corto). Si responde mal, plantilla.
    if _modelo_vivo():
        try:
            sys.path.insert(0, BIN)
            import local_llm
            out, _dt = local_llm.chat(messages, maxt=220, temp=0.2, to=15)
            ok, motivo = _borrador_seguro(out, tasas)
            if ok and _borrador_aceptable(out):
                texto, fuente = out.strip(), "local"
            else:
                intentos.append("local: " + (motivo if not ok else "no parece respuesta al cliente"))
        except Exception as e:
            intentos.append("local: " + type(e).__name__)
    else:
        intentos.append("local: no está en marcha")
    # 2) no se llama a la nube en cada mensaje (gasta el cupo). Queda la plantilla segura.
'''
if old not in src:
    raise SystemExit("bloque no hallado")
src = src.replace(old, new, 1)
open(path, "w", encoding="utf-8").write(src)
print("ok generar")
