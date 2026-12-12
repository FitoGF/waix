# reserva_cupo_urgencias — Reserva para urgencias
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir persistencia atómica (write+rename) y test de concurrencia simulada (10 hilos).
- Componentes: `cupo.py`, `guardia.py` (existentes), `test_cupo.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `guardar_atomico(estado: dict, ruta: str) -> None`: `tmp=ruta+".tmp"; json.dump(estado, open(tmp,'w')); os.rename(tmp, ruta)`.
  2. `cargar_seguro(ruta: str) -> dict`: `try: return json.load(open(ruta)) except: return {}`.
  3. `test_concurrencia() -> bool`: 10 hilos llaman `registrar` 100 veces cada uno → total 1000, sin corrupción.
  4. `test_urgente_pasa() -> bool`: estado al 95% límite, `puede_usar(..., urgente=True)` → True; `urgente=False` → False.
  5. `benchmark() -> float`: 1000 ops `registrar`+`puede_usar` mide ms.
- Pruebas: concurrencia OK; reglas urgente/no urgente correctas; bench <100 ms.
- Criterio de terminado: Backstage "🛡️ Cupo test" muestra "Concurrencia OK, Urgente OK, 1000 ops 42 ms".
- Riesgos y cómo evitarlos: RAM — estado ~5 KB; batería — test <0,2 s; sin internet — local; atomicidad evita corrupción.

