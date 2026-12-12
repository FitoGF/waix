#!/bin/bash
set -euo pipefail

INSTALL=0
for arg in "$@"; do
    if [ "$arg" = "--install" ]; then
        INSTALL=1
    fi
done

LOG_FILE="$HOME/waix/work/apk-build.log"
mkdir -p "$HOME/waix/work" "$HOME/apkserve"

cd "$HOME/waix/apk-src"

# (b) Incrementar versionCode
NEW_VC=$(python3 -c '
import re
path = "app/build.gradle"
with open(path, "r") as f:
    content = f.read()
m = re.search(r"versionCode\s+(\d+)", content)
if not m:
    raise SystemExit("versionCode no encontrado")
old_vc = int(m.group(1))
new_vc = old_vc + 1
content = re.sub(r"versionCode\s+\d+", f"versionCode {new_vc}", content, count=1)
with open(path, "w") as f:
    f.write(content)
print(new_vc)
')
echo "==> versionCode actualizado a: $NEW_VC"

# (c) Compilar con Gradle del sistema
echo "==> Compilando APK con gradle..."
gradle assembleRelease --no-daemon -Dorg.gradle.jvmargs=-Xmx1024m > "$LOG_FILE" 2>&1

# (d) Firmar APK
echo "==> Firmando APK..."
apksigner sign --v4-signing-enabled false --ks waix.keystore --ks-key-alias androiddebugkey --ks-pass pass:android --key-pass pass:android --out "$HOME/waix/work/Waix-signed.apk" app/build/outputs/apk/release/app-release.apk

# (e) Verificar certificado SHA-256
echo "==> Verificando certificado..."
EXPECTED_SHA="b39e3068c8251b4d4166ff79e2d49a959b914a31931ddaec69939ef5eb117b7d"
CERTS_OUTPUT=$(apksigner verify --print-certs "$HOME/waix/work/Waix-signed.apk")
ACTUAL_SHA=$(echo "$CERTS_OUTPUT" | grep -i "certificate SHA-256 digest:" | head -n1 | awk '{print $NF}' | tr '[:upper:]' '[:lower:]')

if [ "$ACTUAL_SHA" != "$EXPECTED_SHA" ]; then
    echo "ERROR: SHA-256 no coincide! Esperado: $EXPECTED_SHA, Obtenido: $ACTUAL_SHA"
    exit 1
fi
echo "==> Firma verificada correctamente (SHA-256 OK)."

# (f) Copiar APK generado
mkdir -p "$HOME/apkserve"
cp "$HOME/waix/work/Waix-signed.apk" /sdcard/Download/Waix-Instalar-v5.apk
cp "$HOME/waix/work/Waix-signed.apk" "$HOME/apkserve/Waix.apk"
echo "==> Copiado a /sdcard/Download/Waix-Instalar-v5.apk y $HOME/apkserve/Waix.apk"

# (g) Instalar si se especifico --install
if [ "$INSTALL" -eq 1 ]; then
    echo "==> Abriendo instalador con termux-open..."
    termux-open /sdcard/Download/Waix-Instalar-v5.apk
fi

echo "==> Build completado exitosamente."
