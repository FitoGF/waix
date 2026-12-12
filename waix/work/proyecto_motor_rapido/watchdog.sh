# Paso 2/5: En watchdog.sh dejá TODOS los arranques de llama-server con '-t 2 -tb 4' y agregá '--cache-reuse 256'. Tiene que pasar 'sh -n'.

Contexto real:
--cache-reuse 256 deja que llama-server reutilice el comienzo del pedido que ya procesó. En la prueba, el segundo pedido procesó 14 tokens en vez de 535.
