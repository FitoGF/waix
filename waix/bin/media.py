#!/usr/bin/env python3
"""Waix media: ver y comprender imagen, audio y video (Gemini gratis + fallback Groq).
Uso: python media.py <ruta> ["pregunta"]   |   from media import analizar
Devuelve dict: ok, tipo, respuesta, transcripcion (audio/video), modelo, error."""
import os, sys, json, time, base64, mimetypes, subprocess, shutil, tempfile, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colmena as C

GB = "https://generativelanguage.googleapis.com"
MAX_IN = 200 * 1024 * 1024      # no aceptamos archivos mayores
INLINE = 14 * 1024 * 1024       # inline_data para imagen/audio hasta aquí
VID_MAX = 20 * 1024 * 1024      # video a subir (se comprime si pasa)
VID_SEG = 180                   # segundos máximos de video analizados
SYS = ("Eres Waix, asistente personal de FitoGF. Analizas archivos multimedia con atención: qué se ve/oye, personas, "
       "objetos, texto visible, tono, emociones, sonidos, idioma, contexto. Responde en español, natural y breve "
       "(2-5 frases) salvo que pidan detalle. No inventes: si algo no se distingue, dilo.")
WORK = os.path.expanduser("~/waix/work/media"); os.makedirs(WORK, exist_ok=True)

def tipo(ruta):
    m = mimetypes.guess_type(ruta)[0] or ""
    if not m and shutil.which("ffprobe"):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", ruta], capture_output=True, text=True)
        s = r.stdout.split()
        m = "video/mp4" if "video" in s and "audio" in s else ("audio/ogg" if "audio" in s else ("image/jpeg" if "video" in s else ""))
    ext = os.path.splitext(ruta)[1].lower()
    m = {".ogg": "audio/ogg", ".oga": "audio/ogg", ".opus": "audio/ogg", ".m4a": "audio/mp4", ".webm": m or "video/webm",
         ".mp3": "audio/mpeg", ".wav": "audio/wav", ".heic": "image/heic", ".webp": "image/webp"}.get(ext, m)
    return m, (m.split("/")[0] if m.split("/")[0] in ("image", "audio", "video") else "")

def _has_video(ruta):
    if not shutil.which("ffprobe"): return True
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=codec_type", "-of", "csv=p=0", ruta], capture_output=True, text=True)
    return "video" in r.stdout

def _dur(ruta):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta], capture_output=True, text=True, timeout=30)
        return float(r.stdout.strip())
    except Exception: return 0.0

def _ff(*a, t=300):
    return subprocess.run(["ffmpeg", "-y", "-v", "error", *a], capture_output=True, text=True, timeout=t)

def _req(url, data=None, headers=None, method=None, timeout=120, raw=False):
    h = dict(headers or {})
    if data is not None and not isinstance(data, bytes): data = json.dumps(data).encode(); h.setdefault("Content-Type", "application/json")
    rq = urllib.request.Request(url, data, h, method=method)
    with urllib.request.urlopen(rq, timeout=timeout) as r:
        return r if raw else json.loads(r.read().decode() or "{}")

def _err(e):
    if isinstance(e, urllib.error.HTTPError):
        try: b = e.read().decode()[:200]
        except Exception: b = ""
        return f"HTTP {e.code} {b}"
    return f"{type(e).__name__}: {str(e)[:150]}"

def _gem_gen(key, parts, sysm, timeout=180):
    last = ""
    for m in C.gemini_models(key):
        for intento in range(2):
            try:
                r = _req(f"{GB}/v1beta/models/{m}:generateContent?key={key}",
                         {"systemInstruction": {"parts": [{"text": sysm}]}, "contents": [{"role": "user", "parts": parts}],
                          "generationConfig": {"temperature": 0.3}}, timeout=timeout)
                t = "".join(p.get("text", "") for p in r["candidates"][0]["content"].get("parts", [])).strip()
                if t: return t, m
                last = "respuesta vacía"; break
            except urllib.error.HTTPError as e:
                last = _err(e)
                if e.code == 429 and intento == 0: time.sleep(4); continue
                break
            except Exception as e: last = _err(e); break
    raise RuntimeError("Gemini: " + last)

