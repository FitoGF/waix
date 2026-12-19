# Waix Dios (v1.0.0)

Repositorio maestro público y gratuito de **Waix Dios**. Desde aquí cada dispositivo (teléfono, PC solo CPU, PC con GPU o nodo en la nube) descarga únicamente el núcleo común (`core/`) y el perfil adaptado a su hardware, verifica cada archivo por **SHA-256**, corre la **prueba fija offline** y conserva intacta su memoria privada local.

## Estructura

- `core/`: núcleo 100 % offline en Python 3 estándar (sin dependencias externas).
  - `identidad.txt`: identidad clara y editable de Waix.
  - `memoria.py`: memoria privada local en JSONL (las actualizaciones nunca la sobrescriben).
  - `memoria_guardarrail.py`: comprueba `MemAvailable` antes de la prueba del perfil `telefono-6gb`; por debajo de 512 MB avisa y cancela esa tarea sin terminar procesos.
  - `herramientas.py`: herramientas reversibles con respaldo `.bak`, `deshacer()` y registro en `decisiones.jsonl`.
  - `waix_core.py`: CLI y motor mínimo (`entender -> responder breve -> actuar seguro -> registrar decisión`).
  - `prueba_fija.py`: prueba fija local offline (verifica identidad, memoria, respaldos, rollback, CLI, latencia y RAM).
- `profiles/`: perfiles de hardware en JSON.
  - `telefono-6gb.json`: Android/Termux <= 6 GB RAM, máximo 7 de 8 núcleos, modelos 1B–4B cuantizados, límites térmicos, de batería y un mínimo de 512 MB de memoria disponible antes de la prueba.
  - `pc-cpu.json`: PC solo CPU de 8–16 GB RAM, modelos 3B–8B.
  - `pc-gpu.json`: PC con GPU >= 8 GB VRAM y >= 12 GB RAM, modelos 7B–27B (incluye candidatos ternarios como Loyal 6GB marcados solo para evaluación con prueba fija).
  - `nube.json`: nodo/hub opcional en la nube (solo datos públicos).
- `manifest.json` y `build_manifest.py`: manifiesto versionado con SHA-256, tamaños y reglas de hardware.
- `clonar.sh` y `sync.sh`: la actualización del perfil de teléfono comprueba primero el guardarraíl de memoria; los archivos del manifiesto se verifican por SHA-256 y una prueba fija offline valida el staging y la instalación. El respaldo `.bak` permite rollback automático si falla el intercambio o la validación final.
- `worker/`: puerta gratuita en Cloudflare Workers (`GET /`, `GET /api/manifiesto`, `GET /clonar`).

## Clonar en un comando

Puerta pública en Cloudflare Workers:

```bash
# Autodetección de hardware
curl -fsSL "https://waix-dios.waxfitogf.workers.dev/clonar" | bash

# Con perfil y carpeta explícitos
curl -fsSL "https://waix-dios.waxfitogf.workers.dev/clonar?perfil=pc-cpu" | bash -s -- --destino ./waix-pc
```

## Actualizar sin tocar la memoria local

```bash
bash ./waix-pc/sync.sh
```

La memoria privada vive en `datos_locales/` y nunca se sube ni se sobrescribe.

## Validación Android con presión de memoria

El workflow manual `.github/workflows/prueba-android-waix-dios.yml` reserva memoria dentro del emulador hasta acercarse a 663 MB disponibles, conserva un suelo de seguridad de 576 MB y libera su proceso al terminar. Sin red y con la presión activa, comprueba `sync.sh` al día, una actualización y el rollback ante un SHA-256 corrupto; cada instalación debe pasar `prueba_fija.py` offline (10/10). También ejecuta el guardarraíl y la prueba fija del checkout bajo presión, y adjunta hashes antes/después, `MemAvailable`, `dumpsys meminfo`, el estado de reserva, el RSS pico, los logs y el resumen PASS/FAIL como `prueba-android-waix`.

Para ejecutarlo: GitHub → **Actions** → **Prueba Android Waix Dios** → **Run workflow**. El resultado `pixel_techo_resultado` compara la memoria disponible medida (objetivo 663 MB, con el umbral del perfil de 512 MB) y el RSS pico de la prueba con los ~663 MB libres del Pixel de 5,3 GB.
El resumen incluye `checkout_sha256` y `liberacion_presion`; los artefactos conservan los hashes comparados, el estado final del asignador y `/proc/meminfo` tras su salida. La liberación solo pasa si el asignador indica `released`, ya no está en ejecución y se pudo leer `MemAvailable`.

Validaciones locales del código:

```bash
bash -n waix-dios/clonar.sh waix-dios/sync.sh waix-dios/scripts/prueba_android_ci.sh
python3 -m py_compile waix-dios/core/memoria_guardarrail.py waix-dios/scripts/presion_memoria_android.py waix-dios/build_manifest.py
WAIX_OFFLINE=1 python3 waix-dios/core/prueba_fija.py
```
