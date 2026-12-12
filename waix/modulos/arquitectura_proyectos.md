# Arquitectura de proyectos de Waix

<!-- modulo: arquitectura_proyectos
palabras_clave: arquitectura, proyecto, proyectos, pedido, slug, pasos, paso, verificar, copiar, bak, ok_implementar, cola, elegibles, autopista, modulo, módulos, entrada, logica, lógica, salida, prueba, bin, modulos, rutas, local_rutas, index.html, plataformas, virus, descomponer, diseñar, investigar, colmena
descripcion: Manual de cómo descomponer una petición en un proyecto Waix con pasos verificables, sin reescribir el núcleo.
-->

Manual local (09/11). Describe cómo funcionan de verdad los proyectos de Waix, no un esquema inventado. La Colmena y `investigar.disenar()` deben seguir este formato.

## 1. Qué es un proyecto

Cada proyecto es un JSON en `~/.waix/entrenamiento/proyectos/<slug>.json`. Campos reales que ya usa la cola:

- `slug`, `pedido`, `estado` (`pendiente`, `activo`, `en_espera`, `propuesto`, `produccion`, `pausado`, `archivado`), `prioridad`, `pasos`, a veces `copiar`, `destino`, `depende`, `urgente`.
- El estado visible en el chat (`completado`, `en_progreso`, `pendiente`, `pausado`) sale de ese JSON (misma regla que `proyectos.estado_humano` / `local_rutas`). No hay otra cola.
- Un paso tiene `id`, `tarea`, `archivo`, `fmt`, `check`, `contexto`, `pistas`, `estado` (`pendiente` u `ok`). El `check` es medible: casi siempre `{"tipo":"py_func","prueba":"...","esperado":"..."}` o un `regex`.
- El trabajo de un paso se hace en una **COPIA** bajo `~/waix/work/proyecto_<slug>/`, con `.bak` (o `.bak-<marca>`) **antes** de editar. No se pisa el original hasta que el mentor (o el usuario) deje `~/.waix/ok_implementar_<slug>`. **Waix nunca crea ese archivo.**
- Si un paso se atasca o se pausa, Waix puede buscar una **autopista** (primero local/gratis, luego como máximo una consulta a la nube), con tope de 2 por proyecto y día, y contra el cupo de 500. Las pistas del mentor mandan si existen.

## 2. Cómo descomponer una petición

Toda petición se parte en módulos chicos, cada uno con cuatro caras:

1. **Entrada** — qué datos recibe (texto, archivo, evento de la UI, error).
2. **Lógica** — una función o un script corto que hace una sola cosa.
3. **Salida** — qué devuelve o qué archivo deja (texto, dict, código generado).
4. **Prueba** — un `check` que se puede ejecutar y comparar con un `esperado` fijo.

Reglas de corte:

- Un paso = una función nueva o un cambio acotado (no “hacer toda la app”).
- El paso 1 crea el archivo y la primera función; los siguientes **agregan** y conservan lo anterior.
- El enunciado nombra el archivo, la firma y un ejemplo de entrada/salida.
- Si hace falta UI, el paso trabaja sobre una **copia** de `www/index.html`, no sobre el archivo vivo.
- Si la petición menciona otro sistema (Swift, PowerShell, zsh) se elige plataforma según `plataformas.md`: usar lo disponible, no fallar.

## 3. Dónde va cada cosa

| Qué | Dónde | Cuándo |
|-----|--------|--------|
| Herramienta o script reutilizable | `~/waix/bin/` (primero la copia en `work/proyecto_<slug>/`) | módulos Python/bash que Waix va a llamar |
| Ruta o manual local, sin modelo | `~/waix/modulos/` (`local_rutas.py`, `intenciones.json`, este manual, `investigar.py`) | detección de pedidos, diseño, diagnóstico |
| Interfaz del chat | copia de `~/waix/www/index.html` | gestos, botones, estilos |
| Diccionarios y errores | `~/waix/bin/diccionario*.json`, `errores*.json` | pistas y consulta local |
| Pruebas de lenguaje/SO | `~/waix/plataformas/` y `plataformas.md` | elegir runtime y no exigir lo que no hay |
| Cola y estado | `~/.waix/entrenamiento/proyectos/<slug>.json` | la única fuente de verdad |

