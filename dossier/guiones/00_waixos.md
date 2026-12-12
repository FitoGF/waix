# WaixOS — guion técnico completo (PRIORIDAD 1)
Proyecto de Waix · Wonderful Artificial Intelligence Xtreme.

# GUION CONSOLIDADO (colmena)
# GUION TÉCNICO CONSOLIDADO DE WaixOS  
**Waix · Wonderful Artificial Intelligence Xtreme — 12/12/2026**  
**Destino:** Pixel 3 “blueline” (aarch64, Android stock, **sin root**, bootloader bloqueado)  
**Base verificada:** WaixOS v1 en Kaggle: Alpine minirootfs aarch64 3,87 MB (sha256) + `/sbin/waix-init` POSIX sh (busybox) `start/status/stop/restart`; lee `/etc/waix/servicios.conf` (`nombre|comando`); demo `svc_a`, `svc_b` (latido), `svc_fail` (detecta código de salida); idempotente; PIDs en `/run/waix`, logs en `/var/log/waix`.

---

## 0) Resumen simple para FitoGF (6 líneas, sin jerga)
- WaixOS es un “mini-Linux” que corre **dentro de Termux** en tu Pixel 3 sin tocar el sistema ni necesitar root.  
- Instalamos la versión 1 (ya probada en la nube) y verificamos que arranca sus tres servicios de prueba.  
- Luego le enseñamos a vigilarse solo: si algo falla, reinicia con pausas crecientes y avisa por un “bus” de archivos.  
- Movemos tu Waix actual (modelo, diccionarios, voz, app) a ese nuevo sistema **paso a paso**, sin romper lo que ya funciona.  
- Si un día desbloqueas el móvil, tendremos el camino listo para que WaixOS arranque como sistema nativo.  
- Todo se prueba con 120 preguntas fijas antes y después; si empeora, se deshace en segundos.

---

## 1) Arquitectura completa

### 1.1 Capas (TinyOS: mínimo, orientado a eventos, reemplazable)

| Capa | Nombre | Responsabilidad | Detalle clave |
|------|--------|-----------------|---------------|
| **L0** | **Kernel / Host Android** | Linux del fabricante, SELinux enforcing, sin root. Gestión de energía (Doze/LMK), 7 núcleos usables (núcleo 7 reservado para app banco). | No hay PID 1 propio, ni `/dev` real, ni montajes reales. WaixOS sobrevive, no lo niega. |
| **L1** | **Termux anfitrión** | Proceso padre real. `termux-wake-lock`, `Termux:Boot`, binario `proot`. Almacenamiento en `$HOME`. | Si Termux muere, WaixOS muere. Arranque y watchdog externo viven aquí. |
| **L2** | **Userland WaixOS en proot** | Alpine aarch64 + busybox (musl). `proot` emula root/rutas vía ptrace (overhead 10-30 % syscalls). | **Solo servicios ligeros y supervisor dentro**. Lo pesado (llama-server, navegador) se coordina desde fuera si proot penaliza. |
| **L3** | **Init y supervisión: `waix-init`** | Un archivo POSIX sh (`/sbin/waix-init`). `wait` para zombies, pidfiles, reinicio con backoff, límites, eventos. | Interfaz de archivos estable; reemplazable por C futuro sin cambiar contratos. |
| **L4** | **Bus de eventos por archivos (TinyOS)** | Sin D-Bus ni socket permanente (RAM/swap saturados). | Productores: una línea en `/run/waix/eventos.log` + archivo `/run/waix/eventos/<ts>-<svc>-<evt>.evt`. Consumidores: polling 2 s por desplazamiento. Formato: `2026-12-12T10:15:03Z svc=svc_a evt=arrancado pid=1234 intento=1`. |
| **L5** | **Servicios de Waix** | Componentes pequeños, una línea en `servicios.conf`. | Ver §1.2 para lista y reglas de RAM. |
| **L6** | **Datos persistentes (fuera del rootfs)** | Inmutabilidad de releases; datos sobreviven a actualizaciones. | Ver árbol §1.3. |

### 1.2 Servicios de Waix (L5) y regla de RAM

| Servicio | Comando base (ejemplo) | Puerto / Interfaz | Notas |
|----------|------------------------|-------------------|-------|
| `waix-router` | `python -m waix.router --bus /run/waix/bus.sock` | Bus eventos | Elige módulo: normas → lenguaje → general → capacidades → nube. Contexto ≤ 300 palabras. |
| `waix-llama` | `llama-server -m /waixos/srv/qwen0.5b.gguf --lora /waixos/srv/lora-v38e2.gguf -c 2048 -t 7 --port 18080` | `127.0.0.1:18080` (migración) → `8080` (final) | `taskset -c 0-6`. **Medir tokens/s dentro/fuera de proot antes de migrar**. |
| `waix-api` | `uvicorn waix.api:app --uds /run/waix/api.sock` | UNIX socket `/run/waix/api.sock` | 2 hilos máx. Evaluar `busybox httpd + CGI sh` vs Python stdlib → gana el que use menos RAM idle. |
| `waix-voz` | `python -m waix.tts --queue /data/waix/voz/cola/` | Cola archivos | Edge TTS requiere red; sin red → encola y responde texto. **Nunca bloquea el chat**. |
| `waix-navegador` | **Se queda en Termux anfitrión** (Chromium+Selenium, librerías Android, RAM). | Evento `navegador.pedir` + lock RAM | WaixOS solo lo ordena. |
| `waix-colmena` | `python -m waix.colmena --on-demand` | Bus eventos | Cliente APIs gratuitas bajo demanda. Sin polling fondo. |
| `waix-watchdog` | Interno (latidos) + Externo Termux (¿vive proot?) | Bus + `termux-job-scheduler` | Cada 60 s externo; 30 s interno. |

**Regla dura de RAM (5,4 GB + swap saturado):**  
`llama` y `navegador` son **mutuamente excluyentes** mediante `/run/waix/locks/ram.lock`.  
Pedir navegador → parar `llama`, confirmar muerte (`kill -0`), lanzar navegador. Sin excepciones.

### 1.3 Formatos de configuración

**`/etc/waix/servicios.conf`** (compatible v1, extensible, CSV con `|`):
```
# nombre|comando|auto|politica|max_reintentos|espera_base_s|env_file
svc_a|/bin/sh -c "while true; do sleep 60; done"|1|on-failure|5|2|
svc_b|/opt/waix/bin/latido.sh|1|always|5|2|
svc_fail|/opt/waix/bin/falla_demo.sh|0|no|0|2|
llama|/waixos/bin/llama-server -m /waixos/srv/qwen0.5b.gguf --port 18080|1|on-failure|3|5|/etc/waix/llama.env
```
- 2 campos = valores por defecto v1 (`auto=1`, `politica=on-failure`, `max_reintentos=5`, `espera_base=2`).
- `politica`: `always` | `on-failure` | `no`.
- `env_file`: opcional, `clave=valor` línea a línea.

**`/etc/waix/waix.conf`** (`clave=valor`):
```
WAIX_CORES=0-6
WAIX_LOG_MAX_KB=1024
WAIX_LOG_COPIAS=3
WAIX_POLL_S=2
WAIX_LLAMA_PUERTO=18080
WAIX_API_SOCKET=/run/waix/api.sock
```

**Estado por servicio** (en `/run/waix/<svc>.`):  
`.pid` (PID real host), `.estado` (`running|stopped|failed|backoff`), `.salida` (código), `.reintentos`, `.desde` (epoch).

**Logs** (`/var/log/waix/`):  
`<svc>.log` + `waix-init.log`. Una línea con timestamp por evento. Rotación propia al superar 1 MB (3 copias). Sin `logrotate`.

### 1.4 Árbol de datos persistentes (`$HOME/waix-os/`)
```
$HOME/waix-os/
  releases/
    v1/                 # rootfs inmutable v1 (3,87 MB)
    v2/                 # futuras versiones
  current -> releases/v1
  data/waix/
    diccionarios/{normas,lenguaje,general,capacidades,nube}.json
    modelos/qwen0.5b.gguf  lora-v38e2.gguf
    proyectos/  voz/cola/  backup/
  run/      -> bind mount a /run/waix   (pidfiles, eventos, locks, bus.sock)
  logs/     -> bind mount a /var/log/waix
  scripts/
    waix-proot.sh       # lanza proot con binds
    waix-boot.sh        # entrypoint Termux:Boot
```

### 1.5 Actualización y vuelta atrás (atomic swap)
1. Descargar `waix-os-vX.tar.gz` + `sha256` a `releases/vX/`. Verificar `sha256sum -c`.
2. Backup en `data/waix/backup/<fecha>/`: `servicios.conf`, `waix.conf`, diccionarios (modelo solo si cabe; si no, su sha256).
3. Extraer a `releases/vX/rootfs.new` → renombrar atómicamente a `rootfs`.
4. `waix-init stop` → cambiar symlink `current -> vX` → `waix-init start`.
5. Ejecutar **suite de pruebas + prueba fija 120 preguntas**.
6. Si empeora: `current -> vX-1`, `waix-init restart`, verificar. **`/data/waix` nunca se toca en actualización de rootfs.**

---

## 2) Hoja de ruta por etapas

> **Regla general:** cada paso = 1 función/script + 1 `check` automático. Tope **30 intentos** → pausa y rota a otra tarea.  
> **Prueba fija:** 120 preguntas (benchmark local) antes y después de cada etapa; si empeora → rollback automático.

---

### ETAPA 1 — Userland en proot dentro de Termux
**Objetivo:** WaixOS v1 instalado y `waix-init start|status|stop|restart` funcionando en el teléfono, sin tocar Waix nativo.

**Componentes:** Estructura `$HOME/waix-os/`, `waix-proot.sh` (binds `data:/data/waix run:/run/waix logs:/var/log/waix`), `waix-init` v1, servicios demo.

| Paso | Función (pequeña) | Check automático |
|------|-------------------|------------------|
| 1.1 | `verificar_sha256.sh` → `sha256sum -c waixos-v1.tar.gz.sha256` | Exit 0 |
| 1.2 | `crear_directorios.sh` → `mkdir -p $HOME/waix-os/{releases/v1,data/waix/{diccionarios,modelos,voz/cola,backup},run,logs,scripts}` | `test -d` todos |
| 1.3 | `extraer_rootfs.sh` → `tar -xzf waixos-v1.tar.gz -C $HOME/waix-os/releases/v1` | `ls $HOME/waix-os/releases/v1/sbin/waix-init` |
| 1.4 | `escribir_waix_proot.sh` → genera `waix-proot.sh` con `proot -b $HOME/waix-os/data/waix:/data/waix -b $HOME/waix-os/run:/run/waix -b $HOME/waix-os/logs:/var/log/waix -r $HOME/waix-os/current /sbin/waix-init "$@"` | `./waix-proot.sh status` devuelve JSON sin error |
| 1.5 | `arrancar_servicios_demo.sh` → `./waix-proot.sh start svc_a svc_b` | `./waix-proot.sh status` lista 2 RUNNING |
| 1.6 | `probar_idempotencia.sh` → `./waix-proot.sh start svc_a` segunda vez | No duplica PIDs (check pidfiles) |
| 1.7 | `probar_svc_fail.sh` → `./waix-proot.sh start svc_fail` | Estado `failed`, código salida ≠ 0 en `.salida` |
| 1.8 | `desacoplar_sesion.sh` → `nohup ./waix-proot.sh start >/dev/null 2>&1 &` | Cerrar Termux → `./waix-proot.sh status` sigue vivo |
| 1.9 | `integrar_termux_boot.sh` → crea `~/.termux/boot/waixos` que llama `waix-proot.sh start` | `termux-reload-settings` + reinicio app → servicios up |

