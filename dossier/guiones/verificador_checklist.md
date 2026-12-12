# verificador_checklist — Verificador de mi checklist (ordenado, certero)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir persistencia de checklist por proyecto (JSON) y test de ciclo completo (marcar → siguiente → entregar).
- Componentes: `verificador_checklist.py` (existente), `checklist_proyecto.py` (nuevo), `test_checklist.py` (nuevo).
- Pasos para el modelo local de 0,5B:
  1. `cargar(slug: str) -> dict`: `json.load(open(f"checklists/{slug}.json"))` o `{punto:False for punto in LISTA_MAESTRA}`.
  2. `guardar(slug: str, marcados: dict) -> None`: atomic write.
  3. `ciclo_completo(slug: str) -> bool`: simula marcar todos en orden → `puede_entregar` True → `siguiente_paso` ''.
  4. `test_persistencia() -> bool`: guardar → recargar → iguales.
  5. `test_ciclo() -> bool`: `ciclo_completo` True.
- Pruebas: persistencia y ciclo OK.
- Criterio de terminado: Backstage "✅ Checklist" select proyecto → muestra checklist con checkboxes; botón "💾 Guardar" persiste; botón "🧪 Ciclo" → "OK".
- Riesgos y cómo evitarlos: RAM — checklists ~10 KB c/u; batería — test <0,2 s; sin internet — local.

