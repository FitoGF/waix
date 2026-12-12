# aprender_de_verdad — Aprender de verdad
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: archivado (4/4 pasos).

## Propuesta de nemotron-ultra
**Fusiona en `aprender_del_error`** (misma meta, menos pasos).  
- Objetivo: Waix detecta errores repetidos, cambia de enfoque y pide ayuda al 3er fallo idéntico.  
- Componentes: `aprender.py` (nuevo módulo en `~/waix/bin/`), diccionario `lecciones.json`.  
- Pasos:  
  1. `firma_error(traza:str) -> str`: extrae última línea con `Error`/`Exception`; normaliza (minúsculas, quita rutas/números).  
  2. `es_repetido(cod_nuevo, cod_previo, firma_nueva, firmas_previas, umbral=0.9) -> bool`: `difflib.SequenceMatcher` entre códigos; `True` si ratio ≥ umbral y firma igual.  
  3. `lecciones_relevantes(firma, lecciones) -> list`: filtra lecciones cuyas keywords (extraídas de `firma`) coincidan ≥ 1.  
  4. `decidir(historial) -> str`: si última firma aparece 3 veces en `historial` → `"PIDE_AYUDA"`; si 2 veces → `"CAMBIA_ENFOQUE"`; si 1 → `"REINTENTA"`.  
- Pruebas:  
  - `firma_error("File \"x.py\", line 1\nIndentationError: expected an indented block")` → `"indentationerror expected an indented block"`.  
  - `es_repetido` con códigos idénticos → `True`; con 10 % diff → `False`.  
  - `lecciones_relevantes("indentationerror", [{"kw":["indent"]},{"kw":["type"]}])` → solo la primera.  
  - `decidir([{"firma":"e1"},{"firma":"e1"},{"firma":"e1"}])` → `"PIDE_AYUDA"`.  
- Criterio: FitoGF ve en la app (panel “Consejo”) el badge “Aprendiendo: CAMBIA_ENFOQUE” o “PIDE_AYUDA” tras 2/3 fallos iguales.  
- Riesgos: RAM (diccionario pequeño, <50 KB), batería (solo CPU ligera), offline (todo local).

---

