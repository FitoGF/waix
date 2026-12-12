# Plan de generación de imágenes local (Pixel 4 XL, sin internet)

## Motor
- **stable-diffusion.cpp** compilado en Termux (solo CPU).

## Modelo
- Modelo ligero tipo **SD-Turbo** o **tiny-SD** cuantizado **q4_0** o **q8_0** (≈ 200–500 MB en disco).

## Tamaño de imagen
- **256×256** o **512×512** píxeles (empezar con 256 para medir).

## RAM estimada
- **256×256, q4_0**: ~**600–800 MB**  
- **512×512, q4_0**: ~**1.2–1.6 GB**  
- **q8_0** suma ~30–40 % más RAM.

## Tiempo estimado (CPU Snapdragon 855, 4 hilos)
- **256×256, 4–8 pasos (SD-Turbo)**: **15–30 s**  
- **512×512, 20–30 pasos (tiny-SD)**: **2–4 min**

## Vulkan / GPU
- Adreno 640 expone **Vulkan 1.1**; ggml/gguf exige **≥ 1.2** → **no usable**.  
- Forzar `--gpu-layers 0` (CPU pura).

## Pasos mínimos
- Compilar stable-diffusion.cpp en Termux (`cmake -DGGML_OPENMP=ON …`).
- Convertir/descargar modelo `.gguf` (q4_0 o q8_0) y colocar en `~/waix/models/`.
- Ejecutar inferencia de prueba: `./sd -m modelo.gguf -p "prompt" -W 256 -H 256 -s 4 --gpu-layers 0 -o salida.png`.
- Medir RAM real, tiempo y temperatura; ajustar pasos/tamaño según margen térmico.
- Integrar en pipeline `generador_medios` (entrada texto → imagen .png → opcional .webp).

> **Nota**: No descargar modelos en este paso; solo dejar el plan listo para la medición del paso 5.