No se reescribe el núcleo (`waix-api.py`, el bucle de `proyectos.py`) para cada petición: se agrega un módulo y, si hace falta, una ruta o una intención.

## 4. Extender sin reescribir el núcleo (analogía del virus, 03/11)

Waix se adapta a lo que hay —poca RAM, sin internet, herramienta ausente, error nuevo— y usa lo disponible en vez de fallar. Crece sumando módulos (como `crecer_modulos`: `registrar_seguro` + `llamar`) sin rehacer el código inicial.

Límites que no se cruzan (también en `plataformas.md`):

- Nunca copiarse a otros equipos.
- Nunca esconderse ni apagar los registros.
- Nunca saltarse permisos (no instalar, borrar, enviar, gastar ni tocar la bóveda sin OK explícito). Waix no crea `ok_implementar_*`.

## 5. Criterios de éxito de un paso

Un paso está bien planteado solo si:

- Se puede ejecutar su `check` en el sandbox del proyecto, sin red.
- Tiene un `esperado` concreto (número, texto o código de salida), no “que se vea bien”.
- Si falla, el error es del paso, no de un archivo que otro paso ya marcó `ok`.
- No pide instalar paquetes ni tocar secretos.

## 6. Ejemplos reales (proyectos ya en producción)

**archivos_seguros** — pedido: leer archivos sin tumbarse. Paso 1: `seguro.leer(ruta)` devuelve el texto o `NO_EXISTE`. Paso 2: `contar_lineas` (0 si no existe). Paso 3: `mem_libre_mb` sobre un *texto* de meminfo, no sobre un comando. Cada paso tiene `py_func` con `print(...)` y un `esperado`.

**bash_exacto** — pedido: un script preciso. Paso 1: `unir.sh` imprime los argumentos unidos con `, `. Paso 2: con `-M` además los pasa a mayúsculas. La prueba corre `bash unir.sh` y compara la salida.

**pensar_hormiga** / **crecer_modulos** — pedidos de método, no de una app: `hormiga.dividir` / `claves` / `buscar` y `modulos.registrar_seguro` / `llamar`. Se extiende el núcleo por registro, no por reescritura. Sirven de plantilla cuando la petición es “agrega una capacidad”.

## 7. Cómo investigar una petición nueva

La función `investigar.disenar(peticion)` (módulo `~/waix/modulos/investigar.py`) hace esto, en este orden:

1. Consulta local: este manual, diccionarios, proyectos finalizados parecidos.
2. Solo si falta algo y hay cupo: **una** consulta a la Colmena pidiendo un diseño en el formato de este manual (cuenta en el cupo 500 y en el tope de 2 consultas por proyecto y día).
3. Devuelve el dict del proyecto (pasos chicos, checks medibles). No lo instala. Si `registrar=True`, lo escribe en la cola; si el slug ya existe, no lo pisa: solo compara.
4. Guarda lo aprendido en el diccionario de arquitectura.

Integración con la ruta «implementa X → proyecto» (otro trabajador): no hace falta editar `investigar.py` ni este manual. En esa ruta, después de detectar el pedido:

```python
import sys, os
sys.path.insert(0, os.path.expanduser("~/waix/modulos"))
import investigar
r = investigar.disenar(peticion, nube=True, registrar=False)
proyecto = r["proyecto"]   # dict listo para la cola
```

Si `r["existente"]` es True, comparar y no volver a registrar. Para pruebas de retención: `disenar(peticion, nube=False)` (100 % local, sin Colmena).

## 8. Memoria modular: solo sube a RAM lo que se usa (10/11)

