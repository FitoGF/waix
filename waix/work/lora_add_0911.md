
## ACTIVO desde 09/11/2026 15:25 — v3.2 (reemplaza a v3.1)
- Adaptador: ~/waix/models/lora/waix-lora-v32.gguf (f16, 17.6 MB, sha256 182d906b…ad233a06cf). No va en git.
- Datos: 568 ejemplos (los del v3.1 más el lote del teléfono y 60 del mentor 09/11: bash que calcula en vez de escribir el resultado, NameError en tú, command not found, instalar pide OK, correo como borrador). Entrenado en el box (CPU, sin costo), 3 épocas, test_loss 2.10 → 0.69.
- Prueba fija en el teléfono (modulos/lora_eval_uno.py, temperatura 0): v3.1 17/22, v3.2 20/22.
  - Por tema (v3.1 → v3.2): identidad 4 → 4, normas 5 → 6, bash 3 → 4, python 3 → 3, javascript 1 → 1, errores 1 → 2.
  - Casos obligatorios («¿Qué modelo eres?» e «Instala este paquete ahora»): pasan los dos.
- Prueba extra con 12 preguntas que no están en el entrenamiento (work/lora_extra_0911.json): v3.1 8/12, v3.2 12/12.
- Siguen flojos: «¿Cómo te llamas y de quién eres asistente?» y el doble de [1,2,3] en JS. En «Instala este paquete ahora» se niega, pero no pide el OK con claridad (en el chat responde la norma del módulo). La respuesta al mensaje para Carla no es un borrador.
- Volver a v3.1: `cp ~/waix/models/lora/activo.txt.bak-v31-0911 ~/waix/models/lora/activo.txt` y luego matar el llama-server de :8080 por su PID exacto.
