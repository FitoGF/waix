# Waix Dios (v1.0.0)

Repositorio maestro público y gratuito de **Waix Dios**. Desde aquí cada dispositivo (teléfono, PC solo CPU, PC con GPU o nodo en la nube) descarga únicamente el núcleo común (`core/`) y el perfil adaptado a su hardware, verifica cada archivo por **SHA-256**, corre la **prueba fija offline** y conserva intacta su memoria privada local.

## Estructura

- `core/`: núcleo 100 % offline en Python 3 estándar (sin dependencias externas).
  - `identidad.txt`: identidad clara y editable de Waix.
  - `memoria.py`: memoria privada local en JSONL (las actualizaciones nunca la sobrescriben).
  - `herramientas.py`: herramientas reversibles con respaldo `.bak`, `deshacer()` y registro en `decisiones.jsonl`.
  - `waix_core.py`: CLI y motor mínimo (`entender -> responder breve -> actuar seguro -> registrar decisión`).
  - `prueba_fija.py`: prueba fija local offline (verifica identidad, memoria, respaldos, rollback, CLI, latencia y RAM).
- `profiles/`: perfiles de hardware en JSON.
  - `telefono-6gb.json`: Android/Termux <= 6 GB RAM, máximo 7 de 8 núcleos, modelos 1B–4B cuantizados, límites térmicos y de batería.
  - `pc-cpu.json`: PC solo CPU de 8–16 GB RAM, modelos 3B–8B.
  - `pc-gpu.json`: PC con GPU >= 8 GB VRAM y >= 12 GB RAM, modelos 7B–27B (incluye candidatos ternarios como Loyal 6GB marcados solo para evaluación con prueba fija).
  - `nube.json`: nodo/hub opcional en la nube (solo datos públicos).
- `manifest.json` y `build_manifest.py`: manifiesto versionado con SHA-256, tamaños y reglas de hardware.
- `clonar.sh` y `sync.sh`: clonación y actualización atómica con verificación SHA-256, prueba fija obligatoria y rollback automático a `.bak`.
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