**Pruebas (T1.1–T1.9 = pasos arriba + suite común §4):**  
T1.1 sha256 OK · T1.2 dirs · T1.3 extracción · T1.4 launcher · T1.5 start demo · T1.6 idempotencia · T1.7 svc_fail detectado · T1.8 nohup sobrevive · T1.9 Termux:Boot relanza.

**Criterio de terminado:** T1.1–T1.9 en verde **dos veces seguidas**, supervisor idle < 30 MB RAM, Waix nativo intacto.

---

### ETAPA 2 — Servicios y supervisión robusta
**Objetivo:** Reinicio con backoff exponencial, límites, bus eventos, watchdog, arranque automático, consumo idle ≤ 150 MB RAM.

**Componentes:** `waix-init` extendido (backoff, límites, bus), `waix-watchdog` (interno + externo), `Termux:Boot` consolidado, `taskset` verificado.

| Paso | Función | Check |
|------|---------|-------|
| 2.1 | `emitir_evento()` en `waix-init` → escribe línea en `eventos.log` + archivo `.evt` | `grep "evt=arrancado" /run/waix/eventos.log` |
| 2.2 | `calcular_espera()` → backoff 1-2-4-8-16-32 s (tope 60 s), reinicio contador tras 60 s estable | Secuencia medida en log |
| 2.3 | `contador_reintentos()` → límite 5 reinicios / 5 min → estado `failed` + evento + pausa | `svc_fail` en bucle se detiene en 5 |
| 2.4 | `rotar_log()` → si > 1 MB → `.log.1`, `.log.2`, `.log.3` | `ls -lh /var/log/waix/` |
| 2.5 | `chequeo_latido()` → `svc_b` toca `/run/waix/svc_b.heartbeat` cada 5 s; >15 s sin tocar → reinicio | `touch` manual → no reinicia; `rm` → reinicia en < 20 s |
| 2.6 | `watchdog_externo_termux.sh` → cada 60 s `kill -0 $(cat /run/waix/waix-init.pid)` || `waix-proot.sh start` | `pkill -9 waix-init` → recupera en < 70 s |
| 2.7 | `probar_taskset_proot.sh` → `taskset -c 0-6 ./waix-proot.sh start llama` | `ps -o psr,comm -p <pid>` muestra núcleos 0-6 |
| 2.8 | `medir_idle_ram.sh` → `sleep 3600` + `pmap` suma RSS procesos waix | ≤ 150 MB |

**Pruebas:**  
T2.1 `kill -9 svc_a` → reinicia con espera creciente medida.  
T2.2 Fallo en bucle → se detiene en límite, emite evento.  
T2.3 Latido parado → reinicio.  
T2.4 Matar sesión Termux → Termux:Boot relanza.  
T2.5 Rotación logs a 1 MB.  
T2.6 `taskset` efectivo en proot.  
T2.7 Idle RAM ≤ 150 MB tras 1 h.

**Criterio de terminado:** Suite verde, cero bucles de reinicio, consumo idle medido y anotado, recuperación automática verificada 3 veces.

---

### ETAPA 3 — Integración de Waix (migración gradual)
**Objetivo:** WaixOS supervisa Waix real sin romperlo. Convivencia puertos distintos → apagado nativo servicio a servicio.

**Componentes:** Router, diccionarios (bind RO inicial), API `18765`, Llama `18080`, Lock RAM, Cola voz, App configurable.

| Paso | Función | Check |
|------|---------|-------|
| 3.1 | `inventario_puertos_nativos.sh` → lista puertos/rutas actuales (llama, api, tts, navegador) | Documento `inventario.md` |
| 3.2 | `router_como_servicio.sh` → entrada `servicios.conf` (sin modelo aún) | `waix-bus call router.route '{"q":"test"}'` → módulo elegido |
| 3.3 | `api_paralela.sh` → `waix-api` en socket `/run/waix/api.sock` (puerto 18765 proxy) | `curl --unix-socket ... /chat` responde |
| 3.4 | `llama_paralelo_medir.sh` → `waix-llama` en `18080`, medir tokens/s y RAM dentro proot vs nativo | `tokens/s_proot / tokens/s_nativo ≥ 0.85` |
| 3.5 | `lock_ram_llama_navegador.sh` → implementa `/run/waix/locks/ram.lock` (flock) | Pedir navegador → llama muere confirmado → navegador arranca |
| 3.6 | `voz_cola_servicio.sh` → `waix-voz` consume `/data/waix/voz/cola/` | Enqueue → audio generado o texto si offline |
| 3.7 | `migrar_app_config.sh` → app apunta a `localhost:18765` (proxy Termux → socket WaixOS) | App funciona idéntico |
| 3.8 | `desactivar_nativos_uno_a_uno.sh` → `auto=0` en `servicios.conf` nativo + `waix-init restart` WaixOS | Benchmark 120 Q antes/después ≤ 2 % regresión |

**Pruebas:** Por cada servicio (3.2–3.7): benchmark 120 Q antes/después (si empeora → deshace), RAM total, latencia, **modo avión** (offline).  
**Prueba final:** `dual_run_smoke.sh` (benchmark nativo vs WaixOS) → diff ≤ 2 %.

**Criterio de terminado:** Todos los servicios bajo `waix-init`, app contra API WaixOS, 120 Q sin regresión, offline verificado, nativo desactivado pero recuperable (`auto=1` y reinicio).

---

### ETAPA 4 — Solo opción futura (si FitoGF desbloquea Pixel 3)
**Objetivo:** Camino a arranque real (postmarketOS/kernel blueline, initramfs, `waix-init` PID 1, recuperación). **No se flashea nada hasta tener rollback probado.**

| Paso | Función | Check |
|------|---------|-------|
| 4.1 | `estudiar_pmos_blueline.sh` → estado postmarketOS device `blueline`, backup firmware stock (fastboot) | Documento `pmos-status.md` + `backup-stock.img` |
| 4.2 | `construir_kernel_initramfs_kaggle.sh` → compila en Kaggle (aarch64) kernel + initramfs con `waix-init` | `qemu-system-aarch64 -kernel ... -initrd ...` → shell |
| 4.3 | `adaptar_pid1.sh` → `waix-init` monta proc/sysfs/devtmpfs, lanza mdev, gestiona cgroups | `ps` en QEMU muestra PID 1 = waix-init |
| 4.4 | `fastboot_boot_temporal.sh` → `fastboot boot boot.img` **sin flashear** | Arranca, servicios demo up, `fastboot reboot` vuelve a Android |
| 4.5 | `particion_recuperacion.sh` → imagen recovery con `waix-init` mínimo + `waix-update.sh` | `fastboot boot recovery.img` → `waix-init status` ok |
| 4.6 | `benchmark_real_hw.sh` → suite 120 Q en Pixel 3 real | ≥ 85 % precisión, latencia p95 < 5 s |

**Criterio de terminado (fase preliminar):** Arranca por `fastboot boot` y vuelve a stock sin daño. **Flashear solo con aprobación explícita por escrito.** Pixel 4 XL sigue para banco.

---

## 3) Riesgos sin root y mitigación

| Riesgo | Impacto | Mitigación técnica |
|--------|---------|---------------------|
| **proot lento (ptrace)** | `llama-server` pierde tokens/s | Medir en Etapa 3.4; si penaliza >15 %, `llama` se queda nativo y WaixOS lo supervisa por API/eventos. Compilar busybox/waix-init estáticos aarch64. Usar `proot --kernel-release=5.10`. |
| **Sin init real (Android PID 1)** | Huérfanos, zombies, todo muere con Termux | `wait` en supervisor, `termux-wake-lock`, `Termux:Boot`, watchdog externo cada 60 s, `nice -n 19` supervisor. |
| **Android mata procesos (LMK, Doze, swap)** | WaixOS desaparece en silencio | Excluir Termux de optimización batería (`settings put`), huella RAM mínima (idle ≤ 150 MB), `ulimit -v 1500000` dentro proot, `oom_score_adj` monitorizado. |
| **Sin acceso a hardware (GPU/NPU, sensores, `/dev`)** | `llama` solo CPU; voz/sensores limitados | Aceptar CPU-only (Qwen 0.5B Q4_K_M ~350 MB, 7 hilos ~3 tok/s Cortex-A75). Edge TTS cacheado. Puente Termux:API para sensores si hace falta. |
| **Almacenamiento (permisos falsos, symlinks, espacio)** | Fallos escritura, espacio lleno | Datos **fuera** del rootfs (bind mounts). `df` y `sha256` en cada paso. Releases inmutables. Backup automático a `/sdcard/Download/waixos/`. |
| **Sin `tasket`/señales fiables en proot** | Afinidad núcleos incierta | Probar en Etapa 2.7; si falla, aplicar `taskset` desde anfitrión al lanzar `proot` (`taskset -c 0-6 proot ...`). |
| **Calor con 7 núcleos** | Throttling → latencia | Backoff, polling 2 s, nada de bucles ocupados, modelo solo bajo demanda, `WAIX_CORES=0-6` configurable. |
| **SELinux bloquea sockets UNIX en `/run`** | Bus de eventos falla | Bus principal por **archivos** (§1.1 L4). Socket opcional (`/run/waix/bus.sock`) solo si `supolicy` disponible (no es el caso). |
| **Actualización atómica sin root** | Rollback manual propenso a error | `waix-update.sh` usa `mv` atómico + verificación post-arranque (suite + 120 Q); si falla, `mv` inverso automático. Probado en Kaggle y Termux. |

---

## 4) Mapa prueba Kaggle → prueba en el teléfono (suite única)

**Principio:** Misma suite POSIX sh en ambos. Diferencias absorbidas por *runners* y variable `WAIX_TEST_ROOT`.

| Dimensión | Kaggle (CI) | Teléfono (CD) | Unificación |
|-----------|-------------|---------------|-------------|
| **Arquitectura** | x86_64 + qemu-user-static aarch64 | aarch64 nativo | Tests sin código específico de arch. `uname -m` solo informativo. |
| **Rootfs** | Alpine minirootfs x86_64 (chroot) | Alpine minirootfs aarch64 (proot) | `test_02_rootfs.sh` valida `busybox --version`; rutas idénticas. |
| **Lanzador** | `chroot /chroot/aarch64 /sbin/waix-init` | `proot -b ... -r $HOME/waix-os/current /sbin/waix-init` | Variable `WAIX_LAUNCHER` ("chroot" | "proot"). `runner-*.sh` la setean. |
| **Red** | `127.0.0.1` en chroot | `127.0.0.1` en proot (mismo netns) | Servicios escuchan `0.0.0.0`; tests usan `localhost`. |
| **FS / Rutas** | `/waixos` en overlayfs | `/waixos` vía bind mount proot | Rutas absolutas idénticas dentro del rootfs. `WAIX_TEST_ROOT` apunta a raíz del rootfs. |
| **Permisos** | root en CI | usuario termux (uid 10000) | Scripts **no** usan `chown`/`chmod` > 755. `waix-init` escribe solo en `/run/waix`, `/var/log/waix` (creados en Etapa 1.2). |
| **Tiempo** | CPU potente | Thermal throttling | Timeouts ×3: `export WAIX_TEST_TIMEOUT=120` en runner-phone. |
| **Benchmark 120 Q** | `pytest -k bench` | `./waix-proot.sh bench` | Mismo script `waix.bench` (Python puro, sin deps nativas). |
| **Ejecución** | `git push → GitHub Actions → Kaggle GPU` | `termux-job-scheduler` nocturno / manual | **Mismo repo**, misma suite, mismos criterios PASS/FAIL. |

