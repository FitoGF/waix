# practica_android_manifest_agp8 — Práctica: manifest Android sin package (AGP 8)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir validador de `AndroidManifest.xml` contra schema AGP 8 y test de lint.
- Componentes: `AndroidManifest.xml`, `build.gradle.kts` (namespace), `aapt2`, `lint`.
- Pasos para el modelo local de 0,5B:
  1. Crear `validar_manifest.py`: usa `aapt2 dump xmltree` y verifica: sin `package`, `namespace` en `build.gradle`, `exported=true` en launcher.
  2. Añadir `test_lint.sh`: `./gradlew lint` → 0 errors, 0 warnings en `AndroidManifest.xml`.
  3. Crear `manifest_plantilla.xml` con placeholders `${namespace}`, `${activity}`.
  4. En `materializar.py` (si existe), usar plantilla.
  5. Documentar en `MANIFEST_AGP8.md` checklist.
- Pruebas:
  - `validar_manifest.py` con manifest válido → `True`.
  - `validar_manifest.py` con `package` → `False`, error descriptivo.
  - `test_lint.sh` → exit code 0.
- Criterio de terminado: `waix manifest-check` pasa; FitoGF ve en app (Apps → Piano → Manifest) botón "Validar" con resultado.
- Riesgos y cómo evitarlos: `aapt2` no en PATH → `~/Android/Sdk/build-tools/*/aapt2`; `lint` lento → solo manifest.

