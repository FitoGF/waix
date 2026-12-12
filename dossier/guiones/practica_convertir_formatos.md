# practica_convertir_formatos — Práctica: convertir formatos de archivos
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Soportar streaming para archivos >50 MB y añadir conversión CSV↔Parquet; botón "Convertir" en la app con selector de formato.
- Componentes: `convertir.py`, `requirements.txt` (añadir `pyarrow`), `app/ui/convertir.html`, `app/api.py` (endpoint `/convertir`).
- Pasos para el modelo local de 0,5B:
  1. Función `convertir_stream(origen, destino, chunk_size=1<<20)` que lee/escribe en bloques para CSV→JSON y JSON→CSV.
  2. Añadir rama `if origen.suffix=='.parquet' or destino.suffix=='.parquet':` usando `pyarrow.csv` / `pyarrow.parquet`.
  3. En `app/api.py`, endpoint `POST /convertir` que recibe `origen`, `destino`, `formato` y devuelve `{ok, bytes_escritos}`.
  4. En `app/ui/convertir.html`, formulario con `<input type=file>`, `<select id=fmt>`, botón que llama a `fetch('/convertir',...)`.
  5. Test de regresión: 3 archivos (1 KB, 10 MB, 60 MB) × 4 formatos → todos generan salida válida y original intacto.
- Pruebas: `convertir("a.csv","b.json")` → `b.json` existe y `json.load` ok; `convertir("big.csv","big.parquet")` → `parquet` legible, RAM <100 MB.
- Criterio de terminado: Botón "Convertir" en la app convierte 60 MB CSV→Parquet en <30 s sin OOM; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → streaming + chunk_size; batería → proceso único, sin polling; sin internet → `pyarrow` preinstalado en Termux.

