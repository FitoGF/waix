# Cómo crear a WAIX — Documento consolidado de la colmena

---

## 1) Resumen simple para FitoGF (8 líneas, sin jerga)

WAIX es tu asistente local que vive en el Pixel, funciona sin internet y no gasta batería innecesaria.  
Su cerebro es pequeño (0,5B) pero consulta cuadernos (diccionarios) antes de improvisar.  
Aprende solo de lo que ya funcionó en el teléfono, probado paso a paso con pruebas automáticas.  
Nunca dice “listo” si no se ve o se oye el resultado: audio, texto en pantalla o APK que abre.  
El trabajo pesado (entrenar, compilar) se hace fuera; el teléfono solo ejecuta y verifica.  
La RAM es sagrada: apaga el modelo antes de abrir el navegador y usa 7 núcleos, deja 1 libre.  
Cada cambio pasa el examen fijo de 142 preguntas; si baja la nota secreta, se deshace.  
Tú mandas, WAIX obedece, registra y pide tu “OK” antes de tocar nada sensible.

---

## 2) Arquitectura recomendada

| Capa | Responsabilidad | Implementación concreta en Pixel 6a (5,4 GB RAM) |
|------|-----------------|--------------------------------------------------|
| **Núcleo duro** (siempre residente) | Router de intención, guardián de RAM, watchdog `/health` y `/api/busy`, cola de proyectos, servidor HTTP mínimo, TTS/STT local con caché. | Python `asyncio` + `aiohttp` (~40 MB RSS). **Sin modelo cargado**. |
| **Modelo en caliente** (bajo demanda) | Qwen 0.5B + LoRA activo solo cuando el router lo pide y `MemAvailable > 600 MB`. | `llama-server` GGUF Q4_K_M: `--ctx-size 1024 --batch-size 128 --threads 7 --n-gpu-layers 0 --no-mmap --mlock` → ~380 MB RSS. Apagado obligatorio antes de Chromium/Selenium. |
| **Memoria semántica** | Diccionarios JSONL + índice TF-IDF/BM25 + embeddings locales opcionales (MiniLM-L6-v2 INT8 ONNX, ~15 MB). | Búsqueda híbrida (palabras clave + vector) < 50 ms. `indice.json` generado automáticamente, no editado a mano. |
| **Ejecutor sandbox** | Corre pasos, valida `check` medible, mide RAM/tiempo, sin red. | `bin/sandbox.py` + `firejail --net=none --cpu=0-6 --rlimit-as=200M` (o `prlimit` + cgroups v2 sin root). |
| **Colmena / Mentores** | APIs externas (GROK, gratuitas) solo con internet y autorización del usuario. | Cliente `httpx` con retry/backoff; devuelven **pistas**, nunca soluciones completas. |
| **Persistencia** | Proyectos, logs, LoRA, diccionarios, memoria episódica. | SQLite (`waix.db`) WAL + `PRAGMA synchronous=NORMAL` para metadatos; archivos planos para blobs. Cifrado `age` en Bóveda. |

**Regla de oro:** *Nada* que no sea el núcleo duro reside en RAM permanente. Todo lo demás: **carga → usa → descarga**.

---

## 3) Diccionarios y manuales: mejoras