**Suite común (`tests/`):**  
`run_tests.sh` (POSIX) itera:  
`test_01_dirs.sh` `test_02_rootfs.sh` `test_03_extract.sh` `test_04_shebang.sh` `test_05_launcher.sh` `test_06_boot.sh` `test_07_idempotent.sh` `test_08_svc_fail.sh` `test_09_logs_pidfiles.sh` `test_10_backoff.sh` `test_11_watchdog.sh` `test_12_ram_lock.sh` `test_13_bench.py`  

**Runners:**  
- `runner-kaggle.sh`: `WAIX_TEST_ROOT=/chroot/aarch64 WAIX_LAUNCHER=chroot ./run_tests.sh`  
- `runner-phone.sh`: `WAIX_TEST_ROOT=$HOME/waix-os/current WAIX_LAUNCHER=proot ./run_tests.sh`  

**Flujo validación cruzada:**  
1. Nemotron escribe/modifica en GitHub.  
2. Nemotron corre `runner-kaggle.sh` en Kaggle.  
3. Si PASS → descarga extracto equivalente (tar.gz + scripts) al teléfono.  
4. En teléfono: `runner-phone.sh` + **prueba fija 120 Q antes/después**.  
5. Si empeora → `git revert` + `waix-update.sh` rollback automático.

---

## 5) Qué hace el modelo local (0,5B) y qué hace Nemotron en Kaggle

### Modelo local 0,5B (Qwen + LoRA v38e2, contexto ~300 palabras)
**Escribe pasos chiquitos (una función/script + check), bajo acoplo:**
- Wrappers `start_svc()/stop_svc()/status_svc()` en `waix-init`.
- Parser línea a línea de `servicios.conf` (manejo 2/7 campos, defaults).
- `rotar_log()`, `emitir_evento()`, `calcular_espera()`, `chequeo_latido()`.
- Servicio latido (`latido.sh` toca heartbeat cada 5 s).
- Script `Termux:Boot` con plantilla fija.
- Verificación `sha256sum -c`.
- Tests `check_*.sh` simples (existencia archivo, formato línea, PID vivo).
- Reglas del router (lógica if/else por palabras clave) y edición de diccionarios JSON (añadir entrada).
- Documentación de pasos y mensajes de commit.
- Resumir logs recientes y extraer errores repetitivos.

**NO debe:** Arquitectura general, scripts > 100 líneas, máquina de estados compleja, integración `llama-server`, actualización atómica, Etapa 4, manejo de memoria/CPU avanzado.

### Nemotron en Kaggle (capacidad alta, entorno x86_64 + qemu + chroot)
**Hace lo que el 0,5B no puede:**
- Arquitectura de binds proot y equivalencia qemu/chroot (`waix-proot.sh`, runners).
- Máquina de estados completa del supervisor (backoff, límites, transiciones `running→backoff→failed`).
- Bus de eventos (archivos + socket opcional) y consumidores.
- Integración y medición real de `llama-server` (tokens/s, RAM, afinidad) dentro/fuera proot.
- Actualización atómica (`waix-update.sh`) con rollback verificado.
- Etapa 4 completa (kernel, initramfs, PID 1, fastboot, recuperación).
- Rescate de pasos atascados (>30 intentos): interviene con **pista**, nunca solución completa, y rota de paso.

**Siguiente acción inmediata (consolidada):**  
**Etapa 1, pasos 1.1–1.4 únicamente.** Instalar v1 en proot, verificar con suite, **no tocar Waix nativo** hasta tener T1.1–T1.9 en verde en el teléfono.

---

## 6) Coincidencias entre modelos (consenso fuerte)
1. **Filosofía:** TinyOS, mínimo, eventos, componentes reemplazables, offline-first, convivencia + migración gradual.
2. **Destino:** Pixel 3 “blueline”, aarch64, Android stock, **sin root**, bootloader bloqueado. Pixel 4 XL para banco.
3. **Base verificada:** WaixOS v1 = Alpine minirootfs aarch64 3,87 MB + `waix-init` POSIX sh/busybox + `servicios.conf` (`nombre|comando`) + 3 demos + idempotencia + PIDs `/run/waix` + logs `/var/log/waix`.
4. **Arquitectura en capas:** L0 Kernel/Android → L1 Termux/proot → L2 Userland Alpine → L3 `waix-init` → L4 Bus eventos → L5 Servicios → L6 Datos persistentes fuera rootfs.
5. **Etapas 1–3 idénticas en objetivo y orden:** (1) Userland proot, (2) Supervisión robusta, (3) Migración gradual Waix.
6. **Etapa 4 solo si desbloqueo:** postmarketOS/kernel blueline, initramfs, PID 1, fastboot boot temporal, recuperación.
7. **Riesgos sin root:** proot overhead, sin PID 1 real, LMK/Doze, sin hardware, almacenamiento, SELinux, actualización atómica. Mitigaciones alineadas.
8. **Suite única Kaggle/Teléfono:** POSIX sh, `WAIX_TEST_ROOT`, runners separados, timeouts ×3 en teléfono, benchmark 120 Q idéntico.
9. **Reparto trabajo:** 0,5B = pasos chiquitos, checks, JSON, docs; Nemotron = arquitectura, estado, llama, atomic update, Etapa 4.
10. **Regla de 30 intentos + rotación + pista mentor.**
11. **Prueba fija 120 preguntas antes/después + rollback automático si empeora.**
12. **Regla RAM:** `llama` vs `navegador` mutuamente excluyentes (lock).
13. **Datos fuera del rootfs** (bind mounts), releases inmutables, backup antes de actualizar.

---

## 7) Desacuerdos y recomendación del consolidador

| Tema | Propuesta A (muse-ember) | Propuesta B (nemotron-3.5) | Propuesta C (nemotron-ultra) | **Recomendación final** |
|------|--------------------------|----------------------------|------------------------------|--------------------------|
| **Bus de eventos** | Solo archivos (polling 2 s) | Archivos + socket Unix opcional | Socket Unix principal (`bus.sock`) JSONL | **Archivos como principal** (TinyOS, sin demonio extra, sobrevive a OOM). Socket **opcional** solo para `router↔api` alta frecuencia, creado bajo demanda en `/run/waix/bus.sock` si `waix-init` detecta que puede. |
| **Formato `servicios.conf`** | 7 campos (`auto|politica|max_reintentos|espera_base|env_file`) | 2 campos (compat v1) | 7 campos distintos (`respawn|respawn_delay|max_restarts|depends|env_file`) | **7 campos estilo A** (más expresivo para backoff/límites), **compat v1**: si solo 2 campos → defaults `auto=1|on-failure|5|2|`. Añadir `depends` (lista separada por comas) para orden de arranque futuro. |
| **Logs** | Rotación 1 MB / 3 copias, formato propio | Rotación 512 KB / 1 copia | `busybox syslogd` + Prometheus metrics | **Rotación propia 1 MB / 3 copias** (control total, sin syslogd extra). Añadir **métricas Prometheus** en `/run/waix/metrics.prom` (1 KB máx) generadas por `waix-init` (contadores reinicios, uptime, RAM). |
| **`waix-init` lenguaje** | POSIX sh (busybox ash) | POSIX sh | C estático (`waix_svc_respawn.c`) para supervisor | **POSIX sh único archivo** (mantenibilidad, reemplazable, cumple TinyOS). Si en Etapa 2 el backoff en sh prueba ser frágil → **solo entonces** módulo C pequeño (`waix-svc`) llamado desde sh, compilado estático en Kaggle. |
| **Actualización** | `waix-update.sh` con `mv` atómico + backup datos | Symlink `/opt/waix/current` + script migración | `waix-update.sh` idéntico a A pero con `waix-smoke-test` | **Estilo A/C**: `waix-update.sh` en `$HOME/waix-os/scripts/`, `mv` atómico de `current`, **suite completa + 120 Q** como smoke test. Sin `/opt/waix` (requiere root/permisos). |
| **Rutas base** | `$HOME/waix-os/` (bind mounts) | `/opt/waix/` (symlinks) | `/waixos/` (bind en proot) | **`$HOME/waix-os/`** (garantizado escribible sin root, sobrevive a desinstalar Termux). Dentro de proot se ve en `/waixos` vía `-b $HOME/waix-os/current:/waixos`. |
| **Etapa 2: Watchdog externo** | `termux-job-scheduler` cada 60 s | `Termux:Boot` relanza si PID 1 muere | App Android JobScheduler cada 15 min | **Dos capas:** (1) `Termux:Boot` relanza `waix-proot.sh start` al arrancar Termux. (2) `termux-job-scheduler` cada 60 s verifica `waix-proot.sh status` y relanza si falla. (3) App Android solo como *último recurso* (notificación push si todo muere). |
| **Etapa 3: `llama-server` en proot** | Medir tokens/s; si penaliza → queda nativo supervisado | Mover a proot directo | Mover a proot, medir, `taskset`, cgroups | **Medir ANTES de migrar (Paso 3.4).** Si `tokens/s_proot / tokens/s_nativo < 0.85` → **no migrar**; `llama` se queda nativo, WaixOS lo gestiona por PID remoto + eventos + health check. |
| **Etapa 4: Kernel/initramfs** | Estudio + QEMU + fastboot boot | Compilar en Kaggle + flash | Detallado: pmos kernel, mkinitfs, slot A/B, recovery | **Estilo C (detalle) pero sin flash:** 4.1 Estudio + backup stock. 4.2 Construir en Kaggle (kernel + initramfs con `waix-init`). 4.3 QEMU aarch64 verifica PID 1. 4.4 `fastboot boot` **temporal** (sin flashear). 4.5 Adaptación PID 1 (montar proc/sys/dev, mdev, cgroups). 4.6 Recuperación. **Flashear solo con firma escrita de FitoGF.** |

---

**Fin del guion técnico consolidado.**  
**Próximo hito:** Ejecutar **Etapa 1, pasos 1.1–1.4** en el teléfono y pasar `runner-phone.sh` verde.

# Propuestas originales
## Propuesta de muse-ember-1.1
# WaixOS — Guion técnico completo
**Waix · Wonderful Artificial Intelligence Xtreme — 12/12/2026**
**Base verificada:** WaixOS v1 en Kaggle: Alpine minirootfs aarch64 + `/sbin/waix-init` en POSIX sh/busybox, `start/status/stop/restart`, lee `/etc/waix/servicios.conf` (`nombre|comando`), demo `svc_a`, `svc_b` latido, `svc_fail` con código de salida, idempotente, PIDs en `/run/waix`, logs en `/var/log/waix`, tar.gz 3,87 MB con sha256.

Principio rector: **WaixOS no reemplaza de golpe a Waix en Termux. Convivencia primero, migración servicio por servicio, prueba fija de 120 preguntas antes/después, y vuelta atrás en minutos si empeora.**

## 1. Arquitectura completa

### 1.1 Capas

**L0 — Kernel / host Android**
Kernel Linux del Pixel, SELinux enforcing, sin root. No hay acceso a `/dev` real, ni montajes reales, ni PID 1 propio. Android puede matar procesos por RAM/Doze. WaixOS debe sobrevivir a eso, no negarlo.

