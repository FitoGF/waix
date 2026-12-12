with open('/data/data/com.termux/files/home/waix/bin/waix-api.py', 'r') as f:
    code = f.read()

old_share = '''            if self.path == "/api/audio/share":
                try:
                    subprocess.Popen(["termux-share", "-a", "send", "-c", "audio/mpeg", src], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                    return self._json(200, {"ok": True})
                except Exception as e:
                    return self._json(500, {"error": str(e)})'''

new_share = '''            if self.path == "/api/audio/share":
                try:
                    # Forzar apertura directa del selector con am start via intent ACTION_SEND para mostrar el menú flotante real
                    dest = "/sdcard/Download/Waix/" + fname
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    import shutil
                    shutil.copy(src, dest)
                    cmd = ["am", "start", "-a", "android.intent.action.SEND", "-t", "audio/mpeg", "--eu", "android.intent.extra.STREAM", "file://" + dest]
                    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                    return self._json(200, {"ok": True, "shared_path": dest})
                except Exception as e:
                    return self._json(500, {"error": str(e)})'''

if old_share in code:
    code = code.replace(old_share, new_share)
    with open('/data/data/com.termux/files/home/waix/bin/waix-api.py', 'w') as f:
        f.write(code)
    print("REPLACED OK")
else:
    print("OLD SHARE NOT FOUND")
