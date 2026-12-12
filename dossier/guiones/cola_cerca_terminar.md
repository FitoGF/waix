# cola_cerca_terminar — Cola: primero los cerca de terminar
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (4/4 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir prioridad por "valor" (etiqueta usuario: alta/media/baja) y envejecimiento (proyectos antiguos suben prioridad).
- Componentes: `avance.py`, `cerca.py`, `ordenar.py`, `elegir.py`, `proyectos.py` (existente, lista proyectos con metadatos).
- Pasos para el modelo local de 0,5B:
  1. En `avance.py`: `fraccion` ya existe; añadir `peso_valor(valor_str) -> float`: 'alta'=1.0, 'media'=0.6, 'baja'=0.3, default=0.5.
  2. En `cerca.py`: `esta_cerca` ya existe; añadir `antiguedad_dias(fecha_creacion) -> float` días desde creación.
  3. En `ordenar.py`: `ordenar_cola` nuevo algoritmo: `score = fraccion*0.5 + peso_valor*0.3 + min(antiguedad/30, 1.0)*0.2`; orden descendente.
  4. En `elegir.py`: `elegir_siguiente` usa nuevo `ordenar_cola`; ignora proyectos con `estado='bloqueado'`.
  5. En `proyectos.py`: añadir campo `valor` en metadatos; UI para editar (select en Backstage).
- Pruebas:
  - `peso_valor('alta')` → 1.0; `'desconocido'` → 0.5.
  - `antiguedad_dias('2026-01-01')` en 2026-12-12 → ~346.
  - `ordenar_cola` con 3 proyectos mock → orden correcto por score.
  - `elegir_siguiente` salta bloqueados.
- Criterio de terminado: FitoGF en Backstage → "Cola" ve lista ordenada con score; puede cambiar "Valor" de cada proyecto; Waix elige el siguiente automáticamente.
- Riesgos y cómo evitarlos: Cálculo trivial (sin bucles pesados); `fecha_creacion` ISO string → `datetime.fromisoformat`; persistir `valor` en `proyecto.json`.