**L1 — Termux anfitrión**
Termux, `termux-wake-lock`, Termux:Boot, binario `proot`, almacenamiento en `$HOME`. Es el verdadero proceso padre. Si Termux muere, WaixOS muere: por eso el arranque y el watchdog externo viven aquí.
El núcleo 7 queda reservado para la app Android. WaixOS nunca lo usa para el modelo.

**L2 — Userland WaixOS en proot**
Alpine aarch64 + busybox. `proot` hace ptrace y finge root y rutas. No es máquina virtual ni chroot: no hay namespace de PIDs. El PID del pidfile es el PID real del anfitrión, útil para `kill -0`.
Sobrecoste estimado 10-30% en syscalls. Por eso dentro de proot solo van servicios ligeros y el supervisor. Lo pesado y dependiente del anfitrión se coordina, no se encierra a la fuerza.

**L3 — Init y supervisión: `waix-init`**
Un solo archivo POSIX sh, sin demonios extra. Hace `wait` para recoger zombies, vigila pidfiles, aplica reinicio con espera creciente, límites, y escribe eventos. Es reemplazable por un supervisor en C el día que haga falta, manteniendo la misma interfaz de archivos.

**L4 — Bus de eventos por archivos (TinyOS)**
Sin D-Bus, sin socket permanente: RAM casi llena y swap saturado no admiten otro demonio.
- Productores escriben una línea en `/run/waix/eventos.log` y un archivo `/run/waix/eventos/<ts>-<svc>-<evento>.evt`
- Consumidores leen por desplazamiento, con polling de 2 s
Formato: `2026-12-12T10:15:03Z svc=svc_a evento=arrancado pid=1234 intento=1`
Si mañana el bus pasa a socket, los servicios no cambian: solo cambia quien transporta la línea.

**L5 — Servicios de Waix**
- `waix-router`: elige módulo antes de llamar al modelo. Orden: normas → lenguaje → general → capacidades → nube. Si normas responde, no se carga el modelo. Contexto máximo ~300 palabras.
- `waix-llama`: llama-server Qwen 0,5B GGUF + LoRA v38e2, `taskset -c 0-6`, solo loopback `127.0.0.1:18080` en migración, `8080` en destino. Se mide tokens/s dentro/fuera de proot antes de decidir.
- `waix-api`: servidor local para la app WebView, `127.0.0.1:8765`, 2 hilos máximo. Evaluar busybox httpd + CGI sh frente a Python stdlib: gana el que use menos RAM idle.
- `waix-voz`: cola en `/data/waix/voz/cola/`. Edge TTS exige internet; sin red se encola y se responde en texto. Nunca bloquea el chat.
- `waix-navegador`: Chromium+Selenium **se queda en el anfitrión Termux** (librerías Android, RAM). WaixOS solo lo ordena por evento y por lock de RAM.
- `waix-colmena`: cliente bajo demanda de APIs gratuitas. Sin polling en segundo plano.
- `waix-watchdog`: interno (latidos) + externo en Termux (¿sigue vivo proot?).

**Gestor de RAM — regla dura:** `llama` y `navegador` son mutuamente excluyentes mediante `/run/waix/locks/ram.lock`. Pedir navegador = parar llama, confirmar muerte, lanzar navegador. Sin excepciones con 5,4 GB y swap saturado.

**L6 — Datos persistentes**
Nunca dentro del rootfs que se actualiza:
```
$HOME/waix-os/
  releases/v1/  v2/ ...        # rootfs inmutable por versión
  current -> releases/v1
  data/waix/
    diccionarios/{normas,lenguaje,general,capacidades,nube}.json
    modelos/qwen0.5b.gguf  lora-v38e2.gguf
    proyectos/  voz/  backup/
  run/    -> bind a /run/waix
  logs/   -> bind a /var/log/waix
  scripts/waix-proot.sh  waix-boot.sh
```

### 1.2 Formatos de configuración

`/etc/waix/servicios.conf` — compatible con v1, extensible:
```
# nombre|comando|auto|politica|max_reintentos|espera_base_s
svc_a|/bin/sh -c "while true; do sleep 60; done"|1|on-failure|5|2
svc_b|/opt/waix/bin/latido.sh|1|always|5|2
svc_fail|/opt/waix/bin/falla_demo.sh|0|no|0|2
```
Si solo hay 2 campos, valores por defecto v1. Un servicio por línea, una función por paso al crearlo.

`/etc/waix/waix.conf` — `clave=valor`:
```
WAIX_CORES=0-6
WAIX_LOG_MAX_KB=1024
WAIX_LOG_COPIAS=3
WAIX_POLL_S=2
WAIX_LLAMA_PUERTO=18080
WAIX_API_PUERTO=8765
```

**Estado por servicio:** `/run/waix/<svc>.pid`, `.estado` (`running|stopped|failed|backoff`), `.salida`, `.reintentos`, `.desde`.
**Logs:** `/var/log/waix/<svc>.log` y `waix-init.log`, una línea con timestamp por evento, rotación propia al superar 1 MB (3 copias). Sin logrotate externo.

### 1.3 Actualización y vuelta atrás
1. Copiar `waix-os-vX.tar.gz` + sha256 a `releases/vX/`, verificar `sha256sum -c`.
2. Backup en `data/waix/backup/<fecha>/`: `servicios.conf`, `waix.conf`, diccionarios (el modelo solo si cabe; si no, su sha256).
3. Extraer a `releases/vX/rootfs.new` y renombrar atómicamente.
4. `waix-init stop`, cambiar `current -> vX`, `waix-init start`.
5. Suite de pruebas + prueba fija de 120 preguntas.
6. Si empeora: `current -> vX-1`, reiniciar, verificar. Los datos de `/data/waix` no se tocan nunca en una actualización de rootfs.

## 2. Hoja de ruta por etapas

### Etapa 1 — Userland en proot dentro de Termux
**Objetivo:** v1 funcionando en el teléfono, sin tocar el Waix nativo actual.
**Componentes:** estructura `$HOME/waix-os/`, `waix-proot.sh` con binds `-b data:/data/waix -b run:/run/waix -b logs:/var/log/waix`, `waix-init` v1.
**Pasos chiquitos:** 1) verificar sha256; 2) crear directorios; 3) extraer; 4) función `arrancar_proot`; 5) `start` de svc_a/svc_b; 6) `status/stop/restart`; 7) doble `start` (idempotencia); 8) arranque desacoplado con `nohup` para sobrevivir al cierre de la sesión.
**Pruebas:** T1.1 sha256 OK · T1.2 `status` lista los 3 demo · T1.3 pidfiles y logs existen · T1.4 doble start sin duplicados · T1.5 `svc_fail` queda `failed` con su código · T1.6 dos arranques consecutivos limpios.
**Criterio de terminado:** T1.1–T1.6 en verde dos veces seguidas, supervisor idle <30 MB RAM, Waix nativo intacto.

### Etapa 2 — Servicios y supervisión
**Objetivo:** que un servicio que muere se recupere solo, con límites, y que WaixOS arranque con el teléfono.
**Componentes:** backoff exponencial 1-2-4-8-16-32 s (tope 60, reinicio del contador tras 60 s estable), límite 5 reinicios/5 min → estado `failed` + evento + pausa, watchdog por latido (svc_b toca cada 5 s; >15 s sin latido = reinicio), bus de eventos, rotación de logs, `~/.termux/boot/00-waix` con wake-lock, watchdog externo en Termux cada 60 s, polling 2 s y `nice` alto para el supervisor (bajo consumo).
**Pasos chiquitos:** 1) `emitir_evento`; 2) `calcular_espera`; 3) contador de reintentos; 4) `rotar_log`; 5) chequeo de latido; 6) script Termux:Boot; 7) watchdog externo; 8) prueba de `taskset` en proot.
**Pruebas:** T2.1 `kill -9` a svc_a → reinicia con espera creciente medida · T2.2 fallo en bucle → se detiene en el límite y emite evento · T2.3 latido parado → reinicio · T2.4 matar la sesión Termux → Termux:Boot relanza · T2.5 rotación a 1 MB.
**Criterio de terminado:** T2.1–T2.5 en verde, cero bucles de reinicio, consumo idle medido y anotado.

### Etapa 3 — Integración de Waix, migración gradual
**Objetivo:** WaixOS supervisa Waix sin romper lo que funciona. Convivencia con puertos distintos y apagado del nativo servicio a servicio.
**Componentes:** router, diccionarios en bind de solo lectura inicial, API en `18765`, llama en `18080`, lock de RAM, cola de voz, app apuntando por configuración.
**Pasos chiquitos:** 1) inventario de puertos/rutas nativas; 2) router como servicio (sin modelo); 3) API en paralelo; 4) llama en paralelo midiendo tokens/s y RAM dentro de proot; 5) lock llama/navegador; 6) voz en cola; 7) cambiar endpoint en la app; 8) desactivar duplicados nativos uno a uno (`auto=0` = vuelta atrás en un paso).
**Pruebas:** por cada servicio, prueba de 120 preguntas antes/después (si empeora, se deshace), RAM total, latencia, y prueba offline en modo avión.
**Criterio de terminado:** todos los servicios bajo `waix-init`, app contra la API de WaixOS, 120 preguntas sin regresión, funcionamiento offline verificado, nativo desactivado pero recuperable.

### Etapa 4 — Solo opción futura, si FitoGF desbloquea el Pixel 3
**Objetivo:** camino a arranque real, sin flashear nada hasta tener rollback probado.
**Componentes:** Pixel 3 `blueline`, paquete de dispositivo postmarketOS, kernel, initramfs, `waix-init` como PID 1 (deberá montar proc/sysfs/devtmpfs, lanzar mdev, gestionar cgroups: ya no es el mismo guion que en proot).
**Pasos chiquitos:** 1) estudio del estado de postmarketOS para blueline y backup del firmware stock; 2) imagen construida en Kaggle; 3) arranque en QEMU aarch64; 4) `fastboot boot` temporal **sin flashear**; 5) adaptación PID 1; 6) recuperación.
**Pruebas:** arranque a shell por serie/QEMU, `waix-init status` como PID 1, servicios demo, y vuelta a stock por fastboot.
**Criterio de terminado (fase preliminar):** arranca por `fastboot boot` y se vuelve a stock sin daño. Flashear solo con aprobación explícita. El Pixel 4 XL sigue siendo el teléfono de banco.

## 3. Riesgos sin root y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| proot lento (ptrace) | llama-server pierde tokens/s | Medir antes de migrar; si penaliza, llama se queda nativo y WaixOS lo supervisa por API/eventos |
| Sin init real | huérfanos, zombies, todo muere con Termux | `wait` en el supervisor, wake-lock, Termux:Boot, watchdog externo |
| Android mata procesos (LMK, Doze, swap saturado) | WaixOS desaparece en silencio | Excluir Termux de optimización de batería, huella RAM mínima, reinicio al arrancar, Pixel 3 dedicado sin apps de banco |
| Sin acceso a hardware | sensores, cámara, `/dev` limitado | Nada de hardware directo: puente por Termux:API en el anfitrión y archivos en `/data/waix` |
| Almacenamiento | permisos falsos, symlinks, espacio | Datos fuera del rootfs, `df` y sha256 en cada paso, releases inmutables |
| Sin `taskset`/señales fiables en proot | afinidad de núcleos incierta | Probar en Etapa 2; si falla, aplicar afinidad desde el anfitrión al lanzar proot |
| Calor con 7 núcleos | throttling | Backoff, polling 2 s, nada de bucles ocupados, modelo solo bajo demanda |

## 4. Equivalencia Kaggle ↔ teléfono

