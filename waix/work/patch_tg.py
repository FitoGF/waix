import os,shutil
p=os.path.expanduser('~/waix/bin/telegram.py'); s=open(p).read(); shutil.copy(p,p+'.bak-media')
helper='''
# ---------------- Multimedia (ver y comprender) ----------------
MEDIA_KEYS = ("photo", "voice", "audio", "video", "video_note", "animation")
def media_of(m):
    """(file_id, nombre, mime, tamaño) del adjunto multimedia del mensaje, o None."""
    for k in MEDIA_KEYS:
        v = m.get(k)
        if not v: continue
        if k == "photo": v = v[-1]
        mime = v.get("mime_type") or {"photo": "image/jpeg", "voice": "audio/ogg", "video_note": "video/mp4", "video": "video/mp4", "animation": "video/mp4"}.get(k, "audio/mpeg")
        ext = {"image/jpeg": ".jpg", "audio/ogg": ".ogg", "video/mp4": ".mp4", "audio/mpeg": ".mp3"}.get(mime, "")
        return v["file_id"], v.get("file_name") or (k + ext), mime, v.get("file_size", 0)
    d = m.get("document") or {}
    if (d.get("mime_type") or "").split("/")[0] in ("image", "audio", "video"):
        return d["file_id"], d.get("file_name", "archivo"), d["mime_type"], d.get("file_size", 0)
    return None

def media_upload(path, mime, caption):
    q = urllib.parse.urlencode({"src": "telegram", "name": os.path.basename(path), "text": caption})
    req = urllib.request.Request(API_LOCAL + "/api/upload?" + q, data=open(path, "rb").read(), headers={"Content-Type": mime})
    with urllib.request.urlopen(req, timeout=600) as r: return json.load(r)

def handle_guest(c, m):'''
s=s.replace('\ndef handle_guest(c, m):',helper,1)
# guest: allow media
old='''    if not text:
        return send_text(c, "🙂 Con invitados por ahora sólo puedo charlar por texto.", cid, m.get("message_id"))'''
new='''    med = media_of(m)
    if not text and not med:
        return send_text(c, "🙂 Con invitados puedo charlar por texto y mirar fotos, audios o videos cortos.", cid, m.get("message_id"))'''
assert old in s; s=s.replace(old,new)
old='''    hp = gpath(f"chat-{uid}.jsonl")'''
new='''    if med:
        fid, nm, mime, sz = med
        if sz and sz > 15 * 1024 * 1024:
            return send_text(c, "🙂 Ese archivo es muy grande para mí (máx. 15 MB).", cid, m.get("message_id"))
        api(c, "sendChatAction", chat_id=cid, action="typing")
        try:
            import media as _m
            p = download(c, fid, nm)
            r = _m.analizar(p, text, sistema=GUEST_PROMPT + " Respondé corto y natural sobre el archivo; no repitas la transcripción.", max_bytes=15 * 1024 * 1024)
            reply = r.get("respuesta") if r.get("ok") else "Uy, no pude ver bien ese archivo 😅."
            os.remove(p)
        except Exception as e: reply = "Uy, no pude ver bien ese archivo 😅."; log(f"invitado media: {type(e).__name__}")
        text = f"[{mime.split('/')[0]}] {text}".strip()
        with open(gpath(f"chat-{uid}.jsonl"), "a") as f:
            f.write(json.dumps({"role": "user", "content": text[:1000]}) + "\\n" + json.dumps({"role": "assistant", "content": reply}) + "\\n")
        with open(gpath("casos.jsonl"), "a") as f:
            f.write(json.dumps({"t": int(time.time()), "grupo": group, "pregunta": scrub(text[:300]), "respuesta": scrub(reply[:300])}) + "\\n")
        return send_text(c, reply or "…", cid, m.get("message_id") if group else None)
    hp = gpath(f"chat-{uid}.jsonl")'''
assert old in s; s=s.replace(old,new,1)
# admin
i=s.index('    if m.get("voice") or m.get("audio"):'); j=s.index('    extra = ""\n    if m.get("photo"):')
new='''    med = media_of(m)
    if med:
        fid, nm, mime, sz = med
        if sz and sz > 20 * 1024 * 1024:
            return send_text(c, "📦 Telegram no deja a los bots bajar archivos de más de 20 MB. Pásamelo más corto o por la app.")
        api(c, "sendChatAction", chat_id=cid, action="record_voice" if mime.startswith("audio") else "typing")
        try:
            p = download(c, fid, nm); r = media_upload(p, mime, text)
            reply = r.get("answer") or r.get("reply") or "…"
        except Exception as e: reply = f"⚠️ No pude analizar el archivo ({type(e).__name__})."
        send_reply(c, reply)
        if (c.get("voz") or m.get("voice")) and reply and not reply.startswith("⚠️"):
            mp3 = voice_mp3(reply)
            if mp3: send_file(c, "sendAudio", "audio", mp3); os.remove(mp3)
        return
'''
s=s[:i]+new+s[j:]
if 'import urllib.parse' not in s and 'urllib.parse' not in s.split('\n',20)[-1]:
    s=s.replace('import ','import urllib.parse, ',1)
open(p,'w').write(s)
