# lora_certero — Ejemplos LoRA certeros de identidad/normas (sin activar)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (2/2 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir validador de ejemplos LoRA contra `normas.json` y generador de dataset balanceado.
- Componentes: `certero.py`, `normas.json`, `diccionario.json`, `v38e2` (LoRA adapter).
- Pasos para el modelo local de 0,5B:
  1. En `certero.py`, añadir `validar_normas(ejemplo) -> bool`: carga `normas.json`, verifica que `respuesta` no viola ninguna regla (regex por norma).
  2. Añadir `balancear(ejemplos, max_por_tipo=50) -> list`: agrupa por `tipo` (identidad, norma, capacidad), trunca.
  3. Crear `generar_dataset.py`: lee `diccionario.json`, crea ejemplos sintéticos para cada norma, valida y balancea, guarda `lora_dataset.jsonl`.
  4. Añadir `test_certero.py`: 10 ejemplos válidos, 5 inválidos → `valida` y `validar_normas` aciertan.
  5. Documentar en `LORA_CERTERO.md` formato de ejemplo y pipeline.
- Pruebas:
  - `valida('¿Quién eres?', 'Soy Waix.')` → `True`.
  - `validar_normas({'messages':[...]})` → `True` si cumple normas.
  - `balancear(100 ejemplos, 10)` → ≤10 por tipo.
  - `generar_dataset.py` → `lora_dataset.jsonl` válido.
- Criterio de terminado: `waix lora-dataset` genera dataset; FitoGF ve en app (Entrenamiento → LoRA) botón "Generar dataset" y contador de ejemplos por tipo.
- Riesgos y cómo evitarlos: `normas.json` cambia → `validar_normas` recarga en cada llamada; dataset grande → streaming write.