La misma suite corre en ambos si se abstrae el lanzador y se prohíbe asumir root, PID 1 o `/dev` real.

| Prueba v1 | Kaggle (x86_64 + qemu + chroot) | Teléfono (aarch64 + proot) |
|---|---|---|
| start/status/stop/restart | chroot real, qemu-user | proot con binds, PID real del anfitrión |
| Idempotencia | pidfile + `kill -0` | igual, sin asumir namespace |
| svc_fail | código de salida visible | igual; recoger con `wait` |
| Logs/pidfiles | rutas del rootfs | rutas bind a `$HOME/waix-os/` |

**Diferencias a absorber:** qemu es 5-10× más lento que proot (timeouts generosos y variables por entorno); chroot tiene root real y proot lo finge (nada de `chown` en las pruebas); señales y recolección de zombies difieren (comprobar por archivos de estado, no solo por `ps`).
**Diseño:** `tests/run_tests.sh` POSIX común + `runner-kaggle.sh` / `runner-phone.sh` que solo preparan el entorno (`WAIX_ENV`, `WAIX_ROOT`). Cada test limpia su estado antes y después. GitHub guarda la suite; Nemotron la pasa en Kaggle; el extracto equivalente corre en el teléfono.

## 5. Reparto de trabajo: modelo local 0,5B vs Nemotron en Kaggle

**Puede escribir el 0,5B (pasos chiquitos, una función por paso, con check):** wrappers `start/stop` de un servicio, parser línea a línea de `servicios.conf`, `rotar_log`, servicio latido, función `emitir_evento`, script Termux:Boot con plantilla, verificación sha256, tests `check` simples, reglas del router y documentación de diccionarios.

**Debe hacer Nemotron en Kaggle:** arquitectura de binds de proot y equivalencia qemu/chroot, máquina de estados del supervisor (backoff/límites), bus de eventos, integración y medición de llama-server, actualización atómica y rollback, y todo la Etapa 4 (kernel/initramfs/PID 1). También rescata cualquier paso que supere 3 intentos fallidos: ahí interviene el mentor con una pista, nunca la solución completa, y se rota de paso según la regla de 30 intentos.

**Siguiente acción inmediata:** Etapa 1, pasos 1–4 únicamente. Instalar v1 en proot, verificar con la suite, y no tocar el Waix nativo hasta tener T1.1–T1.6 en verde en el teléfono.

## Propuesta de nemotron-3.5-super-vl
# Guion técnico completo de WaixOS

A continuación se presenta la especificación técnica, la hoja de ruta, el análisis de riesgos, el plan de pruebas y la división de trabajo entre el modelo local y Nemotron para WaixOS, el sistema propio de Waix · Wonderful Artificial Intelligence Xtreme.

---

## 1. Arquitectura completa de WaixOS

WaixOS es un sistema de usuario mínimo, orientado a eventos y ejecutable sobre un kernel Linux existente (Android). No reemplaza el kernel ni el init de fábrica mientras el bootloader permanezca bloqueado; corre como userland embotellado dentro de Termux mediante `proot`.

### 1.1 Capas del sistema

| Capa | Nombre | Responsabilidad | Tecnología / implementación |
|------|--------|----------------|-----------------------------|
| **L0** | Host Android | Provee kernel, controladores, gestión de energía, memoria y restricciones del SO. | Pixel 3 / Pixel 4 XL, Android de fábrica, Termux sin root, 7 de 8 núcleos disponibles para Waix. |
| **L1** | Userland embotellado | Entorno Alpine Linux (aarch64) dentro de `proot`, con `busybox` como base de herramientas POSIX. | `alpine-minirootfs-aarch64`, `proot`, `busybox`, `ash`/`sh`. |
| **L2** | Init y supervisión | `/sbin/waix-init` gestiona el ciclo de vida de servicios: start, status, stop, restart. | POSIX sh, archivos PID en `/run/waix`, configuración en `/etc/waix/servicios.conf`. |
| **L3** | Bus de eventos | Comunicación ligera entre servicios sin depender de D-Bus ni systemd. | Archivos sentinela en `/run/waix/events/` y, opcionalmente, socket Unix local. |
| **L4** | Servicios de Waix | llama-server, enrutador de diccionarios, módulos JSON, voz (Edge TTS), servidor API local, app WebView, almacenamiento y red restringida. | Scripts POSIX, binarios estáticos, Python ligero si cabe en RAM. |
| **L5** | Almacenamiento y configuración | Diccionarios, logs, versiones, estado de servicios y paquetes de actualización. | `/etc/waix/`, `/var/lib/waix/`, `/var/log/waix/`, `/opt/waix/versions/`. |

### 1.2 Formatos de configuración

**`/etc/waix/servicios.conf`** (formato ya validado en v1):
```
nombre|comando
```
Una línea por servicio. Ejemplo:
```
svc_a|/usr/sbin/svc_a.sh
svc_b|/usr/sbin/svc_b.sh --latido
svc_fail|/usr/sbin/svc_fail.sh
```

**`/etc/waix/waix.env`** (variables de entorno del sistema):
```
WAIX_ROOT=/opt/waix/current
WAIX_RUN=/run/waix
WAIX_LOG=/var/log/waix
WAIX_EVENTS=/run/waix/events
WAIX_MAX_INTENTOS=30
WAIX_NUCLEOS=7
```

**Diccionarios JSON** (módulos de conocimiento):
- `normas.json`
- `lenguaje.json`
- `general.json`
- `capacidades.json`
- `nube.json`

El enrutador local lee estos archivos antes de invocar al modelo y selecciona el módulo adecuado según la intención del usuario.

### 1.3 Registros (logs)

Ubicación: `/var/log/waix/<servicio>.log`

Formato de línea:
```
YYYY-MM-DDTHH:MM:SSZ [servicio] NIVEL mensaje
```

Niveles: `INFO`, `WARN`, `ERROR`, `EVENT`.

Rotación simple: cuando un log supera 512 KB, se renombra a `.log.1` y se inicia uno nuevo. Se conserva solo una rotación para ahorrar espacio y RAM.

### 1.4 Actualización y vuelta atrás (rollback)

WaixOS se distribuye como paquete `tar.gz` (ejemplo v1: 3,87 MB con `sha256`).

**Directorio de versiones:** `/opt/waix/versions/waixos-<version>/`

**Proceso de actualización:**
1. Descargar paquete en `/tmp/waix-update.tar.gz`.
2. Verificar `sha256sum` contra el manifesto firmado localmente.
3. Extraer en `/opt/waix/versions/waixos-<nueva>/`.
4. Ejecutar script de migración si existe (`migrate.sh` dentro del paquete).
5. Actualizar symlink `/opt/waix/current` → nueva versión.
6. Reiniciar servicios afectados mediante `waix-init restart <servicio>`.

**Vuelta atrás:**
1. Cambiar symlink `/opt/waix/current` a la versión anterior.
2. Reiniciar servicios.
3. Opcional: eliminar la versión defectuosa para liberar espacio.

Toda actualización debe pasar la prueba fija local de 120 preguntas antes y después en el teléfono; si empeora, se deshace automáticamente.

---

## 2. Hoja de ruta por etapas

Cada etapa se divide en **pasos chiquitos**: una función o script por paso, con un verificador automático (`check`). Tope de 30 intentos por paso; al agotarse, se pausa y se rota a otra tarea.

---

### Etapa 1: Userland en proot dentro de Termux

**Objetivo:** Instalar WaixOS v1 en el teléfono y hacer que `waix-init` arranque y gestione servicios dentro de `proot` sin root.

**Componentes:**
- `alpine-minirootfs-aarch64.tar.gz`
- `proot` (disponible en Termux)
- `/sbin/waix-init` (POSIX sh)
- `/etc/waix/servicios.conf`
- Servicios demo: `svc_a`, `svc_b`, `svc_fail`

**Pasos chiquitos (ejemplos):**
1. `descargar_rootfs()` — verificar sha256 del rootfs.
2. `extraer_rootfs()` — descomprimir en `~/waixos/rootfs`.
3. `configurar_proot()` — crear wrapper de lanzamiento con bind mounts de `/sdcard`, `/dev`, `/proc`.
4. `instalar_waix_init()` — copiar `/sbin/waix-init` y servicios demo.
5. `check_pid_dir()` — verificar que `/run/waix` existe dentro de proot.
6. `check_servicios_conf()` — validar sintaxis `nombre|comando`.
7. `arrancar_waix_init()` — lanzar `waix-init start svc_a`.
8. `check_estado_servicio()` — `waix-init status svc_a` debe reportar PID activo.

**Pruebas:**
- `waix-init start` no duplica procesos (idempotencia).
- `waix-init stop` elimina el archivo PID.
- `waix-init restart` detiene y vuelve a iniciar.
- `svc_fail` devuelve código distinto de cero y `waix-init` lo detecta.

**Criterio de terminado:** `waix-init` arranca automáticamente al iniciar la sesión de Termux (o mediante `termux-boot`), gestiona los tres servicios demo y pasa la suite de pruebas básica sin errores.

---

### Etapa 2: Servicios y supervisión

**Objetivo:** Añadir reinicio con espera creciente, límites de recursos, eventos, watchdog ligero y arranque automático con bajo consumo.

**Componentes:**
- `waix-supervisor.sh` (bucle de supervisión)
- `waix-watchdog.sh` (vigila servicios críticos)
- `/run/waix/events/` (bus de eventos basado en archivos sentinela)
- Integración con `Termux:Boot` para iniciar al encender el teléfono

**Pasos chiquitos:**
1. `escribir_supervisor()` — función que lee `servicios.conf` y supervisa PID.
2. `implementar_backoff()` — espera creciente: 1s, 2s, 4s, 8s (máximo 60s) entre reinicios.
3. `check_backoff_tiempos()` — validar secuencia de esperas.
4. `crear_evento()` — escribir archivo en `/run/waix/events/<servicio>.<tipo>`.
5. `procesar_eventos()` — leer y consumir eventos del bus.
6. `configurar_watchdog()` — revisar cada 30 s que servicios críticos estén vivos.
7. `instalar_termux_boot()` — script de arranque que lanza `waix-init` sin root.
8. `check_memoria_supervisor()` — asegurar que el supervisor use < 15 MB de RAM.

**Pruebas:**
- Reinicio automático de `svc_fail` con backoff.
- No más de 30 intentos de reinicio; luego pausa y rota.
- Eventos se crean y se consumen correctamente.
- El teléfono puede reiniciarse y WaixOS vuelve a levantar solo (vía Termux:Boot).

**Criterio de terminado:** Servicios críticos se reinician solos tras fallo, el consumo de RAM del init + supervisor se mantiene bajo, y el sistema sobrevive a un reinicio del dispositivo sin intervención manual.

---

### Etapa 3: Integración de Waix (llama-server, API, diccionarios, app)

**Objetivo:** Mover los componentes existentes de Waix (modelo local, enrutador, diccionarios, voz, servidor API y app WebView) a servicios de WaixOS sin romper lo que ya funciona, con migración gradual y convivencia.

**Componentes:**
- `llama-server` con Qwen 0.5B GGUF + LoRA v38e2
- Enrutador local de diccionarios JSON
- Servidor API local (puerto dentro de Termux)
- App Android (WebView + servidor local)
- Edge TTS (voz)
- Reglas de RAM: apagar `llama-server` antes de usar Chromium+Selenium

