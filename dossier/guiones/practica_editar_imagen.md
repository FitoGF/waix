# practica_editar_imagen — Práctica: edición básica de imágenes
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: hecho (1/1 pasos).

## Propuesta de nemotron-ultra
- Objetivo: Añadir filtro "bordes" (Sobel) y modo batch (carpeta → carpeta); botón "Editar lote" en la app.
- Componentes: `editar.py`, `app/api.py` (`/imagen/batch`), `app/ui/imagen.html`, `PIL.ImageFilter`.
- Pasos para el modelo local de 0,5B:
  1. Función `bordes(ruta_entrada, ruta_salida)` que abre, convierte a `L`, aplica `ImageFilter.FIND_EDGES`, guarda.
  2. Función `batch_procesar(entrada_dir, salida_dir, operacion, **kwargs)` que itera `*.jpg,*.png`, crea `salida_dir`, llama a `operacion` por archivo.
  3. Endpoint `POST /imagen/batch` recibe `operacion`, `params`, lista de archivos (multipart), devuelve ZIP con resultados.
  4. UI: `<input type=file multiple webkitdirectory>`, select operación, botón "Procesar lote" → descarga ZIP.
  5. Test: 5 imágenes 2 MP → batch bordes genera 5 PNG con bordes visibles, originales intactos, RAM <80 MB.
- Pruebas: `bordes("in.jpg","out.png")` → `out.png` modo `L`, bordes detectados; `batch_procesar` 3 archivos → 3 salidas, 0 errores.
- Criterio de terminado: Botón "Editar lote" en la app procesa 20 fotos en <60 s; test 120 preguntas ≥95 %.
- Riesgos y cómo evitarlos: RAM → procesa una a la vez; batería → sin hilos extra; sin internet → PIL local.

