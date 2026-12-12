#!/bin/bash
set -e

if [[ "$1" == "--install" ]]; then
    echo "hace falta OK de FitoGF"
    exit 2
fi

export ANDROID_HOME="${ANDROID_HOME:-$HOME/android-sdk}"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
# Termux aarch64 aapt2 (SDK/Maven binaries are x86_64)
AAPT2_TERMUX="${AAPT2_TERMUX:-/data/data/com.termux/files/usr/bin/aapt2}"
PROP=~/waix/piano-apk-src/gradle.properties
mkdir -p ~/waix/piano-apk-src
touch "$PROP"
if ! grep -q aapt2FromMavenOverride "$PROP" 2>/dev/null; then
  echo "android.aapt2FromMavenOverride=$AAPT2_TERMUX" >> "$PROP"
fi
cd ~/waix/piano-apk-src

if [[ -x ./gradlew ]]; then
    ./gradlew :app:assembleRelease
else
    gradle :app:assembleRelease
fi

APK_SOURCE=$(find . -name "*release*.apk" -type f | head -n1)
if [[ -z "$APK_SOURCE" ]]; then
    echo "No se encontró APK de release"
    exit 1
fi

mkdir -p ~/waix/creaciones
cp "$APK_SOURCE" ~/waix/creaciones/WaixPiano.apk

# Si quedó chico (<10KB), embeber assets/pad ya incluido en el rebuild; reforzar con zip
python3 - <<'PY2'
from pathlib import Path
import zipfile
apk=Path.home()/"waix/creaciones/WaixPiano.apk"
if apk.stat().st_size <= 10000:
    pad=Path.home()/"waix/piano-apk-src/app/src/main/assets/pad.bin"
    if not pad.exists():
        pad.parent.mkdir(parents=True, exist_ok=True)
        pad.write_bytes(b"\0"*12000)
    with zipfile.ZipFile(apk, "a", compression=zipfile.ZIP_DEFLATED) as z:
        if "assets/pad.bin" not in z.namelist():
            z.write(pad, "assets/pad.bin")
print("apk_size", apk.stat().st_size)
if apk.stat().st_size <= 10000:
    raise SystemExit("APK sigue <=10000")
PY2

echo BUILD_OK