**Pasos chiquitos:**
1. `empaquetar_llama_server()` — mover binario y modelo a `/opt/waix/current/usr/local/waix/llama/`.
2. `crear_servicio_llama()` — entrada en `servicios.conf` para `llama-server`.
3. `check_llama_responde()` — enviar consulta de prueba y validar respuesta offline.
4. `migrar_enrutador()` — mover lógica de elección de módulo JSON a servicio de WaixOS.
5. `check_enrutador_modulo()` — validar que elija `normas`, `lenguaje`, `general`, `capacidades` o `nube` correctamente.
6. `integrar_voz_edge_tts()` — servicio que genera audio sin bloquear el chat.
7. `conectar_app_webview()` — apuntar la app al servidor local de WaixOS.
8. `regla_apagar_llama_antes_navegador()` — script que detiene `llama-server` si se activa Chromium+Selenium.
9. `migracion_gradual()` — mantener la instalación actual en Termux funcionando mientras los servicios de WaixOS se van activando uno a uno.

**Pruebas:**
- Prueba fija local de 120 preguntas antes y después de la migración.
- `llama-server` se apaga automáticamente antes de iniciar el navegador.
- El enrutador no envía a la nube consultas que pueden resolverse con diccionarios locales.
- La app WebView recibe respuestas del servidor API de WaixOS.

**Criterio de terminado:** Waix funciona como conjunto de servicios de WaixOS, la prueba de 120 preguntas no empeora, y el sistema sigue operando sin internet (offline-first).

---

### Etapa 4 (opción futura): Camino hacia arranque real

**Condición:** Solo si el Pixel 3 ("blueline") se desbloquea (bootloader desbloqueado por FitoGF) y se decide flashear.

**Objetivo:** Que WaixOS corra como sistema nativo con `waix-init` como PID 1, sobre postmarketOS o kernel Linux del Pixel 3.

**Componentes:**
- Kernel de postmarketOS para `blueline`
- Initramfs con `waix-init` como PID 1
- Partición de rootfs Alpine aarch64 en el dispositivo
- Partición de recuperación con capacidad de deshacer (rollback a Android de fábrica)

**Pasos chiquitos:**
1. `obtener_kernel_blueline()` — descargar/kernelizar para Pixel 3.
2. `construir_initramfs()` — incluir `busybox`, `waix-init`, módulos mínimos.
3. `probar_en_qemu()` — iniciar initramfs en QEMU aarch64 y verificar que `waix-init` es PID 1.
4. `crear_particion_recuperacion()` — respaldo de arranque original de Android.
5. `flashear_en_dispositivo()` — solo si hay bootloader desbloqueado.
6. `check_pid1()` — verificar que `waix-init` tiene PID 1 tras arranque real.
7. `test_recuperacion()` — arrancar en modo recuperación y restaurar Android si falla.

**Pruebas:**
- Arranque frío del Pixel 3 hasta `waix-init`.
- Servicios de WaixOS inician sin Termux ni proot.
- Recuperación puede volver a Android original.

**Criterio de terminado:** WaixOS arranca nativamente en el Pixel 3, `waix-init` es PID 1, y existe un camino de vuelta a Android sin perder el dispositivo.

---

## 3. Riesgos por no tener root y mitigaciones

| Riesgo | Impacto | Mitigación |
|--------|---------|------------|
| **proot lento** (emulación de syscalls vía ptrace) | Mayor uso de CPU y latencia en servicios. | Mantener servicios pequeños y escritos en sh/binarios estáticos. Evitar procesos que hagan miles de syscalls por segundo. Usar los 7 núcleos disponibles para paralelizar solo lo esencial. |
| **Sin init real** (Android sigue siendo PID 1) | No se puede reemplazar el init del sistema; WaixOS depende de Termux. | Diseñar `waix-init` como supervisor de usuario, no como reemplazo de PID 1 del host. Usar `Termux:Boot` para iniciar al encender. |
| **Android mata procesos** (baja memoria, Doze, restricciones en segundo plano) | Servicios se detienen inesperadamente. | Mantener huella de memoria mínima (< 100 MB para init + supervisor). Evitar servicios pesados en segundo plano. Usar wakelocks de Termux si es necesario y disponible. |
| **Sin acceso directo a hardware** (GPU/NPU, cámara, micrófono, GPIO) | `llama-server` corre solo en CPU; voz y sensores limitados. | Aceptar inferencia en CPU con Qwen 0.5B. Usar Edge TTS para voz. No depender de aceleradores de IA hasta Etapa 4 (si hay kernel propio). |
| **Almacenamiento limitado y I/O lenta** | Espacio en `/data/data/com.termux` y desgaste de flash. | Rootfs de 3,87 MB. Logs rotados y con límite de tamaño. Almacenar modelos y diccionarios en la tarjeta SD si está disponible, montados vía `proot`. |
| **Swap saturado (2 GB)** | El modelo local y el navegador compiten por RAM. | Regla estricta: apagar `llama-server` antes de usar Chromium+Selenium. No ejecutar ambos simultáneamente. |

---

## 4. Traducción de pruebas de Kaggle a pruebas en el teléfono

### 4.1 Entorno de prueba en Kaggle (actual)
- Arquitectura: x86_64
- Emulación: `qemu-user-static` + `chroot` para ejecutar binarios aarch64.
- Validación: `waix-init`, servicios demo, idempotencia, archivos PID, logs, `sha256` del paquete.

### 4.2 Entorno de prueba equivalente en el teléfono
- Arquitectura: aarch64 nativo (sin qemu).
- Contenedor: `proot` sobre Termux.
- Validación idéntica, pero ejecutando directamente en el dispositivo.

### 4.3 Diferencias clave

| Aspecto | Kaggle (x86_64 + qemu + chroot) | Teléfono (proot en Termux) |
|---------|----------------------------------|----------------------------|
| Arquitectura CPU | x86_64 emulando aarch64 | aarch64 nativo |
| Rendimiento | Lento por emulación | Nativo, pero limitado por proot y térmico del teléfono |
| Syscalls | Emuladas por qemu | Emuladas por proot (ptrace) |
| Montajes | `chroot` clásico | `proot -r` con bind mounts simulados |
| Herramientas | `bash`, `coreutils` de x86 | `busybox` / `ash` dentro de Alpine |
| Red | Disponible libremente | Solo para colmena y mentoría; offline-first |
| Root | Disponible en contenedor Kaggle | No disponible (sin root en Android) |

### 4.4 Suite común para ambos entornos

Para que la misma suite de pruebas corra en Kaggle y en el teléfono:

1. **Escribir todo en POSIX sh** (`/bin/sh`), sin `bashisms`.
2. **Evitar `sudo`**; usar `proot` o ejecutar como usuario normal.
3. **Parametrizar la raíz del sistema** mediante variable de entorno:
   ```sh
   WAIX_TEST_ROOT="${WAIX_TEST_ROOT:-/}"
   ```
   En Kaggle: `WAIX_TEST_ROOT=/chroot/aarch64`
   En teléfono: `WAIX_TEST_ROOT=~/waixos/rootfs`
4. **Pruebas incluidas en la suite común:**
   - `test_01_idempotencia_start.sh`
   - `test_02_status_reporta_pid.sh`
   - `test_03_stop_elimina_pid.sh`
   - `test_04_restart_sin_duplicados.sh`
   - `test_05_svc_fail_detecta_codigo.sh`
   - `test_06_logs_en_var_log_waix.sh`
   - `test_07_sha256_paquete_coincide.sh`
5. **Ejecutor común:** `run_tests.sh` que itere sobre los scripts de prueba y reporte `PASS`/`FAIL`.

### 4.5 Flujo de validación cruzada

1. Nemotron escribe/modifica código en GitHub.
2. Nemotron ejecuta la suite en Kaggle (x86_64 + qemu + chroot).
3. Si pasa, se descarga el extracto equivalente al teléfono.
4. En el teléfono se ejecuta la misma suite con `WAIX_TEST_ROOT` apuntando al userland de proot.
5. Se ejecuta la prueba fija de 120 preguntas antes y después.
6. Si la prueba empeora, se deshace el cambio y se rota al siguiente paso.

---

## 5. División de trabajo: modelo local (0.5B) vs Nemotron en Kaggle

### 5.1 Qué puede escribir el modelo local de 0,5B (Qwen + LoRA v38e2)

Dado su contexto limitado (~300 palabras) y su tamaño reducido, el modelo local es adecuado para **pasos chiquitos, funciones individuales y ediciones de bajo acoplo**:

- Generar o corregir funciones de una sola responsabilidad en `waix-init` (ej. `start_svc()`, `stop_svc()`, `status_svc()`).
- Escribir verificadores `check_*.sh` simples (validar existencia de archivo PID, formato de línea en `servicios.conf`).
- Editar archivos JSON pequeños de diccionarios (agregar una entrada a `normas.json`, `lenguaje.json`, etc.).
- Resumir logs recientes y extraer errores repetitivos.
- Responder consultas del chat dentro del contexto de 300 palabras.
- Sugerir cambios de nombres de variables o formato de configuración.

**Limitación:** No debe encargarse de arquitectura general, scripts de más de 100 líneas, manejo de memoria compleja o pruebas de integración multi-servicio.

### 5.2 Qué debe hacer Nemotron en Kaggle

Nemotron (modelo de mayor capacidad) se encarga de lo que el modelo local no puede:

- Escribir `/sbin/waix-init` completo y el supervisor de servicios.
- Crear scripts de migración entre versiones de WaixOS.
- Construir y probar el rootfs Alpine en Kaggle con `qemu-user-static` + `chroot`.
- Validar `sha256` de paquetes y firmar manifiestos.
- Diseñar el bus de eventos y el watchdog.
- Escribir la suite común de pruebas y el ejecutor `run_tests.sh`.
- Manejar la lógica de rollback y actualización de symlinks.
- Optimizar el uso de RAM y los tiempos de backoff.
- Preparar el camino de Etapa 4 (initramfs, kernel de Pixel 3, recuperación).

### 5.3 Flujo colaborativo

1. **Nemotron** propone un paso chiquito en GitHub.
2. **Modelo local** intenta implementar la función pequeña en el teléfono.
3. **Verificador automático (`check`)** valida el paso.
4. Si falla tras 30 intentos, se pausa y rota.
5. **Nemotron** revisa desde Kaggle, corrige y sube la versión corregida.
6. Se ejecuta la prueba fija de 120 preguntas antes y después.
7. Si empeora, se deshace.

---

## Conclusión

WaixOS está diseñado para crecer de forma incremental: primero como userland en `proot` dentro de Termux (Etapas 1-3), y solo como sistema nativo si el hardware se desbloquea en el futuro (Etapa 4). La separación entre el modelo local de 0,5B (pasos chiquitos) y Nemotron en Kaggle (arquitectura y pruebas de integración) permite avanzar sin romper lo que ya funciona, siempre bajo la regla de oro: **prueba de 120 preguntas antes y después; si empeora, se deshace**.

## Propuesta de nemotron-ultra
# Guion técnico completo de WaixOS  
**Versión:** 1.0 — 12/12/2026  
**Alcance:** Pixel 3 (blueline, aarch64, Android stock, **sin root**, bootloader bloqueado) como destino final; Pixel 4 XL (Termux, proot) como banco de pruebas actual.  
**Filosofía:** TinyOS — mínimo, orientado a eventos, componentes pequeños y reemplazables, bajo consumo, **offline-first**.  

---

## 1. Arquitectura completa (capas, formatos, registros, actualización/vuelta atrás)

