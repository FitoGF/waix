import os, subprocess, sys
script = os.path.expanduser("~/waix/work/proyecto_piano_apk/build-piano-apk.sh")
apk = os.path.expanduser("~/waix/creaciones/WaixPiano.apk")
gradle = os.path.expanduser("~/waix/piano-apk-src/app/build.gradle")
r = subprocess.run(["bash", script], capture_output=True, text=True, timeout=900)
if r.returncode != 0:
    err = (r.stderr or r.stdout or "")[-800:]
    print(err)
    sys.exit(1)
if not (os.path.isfile(apk) and os.path.getsize(apk) > 10000):
    print("APK ausente o chico")
    sys.exit(1)
g = open(gradle, encoding="utf-8", errors="replace").read()
if "com.waix.piano" not in g or "com.waix.body" in g:
    print("applicationId incorrecto")
    sys.exit(1)
print("OK")
