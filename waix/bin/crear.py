#!/usr/bin/env python
"""crear.py — Waix crea imágenes, música y video LOCALMENTE.
El modelo de texto solo escribe código/partitura; todo el render es local
(rsvg-convert/Pillow, fluidsynth+TimGM6mb, ffmpeg). Uso:
  python crear.py imagen "descripcion"
  python crear.py musica "descripcion" [segundos]
  python crear.py video "descripcion" [segundos] [--sin-musica]
Imprime la ruta del archivo final (última línea)."""
import os, sys, re, json, time, struct, subprocess, shutil
HOME = os.path.expanduser("~")
OUT = os.path.join(HOME, "waix", "creaciones")
SF2 = os.path.join(HOME, "waix", "sf", "TimGM6mb.sf2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def _post(url, data, headers=None, timeout=180):
    import urllib.request
    h = {"Content-Type": "application/json", "User-Agent": "waix-crear/1"}; h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, json.dumps(data).encode(), h), timeout=timeout) as r:
        return json.loads(r.read().decode())

def ask(prompt, system="Eres un artista-programador. Responde solo con el código pedido."):
    """El modelo de texto de Waix (nube gratis, o local) solo escribe código/partitura."""
    import colmena as c
    k = c.load_keys(); errs = []; prov = []
    if k.get("GEMINI_API_KEY"):
        for m in c.gemini_models(k["GEMINI_API_KEY"]):
            prov.append((m, lambda m: "".join(p.get("text", "") for p in _post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k['GEMINI_API_KEY']}",
                {"systemInstruction": {"parts": [{"text": system}]}, "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                 "generationConfig": {"maxOutputTokens": 12000, "temperature": 0.8}})["candidates"][0]["content"]["parts"])))
    oa = lambda url, key, m, extra=None: (_post(url, {"model": m, "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        "max_tokens": 8000, "temperature": 0.8}, dict({"Authorization": f"Bearer {key}"}, **(extra or {})))["choices"][0]["message"].get("content") or "")
    if k.get("GROQ_API_KEY"):
        for m in c.groq_models(k["GROQ_API_KEY"])[:2]: prov.append((m, lambda m: oa(c.GROQ_URL, k["GROQ_API_KEY"], m)))
    if k.get("OPENROUTER_API_KEY"):
        for m in c.openrouter_models()[:4]: prov.append((m, lambda m: oa(c.OR_URL, k["OPENROUTER_API_KEY"], m, c.OR_H)))
    for m, fn in prov:
        try:
            t = fn(m)
            if t and t.strip(): print("modelo:", m, file=sys.stderr); return t
        except Exception as e: errs.append(f"{m}:{getattr(e,'code','') or type(e).__name__}")
    try:  # sin nube: modelo local (llama-server 8080), lo levanto si hace falta (memoria modular 10/11b)
        sys.path.insert(0, os.path.expanduser("~/waix/bin")); import local_llm as _LLM; _LLM.subir(quien="crear")
        r = _post("http://127.0.0.1:8080/v1/chat/completions", {"messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}], "max_tokens": 2000}, timeout=300)
        return r["choices"][0]["message"]["content"]
    except Exception: pass
    raise RuntimeError("ningún modelo respondió: " + "; ".join(errs)[:300])

def block(t, lang):
    m = re.search(r"```(?:%s)?\s*\n(.*?)```" % lang, t, re.S | re.I)
    return (m.group(1) if m else t).strip()

def jobdir(kind):
    d = os.path.join(OUT, f"{time.strftime('%Y%m%d-%H%M%S')}-{kind}"); os.makedirs(d, exist_ok=True); return d

def run_py(code, cwd, timeout=240):
    f = os.path.join(cwd, "gen.py"); open(f, "w").write(code)
    env = {k: v for k, v in os.environ.items() if not re.search(r"KEY|TOKEN|SECRET|PASS", k, re.I)}
    return subprocess.run([sys.executable, f], cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)

# ---------- IMAGEN ----------
def imagen(desc, w=768, h=768, modo="dibujo"):
    if modo == "foto":
        try:
            import difusion; p = difusion.generar(desc, jobdir("foto"))
            if p: return p
        except Exception as e: print("difusión no disponible:", e, file=sys.stderr)
    d = jobdir("img"); err = ""
    for intento in range(3):
        p = (f"Escribe un SVG completo (viewBox=\"0 0 {w} {h}\", width={w} height={h}) que ilustre con detalle y buena composición: «{desc}». "
             "Usa degradados (linearGradient/radialGradient), formas, sombras suaves, capas de fondo a frente, paleta armoniosa. "
             "Sin imágenes externas, sin <script>, sin fuentes raras (texto solo si se pide, font-family sans-serif). Solo el código en ```svg.")
        if err: p += f"\nEl intento anterior falló: {err[:300]}. Corregilo."
        svg = block(ask(p), "svg|xml")
        svg = svg[svg.find("<svg"):] if "<svg" in svg else svg
        if "</svg>" in svg: svg = svg[:svg.rfind("</svg>") + 6]
        open(os.path.join(d, "imagen.svg"), "w").write(svg)
        out = os.path.join(d, "imagen.png")
        r = subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), "-o", out, os.path.join(d, "imagen.svg")], capture_output=True, text=True, timeout=120)
        if r.returncode == 0 and os.path.getsize(out) > 2000: return out
        err = r.stderr or "PNG vacío"
    raise RuntimeError("no se pudo renderizar la imagen: " + err[:200])

# ---------- MÚSICA ----------
def _vlq(n):
    b = [n & 0x7F]; n >>= 7
    while n: b.insert(0, (n & 0x7F) | 0x80); n >>= 7
    return bytes(b)

def write_midi(song, path):
    tpq = 480; bpm = float(song.get("tempo", 100)); tracks = []
    tempo = bytes([0xFF, 0x51, 3]) + int(60e6 / bpm).to_bytes(3, "big")
    for i, tr in enumerate(song.get("pistas", song.get("tracks", []))[:15]):
        ch = 9 if tr.get("bateria") or tr.get("drums") else (i if i < 9 else i + 1)
        evs = []
        for n in tr.get("notas", tr.get("notes", [])):
            try: pitch, st, du = int(n[0]), float(n[1]), float(n[2]); vel = int(n[3]) if len(n) > 3 else 90
            except Exception: continue
            if not (0 <= pitch < 128) or du <= 0: continue
            evs.append((int(st * tpq), 1, bytes([0x90 | ch, pitch, max(1, min(127, vel))])))
            evs.append((int((st + du) * tpq), 0, bytes([0x80 | ch, pitch, 0])))
        evs.sort(key=lambda e: (e[0], e[1]))
        data = (_vlq(0) + tempo if i == 0 else b"")
        if ch != 9: data += _vlq(0) + bytes([0xC0 | ch, int(tr.get("programa", tr.get("program", 0))) % 128])
        t = 0
        for at, _, e in evs: data += _vlq(at - t) + e; t = at
        data += _vlq(0) + b"\xFF\x2F\x00"
        tracks.append(b"MTrk" + struct.pack(">I", len(data)) + data)
    open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), tpq) + b"".join(tracks))

def musica(desc, dur=20, d=None):
    d = d or jobdir("mus"); err = ""
    for intento in range(3):
        p = (f"Compón una pieza original de ~{dur} segundos: «{desc}». Responde SOLO JSON en ```json con la forma "
             '{"tempo":100,"pistas":[{"nombre":"melodia","programa":0,"notas":[[pitch_midi,inicio_en_pulsos,duracion_en_pulsos,velocidad],...]},'
             '{"nombre":"bateria","bateria":true,"notas":[[36,0,0.5,100],...]}]}. '
             "Programas General MIDI (0 piano, 48 cuerdas, 33 bajo, 73 flauta, 25 guitarra...). Incluye melodía, acordes/armonía, bajo y (si encaja) batería (canal GM: 36 bombo, 38 caja, 42 hihat). "
             f"Calcula los pulsos para que dure {dur}s con ese tempo; estructura con inicio, desarrollo y final resolutivo. Sin comentarios.")
        if err: p += f"\nError anterior: {err}"
        t = block(ask(p), "json")
        try: song = json.loads(t[t.find("{"):t.rfind("}") + 1])
        except Exception as e: err = f"JSON inválido {e}"; continue
        mid = os.path.join(d, "musica.mid"); write_midi(song, mid)
        wav = os.path.join(d, "musica.wav")
        r = subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", "44100", "-F", wav, SF2, mid], capture_output=True, text=True, timeout=300)
        if r.returncode != 0 or not os.path.isfile(wav) or os.path.getsize(wav) < 10000:
            err = (r.stderr or "wav vacío")[-200:]; continue
        out = os.path.join(d, "musica.mp3")
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-t", str(dur + 4), "-af", "loudnorm=I=-16,afade=t=out:st=%d:d=3" % max(1, dur), "-b:a", "128k", out], capture_output=True, text=True, timeout=180)
        if r.returncode == 0: os.remove(wav); return out
        err = r.stderr[-200:]
    raise RuntimeError("no se pudo crear la música: " + err[:200])

# ---------- VIDEO ----------
def video(desc, dur=8, con_musica=True, fps=15):
    d = jobdir("vid"); err = ""; n = int(dur * fps)
    for intento in range(3):
        p = (f"Escribe un script Python (solo Pillow, math, random; nada de red) que dibuje una animación de {dur}s: «{desc}». "
             f"Debe guardar exactamente {n} fotogramas 854x480 RGB como frames/f_0000.png ... (os.makedirs('frames', exist_ok=True)), "
             f"con t = i/{fps}. Movimiento fluido, fondo con degradado, varias capas, colores lindos, antialias opcional dibujando a 2x y reduciendo solo si es rápido. "
             "Debe correr en menos de 2 minutos en un celular. Solo código en ```python.")
        if err: p += f"\nEl intento anterior falló:\n{err[-600:]}\nCorregilo."
        code = block(ask(p), "python|py")
        shutil.rmtree(os.path.join(d, "frames"), ignore_errors=True)
        try: r = run_py(code, d, timeout=240)
        except subprocess.TimeoutExpired: err = "timeout >240s, simplifica"; continue
        fr = os.path.join(d, "frames")
        if r.returncode != 0 or not os.path.isdir(fr) or len(os.listdir(fr)) < n // 2:
            err = (r.stderr or "no generó fotogramas")[-600:]; continue
        break
    else: raise RuntimeError("no se pudo crear el video: " + err[:300])
    mudo = os.path.join(d, "mudo.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(fr, "f_%04d.png"),
                    "-vf", "scale=854:480,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", mudo], check=True, timeout=300)
    out = os.path.join(d, "video.mp4")
    if con_musica:
        try:
            m = musica(f"banda sonora para: {desc}", dur, d)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mudo, "-i", m, "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                            "-af", f"afade=t=out:st={max(0, dur-1.5)}:d=1.5", "-shortest", out], check=True, timeout=180)
        except Exception as e:
            print("sin música:", e, file=sys.stderr); shutil.move(mudo, out)
    else: shutil.move(mudo, out)
    shutil.rmtree(fr, ignore_errors=True)
    return out

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); sys.exit(1)
    t0 = time.time()
    if a[0] == "imagen": r = imagen(a[1], modo=("foto" if "--foto" in a else "dibujo"))
    elif a[0] == "musica": r = musica(a[1], int(a[2]) if len(a) > 2 and a[2].isdigit() else 20)
    elif a[0] == "video": r = video(a[1], int(a[2]) if len(a) > 2 and a[2].isdigit() else 8, "--sin-musica" not in a)
    else: print(__doc__); sys.exit(1)
    print(f"({time.time()-t0:.0f}s)", file=sys.stderr); print(r)