### 3.1 Entradas que faltan (prioridad alta)
- **Termux y RAM en Pixel:** `taskset -c 0-6`, núcleo 7 reservado, swap saturado, matar `llama-server` por PID exacto, apagar modelo antes de Chromium/Selenium, `pkg list-all | grep`, wakelock, arranque en boot, watchdog `/health` y `/api/busy`.
- **llama-server y LoRA:** flags, contexto, hilos, `batch=1`, descarga del adaptador con `activo.txt` vacío, rollback.
- **Proyectos y verificación:** paso válido = 1 función + 1 archivo + 1 `check` medible; trabajo en copia con `.bak`; nunca tocar el núcleo; primer carácter = código (nunca `{` de plan JSON); parche chico en vez de reescribir archivos grandes; tope de 30 intentos y rotación.
- **Android AGP 8+:** sin `package=` en manifest, `namespace/applicationId` en Gradle, Activity completa, permisos en tiempo de ejecución, `FileProvider`, prohibido `am start` con `file://` en Android 7+, compilar ≠ instalar.
- **Prueba visible:** “nunca decir listo sin prueba visible” (audio, texto en pantalla, APK que abre) → entrada de normas recuperable siempre.
- **Edición segura:** HTML/JS grande → `node --check`, `python3 -m py_compile`, `bash -n`, `zsh -n`, `python3 -m json.tool`.
- **Bóveda y secretos:** nunca texto plano, logs ni historial; solo `data.enc`, salt y `check.bin`; inputs enmascarados.
- **Dominios sin biblioteca:** juegos (ajedrez, damas, dominó, monopolio, parchís) y música/MIDI (`partituras_piano`, `practica_midi_naturales`) → crear `biblioteca_juegos` y `biblioteca_musica` mínimas.
- **Voz offline:** Edge TTS necesita internet → entrada de respaldo local y protocolo sin red.
- **Manuales no indexados:** reglas anti-fallo de `piano_apk` y `deslizar_para_citar` → entradas genéricas de diccionario.
- **Errores llama.cpp:** OOM, context overflow, slot full, KV cache full → acción automática “bajar `n_ctx`, reiniciar, liberar RAM”.
- **Router de intención:** mapeo palabra clave → módulo (ej. “compilar”→`cpp`, “apk”→`android`).
- **RAM acciones:** umbrales y acciones (ej. “MemAvailable < 300 MB → `apagar_modelo(); activar_swap_agresivo()`”).
- **Plantillas de proyecto:** esqueletos JSON por tipo (app, script, juego, docs) para `pedidos_a_proyecto`.

### 3.2 Formato común único (esquema v2 — JSON Lines)
```json
{
  "id": "bash:echo",
  "tipo": "comando|concepto|error|practica|procedimiento|norma",
  "modulo": "bash",
  "titulo": "echo",
  "keywords": ["imprimir", "salida", "print"],
  "cuando": "cuando el usuario pide imprimir texto en bash",
  "hace": "Imprime texto con salto de línea. Máx. 40 palabras.",
  "ejemplo_ok": "echo hola",
  "ejemplo_falla": "echo sin comillas con $variable se expande",
  "verifica": "bash -n script.sh && ./script.sh",
  "fuente": "probado_pixel_2026-11-01",
  "confianza": "probado_pixel|probado_sandbox|no_probado",
  "proyecto_origen": "bash_exacto",
  "tokens_aprox": 25,
  "hash": "sha256_contenido",
  "version": 1
}
```
**Reglas:** `id` estable `modulo:nombre_normalizado`; `hace` ≤280 caracteres; ejemplo mínimo ejecutable; `verifica` obligatorio en código; `confianza` obligatoria; `indice.json` generado desde diccionarios, no a mano. Migración con `bin/normalizar_diccionarios.py` (valida esquema, escribe `.jsonl`, borra duplicados por `hash`).

### 3.3 Evitar duplicados y basura
- Trabajo nocturno (estilo `lora_lote.py`): similitud TF-IDF/coseno >0,85, mismo `pattern` de error, mismo nombre sin acentos → **cuarentena**, no guardado directo.
- Registro por entrada: veces recuperada, veces usada en código final, si el paso pasó el `check` tras usarla. Lo que nunca se recupera en 90 días y no es norma → **archivar**, no borrar.
- Validación local antes de guardar: JSON válido, esquema v2, ejemplo corre en sandbox (Python/bash/JS), tamaño dentro de límite.
- Una sola fuente por tema: si está en manual, se indexa como entrada; el manual queda como explicación larga, el diccionario como ficha corta.
- Política “una entrada, una verdad”: si `confianza` cambia, se actualiza *in-place* (mismo `id`), no se añade otra.
- Limpieza programada semanal: `bin/podar_diccionarios.py` elimina entradas con `confianza:"no_probado"` > 30 días y `fuente:"colmena"` sin confirmación local.

### 3.4 Validar lecciones de internet antes de guardar (4 puertas)
1. **Fuente y fecha:** preferir documentación oficial.
2. **Reproducir en Pixel/Termux:** copiar a `~/waix/work/`, ejecutar con restricciones reales de RAM, no copiar el texto.
3. **Guardar salida real:** `mensaje_real` (como `errores_bash/cpp/javascript`).
4. **Si no corre en el teléfono:** marcar `no_probado` y **no usarla en pasos críticos**. Para conocimiento general, exigir dos fuentes coincidentes. El mentor opina, pero **no reemplaza la prueba local**.

