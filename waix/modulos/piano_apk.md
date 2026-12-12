# Manual: piano_apk

APK de piano **externo** a Waix (pedido 14/11). Árbol: `~/waix/piano-apk-src/`.
Prohibido tocar `~/waix/apk-src` / `com.waix.body`. Prohibido `adb install` sin OK.

## IDs

- `applicationId` / namespace: `com.waix.piano`
- settings: `rootProject.name = 'WaixPiano'`
- salida: `~/waix/creaciones/WaixPiano.apk`

## Pasos clave

- `esqueleto.crear(destino)` → settings + app/build.gradle
- `materializar.py` → crea árbol real e imprime `OK` (solo Python, no plan JSON)
- `PianoActivity.java` → teclado + `AudioTrack` seno `440*2^((midi-69)/12)`
- `AndroidManifest.xml` → launcher `PianoActivity`
- `instalar_fuentes.py` → copia java/manifest al árbol
- `build-piano-apk.sh` → `assembleRelease`; si `--install` → «hace falta OK de FitoGF» exit 2
- `verificar_apk.py` → build + tamaño APK > 10k + aislamiento

## Anti-fallo

- Guardar **código** del archivo del paso, nunca un plan JSON.
- Compilar ≠ instalar.