def _gem_upload(key, ruta, mime):
    size = os.path.getsize(ruta)
    r = _req(f"{GB}/upload/v1beta/files?key={key}", {"file": {"display_name": os.path.basename(ruta)}}, raw=True,
             headers={"X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
                      "X-Goog-Upload-Header-Content-Length": str(size), "X-Goog-Upload-Header-Content-Type": mime}, timeout=60)
    up = r.headers.get("X-Goog-Upload-URL"); r.read()
    f = _req(up, open(ruta, "rb").read(), method="POST", timeout=300,
             headers={"Content-Length": str(size), "X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"})["file"]
    t0 = time.time()
    while f.get("state") == "PROCESSING" and time.time() - t0 < 180:
        time.sleep(3); f = _req(f"{GB}/v1beta/{f['name']}?key={key}", timeout=30)
    if f.get("state") != "ACTIVE": raise RuntimeError(f"archivo en estado {f.get('state')}")
    return f

def _gem_delete(key, f):
    try: _req(f"{GB}/v1beta/{f['name']}?key={key}", method="DELETE", timeout=20)
    except Exception: pass

def _groq_chat(key, content, model, sysm, timeout=90):
    r = _req("https://api.groq.com/openai/v1/chat/completions",
             {"model": model, "temperature": 0.3, "max_tokens": 700,
              "messages": [{"role": "system", "content": sysm}, {"role": "user", "content": content}]},
             headers={"Authorization": "Bearer " + key, "User-Agent": "waix-media/1"}, timeout=timeout)
    return r["choices"][0]["message"]["content"].strip()

def _vision_targets(k):
    """Modelos con visión gratis, descubiertos en vivo: Groq (llama-4/vision) y luego OpenRouter :free."""
    out = []
    if k.get("GROQ_API_KEY"):
        try:
            ids = [m["id"] for m in _req("https://api.groq.com/openai/v1/models", headers={"Authorization": "Bearer " + k["GROQ_API_KEY"], "User-Agent": "waix-media/1"}, timeout=20)["data"]]
            out += [("groq", i) for i in ids if "llama-4" in i or "vision" in i]
        except Exception: pass
    if k.get("OPENROUTER_API_KEY"):
        try:
            d = _req("https://openrouter.ai/api/v1/models", timeout=20)["data"]
            fr = [m["id"] for m in d if m["id"].endswith(":free") and "image" in m.get("architecture", {}).get("input_modalities", [])
                  and "safety" not in m["id"] and "guard" not in m["id"]]
            # 05/12 (reintento 21:15): Nemotron 3.5 Super VL :free como opción preferida de visión
            _vl = "nvidia/nemotron-3.5-super-vl:free"
            fr.sort(key=lambda i: (0 if i == _vl else 1, ("gemma" not in i) and ("-vl" not in i), i))
            out += [("openrouter", i) for i in fr[:4]]
        except Exception: pass
    return out

def _chat(prov, key, content, model, sysm, timeout=120):
    url = {"groq": "https://api.groq.com/openai/v1/chat/completions", "openrouter": "https://openrouter.ai/api/v1/chat/completions"}[prov]
    r = _req(url, {"model": model, "temperature": 0.3, "max_tokens": 900,
                   "messages": [{"role": "system", "content": sysm}, {"role": "user", "content": content}]},
             headers={"Authorization": "Bearer " + key, "User-Agent": "waix-media/1"}, timeout=timeout)
    return (r["choices"][0]["message"].get("content") or "").strip()

def _groq_chat(key, content, model, sysm, timeout=90):
    return _chat("groq", key, content, model, sysm, timeout)

def _texto(k, prompt, sysm):
    last = ""
    for prov, m in [("groq", "openai/gpt-oss-120b"), ("groq", "qwen/qwen3.8-27b"), ("openrouter", "openai/gpt-oss-120b:free")]:
        key = k.get("GROQ_API_KEY" if prov == "groq" else "OPENROUTER_API_KEY")
        if not key: continue
        try:
            t = _chat(prov, key, prompt, m, sysm)
            if t: return t
        except Exception as e: last = _err(e)
    raise RuntimeError("texto: " + last)

def _groq_vision(k, imgs, texto, sysm):
    content = [{"type": "text", "text": texto}] + [
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(open(i, "rb").read()).decode()}} for i in imgs[:5]]
    last = "sin modelos de visión gratis"
    for prov, m in _vision_targets(k):
        try:
            t = _chat(prov, k["GROQ_API_KEY" if prov == "groq" else "OPENROUTER_API_KEY"], content, m, sysm)
            if t: return t, f"{prov}:{m}"
        except Exception as e: last = _err(e)
    raise RuntimeError("visión fallback: " + last)