### 3.5 Medir si un diccionario ayuda
- **Prueba fija de 142 preguntas** (22 base + 79 visibles + 41 reservadas) antes y después, con router encendido y apagado. Mirar sobre todo la parte **reservada**: si sube solo lo visible, hay memorización.
- **Proyectos reales:** intentos por paso, acierto al primer intento, tiempo hasta `ok`, precisión de recuperación en top-3.
- **Métricas de router:** `aciertos_router / consultas_router` por módulo (log en `rastro.json`).
- **A/B silencioso 48 h:** 50 % consultas usan diccionario, 50 % van directo al modelo; comparar latencia, RAM y calidad (juicio usuario: “útil / basura”).
- **Umbral:** si `utilidad < 0,15` (pocas consultas resueltas sin modelo) → marcar `candidato_a_podar`.
- **Línea base:** terminar primero v38e2 (quedó en 102/142).

---

## 4) Cómo debe aprender, planear y verificarse

### 4.1 Aprendizaje (jerarquía clara)
| Mecanismo | Qué aporta | Integración sin reventar RAM |
|-----------|------------|------------------------------|
| **LoRA = hábitos, no datos** | Identidad, normas, formato de paso, anti-patrones (nunca plan JSON, nunca reescribir todo, parche chico). | Entrenamiento **solo fuera del teléfono** (Kaggle/Colab/box). `lora_lote.py` junta ≥ 50 ejemplos nuevos verificados → sube dataset → job remoto → descarga `.gguf` → `activo.txt` + reinicio `llama-server`. En el móvil **solo inferencia**. |
| **Diccionarios = hechos** | Datos estables, APIs, patrones de error, plantillas. Recuperables sin internet. | Inserción inmediata tras validación usuario. Índice TF-IDF actualizado < 1 s. |
| **Ejemplos resueltos = mejor escuela** | Contexto “cómo se hace esto aquí” (few-shot dinámico). | Router selecciona ≤ 3 ejemplos del módulo relevante (`caja_bloques`, `errores_*`, `soluciones`) e inyecta en *system prompt* (máx. 200 tokens). |
| **Recuperación episódica** | “La vez que arreglé X”. | `casos.py` (TF-IDF + coseno) sobre `rastro.json` + `soluciones.json`. Devuelve 1-2 casos análogos. |

**Flujo único de aprendizaje:**  
`error / necesidad` → `sandbox` resuelve → `check` pasa → `usuario OK` → **simultáneamente**: (1) entrada en diccionario, (2) ejemplo en `lora_lote.jsonl`, (3) caso en `rastro/soluciones`.

### 4.2 Planificación
- **Proyecto = DAG de pasos** con `dependencias` explícitas (`"necesita": ["paso_2"]`).
- **Validador sin LLM** rechaza si: falta `check`, paso toca el núcleo, genera archivo entero grande, necesita root/internet sin avisar.
- Cada paso: **copia de trabajo (`.bak`) → código chico → `check` → si falla, buscar en `errores` → parche mínimo → reintentar**.
- Límite: **30 intentos** → pausa + rota. *Backoff exponencial* y petición automática de pista a mentor en intentos 10 y 20 (paquete: patrón, últimas líneas, resultado del `check`, no todo el historial).

### 4.3 Verificación (determinista, nunca LLM como juez)
- **`check` obligatorio** por paso: `tipo: py_func | regex | http_code | file_exists | audio_played | apk_installed`. Sin `check` → el paso no se crea.
- **Prueba fija 142 preguntas: gate bloqueante** para cualquier merge a `produccion`. `work/_fija142.sh` debe devolver 0 solo si `reservada ≥ baseline - 2`.
- **Validación sintáctica antes de guardar:** `python3 -m py_compile`, `bash -n`, `node --check`, `zsh -n`, `python3 -m json.tool`.
- **Prueba visible** obligatoria para declarar “listo”: audio que suena, texto en pantalla, APK que abre.

---

## 5) Plan en 3 etapas

