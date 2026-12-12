path = "/data/data/com.termux/files/home/waix/bin/waix-api.py"
with open(path, "r") as f:
    content = f.read()

old_speak = '''        if self.path.startswith("/api/speak"):
            import re as _re, time as _time
            text = (body.get("text") or "").strip()
            voice = (body.get("voice") or "es-MX-JorgeNeural").strip()
            rate = (body.get("rate") or "-8%").strip()
            if not text:
                return self._json(400, {"error": "text required"})
            if not _re.match(r'^[a-z]{2}-[A-Z]{2}-\\w+Neural$', voice):
                return self._json(400, {"error": "voice invalid"})
            if not _re.match(r'^[+-]?\\d+%$', rate):
                return self._json(400, {"error": "rate invalid"})
            try:
                tts_dir = os.path.join(ROOT, "www", "tts")
                os.makedirs(tts_dir, exist_ok=True)
                fname = f"say-{int(_time.time())}.mp3"
                out = os.path.join(tts_dir, fname)
                cmd = ["edge-tts", f"--voice={voice}", f"--rate={rate}", "--text", text, "--write-media", out]
                subprocess.run(cmd, check=True, timeout=60)
                if body.get("play"):
                    subprocess.Popen(["termux-media-player", "play", out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return self._json(200, {"url": f"/tts/{fname}"})
            except Exception as e:
                return self._json(500, {"error": str(e)})'''

new_speak = '''        if self.path.startswith("/api/speak"):
            import re as _re, time as _time
            text = (body.get("text") or "").strip()[:400]
            voice = (body.get("voice") or "es-MX-JorgeNeural").strip()
            rate = (body.get("rate") or "-8%").strip()
            if not text:
                return self._json(400, {"error": "text required"})
            if not _re.match(r'^[a-z]{2}-[A-Z]{2}-\\w+Neural$', voice):
                return self._json(400, {"error": "voice invalid"})
            if not _re.match(r'^[+-]?\\d+%$', rate):
                return self._json(400, {"error": "rate invalid"})
            try:
                tts_dir = os.path.join(ROOT, "www", "tts")
                os.makedirs(tts_dir, exist_ok=True)
                fname = f"say-{int(_time.time())}.mp3"
                out = os.path.join(tts_dir, fname)
                cmd = ["edge-tts", f"--voice={voice}", f"--rate={rate}", "--text", text, "--write-media", out]
                subprocess.run(cmd, check=True, timeout=60)
                if body.get("play"):
                    subprocess.Popen(["termux-media-player", "play", out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    if "ev" in globals() or "ev" in locals():
                        try: ev("speak", "reproduciendo en el teléfono: " + fname)
                        except Exception: pass
                return self._json(200, {"url": f"/tts/{fname}"})
            except Exception as e:
                if "ev" in globals() or "ev" in locals():
                    try: ev("speak", "ERROR: " + str(e))
                    except Exception: pass
                return self._json(500, {"error": str(e)})'''

if old_speak in content:
    content = content.replace(old_speak, new_speak, 1)
    with open(path, "w") as f:
        f.write(content)
    print("Backend /api/speak updated successfully")
else:
    print("Error: old_speak not found")
