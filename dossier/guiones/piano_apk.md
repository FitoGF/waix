# piano_apk — Piano APK externo (🎹 teclado, fuera de Waix)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (10/10 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir test de APK firmado (debug), verificación de permisos y script de release automatizado.
- Componentes: `~/waix/piano-apk-src/`, `build-piano-apk.sh`, `verificar_apk.py`, `PianoActivity.java`, `AndroidManifest.xml`, `gradle`.
- Pasos para el modelo local de 0,5B:
  1. En `build-piano-apk.sh`, añadir `assembleDebug` y `assembleRelease`; firmar debug con `debug.keystore`.
  2. En `verificar_apk.py`, añadir `verificar_permisos(apk) -> list`: `aapt dump permissions` → solo `INTERNET` (si usa red) y `FOREGROUND_SERVICE` (audio).
  3. Crear `release_piano.sh`: `build-piano-apk.sh`, `verificar_apk.py`, copia a `~/waix/work/piano-<version>.apk` con version de `gradle.properties`.
  4. Añadir `test_ui.py` (opcional, requiere `uiautomator2`): instala debug, lanza, pulsa 3 teclas, verifica sonido (mock).
  5. Documentar en `PIANO_RELEASE.md` pasos para FitoGF.
- Pruebas:
  - `build-piano-apk.sh` → genera `app-debug.apk` y `app-release-unsigned.apk`.
  - `verificar_apk.py` → permisos OK, `minSdk >= 21`, `targetSdk = 34`.
  - `release_piano.sh` → APK final en `work/`.
  - `test_ui.py` (si corre) → pass.
- Criterio de terminado: `waix piano-build` compila y verifica; FitoGF ve en app (Apps → Piano) botón "Compilar APK" y "Instalar (requiere OK)" con barra de progreso.
- Riesgos y cómo evitarlos: Gradle RAM → `org.gradle.jvmargs=-Xmx1g` en `gradle.properties`; keystore perdido → `debug.keystore` regenerable.