Principio del usuario: «dependiendo de lo que esté haciendo es lo que sube a RAM, lo otro se mantiene en almacenamiento». El teléfono tiene 5,4 GB y Android usa la mayor parte.

- **Modelo local (llama-server :8080).** No arranca al iniciar el teléfono ni lo levanta el watchdog. El primer cliente que lo necesita llama a `local_llm.subir()`, que es el único punto de arranque. Usa un lock (`~/waix/work/llm.lock`) para que nunca haya dos procesos en :8080, espera a `/health` y anota el tiempo de carga en `~/waix/work/llm_cargas.jsonl` (3 s con el archivo en caché y unos 18 s en frío). `local_llm.chat()` lo levanta solo y marca la última actividad en `~/waix/work/llm.last`. El watchdog llama cada minuto a `local_llm.py --descargar-inactivo 600`: si pasaron 10 minutos sin pedidos y no procesa nada, lo mata por PID exacto, aunque reposo esté corriendo. Para dejarlo fijo: crear `~/waix/work/llm.fijo`.
- **Sin caché de prompts en RAM** (`--cache-ram 0`). El valor por defecto (8192 MiB) crecía hasta unos 600 MiB.
- **Clientes que hablan directo con :8080** (telegram, crear.py, waix-api `llm()`, retencion_eval): antes de pedir llaman a `local_llm.subir()`. Un cliente nuevo debe hacer lo mismo y nunca lanzar otro `llama-server` ni `llama-cli`.
- **Módulos pesados** (imagen MNN/difusión, voz, dibujo con numpy/Pillow): se corren en un subproceso que termina al acabar (`subprocess.run` con timeout), o se importan solo dentro de la función que los usa. Nunca se importan al inicio de waix-api, reposo o telegram.
- **Medir:** `python ~/waix/bin/local_llm.py --estado` (PIDs, idle, MB) y `bash ~/waix/bin/ram.sh info`.

## 9. Mantenimiento y limpieza autónomos (11/11)

`bin/mantenimiento.py` limpia los restos sin pedir permiso, pero **nunca borra directo**: todo va a `~/waix/papelera/AAAAMMDD/` con un `indice.jsonl` (origen → destino) y solo se vacían las carpetas de más de 7 días. `--restaurar AAAAMMDD [--filtro TEXTO]` devuelve cada cosa a su lugar.

- **Lista blanca:** `prueba_*` y temporales `*.tmp`/`tmp*` con más de 24 h; logs de más de 5 MB (se guarda el final); `.bak-*` de más de 14 días (siempre queda el más nuevo de cada archivo); `__pycache__`.
- **Nunca:** modelos (`models/`, `*.gguf`), `~/.waix`, `.git`, `apk-src`, archivos que sigue git, nombres que aparecen en el código, ni carpetas de proyectos.
- Corre solo una vez por día desde `reposo.py` (Waix ocioso, RAM ≥ 400 MB). `--simular` muestra qué haría sin hacerlo.
- Registro en `work/mantenimiento.log`; resumen en `para_mentor.md` solo si movió, liberó o falló algo.
- Si un proyecto necesita archivos de prueba que duren, que no se llamen `prueba_*`/`tmp*` o que estén dentro de su carpeta `proyecto_<slug>`.

## 10. Razonamiento antes de responder (11/11)

Módulo `modulos/razonamiento/` (proyecto «razonamiento», 4 etapas en orden): **interiorización** (identificar qué se pregunta: qué, quién, por qué, cuál, y contestar solo eso en 1–2 frases), **concordancia** (género, número, tiempo y el mismo sujeto de la pregunta), **lógica** (silogismos, verdadero/falso, condicionales, contradicciones) y **analítica** (partes numeradas, comparar según el criterio pedido, causa y efecto).

- El corrector es offline y por reglas (`razon.py`): si se usa el LLM local, siempre se verifica con reglas.
- Regla para cualquier respuesta: no pegar normas ni la propia identidad cuando no se preguntan.
- Las respuestas modelo de los ejercicios sirven como datos de LoRA.

