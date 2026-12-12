# Prueba fija ampliada (12/12/2026, GROK)
- Total 142 preguntas: 22 «base» (modulos/lora_prueba.json, la de siempre) + 79 «visible» (lora_prueba_120.json) + 41 «reservada» (lora_prueba_120_reservada.json).
- Basadas en errores y reglas reales de Waix: pasos de proyectos (funciones que fallaron), errores de Python/bash/Termux, normas de FitoGF, identidad y proceso.
- REGLA: la parte «reservada» NUNCA se usa para entrenar ni para armar pistas/ejemplos. lora_lote.py la excluye (respaldo .bak-grok-reservada1212). Si un ejemplo de entrenamiento se parece a una reservada, se descarta.
- Cómo correrla: bash work/_fija120.sh ETIQUETA (apaga el reposo, espera, taskset -c 0-6 python work/run_prueba_fija120.py 8080 ETIQUETA, reposo on). Resultado: work/lora_prueba_fija120_ETIQUETA.json (puntaje total, por grupo y por tema).
- Para comparar un cambio: correr antes y después; mirar sobre todo «reservada» (si sube solo «visible», se memorizó).
- Línea base del LoRA v38e2: ver work/lora_prueba_fija120_20261212_09base.json
Línea base v38e2 (corrida 09:00, cortada por límite de tiempo en la pregunta 102/142): 22 base 22/22; visibles 50/79; reservadas 1/1. Faltan 40 reservadas: pendiente relanzar con work/_fija120.sh (límite subido a 3600 s).