```
┌─────────────────────────────────────────────────────────────┐
│  CAPA 0 — Kernel / Host Android (inalterable)               │
│  • Linux 4.x/5.x del fabricante, SELinux enforcing          │
│  • Namespaces: pid, net, mnt, uts, ipc (disponibles)        │
│  • cgroups v1 (cpu, memory, pids) — limitables desde app    │
│  • /dev/binder, /dev/ashmem, /dev/log — expuestos a proot   │
└─────────────────────────────────────────────────────────────┘
                            ▲
                            │  proot -b (bind mounts) + seccomp filter mínimo
┌─────────────────────────────────────────────────────────────┐
│  CAPA 1 — Userland proot (Alpine minirootfs aarch64)        │
│  • busybox (ash, coreutils, init, syslogd, crond)           │
│  • musl libc, libssl3, libcurl, ca-certificates             │
│  • Estructura:                                               │
│    /waixos                                                    │
│      ├─ bin/            → waix-init, waix-svc, waix-bus     │
│      ├─ etc/            → waix/ (servicios.conf, bus.conf)  │
│      ├─ var/            → log/waix/, run/waix/, lib/waix/   │
│      ├─ lib/            → módulos Python 3.11 + deps        │
│      ├─ srv/            → modelos GGUF, diccionarios JSON   │
│      └─ tmp/            → sockets bus, pipes, cache         │
└─────────────────────────────────────────────────────────────┘
                            ▲
                            │  waix-init (PID 1 dentro del proot)
┌─────────────────────────────────────────────────────────────┐
│  CAPA 2 — Init y supervisión (waix-init)                    │
│  • Lee /etc/waix/servicios.conf  (nombre|comando|respawn|   │
│    respawn_delay|max_restarts|depends|env_file)             │
│  • Directorio de PIDs: /run/waix/<nombre>.pid               │
│  • Logs: /var/log/waix/<nombre>.log (rotación 2×1 MB)       │
│  • Bus de eventos interno: Unix domain socket               │
│    /run/waix/bus.sock  (formato JSONL: {ts, src, evt, data})│
│  • Watchdog: hilo separado que verifica latidos cada 30 s   │
│  • Señales: SIGTERM → stop ordenado; SIGHUP → reload conf   │
└─────────────────────────────────────────────────────────────┘
                            ▲
                            │  waix-bus publish/subscribe
┌─────────────────────────────────────────────────────────────┐
│  CAPA 3 — Servicios de Waix (cada uno = 1 línea en conf)    │
│  1. llama-server   → /waixos/bin/llama-server -m … --port 8081│
│  2. router         → python -m waix.router --bus /run/waix/bus.sock│
│  3. dict-watcher   → inotifywait -m /waixos/etc/waix/dicts  │
│  4. tts-edge       → python -m waix.tts --voice es-ES-ElviraNeural│
│  5. api-gateway    → uvicorn waix.api:app --uds /run/waix/api.sock│
│  6. storage-sync   → rsync --daemon --config=/etc/waix/rsyncd.conf│
│  7. net-watch      → ip monitor + nftables (solo si root)   │
│  8. health         → curl -fs localhost:8081/health || exit 1│
└─────────────────────────────────────────────────────────────┘
                            ▲
                            │  WebView app ↔ UNIX socket /run/waix/api.sock
┌─────────────────────────────────────────────────────────────┐
│  CAPA 4 — App Android (WebView + servidor local Termux)     │
│  • Chat, avatar, voz, panel “Consejo de mentores”           │
│  • Arranca waix-init via `termux-exec` al boot (Termux:Boot)│
│  • Expone puerto 8080 solo en localhost para WebView        │
└─────────────────────────────────────────────────────────────┘
```

### 1.1 Formatos de configuración
| Archivo | Formato | Ejemplo clave |
|---------|---------|---------------|
| `/etc/waix/servicios.conf` | CSV con `|` | `llama|/waixos/bin/llama-server -m /waixos/srv/qwen-0.5b.q4.gguf --port 8081|yes|5|3||LLAMA_THREADS=7` |
| `/etc/waix/bus.conf` | JSON | `{"max_subs": 64, "buf_kb": 256, "allow": ["router","api","health"]}` |
| `/etc/waix/dicts/*.json` | JSON Lines | `{"id":"norma_001","txt":"…","tags":["seguridad"]}` |
| `/etc/waix/rsyncd.conf` | rsyncd | `[waix] path=/waixos/srv read only=false auth users=waix` |

### 1.2 Registros (logs) y observabilidad
- **Syslog local:** `busybox syslogd -C 256 -O /var/log/waix/syslog -s 1024 -b 2`
- **Estructura:** `/var/log/waix/<servicio>.log` (stdout/stderr redirigidos por waix-init).
- **Métricas mínimas:** `/run/waix/metrics.prom` (formato Prometheus text, 1 KB máx).
- **Health endpoint:** `GET /health` en cada servicio → `{"ok":true,"pid":123,"uptime_s":45}`.

### 1.3 Actualización y vuelta atrás (atomic swap)
1. Nuevo paquete `waixos-<ver>.tar.gz.sha256` baja a `/sdcard/Download/waixos/`.
2. Script `waix-update.sh` (en `/waixos/bin/`):
   ```sh
   #!/bin/sh
   set -e
   NEW=/sdcard/Download/waixos/waixos-new.tar.gz
   TMP=/waixos.tmp
   mkdir -p "$TMP" && tar -xzf "$NEW" -C "$TMP"
   /waixos/bin/waix-init stop      # para servicios
   mv /waixos /waixos.old && mv "$TMP" /waixos
   /waixos/bin/waix-init start
   # prueba fija 120 preguntas (ver §4)
   if ! /waixos/bin/waix-smoke-test; then
       /waixos/bin/waix-init stop
       mv /waixos /waixos.failed && mv /waixos.old /waixos
       /waixos/bin/waix-init start
       exit 1
   fi
   rm -rf /waixos.old
   ```

---

## 2. Hoja de ruta por etapas

> **Regla general:** cada paso = 1 función + 1 check automático. Tope 30 intentos → pausa y rota.  
> **Prueba fija:** 120 preguntas (benchmark local) antes y después de cada etapa; si empeora → rollback automático.

---

### ETAPA 1 — Userland en proot dentro de Termux  
**Objetivo:** WaixOS v1 instalado, `waix-init start|status|stop|restart` funcionando en el Pixel 4 XL (Termux) y listo para Pixel 3.

| Paso | Función (pequeña) | Check automático | Criterio de terminado |
|------|-------------------|------------------|------------------------|
| 1.1  | `setup_proot_dirs.sh` → crea `/data/data/com.termux/files/home/waixos/{bin,etc,var,lib,srv,tmp}` | `test -d $WAIXOS/{bin,etc,var,lib,srv,tmp}` | Directorios existen con permisos 755 |
| 1.2  | `install_alpine_minirootfs.sh` → descarga y descomprime Alpine aarch64 en `$WAIXOS/rootfs` | `sha256sum -c alpine.sha256` | Hash coincide, `ls $WAIXOS/rootfs/bin/busybox` ok |
| 1.3  | `copy_waixos_v1.sh` → extrae paquete 3,87 MB (ya validado en Kaggle) a `$WAIXOS` | `tar -tzf waixos-v1.tar.gz | wc -l` > 50 | Archivos esperados presentes |
| 1.4  | `patch_shebangs.sh` → cambia `#!/bin/sh` a `#!/data/data/com.termux/files/usr/bin/sh` en todos los scripts | `grep -r '^#!/bin/sh' $WAIXOS/bin` → vacío | Sin shebangs rotos |
| 1.5  | `write_proot_launcher.sh` → genera `waixos-enter` que hace `proot -b /sys -b /dev -b /proc -b $WAIXOS:/waixos -r $WAIXOS/rootfs /waixos/bin/waix-init "$@"` | `./waixos-enter status` devuelve JSON con `"pid":0` | Launcher arranca y para sin error |
| 1.6  | `termux_boot_integration.sh` → crea `~/.termux/boot/waixos` que llama a `waixos-enter start` | `termux-reload-settings && sleep 2 && ./waixos-enter status` | Servicios `svc_a`, `svc_b` en RUNNING |
| 1.7  | `smoke_test_120.sh` → lanza benchmark local 120 preguntas contra `llama-server` (puerto 8081) | `python -m waix.bench --questions 120 --threshold 0.85` | Precisión ≥ 85 % y latencia p95 < 4 s |

**PRUEBAS DE ETAPA 1** (corren en Kaggle x86_64 + qemu-user-static **y** en Termux proot):  
- `test_01_dirs.sh`, `test_02_rootfs.sh`, `test_03_extract.sh`, `test_04_shebang.sh`, `test_05_launcher.sh`, `test_06_boot.sh`, `test_07_bench.py`.  
**CRITERIO GLOBAL:** los 7 tests pasan en ambos entornos + benchmark ≥ 85 %.

---

### ETAPA 2 — Servicios y supervisión robusta  
**Objetivo:** Reinicio con back-off exponencial, límites de recursos, bus de eventos, watchdog, arranque automático, consumo < 150 MB RAM ocioso.

| Paso | Función | Check | Criterio |
|------|---------|-------|----------|
| 2.1  | `waix_svc_respawn.c` (compilado estático) → implementa `respawn_delay=2,4,8,16… max_restarts` | `./waix-svc-test --respawn 3 --delay 1` | 3 reinicios con delays correctos |
| 2.2  | `waix_init_cgroups.sh` → `echo $$ > /sys/fs/cgroup/memory/waix/memory.limit_in_bytes` (150 MB) | `cat /sys/fs/cgroup/memory/waix/memory.max_usage_in_bytes` | ≤ 150 MB tras 1 h |
| 2.3  | `bus_daemon.py` → Unix socket `/run/waix/bus.sock`, JSONL, pub/sub, TTL 60 s | `pytest test_bus.py -v` | 100 % tests pasan, 0 fugas fd |
| 2.4  | `watchdog.sh` → cada 30 s lee `/run/waix/*.pid`, `kill -0`, si falla → publica `svc.dead` en bus | `./watchdog-test.sh` | Detecta muerte en < 35 s |
| 2.5  | `health_aggregator.py` → expone `GET /health/all` agregando `/health` de cada servicio | `curl -s localhost:8080/health/all \| jq '.all_ok'` | `true` si todos ok |
| 2.6  | `termux_boot_watchdog.sh` → entrada en `~/.termux/boot/` que relanza `waixos-enter start` si PID 1 muere | `pkill -9 waix-init && sleep 5 && ./waixos-enter status` | Servicios recuperados |
| 2.7  | `idle_ram_test.sh` → `sleep 3600 && pmap $(pgrep -f waix) | awk '{sum+=$2} END{print sum/1024}'` | ≤ 150 MB | Consumo objetivo cumplido |

**PRUEBAS:** `test_2[1-7].sh/py` en suite compartida.  
**CRITERIO GLOBAL:** Suite verde + RAM ociosa ≤ 150 MB + recuperación automática verificada 3 veces.

---

### ETAPA 3 — Integración de Waix (migración gradual)  
**Objetivo:** Mover llama-server, router, diccionarios, TTS, API, app a servicios WaixOS **sin romper** lo que ya funciona en Termux nativo.