| Horizonte | Objetivo medible | Acciones clave (máx. 3 por etapa) |
|-----------|------------------|-----------------------------------|
| **2 semanas** (sprint “estabilidad”) | 0 crashes OOM; prueba fija 142/142 ≥ baseline; latencia P95 < 3 s. | 1. Migrar todos los diccionarios a JSONL v2 + índice único + adaptador de lectura. 2. `bin/ram_guard.py`: antes de cualquier acción, `assert MemAvailable > umbral(acción)` (modelo 600 MB, build 400 MB, navegador 800 MB). 3. Gate `_fija142.sh` obligatorio en `bin/columna_verde.py` antes de `estado: produccion`. Limpieza de proyectos zombi (`practica_err_*` en 0/1: archivar o arreglar plantilla). |
| **2 meses** (sprint “cerebro útil”) | Router acierta módulo > 90 %; 0 pasos sin `check`; LoRA v39 + 15 % aciertos en parte reservada. | 1. Entrenar LoRA v39 en Kaggle con **solo** ejemplos post-v38e2 + 200 curados a mano (identidad, normas, errores frecuentes). 2. Embeddings locales ONNX (MiniLM INT8) para recuperación semántica híbrida. 3. UI “Consejo de mentores” funcional: `pedir_ayuda` → colmena → sandbox → usuario aprueba → auto-guarda en diccionario/LoRA-lote. Bibliotecas mínimas `biblioteca_juegos` y `biblioteca_musica`. Protocolo de pistas al mentor documentado. |
| **6 meses** (sprint “autonomía real”) | Waix resuelve 80 % peticiones FitoGF sin internet; compila su propio APK; mantiene su propio código. | 1. **Auto-extensión:** Waix detecta módulo faltante → busca en colmena → valida en sandbox → integra (diccionario + LoRA-lote) sin intervención. 2. **WaixOS builder:** pipeline Kaggle (compilar kernel + rootfs + apps) → artefacto `.img` verificado en QEMU user-mode. 3. **Memoria episódica persistente:** SQLite FTS5 + embeddings → “recuerda” contexto de sesiones previas (privacidad: solo en disco, cifrado `age` con passphrase usuario). Cobertura equilibrada Python/bash/JS/Android probados en Pixel como prioridad. |

---

## 6) Coincidencias entre modelos (consenso fuerte)

1. **Arquitectura en capas** con núcleo duro residente y modelo bajo demanda.
2. **Router determinista sin LLM** (reglas + TF-IDF/BM25) como primera línea; modelo solo si no hay entrada local.
3. **LoRA = hábitos/normas**, no enciclopedia; entrenamiento **exclusivamente fuera del teléfono**.
4. **Diccionarios = hechos** (RAG duro) con formato único, versión, hash, confianza y `verifica` obligatorio.
5. **Ejemplos resueltos (`soluciones`)** como principal material de few-shot y entrenamiento.
6. **Pasos chiquitos** (1 función + 1 archivo + 1 `check` medible), trabajo en copia `.bak`, parche mínimo, tope 30 intentos + rotación.
7. **Guardián de RAM** obligatorio: apagar modelo antes de navegador/build, `taskset 0-6`, umbrales duros.
8. **Prueba fija (120/142) como gate bloqueante** antes/después de cada cambio; parte reservada detecta memorización.
9. **Sandbox obligatorio** para todo código (límites RAM/CPU/tiempo, sin red) antes de persistir.
10. **Mentores = pistas**, nunca soluciones; lo aprendido se queda en casa (diccionarios/LoRA-lote).
11. **Nunca “listo” sin prueba visible** (audio, pantalla, APK).
12. **Secretos solo cifrados** (`data.enc`, salt, `check.bin`); nada en logs/historial/texto plano.
13. **Eliminar modelos > 0,5B** y `pkg search`; usar `pkg list-all | grep`.
14. **Índice único generado automáticamente**, no editado a mano.
15. **Validación sintáctica automática** antes de guardar (py_compile, bash -n, node --check, json.tool).

---

## 7) Desacuerdos y recomendación del consolidador

