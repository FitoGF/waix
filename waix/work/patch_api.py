import os,re,shutil
p=os.path.expanduser('~/waix/bin/waix-api.py'); s=open(p).read(); shutil.copy(p,p+'.bak-media')
a='    if n == "dispositivo":'
s=s.replace(a,'''    if n == "ver_media":
        import media as _m
        r = _m.analizar(t.get("file") or t.get("ruta") or a, t.get("pregunta") or t.get("q2") or "")
        return json.dumps(r, ensure_ascii=False)[:4000]
'''+a,1)
a='- dispositivo {"accion"'
s=s.replace(a,'''- ver_media {"file","pregunta"}: VER y COMPRENDER una foto, audio o video del teléfono (Gemini; fallback OpenRouter/Groq). Usala SIEMPRE que el mensaje mencione un adjunto/archivo multimedia ([El usuario envió una foto/video/audio: ruta]) y respondé con lo que devuelve, natural y corto. Límites: video hasta 3 min (se comprime a 480p), archivos hasta 200 MB.
'''+a,1)
# handle_upload: analizar con media.py
i=s.index('    k = c.load_keys()\n    ask = {"image"'); j=s.index('    if not out: return {"reply": f"Guardado en {fp}, pero no pude analizarlo')
new='''    import media as _m
    sysm = CLOUD_SYS + "\\n\\nMEMORIA:\\n" + mem_text()[-3000:] + "\\nRespondé natural y breve; no repitas la transcripción."
    r = _m.analizar(fp, note, sistema=sysm)
    out = None; err = r.get("error", ""); tr = r.get("transcripcion", "") or ""
    if r.get("ok"): LAST_MODEL[0] = r.get("modelo", "")
    ans_only = r.get("respuesta", "") if r.get("ok") else ""
    if ans_only and kind == "audio" and tr and tr not in ("(sin voz)", "."):
        # audio con voz = el usuario le habla a Waix: actuar sobre lo dicho, con el contexto de comprensión
        ans_only = cloud_chat(tr + (" " + note if note else "") + f"\\n[Contexto del audio (no lo leas): {r.get('respuesta','')[:400]}]") or ans_only
        out = f"🎙️ Transcripción: {tr}\\n\\n" + ans_only
    else:
        out = ans_only or None
'''
s=s[:i]+new+s[j:]
s=s.replace('return {"reply": out, "tools": [kind, "nube:" + LAST_MODEL[0]], "file": fp, "audio_url": audio_url}','return {"reply": out, "answer": ans_only, "transcripcion": tr, "tools": [kind, "ver_media", "nube:" + LAST_MODEL[0]], "file": fp, "audio_url": audio_url}')
s=s.replace('    if kind == "video" and len(data) > 20 * 1024 * 1024: return {"reply": f"Guardado en {fp}. El video pesa {len(data)//1048576} MB; analizo solo hasta 20 MB.", "file": fp}\n','')
open(p,'w').write(s)