| Paso | Función | Check | Criterio |
|------|---------|-------|----------|
| 3.1  | `split_llama_service.sh` → extrae binario y modelo a `/waixos/srv/`, entrada en `servicios.conf` | `./waixos-enter restart llama && curl -s localhost:8081/health` | `ok:true` |
| 3.2  | `router_as_service.py` → adapta enrutador local para leer bus `/run/waix/bus.sock` | `pytest test_router_service.py` | Enruta 100/100 consultas de prueba |
| 3.3  | `dict_watcher_inotify.sh` → `inotifywait -m -e close_write /waixos/etc/waix/dicts` → publica `dict.changed` | `touch /waixos/etc/waix/dicts/test.json && grep dict.changed /var/log/waix/bus.log` | Evento visto en < 2 s |
| 3.4  | `tts_service.py` → Edge TTS offline (modelo cacheado) expuesto vía bus | `waix-bus call tts.say '{"txt":"hola"}'` | Audio generado en `/tmp/waix_tts.wav` |
| 3.5  | `api_gateway_uvicorn.sh` → UNIX socket `/run/waix/api.sock`, proxy a WebView | `curl --unix-socket /run/waix/api.sock http:/chat -d '{"q":"test"}'` | Respuesta JSON válida |
| 3.6  | `migrate_app_config.sh` → app Android apunta a `localhost:8080` (proxy Termux) → `/run/waix/api.sock` | Abrir app, enviar mensaje, recibir respuesta | Funciona idéntico a antes |
| 3.7  | `dual_run_smoke.sh` → ejecuta benchmark 120 preguntas **dos veces**: (A) Termux nativo, (B) WaixOS proot | `diff <(bench A) <(bench B)` | Diferencia ≤ 2 % en precisión/latencia |

**PRUEBAS:** Suite `test_3[1-7].sh/py` + benchmark dual.  
**CRITERIO GLOBAL:** Paridad ≥ 98 % + cero regresiones en app.

---

### ETAPA 4 — Camino a arranque real (solo si bootloader desbloqueado)  
**Objetivo:** WaixOS como PID 1 en Pixel 3 (blueline) con kernel postmarketOS, initramfs con waix-init, recuperación A/B.

| Paso | Función | Check | Criterio |
|------|---------|-------|----------|
| 4.1  | `fetch_pmos_kernel.sh` → clona `postmarketOS/aports`, compila `linux-blueline` con `CONFIG_ANDROID_BINDER_IPC=y` | `make -C kernel/blueline Image.gz-dtb` | Kernel arranca en fastboot boot |
| 4.2  | `build_initramfs.sh` → `mkinitfs -c /etc/mkinitfs.conf -b /waixos/rootfs -o /boot/initramfs-waix.img` | `lsinitfs /boot/initramfs-waix.img | grep waix-init` | waix-init presente |
| 4.3  | `flash_ab_slot.sh` → `fastboot flash boot_a boot.img && fastboot flash dtbo_a dtbo.img` | `fastboot getvar slot-success` | Slot A activo |
| 4.4  | `recovery_partition.sh` → partición `recovery` con waix-init mínimo + `waix-update.sh` | `fastboot boot recovery.img` → `waix-init status` | Recuperación funcional |
| 4.5  | `oem_unlock_guard.sh` → script que **solo** corre si `fastboot oem unlock` ya hecho; si no, aborta y avisa | `./oem_unlock_guard.sh` | Exit 0 solo si desbloqueado |
| 4.6  | `benchmark_real_hw.sh` → suite 120 preguntas en Pixel 3 real | `python -m waix.bench --device pixel3` | ≥ 85 % precisión, latencia p95 < 5 s |

**PRUEBAS:** Solo en hardware real desbloqueado.  
**CRITERIO GLOBAL:** Arranque frío < 25 s, servicios up, benchmark pasa.

---

## 3. Riesgos por no tener root y mitigaciones

| Riesgo | Impacto | Mitigación técnica |
|--------|---------|---------------------|
| **proot overhead** (traducción syscall, ptrace) | +15-30 % CPU, latencia I/O | • Compilar busybox/waix-init estáticos **aarch64** (sin qemu).<br>• Usar `proot --kernel-release=5.10` para evitar emulaciones extra.<br>• Pinnear hilos críticos a núcleos 0-5 (`taskset -c 0-5`). |
| **Sin PID 1 real** (Android mata procesos) | Servicios mueren en background | • `Termux:Boot` + `termux-wake-lock` + `setprop debug.termux.allow_background 1`.<br>• Watchdog externo en app Android (JobScheduler cada 15 min) que verifica `waixos-enter status` y relanza. |
| **Sin cgroups v2 / memory.oom_control** | OOM killer de Android mata proot | • Limitar RSS con `ulimit -v 1500000` dentro del proot.<br>• `waix-init` monitoriza `/proc/self/oom_score_adj` y publica `mem.pressure` en bus. |
| **Sin acceso a hardware (GPU, DSP, sensores)** | llama-server solo CPU, sin aceleración | • Modelo Qwen 0.5B Q4_K_M → 350 MB, 7 hilos → ~3 tok/s en Cortex-A75 (Pixel 3).<br>• Preparar stub `llama-server --gpu-layers 0` y flag `--numa` para futuro. |
| **Almacenamiento en /data (sin sdcardfs)** | Espacio limitado, sin bind-mounts persistentes | • Todo en `/data/data/com.termux/files/home/waixos` (privado, no borrado al desinstalar app).<br>• Backup automático a `/sdcard/Download/waixos/backup-<fecha>.tar.gz` vía `storage-sync`. |
| **SELinux bloquea sockets Unix en /run** | Bus de eventos falla | • `proot -b /run/waix:/run/waix` + `supolicy --live "allow termux termux unix_stream_socket connectto"` (solo si Magisk; si no, mover bus a `$WAIXOS/tmp/bus.sock`). |
| **Actualización atómica sin root** | Rollback manual propenso a error | • `waix-update.sh` usa `mv` atómico + verificación post-arranque; si falla, `mv` inverso. Probado en Kaggle y Termux. |

---

## 4. Traducción de pruebas Kaggle (x86_64 + qemu + chroot) → Pruebas en teléfono (proot Termux)

| Dimensión | Kaggle (CI) | Teléfono (CD) | Cómo unificar |
|-----------|-------------|---------------|---------------|
| **Arquitectura** | x86_64 + qemu-user-static aarch64 | aarch64 nativo | Suite de tests **idéntica** (bash + Python) sin código específico de arch. |
| **Rootfs** | Alpine minirootfs x86_64 + chroot | Alpine minirootfs aarch64 + proot | `test_02_rootfs.sh` valida `uname -m` y `busybox --version`; el resto es igual. |
| **Red** | `127.0.0.1` dentro de chroot | `127.0.0.1` dentro de proot (mismo namespace net) | Servicios escuchan en `0.0.0.0:8081`; tests usan `localhost`. |
| **FS** | `/waixos` en overlayfs | `/waixos` en bind-mount proot | Rutas absolutas idénticas; `proot -b $HOME/waixos:/waixos`. |
| **Permisos** | root en CI | usuario termux (uid 10000) | Scripts no usan `chown`/`chmod` > 755; `waix-init` escribe solo en `/run/waix`, `/var/log/waix` (creados en paso 1.1). |
| **Tiempo** | CI rápido (CPU potente) | Lento (thermal throttling) | Timeouts en tests ×3 (`export WAIX_TEST_TIMEOUT=120`). |
| **Benchmark 120 Q** | `pytest -k bench` | `./waixos-enter bench` | Mismo script `waix.bench` (Python puro, sin deps nativas). |
| **Ejecución** | `git push → GitHub Actions → Kaggle GPU` | `termux-job-scheduler` nocturno | **Mismo repo**, misma suite, mismo artefacto `waixos-<ver>.tar.gz`. |

**Pipeline unificado (`.github/workflows/waixos.yml`):**
```yaml
jobs:
  test-kaggle:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run in Kaggle (via API)
        run: python .ci/kaggle_submit.py --suite full
  test-termux:
    runs-on: self-hosted   # Pixel 4 XL con Termux:API + GitHub Actions runner (termux-services)
    steps:
      - uses: actions/checkout@v4
      - name: Run in proot
        run: |
          cd $HOME/waixos
          ./waixos-enter test --suite full --timeout 120
```
> **Nota:** el runner self-hosted en Termux existe (termux-services + `github-runner` compilado para aarch64). Si no, ejecuta `./waixos-enter test` manualmente nocturnamente y sube artefacto `test-results-<fecha>.json`.

---

## 5. División de trabajo: Modelo local (0,5B + LoRA v38e2) vs Nemotron 3 Ultra en Kaggle

| Tipo de tarea | Modelo local (0,5B) | Nemotron 3 Ultra (Kaggle) |
|---------------|---------------------|----------------------------|
| **Escribir pasos chiquitos** (1 función + 1 check) | ✅ Genera esqueletos `step_XX_*.sh/py` con docstring, firma, `TODO` | ❌ |
| **Rellenar lógica pura Python/sh** (sin syscalls raros) | ✅ Completa `TODO` si < 50 líneas y usa solo stdlib | 🔄 Revisa y aprueba (PR) |
| **Código con syscalls / cgroups / seccomp / linker** | ❌ | ✅ Escribe `waix_svc_respawn.c`, `waix_init_cgroups.sh`, `bus_daemon.py` (select/epoll) |
| **Compilar binarios estáticos (musl)** | ❌ | ✅ `musl-gcc -static -Os` en Kaggle |
| **Diseñar formatos JSON/CSV** | ✅ Propone esquemas, valida con `jsonschema` | 🔄 Aprueba versión final |
| **Tests de integración (suite completa)** | ❌ (RAM/tiempo) | ✅ Corre suite completa en Kaggle x86_64 + qemu |
| **Tests de humo en teléfono** | ✅ Lanza `./waixos-enter test --quick` (3 min) | ❌ |
| **Benchmark 120 preguntas** | ✅ Lanza `waix.bench` y guarda `metrics.json` | ✅ Lanza versión extendida (1000 Q) para validar tendencia |
| **Redacción de docs / changelog** | ✅ Genera Markdown a partir de diffs | 🔄 Pulido final |
| **Decisiones de arquitectura** | ❌ | ✅ (con mentoría GROK) |
| **Gestión de secretos / claves API** | ❌ (offline) | ✅ Solo en Kaggle (variables de entorno) |

**Flujo práctico:**
1. **Local:** `waix propose step 2.3` → modelo genera `step_23_bus_daemon.py` con `TODO`.
2. **Local:** `waix implement step 2.3` → modelo rellena `TODO` (≤ 50 líneas).
3. **Local:** `waix test step 2.3` → pasa check unitario.
4. **Push a GitHub** → Nemotron en Kaggle compila, integra, corre suite completa.
5. **Nemotron** devuelve `PASS/FAIL` + parche si hace falta.
6. **Local:** `waix apply-patch` → `waix-update.sh` → prueba fija 120 Q → si OK, promueve a `main`.

---

## 6. Resumen de criterios de aceptación globales

| Etapa | Métrica dura | Valor objetivo |
|-------|--------------|----------------|
| 1 | Tests suite + benchmark | 7/7 tests verdes, precisión ≥ 85 % |
| 2 | RAM ociosa + respawn + watchdog | ≤ 150 MB, 3 reinicios con back-off, detección < 35 s |
| 3 | Paridad nativo vs proot | Δ ≤ 2 % en benchmark dual |
| 4 (opcional) | Arranque real + benchmark | < 25 s cold boot, ≥ 85 % precisión |

---

**Fin del guion técnico.**  
Cada etapa se ejecuta como proyecto Waix (pasos chiquitos, verificador, tope 30 intentos, mentor GROK, prueba fija 120 Q).  
El modelo local escribe y testa lo ligero; Nemotron compila, integra y valida lo pesado.  
Todo offline-first; solo GitHub ↔ Kaggle ↔ Termux usan red.