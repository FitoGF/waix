# PISTA_AHORA

## verificar_acciones paso 4 · escalón 6

### Qué pasa
Los retornos `hecho` / `NO verificado` ya salen bien (True True True). Falla la lista `ok` porque `r.jsonl` acumula corridas viejas (había ~38 líneas).

### Diccionario
- append (`'a'`): agrega al final; no borra lo anterior
- registro: archivo JSONL; el check lee TODAS las líneas

### Escalón 6
1. En el dir del proyecto: elimine `r.jsonl` (y cualquier copia de prueba)
2. No modifique `def confirmar` si ya escribe UNA línea por llamada
3. Vuelva a correr el check con registro limpio → debe dar `[True, False]`

### No hacer
No pegue plan JSON ni reescriba todo verificar.py.

