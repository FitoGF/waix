# aprender_del_error — Aprender del error
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme. Estado: archivado (4/4 pasos).

## Propuesta de nemotron-ultra
**Reactiva (núcleo del aprendizaje)**; `aprender_seccion` se fusiona aquí.  
- Objeto: Manejar error 400 (y otros) con lección + colmena, medir tokens, firmar error, decidir nube/anotar.  
- Componentes: `aprender.py` (ampliado), `colmena.py` (ya existe), `estado_nube.json` (cupo 5/día).  
- Pasos:  
  1. `tras_fallo_local(ex, error_de, buscar_error, leccion_verificada) -> dict`: arma `{"det":f"local {error_de}: {ex}", "fuente":"local"}`.  
  2. `tokens(s) -> int`: `len(s)//4`.  
  3. `ajustar_pedido(usuario, lecciones, err, max_tok=1800) -> str`: concatena `usuario + "\n" + lecciones_relevantes(err) + "\n" + err`; trunca a `max_tok`.  
  4. `firma(err) -> str`: normaliza (quita comillas, dígitos, minúsculas, espacios múltiples).  
  5. `puede_preguntar_causa(estado, firma) -> bool`: `estado["usos_hoy"].get(firma,0) < 5`.  
  6. `nube_o_anota(msgs, disponible, chat, log_path, proyecto, paso) -> dict`: si `disponible()` → `chat(msgs)` y logea `"nube"`; si no → append JSON line en `log_path` con `"anotado"` y devuelve `{"texto":"[offline] guardado para después"}`.  
- Pruebas:  
  - `tras_fallo_local(ValueError("x"),"parser",…)` → `det` contiene `"local parser: x"`.  
  - `tokens("hola mundo")` → `2`.  
  - `ajustar_pedido` respeta `max_tok` (cuenta tokens).  
  - `firma` igual para `"File \"a.py\" line 5"` y `"File \"b.py\" line 9"` → misma firma.  
  - `puede_preguntar_causa` cuenta por firma/día.  
  - `nube_o_anota` con `disponible=False` → escribe línea en log.  
- Criterio: En la app, botón “Reintentar con lección” usa `ajustar_pedido`; si cupo agotado, muestra “Guardado para la nube”.  
- Riesgos: Cupo nube (5/día/firma) evita gasto; `chat` solo si hay red; logs rotan 1 MB.

---