| Tema | Diferencia | Recomendación |
|------|------------|---------------|
| **Tamaño de contexto del modelo** | muse: ≤300 palabras totales; nemotron-ultra: `--ctx-size 1024` (~800 tokens). | **Usar 1024 tokens** (≈ 750 palabras) para que quepan normas + 1-2 ejemplos + prompt. Forzar `hace` ≤280 chars y few-shot ≤200 tokens. |
| **Embeddings locales** | muse: no menciona; nemotron-ultra: MiniLM INT8 ONNX opcional (~15 MB). | **Incluir en etapa 2 meses** como recuperación semántica híbrida (keywords + vector). Si RAM < 500 MB libre, desactivar y caer a TF-IDF puro. |
| **Formato de diccionario** | muse: campo `cuando` + `tokens_aprox`; nemotron-ultra: `hash` + `version` + JSONL. | **Adoptar esquema v2 consolidado** (ver §3.2) con **todos** los campos: `id, tipo, modulo, titulo, keywords, cuando, hace, ejemplo_ok, ejemplo_falla, verifica, fuente, confianza, proyecto_origen, tokens_aprox, hash, version`. Migración única con `normalizar_diccionarios.py`. |
| **Número de preguntas en prueba fija** | muse: 142 (22+79+41); nemotron: 120. | **Mantener 142** (estructura actual v38e2). Documentar desglose en `PRUEBA_FIJA.md`. |
| **Limpieza de entradas no probadas** | muse: archivar a 90 días; nemotron-ultra: borrar `probado:"no"` > 30 días. | **Archivar (no borrar) a 60 días** si `confianza:"no_probado"` y `fuente:"colmena"` sin confirmación local. Normas y `probado_pixel` nunca se archivan. |
| **Mentor GROK** | nemotron-3.5: revisión semanal de entradas nuevas; muse: mentor opina pero no reemplaza prueba. | **Mentor solo da pistas** (diseño, anti-patrones). Validación de entradas nuevas = **prueba local + OK usuario**. Revisión semanal de métricas de router, no de entradas individuales. |
| **Firejail / root** | nemotron-ultra sugiere `firejail` (requiere root o suid). | **Usar `prlimit` + cgroups v2 sin root** en Termux proot-distro; `firejail` solo si se rootea el dispositivo (fuera de alcance actual). |

---

## 8) Top 10 recomendaciones (consolidadas y priorizadas)

1. **Prueba visible o no existe.** WAIX nunca dice “listo” sin evidencia: audio que suena, texto en pantalla, APK que abre. El backend respondiendo no basta.
2. **Pasos atómicos con `check` medible.** Cada tarea = 1 función + 1 archivo + 1 verificación automática (`py_func`/`regex`/`file_exists`/`audio_played`). Sin `check` no hay paso.
3. **Cerebro chico, cuadernos grandes.** El modelo 0,5B no memoriza: consulta diccionarios (RAG duro) antes de generar. Cuidar los cuadernos (formato único, índice, confianza, `verifica`) vale más que agrandar el modelo.
4. **RAM es combustible: mide antes de gastar.** `ram_guard.py` obligatorio: modelo 600 MB, build 400 MB, navegador 800 MB. Apaga modelo antes de Chromium/Selenium. `taskset -c 0-6`, núcleo 7 libre. Swap saturado = no levantes modelo.
5. **Examen fijo antes y después de cada cambio.** 142 preguntas (22 base + 79 visibles + 41 reservadas). Si baja la **reservada**, revierte. Sin examen no hay mejora real.
6. **SandBox siempre: nada corre en vivo sin red de seguridad.** Código de colmena, parches, pasos de proyecto → `bin/sandbox.py` (límites RAM/CPU/tiempo, sin red). Si no pasa el `check`, no existe.
7. **LoRA se entrena en la nube gratis, nunca en el móvil.** Kaggle/Colab CPU gratis. Junta ≥ 50 ejemplos verificados → sube → entrena → baja `.gguf` → `activo.txt` → reinicia servidor. En el Pixel **solo inferencia**.
8. **Parchea, no reescribas.** Cambios en HTML/JS/archivos grandes = diffs mínimos (`VIEJO/NUEVO`). Reescribir entero = bugs nuevos, pérdida de Bóveda/Backstage, horas perdidas.
9. **Internet solo para preguntar, lo aprendido se queda en casa.** Colmena/mentores = biblioteca externa. Lo que sirve → guárdalo en tus diccionarios/LoRA-lote con `confianza:"probado_pixel"`. Mañana sin wifi sigues sabiéndolo.
10. **Tú mandas, WAIX obedece y registra.** Nada de instalar, borrar, enviar, gastar batería ni tocar la Bóveda sin tu “OK” en pantalla. Logs públicos, código tuyo, teléfono tuyo. WAIX es *tu* herramienta, no un inquilino.