def _whisper(key, ruta):
    r = subprocess.run(["curl", "-s", "-m", "120", "https://api.groq.com/openai/v1/audio/transcriptions", "-H", "Authorization: Bearer " + key,
                        "-F", "model=whisper-large-v3", "-F", "response_format=verbose_json", "-F", "file=@" + ruta], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    if "text" not in j: raise RuntimeError("whisper: " + str(j.get("error", j))[:150])
    return j["text"].strip(), j.get("language", "")

def _jpeg_small(ruta, tmp):
    out = os.path.join(tmp, "img.jpg")
    if shutil.which("ffmpeg") and _ff("-i", ruta, "-vf", "scale='min(1280,iw)':-2", "-q:v", "4", out, t=60).returncode == 0: return out
    return ruta

def _split(t):
    """Separa 'TRANSCRIPCION: ...' / 'RESPUESTA: ...' si el modelo las devolvió."""
    tr, resp = "", t
    up = t.upper()
    if "RESPUESTA:" in up:
        i = up.index("RESPUESTA:"); resp = t[i + 10:].strip(); head = t[:i]
        if "TRANSCRIPCI" in head.upper():
            j = head.upper().index("TRANSCRIPCI"); tr = head[j:].split(":", 1)[-1].strip()
    return tr, resp

AUD_ASK = ("Escucha el audio y comprendelo (contenido, intención, tono/emoción, sonidos de fondo, idioma, cuántas voces). "
           "Devuelve EXACTAMENTE dos secciones:\nTRANSCRIPCION: <lo dicho literalmente, o '(sin voz)'>\n"
           "RESPUESTA: <tu comprensión/respuesta natural y breve>")

def analizar(ruta, pregunta="", sistema=None, max_bytes=MAX_IN):
    ruta = os.path.expanduser(ruta); sysm = sistema or SYS
    if not os.path.isfile(ruta): return {"ok": False, "error": "no existe " + ruta}
    size = os.path.getsize(ruta)
    if size > max_bytes: return {"ok": False, "error": f"archivo de {size // 1048576} MB supera el límite de {max_bytes // 1048576} MB"}
    mime, kind = tipo(ruta)
    if kind == "video" and not _has_video(ruta): kind, mime = "audio", ("audio/webm" if ruta.endswith(".webm") else "audio/mp4")
    if not kind: return {"ok": False, "error": f"tipo no soportado ({mime or 'desconocido'})"}
    k = C.load_keys(); gk, qk = k.get("GEMINI_API_KEY"), k.get("GROQ_API_KEY")
    q = pregunta.strip()
    errs = []; tmp = tempfile.mkdtemp(dir=WORK)
    try:
        if kind == "image":
            ask = (q or "¿Qué hay en esta imagen? Descríbela y explica lo importante.") + " Incluye texto visible si lo hay."
            if gk:
                try:
                    src = ruta if size <= INLINE else _jpeg_small(ruta, tmp)
                    m2 = mime if src == ruta else "image/jpeg"
                    t, m = _gem_gen(gk, [{"inline_data": {"mime_type": m2, "data": base64.b64encode(open(src, "rb").read()).decode()}}, {"text": ask}], sysm)
                    return {"ok": True, "tipo": "imagen", "respuesta": t, "modelo": m}
                except Exception as e: errs.append(str(e))
            if qk or k.get("OPENROUTER_API_KEY"):
                try:
                    t, m = _groq_vision(k, [_jpeg_small(ruta, tmp)], ask, sysm)
                    return {"ok": True, "tipo": "imagen", "respuesta": t, "modelo": m}
                except Exception as e: errs.append(str(e))
        elif kind == "audio":
            ask = AUD_ASK + ("\nPregunta del usuario: " + q if q else "")
            if gk:
                try:
                    src, m2 = ruta, mime
                    if size > INLINE and shutil.which("ffmpeg"):
                        src = os.path.join(tmp, "a.ogg"); m2 = "audio/ogg"; _ff("-i", ruta, "-t", "1200", "-ac", "1", "-c:a", "libopus", "-b:a", "24k", src)
                    parts = [{"inline_data": {"mime_type": m2, "data": base64.b64encode(open(src, "rb").read()).decode()}}, {"text": ask}]
                    t, m = _gem_gen(gk, parts, sysm)
                    tr, resp = _split(t)
                    return {"ok": True, "tipo": "audio", "transcripcion": tr, "respuesta": resp, "modelo": m}
                except Exception as e: errs.append(str(e))
            if qk:
                try:
                    tr, lang = _whisper(qk, ruta)
                    resp = _texto(k, f"Transcripción de un audio (idioma {lang}): «{tr}». {q or 'Comprende su contenido e intención y responde.'} (solo tienes el texto, no el tono)", sysm)
                    return {"ok": True, "tipo": "audio", "transcripcion": tr, "respuesta": resp, "modelo": "groq:whisper-large-v3"}
                except Exception as e: errs.append(str(e))
        else:  # video
            if not shutil.which("ffmpeg"): errs.append("falta ffmpeg (pkg install ffmpeg)")
            dur = _dur(ruta) if shutil.which("ffprobe") else 0
            ask = (q or "¿Qué pasa en este video?") + (" Considera imagen y audio: acciones, texto en pantalla, voces (resume lo dicho), música/sonidos (si solo hay un tono o música, dilo; NO inventes voces). "
                   "Devuelve TRANSCRIPCION: <voz dicha o '(sin voz)'> y RESPUESTA: <respuesta natural breve>.")
            if dur > VID_SEG: ask += f" (Se analizaron solo los primeros {VID_SEG} s de {int(dur)} s.)"
            src = ruta
            if shutil.which("ffmpeg") and (size > VID_MAX or dur > VID_SEG):
                src = os.path.join(tmp, "v.mp4")
                for crf in ("30", "36"):
                    _ff("-i", ruta, "-t", str(VID_SEG), "-vf", "scale=-2:'min(480,ih)'", "-r", "15", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", crf, "-c:a", "aac", "-b:a", "48k", "-ac", "1", src, t=600)
                    if os.path.isfile(src) and os.path.getsize(src) <= VID_MAX: break
            if gk and os.path.isfile(src) and os.path.getsize(src) <= VID_MAX:
                f = None
                try:
                    f = _gem_upload(gk, src, "video/mp4" if src != ruta else mime)
                    t, m = _gem_gen(gk, [{"file_data": {"mime_type": f["mimeType"], "file_uri": f["uri"]}}, {"text": ask}], sysm, timeout=240)
                    tr, resp = _split(t)
                    return {"ok": True, "tipo": "video", "transcripcion": tr, "respuesta": resp, "modelo": m}
                except Exception as e: errs.append(str(e))
                finally:
                    if f: _gem_delete(gk, f)
            if shutil.which("ffmpeg"):  # fallback: fotogramas + audio por separado
                try:
                    d = min(dur or 30, VID_SEG); step = max(1.0, d / 5)
                    _ff("-i", ruta, "-t", str(d), "-vf", f"fps=1/{step:.2f},scale=-2:'min(480,ih)'", "-frames:v", "5", os.path.join(tmp, "f%02d.jpg"))
                    frames = sorted(os.path.join(tmp, x) for x in os.listdir(tmp) if x.startswith("f") and x.endswith(".jpg"))
                    aud = os.path.join(tmp, "a.mp3"); has_a = _ff("-i", ruta, "-t", str(d), "-vn", "-ac", "1", "-b:a", "48k", aud).returncode == 0 and os.path.getsize(aud) > 2000
                    vis = ""; tr = ""
                    if frames:
                        vis, _ = _groq_vision(k, frames, f"Son {len(frames)} fotogramas en orden, uno cada {step:.0f} s de un video. Describe qué pasa (texto visible, colores, acciones).", sysm)
                    if has_a and qk:
                        try: tr, _ = _whisper(qk, aud)
                        except Exception as e: errs.append(str(e))
                    if vis or tr:
                        resp = _texto(k, f"Fotogramas: {vis}\nAudio transcrito: «{tr or '(sin voz)'}»\n{q or 'Explica qué pasa en el video.'}", sysm)
                        return {"ok": True, "tipo": "video", "transcripcion": tr, "respuesta": resp, "modelo": "groq:fotogramas+whisper"}
                except Exception as e: errs.append(str(e))
        return {"ok": False, "tipo": kind, "error": " | ".join(errs)[-500:] or "sin proveedores"}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    print(json.dumps(analizar(sys.argv[1], " ".join(sys.argv[2:])), ensure_ascii=False, indent=1))
