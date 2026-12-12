# Dossier de Waix · Wonderful Artificial Intelligence Xtreme
Fecha: 12/12/2026. Total de proyectos: 136.

## PROYECTO PRIORITARIO: WaixOS — sistema propio de Waix · Wonderful Artificial Intelligence Xtreme

## Meta a largo plazo
El Pixel 3 (aarch64, Android de fábrica, SIN root, bootloader hoy bloqueado) será la casa de Waix con su propio WaixOS. Se inspira en postmarketOS, LineageOS y Linux, con filosofía TinyOS: mínimo, orientado a eventos, componentes pequeños y reemplazables, bajo consumo; corre sobre un kernel Linux. El Pixel 4 XL (donde hoy corre Waix en Termux) queda para las apps del banco.

## Estado actual (12/12/2026)
- WaixOS v1 pasó TODAS las pruebas en Kaggle hoy: rootfs Alpine minirootfs aarch64 + /sbin/waix-init en POSIX sh (busybox) con start/status/stop/restart; lee /etc/waix/servicios.conf (nombre|comando); servicios demo svc_a, svc_b (latido) y svc_fail (detecta fallo con código); idempotente (sin duplicados); PIDs en /run/waix, logs en /var/log/waix. Paquete tar.gz de 3,87 MB con sha256.
- Pruebas en Kaggle (x86_64) con qemu-user-static + chroot. Construido y corregido por Nemotron 3 Ultra.
- Está copiado al teléfono pero NO instalado.
- Flujo de trabajo: las ediciones van a GitHub, Nemotron las prueba en Kaggle y, si pasan, se lleva el extracto equivalente al teléfono (con prueba fija antes y después; si empeora, se deshace).
- Restricciones del teléfono: sin root, Termux, proot disponible, poca RAM, 7 núcleos usables, debe funcionar sin internet, sin flashear salvo como opción futura si FitoGF desbloquea el teléfono.

## Lo que pedimos (guion técnico COMPLETO de WaixOS)
1. Arquitectura completa: capas (kernel/host Android, userland proot, init y supervisión, bus de eventos, servicios de Waix: llama-server, enrutador, diccionarios, voz, app/API, almacenamiento, red), formatos de configuración, registros, actualización y vuelta atrás.
2. Hoja de ruta por etapas, cada una con objetivo, componentes, pasos chiquitos, PRUEBAS y CRITERIO DE TERMINADO:
   - Etapa 1: userland en proot dentro de Termux (instalar v1, arrancarlo, waix-init funcionando en el teléfono).
   - Etapa 2: servicios y supervisión (reinicio con espera creciente, límites, eventos, watchdog, arranque con Termux:Boot, bajo consumo).
   - Etapa 3: integración de Waix (mover llama-server, API, diccionarios y app a servicios de WaixOS sin romper lo que ya funciona; convivencia y migración gradual).
   - Etapa 4 (solo opción futura, si el teléfono se desbloquea): camino hacia un arranque real (postmarketOS/kernel del Pixel 3 "blueline", initramfs, waix-init como PID 1, recuperación).
3. Riesgos por no tener root (proot lento, sin init real, Android mata procesos, sin acceso a hardware, almacenamiento) y cómo mitigarlos.
4. Cómo se traduce cada prueba de Kaggle (x86_64 + qemu + chroot) a una prueba equivalente en el teléfono (proot en Termux), qué diferencias hay y cómo hacer que la misma suite corra en ambos.
5. Qué partes puede escribir el modelo local de 0,5B (pasos chiquitos) y cuáles debe hacer Nemotron en Kaggle.
Responde en español neutro, con títulos claros.

## GUION CONSOLIDADO DE WaixOS (resumen de la colmena)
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
| 3.3 | `api_p

## Arquitectura y restricciones de Waix · Wonderful Artificial Intelligence Xtreme
- Vive en un teléfono Android (Pixel, 8 núcleos, ~5,4 GB de RAM con la memoria casi llena y swap de 2 GB saturado) dentro de Termux, sin root.
- Cerebro local: llama-server con un modelo Qwen de 0,5B (GGUF) + adaptador LoRA propio (v38e2). Funciona sin internet (offline-first).
- Usa 7 de 8 núcleos (el núcleo 7 queda reservado para la app). Antes de usar el navegador propio (Chromium+Selenium) apaga el modelo local por la RAM.
- Conocimiento en diccionarios/módulos JSON (normas → lenguaje → general → capacidades → nube), con un enrutador local que elige el módulo antes de llamar al modelo; contexto máximo ~300 palabras.
- Sistema de proyectos: cada proyecto tiene pasos chiquitos (una función por paso) con un verificador automático (check); el paso aprobado desbloquea el siguiente; tope de 30 intentos por paso, luego pausa y rota.
- Mentores en la nube (GROK) dan pistas, nunca soluciones. Cada mejora se mide con una prueba fija local de 120 preguntas antes y después; si empeora se deshace.
- Internet solo para la "colmena" (APIs gratuitas de otras IA) y la mentoría; lo aprendido se guarda en los diccionarios para usar sin internet.
- App Android propia (WebView + servidor local) con chat, avatar, voz (Edge TTS), panel Consejo de mentores.
- Trabajos pesados (p. ej. compilar WaixOS) pueden ir a Kaggle; Waix no vive en la nube.

## Proyectos
### acabado_apps — Revisar el acabado de mis apps
Estado: en curso (interno: activo); pasos 0/3
Pedido: FitoGF 05/12 18:50 y 18:59: las apps estaban mal acabadas (piano sin ícono ni teclas) y la idea es que Waix las arregle, no el mentor.
Lección/meta: Una app no está terminada solo porque compila: debe tener ícono propio, interfaz revisada con captura y nombre correcto. Yo mismo reviso eso antes de decir «listo».
Paso actual: tiene_icono_propio(manifiesto:str)->bool: True si hay android:icon y no es el genérico sym_def_app_icon. (intentos: 49)
Nota mentor: 2026-12-05T19:05-03:00 GROK: Waix construye su propio revisor de acabado. Al aprobarse, lo usa en piano_apk y en los juegos de mesa antes de declararlos terminados.
Pasos: tiene_icono_propio(manifiesto:str)->bool: True si hay android:icon y no es el genérico sym_def_app_icon. | faltantes(info:dict)->list: revisa en orden 'icono','captura','nombre' y devuelve los que faltan o son falsos. Mantén ti | veredicto(info:dict)->str: 'TERMINADO' si no falta nada; si no, 'FALTA: ' y los faltantes separados por ', '. Mantén lo 

### boton_copiar_codigo — Botón Copiar en burbujas con código
Estado: en curso (interno: activo); pasos 2/3
Pedido: FitoGF 29/11 10:16 (Para GROK): Quiero que Waix haga esto (Interfaz): Botón «Copiar» en las burbujas que traen código.
Lección/meta: Una mejora de pantalla se arma en funciones chicas que se pueden probar solas (agregar botón, sacar el texto, copiar) antes de tocar la app.
Paso actual: En copiar_codigo.js agrega function copiar(texto, avisar): si existe navigator.clipboard, llama navigator.clipboard.writeText(texto) y cuando termina llama avisar('Copiado'); si falla o no hay clipboa (intentos: 468)
Nota mentor: 2026-11-29T10:20-03:00 GROK: 3 pasos chicos en copiar_codigo.js (conBotonCopiar, textoACopiar, copiar), probados con node. Cuando estén OK, GROK los engancha en la burbuja del chat (donde index.html arma los bloques de código) con copia de respaldo.
Pasos: Escribe copiar_codigo.js con function conBotonCopiar(html): devuelve el mismo html pero con '<button class="btnCopiar">C | En copiar_codigo.js agrega function textoACopiar(codeHtml): convierte el html escapado de un bloque de código en texto n | En copiar_codigo.js agrega function copiar(texto, avisar): si existe navigator.clipboard, llama navigator.clipboard.writ

### interfaz_de_la_app_waix_buscador_en_el_h — 
Estado: en curso (interno: activo); pasos 0/3
Pedido: Interfaz de la app Waix: buscador en el historial del chat con Waix (escribir una palabra y ver los mensajes que la contienen, resaltados, y saltar a ese mensaje)
Paso actual: Escribe plan.md: parte el pedido en al menos 3 pasos chicos y concretos (lista con '-'), cada uno verificable. (intentos: 0)
Pasos: Escribe plan.md: parte el pedido en al menos 3 pasos chicos y concretos (lista con '-'), cada uno verificable. | Escribe solucion.py con el núcleo del primer paso de tu plan (que compile y tenga una función). | Escribe prueba.py que importe solucion y verifique con assert lo que hace, imprimiendo OK.

### juego_ajedrez — Ajedrez digital
Estado: en curso (interno: activo); pasos 1/2
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: movs_caballo(f:int,c:int)->list: casillas (fila,col) adonde salta un caballo, dentro del tablero 0-7, ordenadas. (intentos: 96)
Nota mentor: 2026-12-05T19:25-03:00 GROK: fase 1 = reglas básicas probadas. Fase 2 (después): tablero dibujado, ícono propio y captura revisada con acabado_apps.
Pasos: tablero_inicial()->list[str]: 8 filas de 8 letras. Fila 0 'rnbqkbnr', fila 1 'pppppppp', filas 2-5 '........', fila 6 'P | movs_caballo(f:int,c:int)->list: casillas (fila,col) adonde salta un caballo, dentro del tablero 0-7, ordenadas.

### juego_damas — Damas digitales
Estado: en curso (interno: activo); pasos 0/2
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: tablero_inicial()->list[str]: 8 filas de 8. En casillas oscuras ((fila+col)%2==1): filas 0-2 'b', filas 5-7 'n'; el resto '.'. (intentos: 128)
Nota mentor: 2026-12-05T19:25-03:00 GROK: fase 1 = reglas básicas probadas. Fase 2 (después): tablero dibujado, ícono propio y captura revisada con acabado_apps.
Pasos: tablero_inicial()->list[str]: 8 filas de 8. En casillas oscuras ((fila+col)%2==1): filas 0-2 'b', filas 5-7 'n'; el rest | movs_simples(t:list[str], f:int, c:int)->list: para una ficha 'n' (sube: fila-1), casillas diagonales vacías ('.') dentr

### juego_domino — Dominó digital
Estado: en curso (interno: activo); pasos 2/7
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: repartir(fichas:list, jugadores:int, por_jugador:int=7)->list: devuelve una lista con la mano de cada jugador; el jugador i recibe fichas[i*por_jugador:(i+1)*por_jugador]. (intentos: 0)
Nota mentor: 2026-12-05T19:25-03:00 GROK: fase 1 = reglas básicas probadas. Fase 2 (después): tablero dibujado, ícono propio y captura revisada con acabado_apps. | 2026-12-12T12:10-03:00 GROK: FitoGF señaló que 2 reglas no son un juego. Vuelve a 'activo' con pasos 3-7 (repartir, colocar, jugadas, ganador, partid
Pasos: fichas()->list[tuple]: las 28 fichas (a,b) con 0<=a<=b<=6, ordenadas. | puede_jugar(ficha:tuple, extremo:int)->bool: True si algún lado de la ficha coincide con el número del extremo de la mes | repartir(fichas:list, jugadores:int, por_jugador:int=7)->list: devuelve una lista con la mano de cada jugador; el jugado | colocar(mesa:list, ficha:tuple, lado:str)->list|None: la mesa es la fila de fichas de izquierda a derecha. Mesa vacía: d | jugadas(mano:list, mesa:list)->list: lista de pares (ficha, lado) que se pueden jugar, en el orden de la mano y, para ca | ganador(manos:list, bloqueado:bool)->int: si un jugador ya no tiene fichas, devuelve su índice. Si no, y bloqueado es Tr | partida(manos:list)->int: juega una partida automática y devuelve el índice del ganador. Empieza el jugador 0 con la mes

### juego_monopolio — Monopolio digital
Estado: en curso (interno: activo); pasos 0/2
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: mover(pos:int, d1:int, d2:int)->tuple: el tablero tiene 40 casillas (0 a 39). Devuelve (nueva_pos, paso_por_salida). (intentos: 104)
Nota mentor: 2026-12-05T19:25-03:00 GROK: fase 1 = reglas básicas probadas. Fase 2 (después): tablero dibujado, ícono propio y captura revisada con acabado_apps.
Pasos: mover(pos:int, d1:int, d2:int)->tuple: el tablero tiene 40 casillas (0 a 39). Devuelve (nueva_pos, paso_por_salida). | alquiler(base:int, casas:int)->int: sin casas cobra base; con casas cobra base*(casas+1). casas va de 0 a 4.

### juego_parchis — Parchís digital
Estado: en curso (interno: activo); pasos 0/2
Pedido: FitoGF 05/12 18:44 (vía COMPOSER): nuevos proyectos de juegos de mesa digitales: ajedrez, dominó, parchís, damas, monopolio.
Lección/meta: Un juego de mesa se construye por partes: primero las reglas en código que se puedan probar, después el dibujo, el ícono y la captura.
Paso actual: avanzar(pos:int, dado:int)->int: el tablero tiene casillas 1 a 68 en círculo; después de la 68 sigue la 1. (intentos: 139)
Nota mentor: 2026-12-05T19:25-03:00 GROK: fase 1 = reglas básicas probadas. Fase 2 (después): tablero dibujado, ícono propio y captura revisada con acabado_apps.
Pasos: avanzar(pos:int, dado:int)->int: el tablero tiene casillas 1 a 68 en círculo; después de la 68 sigue la 1. | sale_de_casa(dado:int)->bool: una ficha sale de casa solo si el dado es 5.

### mejora_detector_vr_2 — Mejora: Detector VR 2
Estado: en curso (interno: activo); pasos 0/3
Pedido: Segunda ronda de mejoras de «Detector VR»: programar funciones chicas (recordar_objeto, explicar_objeto, ultimo_objeto), cada una con su prueba automática.
Lección/meta: No alcanza con reconocer: también hace falta explicar y recordar qué se vio.
Paso actual: recordar_objeto(memoria, nombre, detalle)->dict actualizada. (intentos: 31)
Nota mentor: 2026-11-29T08:51:39-03:00 COMPOSER: nuevo proyecto derivado de detector_vr para mejora autónoma. Sin UI (grok-bot).
2026-11-29T09:26:25-03:00 COMPOSER: pausado en serie; espera turno tras mejora_voz_garganta_2.
Pasos: recordar_objeto(memoria, nombre, detalle)->dict actualizada. | explicar_objeto(nombre, detalle)->str breve. | ultimo_objeto(memoria)->str|None.

### mejora_generador_medios_2 — Mejora: Generador de medios 2
Estado: en curso (interno: activo); pasos 2/3
Pedido: Segunda ronda de mejoras de «Generador de medios»: programar funciones chicas (elegir_modo, pedido_valido, prioridad_pedido), cada una con su prueba automática.
Lección/meta: Generar medios offline exige elegir modo, validar pedido y cuidar batería.
Paso actual: prioridad_pedido(pedido)->int más corto = más prioridad. (intentos: 31)
Nota mentor: 2026-11-29T08:51:39-03:00 COMPOSER: nuevo proyecto derivado de generador_medios para mejora autónoma. Sin UI (grok-bot).
Pasos: elegir_modo(pedido)->str entre 'voz','imagen','audio'. | pedido_valido(pedido)->bool. | prioridad_pedido(pedido)->int más corto = más prioridad.

### mejora_gigu_copiloto_2 — Mejora: Gigu copiloto 2
Estado: en curso (interno: activo); pasos 1/3
Pedido: Segunda ronda de mejoras de «Gigu copiloto»: programar funciones chicas (puntuar_zona, mejor_rango, sugerir_salida), cada una con su prueba automática.
Lección/meta: Antes de sugerir viajes, conviene puntuar mejor horarios, zonas y metas sin romper el historial.
Paso actual: mejor_rango(viajes)->tuple[int,int]|None: hora mínima y máxima de los viajes con por_hora máximo. (intentos: 31)
Nota mentor: 2026-11-29T08:51:39-03:00 COMPOSER: nuevo proyecto derivado de gigu_copiloto para mejora autónoma. Sin UI (grok-bot).
2026-11-29T09:26:25-03:00 COMPOSER: pausado en serie; espera turno tras mejora_voz_garganta_2.
Pasos: puntuar_zona(viajes, zona)->float: promedio por_hora de una zona; vacío->0.0. | mejor_rango(viajes)->tuple[int,int]|None: hora mínima y máxima de los viajes con por_hora máximo. | sugerir_salida(viajes)->dict|None con zona/hora_mejor si hay datos.

### mejora_neuroevolucion_2 — Mejora: Neuroevolución 2
Estado: en curso (interno: activo); pasos 2/3
Pedido: Segunda ronda de mejoras de «Neuroevolución»: programar funciones chicas (normalizar_puntajes, tam_elite, nombre_experimento), cada una con su prueba automática.
Lección/meta: El motor evolutivo sirve más cuando se puede reusar y medir fuera del ejemplo XOR.
Paso actual: nombre_experimento(base, n)->str. (intentos: 31)
Nota mentor: 2026-11-29T08:51:39-03:00 COMPOSER: nuevo proyecto derivado de neuroevolucion para mejora autónoma. Sin UI (grok-bot).
2026-11-29T09:26:25-03:00 COMPOSER: pausado en serie; espera turno tras mejora_voz_garganta_2.
Pasos: normalizar_puntajes(xs)->list[float] suma 1.0; vacío->[]. | tam_elite(tam)->int mínimo 2. | nombre_experimento(base, n)->str.

### mejora_titiritero_apps_2 — Mejora: Titiritero apps 2
Estado: en curso (interno: activo); pasos 2/3
Pedido: FitoGF 29/11 08:46 (Para COMPOSER): Actualiza todos los proyectos autónomamente como nuevos proyectos para Waix
Lección/meta: El titiritero mejora cuando convierte una intención en un comando seguro del teléfono.
Paso actual: plan_app(nombre)->dict con accion/cmd si es segura. (intentos: 664)
Nota mentor: 2026-11-29T08:51:39-03:00 COMPOSER: nuevo proyecto derivado de titiritero para mejora autónoma. Sin UI (grok-bot).
2026-11-29T09:26:25-03:00 COMPOSER: pausado en serie; espera turno tras mejora_voz_garganta_2.
Pasos: cmd_app(nombre)->list[str]|None para 'contactos','calendario','camara'. | es_accion_segura(nombre)->bool solo para apps permitidas. | plan_app(nombre)->dict con accion/cmd si es segura.

### partituras_piano — Partituras: leer y escribir (piano)
Estado: en curso (interno: activo); pasos 6/7
Pedido: FitoGF 05/12 15:16-15:20: Nuevo proyecto para Waix: leer y escribir partituras de música, integrado al piano APK. Al terminar, Waix también debe poder leer partituras con el detector VR.
Lección/meta: Una partitura es una lista de notas con duración: si la sé leer y escribir como texto, el piano la puede tocar.
Paso actual: a_tonos(lista, bpm)->list de (frecuencia, ms): ms = int(240000/(bpm*dur)); silencio = frecuencia 0. Con bpm 60: negra (4) = 1000 ms. Mantén lo anterior. (intentos: 170)
Nota mentor: 2026-12-05T15:25-03:00 GROK: fase 1 (este proyecto): notación en texto -> MIDI/frecuencias -> tonos para el piano. Al aprobarse, GROK integra al piano APK (cargar/tocar/guardar partitura) y compila. Fase 2 (proyecto siguiente, al terminar): partitura_vr = leer partituras con la cámara del detector V
Pasos: Paso chico: en notas.py escribe def nota_a_midi(nombre) SOLO para notas naturales (letra C D E F G A B y octava, sin # n | nota_a_midi(nombre)->int: 'C4'->60, 'A4'->69, 'C#4'->61, 'Db4'->61, 'B3'->59. | midi_a_nota(n)->str con sostenidos: 60->'C4', 61->'C#4', 69->'A4', 59->'B3'. Mantén nota_a_midi. | frecuencia(midi)->float redondeada a 2 decimales: 440*2**((midi-69)/12). 69->440.0, 60->261.63. | leer_partitura(texto)->list de dicts {'nota': midi o None si es 'R', 'dur': int}. 'C4/4 R/8 A4/2' -> [{'nota':60,'dur':4 | escribir_partitura(lista)->str: lo inverso de leer_partitura, tokens unidos por un espacio; silencio como 'R'. Mantén le | a_tonos(lista, bpm)->list de (frecuencia, ms): ms = int(240000/(bpm*dur)); silencio = frecuencia 0. Con bpm 60: negra (4

### practica_err_modulenotfounderror — Práctica del error ModuleNotFoundError
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en mejora_voz_garganta_2 paso 3: ModuleNotFoundError: No module named 'existe_archivo
Paso actual: Escribe usa_ruta.py con def ruta_bin() que hace import os y devuelve os.path.expanduser('~/waix/bin'). Importa os ANTES de usarlo. (intentos: 0)
Nota mentor: 27/11 autonomia GROK: práctica por tope de intentos.
Pasos: Escribe usa_ruta.py con def ruta_bin() que hace import os y devuelve os.path.expanduser('~/waix/bin'). Importa os ANTES 

### practica_err_nameerror — Práctica del error NameError
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en mejora_generador_medios_2 paso 3: NameError: name 'pedido_valido' is not defined
Paso actual: Escribe nombres.py con def total(lista) que usa math.fsum. Pon 'import math' arriba del todo, antes de usarlo. (intentos: 0)
Nota mentor: 27/11 autonomia GROK: práctica por tope de intentos.
Pasos: Escribe nombres.py con def total(lista) que usa math.fsum. Pon 'import math' arriba del todo, antes de usarlo.

### practica_err_otro — Práctica del error repetido
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en gigu_copiloto paso 2: no se guardó: el contenido es un plan JSON, no código
Paso actual: Escribe solo_codigo.py: SOLO código Python (sin plan JSON ni markdown) con def saludo(n) que devuelve 'hola ' + n. (intentos: 0)
Nota mentor: Repetida 29/11 12:05 por tope en boton_copiar_codigo paso 2: salida='' esperado='OK' error="[eval]:1
Pasos: Escribe solo_codigo.py: SOLO código Python (sin plan JSON ni markdown) con def saludo(n) que devuelve 'hola ' + n.

### practica_err_syntaxerror — Práctica del error SyntaxError
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en aprender_de_errores paso 2: SyntaxError: invalid syntax)
Paso actual: Escribe sangria.py con def pares(l) que devuelve la lista de números pares, usando for e if bien sangrados (4 espacios). (intentos: 0)
Nota mentor: 27/11 autonomia GROK: práctica por tope de intentos.
Pasos: Escribe sangria.py con def pares(l) que devuelve la lista de números pares, usando for e if bien sangrados (4 espacios).

### practica_err_typeerror — Práctica del error TypeError
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta tras 8 intentos con el mismo error en neuroevolucion paso 5: TypeError: list indices must be integers or slices, not str
Paso actual: Escribe tipos.py con def suma_texto(a, b) que convierte ambos a int y los suma. (intentos: 0)
Nota mentor: Repetida 06/12 00:13 por tope en mejora_titiritero_apps_2 paso 3: TypeError: 'NoneType' object is not subscriptable
Pasos: Escribe tipos.py con def suma_texto(a, b) que convierte ambos a int y los suma.

### practica_midi_naturales — Práctica: nota a número MIDI (solo notas naturales)
Estado: en curso (interno: activo); pasos 0/1
Pedido: Práctica corta: partituras_piano paso 1 lleva 249 intentos con el mismo error (nota_a_midi). Paso más chico: solo notas sin # ni b.
Paso actual: Escribe midi_simple.py con def nota_a_midi(nombre). nombre es una letra C D E F G A B seguida de la octava, por ejemplo 'C4' o 'A4' (sin # ni b). Devuelve un número int, nunca un texto. Dato: C4 vale  (intentos: 0)
Nota mentor: 06/12 18:00 GROK: error repetido >3 veces hoy en partituras_piano.
Pasos: Escribe midi_simple.py con def nota_a_midi(nombre). nombre es una letra C D E F G A B seguida de la octava, por ejemplo 

### apps_contactos_calendario — Apps del teléfono: Contactos y Calendario
Estado: sin uso (interno: produccion); pasos 4/4
Pedido: FitoGF 29/11 08:38 (Para COMPOSER): Enséñale a usar las aplicaciones de contactos y calendario, propias del teléfono
Lección/meta: El teléfono ya tiene Contactos y Calendario: los leo con Termux:API y los abro con intents (am), sin reinventar apps.
Nota mentor: 2026-11-29T08:43:07-03:00 COMPOSER (profesor): 4 pasos (buscar→abrir contactos→abrir calendario→armar evento). Sin UI (grok-bot). Usa termux-contact-list + am MAIN APP_CONTACTS/APP_CALENDAR.
Pasos: Escribe contactos.py con buscar_contactos(contactos, q)->list: filtra dicts con keys name/number; q vacío → todos; match | Escribe abrir_contactos.py con cmd_abrir_contactos()->list[str]: comando am para abrir la app Contactos del teléfono (MA | Escribe abrir_calendario.py con cmd_abrir_calendario()->list[str]: igual que contactos pero category APP_CALENDAR. | Escribe evento.py con armar_evento(titulo, inicio, fin)->dict con keys titulo, inicio, fin (strings). titulo vacío → Val

### detector_vr — Detector VR: reconocer, explicar y traducir
Estado: sin uso (interno: produccion); pasos 4/4
Pedido: FitoGF 24/11 07:14-07:19: entrenamiento Detector VR: reconocer y recordar objetos (paño, aguacate, espejuelos), explicar un objeto al tocarlo o nombrarlo, traducir en vivo.
Lección/meta: Primero reconocer y recordar objetos; luego explicar el objeto tocado o nombrado; luego traducir texto de la cámara. Sin internet cuando se pueda.
Nota mentor: 2026-11-24T12:02:53-03:00 creado por grok-bot (mentoría 12 h, pedidos de FitoGF).
Pasos: Escribe memoria_objetos.py con guardar(nombre, rasgos, archivo) que agrega {nombre: rasgos} a un JSON, y reconocer(rasgo | Escribe tocar.py con objeto_en_toque(objetos, tx, ty)->nombre o None; objetos es una lista de dict con nombre,x,y,w,h. S | Escribe explicar.py con explicar_objeto(nombre, fichas)->str. fichas es un dict nombre -> {que, uso}. Devuelve «<Nombre> | Escribe traducir.py con traducir_texto(texto, glosario)->str: traduce palabra por palabra (busca en minúsculas), deja ig

### gigu_copiloto — Clonar Gigu: copiloto de viajes
Estado: sin uso (interno: produccion); pasos 4/4
Pedido: FitoGF 25/11 09:44 (Consejo): proyecto nuevo de app a estudiar y clonar: Gigu.
Lección/meta: Clonar una app es estudiar qué hace y rehacerlo a mi manera, local y sin enviar datos.
Nota mentor: 25/11 GROK: GigU (co.gigu.app) es un copiloto para choferes: califica ofertas de viaje verde/amarillo/rojo por ganancia por km/hora, calcula ganancia neta tras gastos, guarda historial y avisa por voz. La original lee la pantalla de otras apps con permiso de accesibilidad; la versión de Waix no lo h
Pasos: Escribe tarifa.py con metricas(pago, km, minutos)->dict con 'por_km'=pago/km y 'por_hora'=pago/(minutos/60), ambos redon | Escribe calificar.py con color(por_km, por_hora, meta_km, meta_hora)->str: 'verde' si los dos llegan a su meta; 'rojo' s | Escribe ganancia.py con neta(pago, km, costo_km)->float: pago menos km*costo_km (gasolina y desgaste), redondeado a 2 de | Escribe historial.py con mejor_hora(viajes)->int: viajes es una lista de dict con 'hora' (0-23) y 'por_hora'; devuelve l

### mejora_android_auto_2 — Mejora: Android Auto 2
Estado: sin uso (interno: produccion); pasos 3/3
Pedido: Segunda ronda de mejoras de «Android Auto»: programar funciones chicas (ordenar_comandos, resumir_para_manejo, acciones_seguras), cada una con su prueba automática.
Lección/meta: Al manejar: menos distracción, respuestas mínimas y comandos listos para voz.
Nota mentor: 2026-11-29T08:51:39-03:00 COMPOSER: nuevo proyecto derivado de android_auto para mejora autónoma. Sin UI (grok-bot).
2026-11-29T09:26:25-03:00 COMPOSER: pausado en serie; espera turno tras mejora_voz_garganta_2.
Pasos: ordenar_comandos(comandos)->list[str]: comandos más cortos primero, luego alfabético. | resumir_para_manejo(texto, max_palabras=8)->str: recorta a pocas palabras sin vaciar. | acciones_seguras()->list[str]: devuelve lista fija de acciones no distractivas.

### mejora_traductor_codigo_humano_2 — Mejora: Traductor código-humano 2
Estado: sin uso (interno: produccion); pasos 3/3
Pedido: Segunda ronda de mejoras de «Traductor código-humano»: programar funciones chicas (detectar_intencion, plantilla_explicacion, es_traduccion_consistente), cada una con su prueba automática.
Lección/meta: Traducir mejor es detectar intención: explicar, resumir y volver a código simple.
Nota mentor: 2026-11-29T08:51:39-03:00 COMPOSER: nuevo proyecto derivado de traductor_codigo_humano para mejora autónoma. Sin UI (grok-bot).
2026-11-29T09:26:25-03:00 COMPOSER: pausado en serie; espera turno tras mejora_voz_garganta_2.
Pasos: detectar_intencion(texto)->str entre 'explicar','resumir','codigo'. | plantilla_explicacion(nombre, pasos)->str con formato corto. | es_traduccion_consistente(a,b)->bool: False si alguno vacío.

### mejora_voz_garganta_2 — Mejora: Voz garganta 2
Estado: sin uso (interno: produccion); pasos 3/3
Pedido: Segunda ronda de mejoras de «Voz garganta»: programar funciones chicas (separar_frases, insertar_pausas, voz_lista), cada una con su prueba automática.
Lección/meta: Hablar mejor no es solo sonar: también separar frases y respiración sintética.
Nota mentor: 2026-11-29T08:51:39-03:00 COMPOSER: nuevo proyecto derivado de voz_garganta para mejora autónoma. Sin UI (grok-bot).
Pasos: separar_frases(texto)->list[str] sin vacíos. | insertar_pausas(frases)->str une con ' ... '. | voz_lista(texto)->bool True si hay al menos una frase.

### motor_rapido — Motor rápido
Estado: sin uso (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 29/10 ('Que tal hacer una mezcla de lo mejor de las 3 propuestas?'): -t 2, --cache-reuse 256 con texto fijo al principio, y modelo Q8_0 con respaldo Q4_K_M. Medir después.
Lección/meta: Más hilos no es más rápido en un teléfono: se pisan. Repetir el comienzo idéntico deja reutilizar la caché. Un formato más grande puede ser casi igual de rápido y responder mejor. Siempre medir antes y después.
Nota mentor: Pasado a práctica por GROK 25/11 (piezas del motor ya cubiertas de otra forma; no se borró nada).
Pasos: En local_llm.py cambiá '-t', '4' por '-t', '2' y agregá '-tb', '4' (hilos de lectura del prompt) en el arranque de llama | En watchdog.sh dejá TODOS los arranques de llama-server con '-t 2 -tb 4' y agregá '--cache-reuse 256'. Tiene que pasar ' | Creá prompt_fijo.py con SISTEMA (constante str con tus reglas e identidad, siempre igual) y def armar(usuario, extra='') | Cambio de modelo a Q8_0: el mentor mueve ~/gpu_prueba/q8_0.gguf a ~/waix/models/qwen0.5-q8_0.gguf. Vos, en local_llm.py, | Creá medir.py con def aprobar(gen_antes, gen_despues, ram_libre_mb) -> bool: True solo si gen_despues >= gen_antes*0.95 

### neuroevolucion — Neuroevolución: aprender por prueba y error sin internet
Estado: sin uso (interno: produccion); pasos 6/6
Pedido: FitoGF 26/11 21:24 (Consejo): integrar la neuroevolución a Waix (video de los pajaritos), probar en forma híbrida con aprender del error.
Lección/meta: Si algo falla, pruebo muchas variantes chicas, me quedo con la que mejor funcionó, la guardo en mi memoria y sigo desde ahí; no me rindo ni repito el mismo error.
Nota mentor: 26/11 GROK: fase 1 = aprender la técnica en Python puro (6 pasos). Fase 2 (después): usarla en su forma de actuar: ante un fallo, probar varias variantes y quedarse con la mejor, guardándola en memoria. No se aplica a los pesos del modelo de texto.
Pasos: Escribe red.py con decidir(pesos, entradas)->bool: multiplica pesos[i]*entradas[i] para cada entrada y súmalos; suma ade | Escribe mutar.py con mutar(pesos, escala, semilla)->list: crea rng = random.Random(semilla) y devuelve una lista NUEVA d | Escribe seleccion.py con mejores(poblacion, puntajes, k)->list: devuelve los k individuos con puntaje más alto, del mejo | Escribe evolucion.py con evolucionar(puntuar, n_pesos, tam=20, gens=30, semilla=1)->(mejor, historial). Población inicia | Escribe memoria_evo.py con guardar_mejor(ruta, tarea, pesos, puntaje) y cargar_mejor(ruta, tarea). Guarda en un JSON {ta | Escribe pajaro.py con pasar(pesos, huecos)->int: juego del pajarito. Para cada altura de hueco h (de 0 a 1) el pájaro de

### titiritero_gpu_shaders — Titiritero GPU: shaders propios (float32)
Estado: sin uso (interno: produccion); pasos 4/4
Pedido: FitoGF 29/11 09:07 (sin Para=ambos): Entonces WAIX va a tener que crear sus propios controladores como buen titiritero
Lección/meta: No puedo cambiar el driver del sistema sin root; sí puedo escribir mis propios programas de GPU en float32, como un titiritero.
Nota mentor: 2026-11-29T09:14:39-03:00 COMPOSER: proyecto de aprendizaje (no root). Alineado con respuesta grok 09:09. Sin UI.
Pasos: Escribe gpu_modo.py con elegir_precision(soporta_16bit:bool)->str: 'float16' si True, si no 'float32'. | Escribe shader_plan.py con plan_compute(n_elementos, precision)->dict con keys n, precision, trabajo='compute'. n<=0 → V | Escribe kernel_fake.py con sumar_vectores(a,b)->list[float]: suma elemento a elemento; largos distintos → ValueError. | Escribe titiritero_gpu.py con puede_acelerar(precision, tiene_vulkan)->bool: True solo si tiene_vulkan y precision=='flo

### ahorro_bateria — Ahorro de batería
Estado: archivado (interno: archivado); pasos 6/6
Pedido: Urgente: botón para ahorrar batería en el menú; al activarlo detenés todos tus entrenamientos y bajás el consumo al máximo
Nota mentor: 04/11: marcado completado por el mentor con OK del usuario (todos los pasos ok). Sus archivos NO se instalaron en producción; la integración sigue en el proyecto integrar_ahorro.
[2026-11-21T00:01:43-03:00] En cola de auto-implementación (mentor). Usar .ultimo_aprobado → destino.
[2026-11-21T10:37:5
Pasos: Escribí ahorro.py con activar(ruta_flag, apagar_modelo, reposo_off): guarda en ruta_flag un JSON {"on": true, "t": <hora | Agregá a ahorro.py (mantené activar) desactivar(ruta_flag, reposo_on) que guarda {"on": false} y llama reposo_on(), y ac | En index.html (COPIA de trabajo) agregá al menú (topDropdownContent) un botón '🔋 Ahorro' que haga fetch('/api/ahorro', P | En watchdog.sh (COPIA) hacé que, si existe ~/.waix/ahorro.json con "on": true, NO lance reposo.py y revise el cuerpo cad | En telegram.py (COPIA) hacé que, con el modo ahorro activo, el bucle espere más entre consultas (por ejemplo time.sleep( | Propuesta de endpoint (NO tocás la API): endpoint_ahorro.py con manejar(on, ruta_flag, apagar_modelo, reposo_off, reposo

### aprender_de_verdad — Aprender de verdad
Estado: archivado (interno: archivado); pasos 4/4
Pedido: Pedido del usuario 30/10: que Waix aprenda de sus errores de verdad. Antes de probar, compara su código con el intento anterior. Si repite el error, cambia de enfoque. Al tercer fallo con el mismo error, pide ayuda. Usa solo las lecciones relacionadas con el error y no pierde lo que ya aprobó.
Lección/meta: Repetir el mismo intento no es aprender. Si el error se repite, cambio de enfoque. Al tercer fallo igual, pido ayuda.
Pasos: Crea aprender.py con def firma_error(traza) -> str. Toma la última línea con un tipo de error (por ejemplo «IndentationE | En aprender.py agrega def es_repetido(codigo_nuevo, codigo_previo, firma_nueva, firmas_previas, umbral=0.9) -> bool. Dev | En aprender.py agrega def lecciones_relevantes(firma, lecciones) -> list. Saca las palabras clave de la firma (en minúsc | En aprender.py agrega def decidir(historial) -> str, donde historial es una lista de dicts {'codigo','firma'} y el últim

### aprender_del_error — Aprender del error
Estado: archivado (interno: archivado); pasos 4/4
Pedido: Pedido del usuario 29/10 ('Armale el desafío a Waix con pistas'): si Waix repite los mismos errores igual, no está aprendiendo. Que el 400 pase por internet+lección+colmena, que mida el pedido, que use la colmena para entender la causa y que anote cuando se salta la nube.
Lección/meta: Por qué pasaba: el error 400 cortaba el ciclo con break antes de buscar, escribir la lección y consultar a la colmena; y el cupo de nube se gastaba en reintentos a ciegas sin dejar rastro. Un error que no se estudia se repite. Regla: si el mismo error sale igual 3 veces, antes de reintentar escribí 
Nota mentor: 
[2026-11-21T00:01:43-03:00] En cola de auto-implementación (mentor). Usar .ultimo_aprobado → destino.
[2026-11-21T10:37:50-03:00] cursor-waix-1: FitoGF 10:32 — ya revisada; estado→archivado (salir de En revisión).
Pasos: Creá aprender.py con def tras_fallo_local(ex, error_de, buscar_error, leccion_verificada) -> dict. Arma det = ('local tr | En aprender.py agregá def tokens(s) -> int (estimado: len(s)//4) y def ajustar_pedido(usuario, lecciones, err, max_tok=1 | En aprender.py agregá def firma(err) -> str (normaliza: quita nombres de archivo entre comillas y números, minúsculas, s | En aprender.py agregá def nube_o_anota(msgs, disponible, chat, log_path, proyecto, paso): si disponible() es True devuel

### aprender_seccion — Aprender del error (sección)
Estado: archivado (interno: archivado); pasos 4/4
Pedido: Pedido del usuario 02/11 ('Aprender del error debe ser una sección de aprender de verdad'): sumar ajustar_pedido, puede_preguntar_causa (cupo propio de 5/día), nube_o_anota y tras_fallo_local a la copia de bin/aprender.py sin romper lo que ya hay.
Nota mentor: [2026-11-18T09:02-03:00 cursor-waix-1] archivado por redundancia (OK FitoGF «Si, reducir redundancia»). Misma línea que aprender_de_verdad / aprender_del_error (ya archivado); sección hecha. Bak: proyectos_redundancia_202611180902/aprender_seccion.json
Pasos: In aprender.py add tokens(s)->int (len(s)//4) and ajustar_pedido(usuario, lecciones, err, max_tok=1800)->str: if usuario | In aprender.py add firma(err) (drop quoted names and digits, lowercase, single spaces), puede_preguntar_causa(estado, fi | In aprender.py add nube_o_anota(msgs, disponible, chat, log_path, proyecto, paso): if disponible() return chat(msgs); el | Reply ONLY with one new function, def tras_fallo_local(ex, error_de, buscar_error, leccion_verificada) -> dict, in one p

### audiolibro_cronica_fantasia — Audiolibro: crónica de fantasía (voz local)
Estado: archivado (interno: archivado); pasos 0/5
Pedido: FitoGF 22/11 17:24: Proyecto artístico — Audiolibro World of Warcraft (Lore). Sin copiar texto oficial de Blizzard: Waix escribe crónica propia estilo fantasía y la narra en voz local (espeak-ng).
Paso actual: Escribe plan.md con al menos 4 capítulos de una crónica de fantasía ORIGINAL (título + 1 frase por capítulo). Prohibido copiar lore, nombres o tramas de World of Warcraft u otras franquicias. (intentos: 0)
Nota mentor: 2026-11-22T17:26:41-03:00 cursor-waix-1: creado tras pedido artístico. Copyright: no incluir lore/nombres/tramas oficiales de WoW; texto original o aportado por FitoGF.
2026-11-22T17:27:06-03:00 checks ajustados a tipos válidos (regex/py_func).
2026-11-22T18:01:50-03:00 archivado: duplicado; vivo=au
Pasos: Escribe plan.md con al menos 4 capítulos de una crónica de fantasía ORIGINAL (título + 1 frase por capítulo). Prohibido  | Crea capitulo1.md con 120–200 palabras de prosa original según el capítulo 1 de plan.md (solo texto, sin markdown de cód | Escribe narrar.py con narrar(texto_path, wav_path): lee el .md/.txt y genera WAV con espeak-ng -v es-419 -s 140 -w wav_p | Escribe hacer_audiolibro.py con main(): lee plan.md, toma capitulo1.md, llama narrar.narrar y guarda audio/cap1.wav; imp | Escribe indice.md listando el título del audiolibro, el capítulo 1 y la ruta audio/cap1.wav.

### chat_local_primero — Chat local primero
Estado: archivado (interno: archivado); pasos 3/3
Pedido: Pedido del usuario 28/10: 'Sí, armale el desafío de local primero en el chat': en el chat primero el modelo local, la nube solo de respaldo; wants_search sin coincidencias parciales; y registrar qué modelo contestó
Pasos: En la COPIA de waix-api.py, en def agent(text), en la parte de charla normal (el comentario '# normal / search-augmented | En la COPIA de waix-api.py corregí def wants_search(text) para que cada clave cuente solo como palabra completa o como c | En la COPIA de waix-api.py, en agent(), cuando contesta la charla normal: si respondió local agregá 'modelo local' a not

### cola_auto_impl_recomendadas — Cola: auto-implementar recomendadas del mentor
Estado: archivado (interno: archivado); pasos 8/8
Pedido: OK FitoGF 20/11 23:56: las recomendadas como proyectos para auto implementar
Nota mentor: 2026-11-21T00:01:43-03:00 cursor-waix-1: índice de cola. Integrar cada slug con .ultimo_aprobado → destino (herramienta auto_implementar).
Pasos: Auto-implementar proyecto `boton_reset`: con los archivos `.ultimo_aprobado` de ~/waix/work/proyecto_boton_reset/, aplic | Auto-implementar proyecto `integrar_ahorro`: con los archivos `.ultimo_aprobado` de ~/waix/work/proyecto_integrar_ahorro | Auto-implementar proyecto `local_first`: con los archivos `.ultimo_aprobado` de ~/waix/work/proyecto_local_first/, aplic | Auto-implementar proyecto `pensar_hormiga`: con los archivos `.ultimo_aprobado` de ~/waix/work/proyecto_pensar_hormiga/, | Auto-implementar proyecto `progreso_backstage`: con los archivos `.ultimo_aprobado` de ~/waix/work/proyecto_progreso_bac | Auto-implementar proyecto `usar_diccionario`: con los archivos `.ultimo_aprobado` de ~/waix/work/proyecto_usar_diccionar | Auto-implementar proyecto `ahorro_bateria`: con los archivos `.ultimo_aprobado` de ~/waix/work/proyecto_ahorro_bateria/, | Auto-implementar proyecto `aprender_del_error`: con los archivos `.ultimo_aprobado` de ~/waix/work/proyecto_aprender_del

### contador_lineas_prueba_mentor_devuelva — contador_lineas_prueba_mentor_devuelva
Estado: archivado (interno: archivado); pasos 0/2
Pedido: Pedido del usuario 10/11 00:19: Implementa un contador de lineas de prueba mentor que devuelva 0 si el archivo no existe
Paso actual: Crea seguro.py con leer(ruta): devuelve el texto del archivo, o 'NO_EXISTE' si no existe. Nunca lances excepción. (intentos: 0)
Nota mentor: Prueba del mentor (ruta implementa→investigar.disenar) 10/11; archivado, no borrar.
Pasos: Crea seguro.py con leer(ruta): devuelve el texto del archivo, o 'NO_EXISTE' si no existe. Nunca lances excepción. | Agrega a seguro.py contar_lineas(ruta): número de líneas, 0 si el archivo no existe.

### contador_vocales_prueba_del_mentor — 
Estado: archivado (interno: archivado); pasos 0/3
Pedido: Pedido del usuario 10/11 00:00: Implementa un contador de vocales de prueba del mentor
Paso actual: Escribe plan.md: parte el pedido en al menos 3 pasos chicos y concretos (lista con '-'), cada uno verificable. (intentos: 0)
Nota mentor: 10/11 00:00: proyecto de PRUEBA del mentor (ruta implementa→proyecto). Cancelado: no trabajar.
Pasos: Escribe plan.md: parte el pedido en al menos 3 pasos chicos y concretos (lista con '-'), cada uno verificable. | Escribe solucion.py con el núcleo del primer paso de tu plan (que compile y tenga una función). | Escribe prueba.py que importe solucion y verifique con assert lo que hace, imprimiendo OK.

### practica_etimologia — Práctica: contar de dónde viene una palabra
Estado: archivado (interno: archivado); pasos 0/1
Pedido: Aprender a consultar la etimología (el origen) de una palabra en el diccionario.
Paso actual: Escribe origen.py con origen(pregunta) que, ante «de dónde viene la palabra X» o «etimología de X», consulte el diccionario etimológico y devuelva el origen de la palabra (la línea de etimología). Use (intentos: 22)
Nota mentor: 2026-11-17T09:05-03:00 grok-bot: práctica para usar el diccionario etimológico (pedido de FitoGF).
[2026-11-18T09:02-03:00 cursor-waix-1] archivado por redundancia (OK FitoGF «Si, reducir redundancia»). Cubierto por practica_consultar_diccionario + practica_preguntas_de_origen. Bak: proyectos_redund
Pasos: Escribe origen.py con origen(pregunta) que, ante «de dónde viene la palabra X» o «etimología de X», consulte el dicciona

### practica_extraer_audio — Práctica: extraer el audio de un video
Estado: archivado (interno: archivado); pasos 0/1
Pedido: Aprender a sacar solo el sonido de un video con ffmpeg (mp3, wav o m4a).
Lección/meta: Si convierto, saco audio o edito una imagen, el resultado va a un archivo nuevo: nunca borro ni piso el original.
Paso actual: Escribe extraer_audio.py con extraer(video, salida) que use ffmpeg (con subprocess) para guardar solo el audio del video en el formato que indique la extensión de salida (.mp3, .wav o .m4a). Sin image (intentos: 3)
Nota mentor: 2026-11-17T09:35-03:00 grok-bot: práctica nueva (pedido de FitoGF, Consejo 17/11 09:26).
[2026-11-18T09:02-03:00 cursor-waix-1] archivado por redundancia (OK FitoGF «Si, reducir redundancia»). Subconjunto de practica_convertir_video_audio (ambos ffmpeg). Bak: proyectos_redundancia_202611180902/pract
Pasos: Escribe extraer_audio.py con extraer(video, salida) que use ffmpeg (con subprocess) para guardar solo el audio del video

### practica_forma_raiz — Práctica: reconocer la raíz o la forma de una palabra
Estado: archivado (interno: archivado); pasos 0/1
Pedido: Aprender que un plural o una forma (como colmenas) se busca por su palabra de origen en el diccionario.
Paso actual: Escribe raiz.py con explicar(pregunta). Si preguntan por un plural (por ejemplo «qué son las colmenas» o «qué son las abejas»), consulte el diccionario etimológico y diga que es una forma de la palabr (intentos: 6)
Nota mentor: 2026-11-17T09:05-03:00 grok-bot: práctica para usar el diccionario etimológico (pedido de FitoGF).
[2026-11-18T09:02-03:00 cursor-waix-1] archivado por redundancia (OK FitoGF «Si, reducir redundancia»). Matiz de raíz/plural cubierto por el cluster diccionario; ya estaba en saltar. Bak: proyectos_red
Pasos: Escribe raiz.py con explicar(pregunta). Si preguntan por un plural (por ejemplo «qué son las colmenas» o «qué son las ab

### practica_significado_primero — Práctica: primero el significado de la vida real
Estado: archivado (interno: archivado); pasos 0/1
Pedido: Aprender a responder primero el significado común y después el de Waix (colmena, hormiga, mentor).
Paso actual: Escribe orden.py con responder(pregunta). Para palabras que también se usan en el mundo de Waix (por ejemplo colmena, hormiga o mentor), la respuesta debe decir primero el significado de la vida real  (intentos: 6)
Nota mentor: 2026-11-17T09:05-03:00 grok-bot: práctica para usar el diccionario etimológico (pedido de FitoGF).
[2026-11-18T09:02-03:00 cursor-waix-1] archivado por redundancia (OK FitoGF «Si, reducir redundancia»). Solapa con practica_sin_mundo_inventado (vida real primero). Bak: proyectos_redundancia_202611180
Pasos: Escribe orden.py con responder(pregunta). Para palabras que también se usan en el mundo de Waix (por ejemplo colmena, ho

### proyectos_propuestos_chat_local_primero — proyectos_propuestos_chat_local_primero
Estado: archivado (interno: archivado); pasos 0/2
Pedido: Pedido del usuario 14/11 13:29: Implementa ya los 4 proyectos propuestos: chat_local_primero, reserva_cupo_urgencias, prioridad_pendientes y backstage_completo. El dueño dio OK. Si .ultimo_aprobado está viejo frente al live, no pises waix-api.py; avisa.
Paso actual: Crea proyectos_propuestos_chat_local_primero.py con run(texto): recibe la petición en texto, devuelve un dict {'ok': True, 'eco': texto.strip()[:120]}. Nunca lances excepción ni uses red. (intentos: 0)
Pasos: Crea proyectos_propuestos_chat_local_primero.py con run(texto): recibe la petición en texto, devuelve un dict {'ok': Tru | Agrega a proyectos_propuestos_chat_local_primero.py una prueba de borde: run('') devuelve {'ok': False, 'eco': ''}.

### razonamiento_claro — Razonamiento claro: claves sin vacíos, error sintético y resumen real
Estado: archivado (interno: archivado); pasos 3/3
Pedido: Pedido del usuario 04/11 (t648u): optimizar el razonamiento de Waix; desafíos 3 y 4 del diagnóstico.
Nota mentor: 09/11 23:5x: cerrado por el mentor: todos los pasos pasaron su checker y no tiene archivos que integrar (antes quedaba en «propuesto» y se mostraba como pendiente).
[2026-11-18T09:02-03:00 cursor-waix-1] archivado por redundancia (OK FitoGF «Si, reducir redundancia»). Solapa con razonamiento (ambos 
Pasos: Create propuesta_claves.py with claves(err, n=2): same as claves() in ~/waix/bin/hormiga.py (Error/Exception names, then | Create propuesta_busqueda.py with texto_busqueda(err, det, esperado, sintetico): if err.strip() is not empty return err. | Create propuesta_resultado.py with cerrar(d, t0, fuentes) -> dict: return a COPY of d (do not change d) with 's' = secon

### usar_implementar — Usar implementar yo mismo
Estado: archivado (interno: archivado); pasos 3/3
Pedido: Pedido del usuario 02/11 14:27: al terminar un proyecto aprobado, Waix busca ~/.waix/ok_implementar_<slug> y si existe invoca bin/implementar.py él mismo; sin permiso solo deja propuesta.
Pasos: Create integra.py with permiso(slug, ok_dir) -> bool: True only if the file ok_dir/ok_implementar_<slug> exists. Never c | Add al_terminar(proyecto, proyecto_dir, ok_dir, impl): if proyecto['estado']=='propuesto' and proyecto.get('destino') is | Add registrar(log_path, slug, resultado): append one JSON line {'evento':'implementar','slug','resultado','t'} to log_pa

### adaptarse_solo — Adaptarse solo
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 03/11 (t602u): que Waix sea flexible y se adapte solo a lo que tenga (poca memoria, sin internet, errores nuevos) y siga funcionando, sin copiarse a otros equipos ni esconderse.
Pasos: Create adaptar.py with mem_mb(texto) -> int: from the text of /proc/meminfo return MemAvailable in MB (kB // 1024); 0 if | In adaptar.py add hay_red(host='1.1.1.1', puerto=53, timeout=2) -> bool: True if socket.create_connection((host, puerto) | In adaptar.py add modo(ram_mb, red) -> str: 'minimo' if ram_mb < 500, else 'local' if not red, else 'normal'. Keep earli | In adaptar.py add reintentar(f, veces=3) -> value or None: call f(); if it raises, try again up to veces times in total; | In adaptar.py add plan(ram_mb, red, fallos) -> dict with 'modo': modo(ram_mb, red), 'ctx': 1024 if ram_mb < 800 else 204

### android_auto — Android Auto: Waix útil al manejar
Estado: hecho (interno: produccion); pasos 2/2
Pedido: FitoGF 24/11 07:14: proyecto Android Auto, empezando por lo básico, respuestas cortas y por voz.
Lección/meta: Al manejar: respuestas cortas, por voz y nada que distraiga. Primero entender Android Auto; mostrar Waix en la pantalla del auto es un paso grande que necesita OK de FitoGF.
Nota mentor: 2026-11-24T12:02:53-03:00 creado por grok-bot (mentoría 12 h, pedidos de FitoGF).
Pasos: Escribe modo_auto.py con respuesta_corta(texto, max_palabras=15)->str: se queda con la primera oración (hasta el primer  | Escribe seguro_auto.py con es_seguro_en_auto(accion)->bool: True para musica, llamar, navegar, responder_voz; False para

### apple_basico — Apple: zsh/bash compatible con macOS y Swift básico (revisión local; prueba en Actions)
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).
Nota mentor: 
2026-11-17T21:35-03:00 cursor-waix-1: hola_mac.zsh OK; check local
Pasos: Create portable.sh: POSIX shell compatible with macOS (no GNU-only flags like sed -i without suffix, no readlink -f): pr | Create hola.swift (Swift): print("hola Apple"). No imports needed. Windows/macOS no existen en el Pixel: aquí solo se re | Create hola_mac.zsh (zsh): print -r -- 'hola Apple'. Then it runs with zsh and swift on macOS in GitHub Actions.

### aprender_de_errores — Aprender de mis errores (no repetir, anotar pistas y nube)
Estado: hecho (interno: produccion); pasos 5/5
Pedido: FitoGF 07/12 12:40-12:52: revisar si Waix aprende de sus errores, no repite y consulta antes de gastar internet; «Haz todo ahora».
Lección/meta: Si el mismo error sale 3 veces seguidas, cambio de enfoque; anoto si cada pista me sirvió y por qué uso la nube.
Nota mentor: 2026-12-07T12:58-03:00 GROK: piezas chicas en una copia aparte; cuando las 5 pasen, el siguiente desafío es usarlas en su propio ciclo de práctica (con respaldo y prueba fija).
Pasos: contar_repetidos(errores:list)->dict: cuántas veces aparece cada texto de error. ['a','b','a'] -> {'a':2,'b':1}. Lista v | debe_cambiar(errores:list, n=3)->bool: True si los últimos n errores son el mismo texto. Mantén contar_repetidos. | anotar_pista(ruta, pista, sirvio:bool): agrega al final del archivo una línea JSON {'pista': pista, 'sirvio': sirvio}. N | tasa_sirvio(ruta)->float: de las líneas JSON del archivo, fracción con 'sirvio' True, redondeada a 2 decimales; 0.0 si e | anotar_nube(ruta, motivo:str, proveedor:str): agrega una línea JSON con 'motivo', 'proveedor' y 't' (hora time.time()). 

### archivos_seguros — Archivos inexistentes y /proc sin fallar
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).
Nota mentor: 04/11: marcado completado por el mentor con OK del usuario (todos los pasos ok).
Pasos: Create seguro.py with leer(ruta): returns the file text, or 'NO_EXISTE' if the file does not exist (like f.txt). Never r | Add to seguro.py contar_lineas(ruta): number of lines, 0 if the file does not exist. | Add to seguro.py mem_libre_mb(texto): from the TEXT of /proc/meminfo (passed as argument, do not run it as a command) re

### audiolibro_wow_lore — Audiolibro: World of Warcraft (Lore)
Estado: hecho (interno: produccion); pasos 5/5
Pedido: FitoGF 22/11/2026 17:24 (Consejo): Proyecto artístico para Waix: Audiolibro: World of warcraft (Lore)
Nota mentor: 2026-11-22 GROK: creado por pedido de FitoGF. Narración propia (no copiar textos con derechos), audio offline con espeak-ng; uso personal, no publicar.
Pasos: Escribe plan.md: el guion del audiolibro sobre la historia de World of Warcraft, con al menos 6 capítulos en orden (una  | Escribe capitulo_01.md: narración del capítulo 1 (los Titanes, los Dioses Antiguos y el nacimiento de Azeroth), con títu | Escribe capitulo_02.md: narración del capítulo 2 (la Guerra de los Ancestros: los elfos de la noche, el Pozo de la Etern | Escribe narrar.py con una función limpiar(md) que quite las marcas de markdown (los '#' del inicio de línea y los '*') y | Completa narrar.py: además de limpiar(md), si se ejecuta como 'python narrar.py entrada.md salida.wav' lee el capítulo, 

### auto_implementar — Implementar solo lo aprobado
Estado: hecho (interno: produccion); pasos 8/8
Pedido: Pedido del usuario 31/10: aprender a implementar por mi cuenta los proyectos aprobados, siempre con respaldo, verificación, vuelta atrás si falla y permiso previo del usuario. | Reabierto 02/11 (OK del usuario): corregir respaldos con fecha que nunca se borran y vuelta atrás ante cualquier error.
Pasos: En implementar.py, escribir plan(proyecto_dir, destinos): buscar en proyecto_dir los archivos que terminan en '.ultimo_a | Agregar a implementar.py respaldar(destinos, sello=None): para cada destino que exista, copiarlo a destino + '.bak-' + s | Agregar a implementar.py aplicar(plan, verificar, sello=None): respaldar los destinos, copiar cada origen a su destino ( | Agregar a implementar.py compila(destinos): devolver True si todos los archivos .py de la lista compilan con py_compile  | Agregar a implementar.py implementar(slug, proyecto_dir, destinos, ok_dir, verificar=None): nunca aplicar sin permiso. S | Change respaldar(destino, sello='impl') so the backup is NEVER a plain '.bak' (that overwrote older backups). Name it de | Add def revertir(respaldos): respaldos is a list of (destino, bak). For each pair (last first): if bak is not None, copy | Rewrite aplicar(plan_list, verificar, sello) using respaldar(destino, sello) and revertir. Inside one try: for each (ori

### auto_obd — Titiritero: app propia del auto (OBD)
Estado: hecho (interno: produccion); pasos 4/4
Pedido: FitoGF 24/11 08:37-08:54: clonar y modificar apps; primera app YMOBD; la app propia de diagnóstico del auto es la primera práctica de Titiritero (español, sin envío de datos).
Lección/meta: Primera práctica de Titiritero: hablar con el adaptador del auto. Solo lectura, nunca órdenes al motor. Se prueba con un simulador, sin auto.
Nota mentor: 24/11 12 h grok-bot: YMOBD 306 analizada en el box: es una app uni-app (lógica en JS dentro de assets/apps/__UNI__1ECA91C/www). Ya trae español en su selector de idioma. Envíos de datos hallados: estadística de DCloud (tongji), registro a Aliyun (ymobd-log ... /track), Firebase y nube uniCloud (bspa
Pasos: Escribe obd.py con pid_rpm(resp), pid_velocidad(resp), pid_temp(resp) que leen respuestas tipo «41 0C 1A F8». rpm=(A*256 | Escribe dtc.py con decodificar_dtc(dos_bytes)->str: recibe «01 33» y devuelve «P0133». Letra por los 2 bits altos (P,C,B | Escribe seguro.py con comando_seguro(cmd)->bool: True solo para modos 01, 03 y 09 (ej. 010C, 03, 0902) y para ATZ, ATE0, | Escribe simulador.py con responder(cmd)->str que imita un adaptador ELM327 sin auto: 010C -> «41 0C 1A F8», 010D -> «41 

### avatar_2 — Avatar 2: el avatar usa anatomía y física
Estado: hecho (interno: produccion); pasos 4/4
Pedido: FitoGF 24/11 07:58-08:09: proyecto Avatar 2 (8 tareas: mirarlo, saludo real, caras, pensando/dormido, boca real, aspecto, no perderse, ahorrar batería) aplicando la biblioteca de anatomía y física.
Lección/meta: Cada paso del avatar consulta la biblioteca (anatomía o física) antes de escribir código; un cambio por vez, probado.
Nota mentor: 2026-11-24T12:02:53-03:00 creado por grok-bot (mentoría 12 h, pedidos de FitoGF).
Pasos: Escribe limites.py con pegar_borde(x,y,w,h,W,H)->(x,y): y queda entre 0 y H-h; x va a 0 si el centro (x+w/2) es menor qu | Escribe mirar.py con direccion_ojos(cx,cy,tx,ty,max_d=4)->(dx,dy): vector desde el ojo (cx,cy) hacia el toque (tx,ty), d | Escribe saludo.py con angulos_saludo(t)->dict con claves hombro, codo, muneca (grados) para t de 0 a 1. Respeta la anato | Escribe caras.py con cara_para(texto)->str: devuelve feliz, triste, sorprendido, pensando o neutral según palabras del t

### avatar_3d — Avatar 3D de Waix: se mueve, parpadea y habla con la voz local (offline)
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Pedido del usuario 09/11 (aprobado): un muñeco 3D dentro de la app de Waix que se mueva, parpadee y mueva la boca sincronizado con el audio de la voz local, todo sin internet. Depende de la voz de generador_medios.
Pasos: Crea index.html: <meta name=viewport>, fondo oscuro, un <canvas id="avatar"> que ocupe la pantalla, y los <script src> e | Crea avatar.js con crearAvatar(): THREE.Scene, PerspectiveCamera, WebGLRenderer({canvas: document.getElementById('avatar | Crea animacion.js con funciones puras y una de aplicación: aperturaOjo(t) devuelve 1, salvo durante el parpadeo: si (t % | Crea boca.js: volumenRMS(muestras) = raíz del promedio de los cuadrados; aperturaBoca(vol): 0 si vol < 0.02, si no Math. | Crea hablar.js con async function hablar(texto, av): hace fetch('/api/voz', {method: 'POST', headers: {'Content-Type': ' | Edita la COPIA index_app.html (no la de producción): agrega un <iframe id="avatarWaix" src="/work/avatar_3d/index.html">

### backstage_completo — Backstage completo
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Que el Backstage muestre también lo que hago en segundo plano: sesiones de entrenamiento, ejercicios ok/fallo, proyectos, maestría, watchdog y avisos
Pasos: Escribí eventos_bg.py con evento(tipo, texto, ruta='~/.waix/eventos_bg.jsonl'): agrega UNA línea JSON {"t": <time.time() | Escribí sesion_eventos.py con registrar_sesion(ejercicios, ev): ejercicios es una lista de dicts {tarea, ok}; llama ev(' | Escribí mezclar.py con mezclar(api_evs, bg_evs, desde=0): api_evs y bg_evs son listas de dicts con 't'; devuelve una sol | En la COPIA de waix-api.py, en la ruta GET /api/events, mezclá ev_since(...) con los eventos de ~/.waix/eventos_bg.jsonl | Opcional: en la COPIA de index.html, en el render de Backstage, dale un color o ícono distinto a los eventos de fondo se

### bases_3d — Bases 3D por etapas (antes del avatar 3D)
Estado: hecho (interno: produccion); pasos 7/7
Pedido: Pedido del usuario 11/11 07:09: avatar_3d es para más adelante; primero aprender a dibujar en 3D, proyección de luz y sombra en objetos, texturizar, anatomía, física de partículas y fluidos, gravedad y animación. Una etapa por paso, en orden, con manual y corrector offline (numpy/Pillow, RAM ≤ 200 M
Pasos: [Etapa 1] Escribe b1_cubo.py: define TU función proyectar(p, f=100, cx=80, cy=80) que convierte puntos N×3 en N×2 con u  | [Etapa 2] Escribe b2_luz.py: con un rayo por píxel (b3d.rayos(160, 160, 100, (80, 80))) dibuja una esfera de centro (0,  | [Etapa 3] Escribe b3_textura.py: la misma esfera (centro (0, 0, 4), r = 1) SIN piso y con fondo 255. Define TU función u | [Etapa 4] Escribe b4_esqueleto.py: arma un esqueleto humano de frente con el canon de 8 cabezas. Guarda b4_esqueleto.jso | [Etapa 5] Escribe b5_fisica.py con dos funciones: paso_particulas(pos, vel, dt, arrastre) que PRIMERO frena vel = vel*(1 | [Etapa 6] Escribe b6_gravedad.py con: caida(y0, v0, g, dt, t_max, e) que simula hasta t_max con v -= g*dt; y += v*dt; t  | [Etapa 7] Escribe b7_animacion.py con: interpolar(claves, t) lineal entre claves [(t, valor)] (antes de la primera vale 

### bash_exacto — Bash exacto: separadores y mayúsculas
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).
Nota mentor: 04/11: marcado completado por el mentor con OK del usuario (todos los pasos ok).
Pasos: Create unir.sh: prints its arguments joined by ', ' (comma+space), nothing else. Example: bash unir.sh luna tren -> luna | Add to unir.sh: if the first argument is -M, print the rest in UPPERCASE joined by ', '.

### bioguilds — BioGuilds: juego HTML5 (Hogar, mapa, combate, captura)
Estado: hecho (interno: produccion); pasos 14/14
Pedido: Pedido del usuario 04/11-05/11: un juego gráfico que mezcla Pokémon, Los Sims y World of Warcraft (BioGuilds), en HTML5/canvas para el navegador del teléfono, sin instalar nada.
Nota mentor: 
2026-11-17T21:35-03:00 cursor-waix-1: partí bioguilds9 en carga+API; arreglé game.js.
2026-11-17T21:40-03:00 cursor-waix-1: bioguilds10 OK (var equipo para vm).
Pasos: Crea index.html: <meta name=viewport>, un <canvas id="juego"> que ocupe la pantalla y los <script src> en este orden: ho | Crea game.js: obtiene el canvas #juego y ctx = getContext('2d'); ajusta tamaño a la ventana; variable global escena ('ho | Crea hogar.js: objeto companero {nombre, hambre, energia, afecto} (0-100); funciones alimentar(), descansar(), jugar() q | Crea guardar.js: guardarPartida() guarda {companero, jugador, equipo} con localStorage.setItem('bioguilds', JSON.stringi | Crea mapa.js: const TILE (p. ej. 32); mapa = array de filas con 0 suelo, 1 muro, 2 hierba; jugador {x,y}; dibujarMapa(ct | Crea encuentro.js: lista SALVAJES con 3 criaturas {nombre, vida, ataque}; revisarEncuentro() se llama tras moverse: si e | Crea combate.js: dibujarCombate(ctx) muestra companero y salvaje con su vida y botones Atacar/Capturar/Huir; atacar(): t | Crea captura.js: array equipo; intentarCaptura(): probabilidad mayor cuanto menos vida le queda al salvaje (p. ej. 1 - v | Crea test_juego.js con stubs DOM/canvas/localStorage/requestAnimationFrame y cargue con vm hogar.js,guardar.js,mapa.js,e | Nivel 2. Crea test_juego.js que, en Node: (1) arme stubs mínimos de DOM/canvas/localStorage/requestAnimationFrame; (2) c

### bloques_primero — Bloques primero: armar el código con bloques antes de escribir a mano
Estado: hecho (interno: produccion); pasos 5/5
Pedido: FitoGF 26/11 (Consejo): que «Programar con bloques» sea mi forma predeterminada de programar y que aprenda a construir mis bloques antes de programar.
Lección/meta: Antes de programar miro mi caja de bloques: armo el plano con piezas probadas, escribo a mano solo lo que falta y, si una pieza falta, la creo con su prueba y la guardo en la caja.
Nota mentor: 27/11 GROK: 5 pasos sin internet. La caja (16 bloques Python/Bash) está en ~/waix/bin/caja_bloques.json; la práctica diaria practica_bloques.py la hace crecer. El paso 4 guarda el bloque palabra_mas_larga en la caja real.
Pasos: Escribe plano.json: el plano (lista JSON de bloques de la caja, en Python) de un programa que lee datos.txt y muestra cu | Escribe armar.py: agrega ~/waix/bin a sys.path, importa bloques, lee plano.json y guarda en programa.py el código que de | Escribe programa_final.py: copia el código de programa.py (armado con bloques) y agrega A MANO solo lo que falta: despué | Escribe bloque_nuevo.json: convierte lo que hiciste a mano en un bloque nuevo para la caja. Campos: nombre "palabra_mas_ | Escribe plano_final.json: el programa completo armado SOLO con bloques (sin a_mano): lee datos.txt, muestra el total de 

### boton_reset — Botón de reinicio
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Un botón de reset de Waix, para que el usuario lo apriete si me ve trabado
Nota mentor: Conectado a mano por GROK 25/11 11:27 (botón en Backstage, /api/reset, /reset en Telegram).
Pasos: Escribí traba.py con trabado(historial, ahora, n, llama_activa): historial es una lista de (t, step) con la hora y el va | Escribí reset.py con reset_estado(estado): estado es un dict con 'STEP' (lista de 1 string), 'COLMENA_JOBS' (lista de 1  | Escribí reset_http.py: un servidor mínimo con http.server. Definí ESTADO (dict como el del paso 2) y una clase Handler c | En la COPIA de waix-api.py, dentro de do_POST, agregá la ruta /api/reset: vacía STEP, pone COLMENA_JOBS en 0 (con _CL) y | En la COPIA de index.html agregá en el panel Backstage (div id=backstage, junto a las pestañas) un botón '🔄 Reiniciar Wa | Opcional: en la COPIA de telegram.py hacé que /reset (solo si uid == c['chat_id'], el dueño) haga POST a http://127.0.0.

### cola_cerca_terminar — Cola: primero los cerca de terminar
Estado: hecho (interno: produccion); pasos 4/4
Pedido: FitoGF 29/11 07:49 (Para COMPOSER): Quiero que Waix haga esto (Habilidad): Ordenar la cola de proyectos solo: primero los que están cerca de terminar.
Lección/meta: Para no dejar proyectos a medio cerrar: mido cuánto falta (ok/total) y atiendo primero lo que ya está casi listo.
Nota mentor: 2026-11-29T07:52:12-03:00 COMPOSER (profesor): 4 pasos chicos (avance→cerca→ordenar→elegir). Sin tocar UI (grok-bot). Integrar a elegibles() cuando Waix lo tenga OK.
2026-11-29T08:11:45-03:00 COMPOSER: arreglé check paso2 (2/3≠cerca; ahora 3/4).
2026-11-29T08:21:39-03:00 COMPOSER: integrado en elegi
Pasos: Escribe avance.py con fraccion(pasos)->float: pasos es una lista de dicts con clave 'estado'. Devolvé (cantidad con esta | Escribe cerca.py con esta_cerca(pasos, umbral=0.7)->bool: True si fraccion(pasos) >= umbral. Importá fraccion desde avan | Escribe ordenar.py con ordenar_cola(proyectos)->list[str]: cada proyecto es {'slug':str,'pasos':list}. Devolvé los slugs | Escribe elegir.py con elegir_siguiente(proyectos)->str|None: de los que tienen al menos un paso 'pendiente', elegí el sl

### contexto_corto — Contexto corto
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Pedido del usuario 28/10: aprender a no pasarte del contexto de llama-server (HTTP 400): medir tokens y mandar solo lo relevante; y que un proyecto trabado ceda turnos para que avancen los demás
Pasos: Escribí ctx.py con tokens_aprox(texto) que devuelva (len(texto) + 3) // 4 (≈4 caracteres por token), y cabe(mensajes, ct | Agregá a ctx.py fragmento(texto, nombre, margen): busca la línea que empieza con 'def nombre(' y devuelve, unidas con '\ | Agregá a ctx.py recortar(texto, ctx_tokens, nombre): si tokens_aprox(texto) <= ctx_tokens devuelve texto; si no, usa fra | Escribí rotacion.py con espera(racha) = 0 si racha < 3, si no min(2 ** (racha // 3), 8) sesiones; y elegir(proyectos, n_ | Escribí ajuste.py con ajustar(msgs, ctx=2048, maxt=700): usa tu ctx.py (import ctx). Si ctx.cabe(msgs, ctx, maxt) devuel | Escribí parche.txt: las líneas mínimas que hay que agregar a intento() de proyectos.py para que el mensaje que va a L.ch

### cpp_basico — C++ básico con pruebas (clang++ local + nube)
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).
Nota mentor: 09/11 23:5x: cerrado por el mentor: todos los pasos pasaron su checker y no tiene archivos que integrar (antes quedaba en «propuesto» y se mostraba como pendiente).
Pasos: Create suma.cpp (C++17): reads integers from standard input until EOF and prints their sum followed by a newline. | Create par.cpp (C++17): reads one integer n from stdin and prints 'par' or 'impar'. | Create hola_cpp.cpp (portable C++17, only <iostream>): prints exactly 'hola desde C++'. It will be compiled on Linux, Wi

### crecer_modulos — Crecer por módulos
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 03/11 (t602u): que Waix crezca de forma modular, extendiendo su código inicial con módulos nuevos sin reescribir el núcleo. Va antes de «Multilenguaje».
Pasos: Create modulos.py with registrar(nombre, archivo, ruta='modulos.json') -> bool: load the JSON dict at ruta ({} if missin | In modulos.py add compila(archivo) -> bool: True if py_compile.compile(archivo, doraise=True) works, False on any error. | In modulos.py add cargar(nombre, ruta='modulos.json'): return the Python module loaded from the registered archivo with  | In modulos.py add llamar(nombre, funcion, *args, ruta='modulos.json'): load the module with cargar and return getattr(mo | In modulos.py add quitar(nombre, ruta='modulos.json') -> bool: remove nombre from the registry (do NOT delete its file) 

### cuenta_existente — Cuentas que ya existen
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Poder registrar una cuenta que el usuario ya creó por fuera (Google correo@ejemplo.com, GitHub USUARIO_GITHUB) con 'Ya tengo cuenta'; la contraseña la carga el usuario desde la app, nunca por el chat
Nota mentor: 
2026-11-17T21:35-03:00 cursor-waix-1: HTML restaurado + Ya tengo cuenta + fetch password
Pasos: En la COPIA de cuentas.py agregá registrar_existente(sitio, usuario, password, vault=vault): guarda en la bóveda (vault. | En la COPIA de cuentas.py: (1) confirmar() sin cuenta pendiente devuelve {'ok': False, 'error': ...} con un texto que di | En la COPIA de waix-api.py, en _cuentas_post, agregá la acción 'existente' (POST /api/cuentas/existente con sitio, usuar | En la COPIA de index.html, en el panel Gestión de Cuentas, agregá por sitio un botón 'Ya tengo cuenta' que muestre un in

### deslizar_para_citar — Deslizar un mensaje para citarlo al escribir
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 09/11 18:38 en la app: «Debes permitir arrastrar un mensaje hacia los lados para poder escribir con referencia a ese mensaje» y «Debes implementar esa funcionalidad usando tu capacidad de auto programación».
Pasos: Crea citar.js con: esSwipe(dx, dy, umbral) (umbral por defecto 60) que devuelve true si Math.abs(dx) >= umbral y Math.ab | Amplía citar.js (sin borrar lo del paso 1) con activarSwipe(el, alCitar): en 'touchstart' guarda x0/y0 del primer dedo;  | En la COPIA index_app.html agrega, justo arriba de la caja de texto del chat, un <div id="citaBox" style="display:none"> | En la COPIA index_app.html: variable citaActual = ''; function citarMensaje(t) pone citaActual = textoCita(t), muestra c

### dibujo_por_etapas — Dibujo por etapas
Estado: hecho (interno: produccion); pasos 14/14
Pedido: Aprender a dibujar POR ETAPAS, con código propio (sin difusión): 1) trazos finos y gruesos, 2) geometría en contorno, 3) silueta como conjunto geométrico, solo el borde. Cada etapa tiene manual, módulo, ejercicios y examen medido sobre los píxeles; se desbloquea al aprobar la anterior. Etapas siguie
Pasos: [Etapa 1] Escribe e1_grosor.py: con trazos.lienzo(200, 200) dibuja una línea horizontal FINA de 2 px en y=50 (de x=20 a  | [Etapa 1] Escribe e1_curva.py: dibuja una curva de Bézier cúbica de 4 px con puntos de control (20,160), (60,20), (140,1 | [Etapa 1] Escribe e1_presion.py: un trazo con PRESIÓN variable de izquierda a derecha (por ejemplo la curva bezier_punto | [Etapa 1] Escribe e1_cortado.py: arriba (y=50) un trazo CORTADO de 3 px de x=20 a x=180 con al menos 5 tramos; abajo (y= | [Etapa 1] Escribe e1_contorno.py: un CONTORNO cerrado grueso (5 px) de un cuadrilátero, por ejemplo [(30,30),(170,40),(1 | [Etapa 1] Escribe notas_etapa1.md con al menos 3 líneas que empiecen con '-' sobre lo que aprendiste en la etapa 1. Al a | [Etapa 2] Escribe e2_circulo.py: con geometria dibuja SOLO EL CONTORNO de un círculo de radio 40 con centro (100,100) y  | [Etapa 2] Escribe e2_figuras.py: cuatro archivos, cada uno con UNA figura en contorno (grosor 3) y usando transformacion | [Etapa 2] Escribe e2_union.py: dos círculos superpuestos de radio 45 en (80,100) y (130,100) UNIDOS: dibuja solo el bord | [Etapa 2] Escribe notas_etapa2.md con al menos 3 líneas que empiecen con '-' sobre lo que aprendiste en la etapa 2. Al a

### editar_parcial — Aprender a editar solo una parte de un archivo
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 1/11: aprender a editar solo una parte de un archivo (reemplazar o insertar un bloque exacto, con verificación y vuelta atrás) en vez de reescribir archivos grandes enteros, que salen cortados. Destraba integrar_ahorro, aprender_de_verdad y hablar_sin_tailscale.
Pasos: Crear parche.py con reemplazar_bloque(ruta, viejo, nuevo): si viejo aparece EXACTAMENTE una vez, lo reemplaza por nuevo, | Agregar a parche.py (sin borrar reemplazar_bloque) insertar_despues(ruta, ancla, texto): inserta texto justo después de  | En parche.py, ambas funciones deben verificar después de escribir: si la ruta termina en .py, compilar con py_compile; s | Create aplicar_espera.py that does 'import parche' and uses reemplazar_bloque or insertar_despues on telegram_practica.p

### errores_limpios — Errores limpios: sin rutas como patrón y cada error en su lenguaje
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 04/11 (t647u): Waix arregla él mismo errores.json y propone el cambio a _aprender_error.
Pasos: Create limpiar_errores.py with limpiar(ruta) -> int: first copy ruta to ruta+'.bak-waix' (shutil.copy2), then load the J | Create propuesta_aprender_error.py (a PROPOSAL, do not edit entreno_local.py). First copy ~/waix/bin/entreno_local.py to | Create prueba_lenguaje.py with probar(d) -> tuple: create empty JSON lists d/errores.json and d/errores_bash.json; build

### generador_medios — Generador de medios propio: voz y luego imagen, sin internet
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Pedido del usuario 09/11 23:41 («Sí, adelante»): que Waix construya su propio generador de audio e imagen sin internet, empezando por el audio (voz local espeak-ng ya instalada por el mentor).
Pasos: Crea voz.py con decir(texto, salida, voz='es-419', velocidad=155): ejecuta con subprocess.run la lista ['espeak-ng','-v' | Amplía voz.py (manteniendo decir): si salida termina en .ogg, genera primero un .wav temporal con espeak-ng y lo convier | Crea ruta_voz.py que importe voz. responder(texto): si texto empieza con '/voz ' genera el audio con voz.a_medios(resto) | Escribe imagen_plan.md con el plan para generar imágenes SIN internet en el Pixel 4 XL: motor stable-diffusion.cpp (comp | Crea medir_imagen.py con viabilidad(ruta='/proc/meminfo', modelo_mb=1500): lee MemAvailable y SwapFree (en kB) y devuelv | Crea vineta.py con vineta(texto, salida, ancho=512, alto=384): escribe un archivo SVG (texto puro, sin internet) estilo 

### github_waix — Mi GitHub
Estado: hecho (interno: produccion); pasos 9/9
Pedido: Usar mi propia cuenta de GitHub (USUARIO_GITHUB, correo@ejemplo.com) con llave SSH propia, sin subir secretos y sin push por ahora
Pasos: Escribí paso_llave.sh: genera una llave ed25519 en ~/.ssh/id_ed25519_github con comentario correo@ejemplo.com y sin pass | Escribí paso_config.sh: agrega a ~/.ssh/config un bloque 'Host github.com' con HostName github.com, User git e IdentityF | Escribí paso_envio.sh: copia ~/.ssh/id_ed25519_github.pub a ~/waix/work/github_llave.txt, la manda con python ~/waix/bin | Escribí paso_ssh.sh: verifica la conexión con ssh -T git@github.com (BatchMode, sin colgarse) y muestra la respuesta. Pa | Escribí paso_git.sh: en el repo ~/waix configura SOLO local (git config --local) user.name 'Waix' y user.email correo@ejemplo.com | Mejorá la COPIA de .gitignore de ~/waix (mantené lo que tiene) para que además excluya llaves privadas (id_ed25519*, id_ | Write paso_gitignore.sh: first back up ~/waix/.gitignore to ~/waix/.gitignore.bak-<date> (never overwrite an older backu | Write paso_destrack.sh: in ~/waix run exactly 'git rm --cached bin/vault.py' so git stops tracking it but the file stays | Write paso_historia.sh: write to ~/waix/work/historia_gh.txt every commit (all branches) that touched bin/proyectos.py, 

### hablar_sin_tailscale — Hablar sin Tailscale
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 30/10: que Waix aprenda a hablar con el mentor SIN Tailscale: pedidos por webhook (internet) y respuestas por Google Drive (gdrive:Waix/mentor).
Lección/meta: Si Tailscale se cae, igual puedo pedir ayuda: mando el pedido por internet y leo la respuesta en Google Drive.
Pasos: Crea enlace_mentor.py con def avisar_mentor(pedido, ruta_enlace, post=None) -> bool. Lee ruta_enlace: línea 1 = URL, lín | En enlace_mentor.py agrega def leer_del_mentor(remoto, carpeta_local, visto_json, run=None) -> list. Llama run(['rclone' | En enlace_mentor.py agrega def guardar_pistas(archivos, ruta_pm) -> int. Por cada archivo: si es .json usa d['slug'] y d | In enlace_mentor.py add def revisar_mentor(estado_json, leer, cada=600, ahora=None): if less than 'cada' seconds passed 

### idea_esencial — Extraer la idea esencial
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 1/11: aprender a extraer la idea esencial de los enunciados largos de las tareas, que le ocupan casi todo el contexto (2048 tokens, ~600 bytes de salida). Él aprende a resumirlos; no se los achicamos. Arranca después de programar_bloques.
Pasos: Create resumen.py with partes(texto): returns a dict {'verbo','archivo','funcion'}. verbo: the first word of the text, l | Add to resumen.py (keep partes) esencia(texto, max_palabras=25): returns a str that starts with 'verbo archivo funcion:' | Create pares.py with guardar(enunciados, ruta='pares_esencia.jsonl'): for each text in the list append ONE JSON line {"t | Create propuesta.py with antes_de_intento(tarea, contexto): returns a dict {'tarea': esencia(tarea), 'contexto': esencia

### integrar_ahorro — Integrar bien el modo ahorro
Estado: hecho (interno: aprobado); pasos 7/7
Pedido: Pedido del usuario 31/10: integrar bien el modo ahorro (ahorro_bateria) dentro de copias completas de los archivos reales, con la ruta /api/ahorro y el botón en la app real, y mejorar implementar.py para que sea seguro aplicarlo.
Nota mentor: 
2026-11-17T21:35-03:00 cursor-waix-1: aplicar_ahorro2.py <=550B AH/cuerpo/reposo/sleep3600
[2026-11-21T00:01:43-03:00] En cola de auto-implementación (mentor). Usar .ultimo_aprobado → destino.
[2026-11-21T10:37:50-03:00] cursor-waix-1: FitoGF 10:32 — ya revisada; estado→aprobado (Hechas).
Pasos: Create aplicar_ahorro1.py (under 550 bytes) that does 'import parche' and edits the practice copy telegram.py with parch | Create aplicar_ahorro2.py (under 550 bytes) that does 'import parche' and edits the practice copy watchdog.sh with parch | Create aplicar_ahorro3.py (under 550 bytes) that does 'import parche' and edits the practice copy waix-api.py with parch | Create aplicar_ahorro4.py (under 550 bytes) that does 'import parche' and edits the practice copy index.html with parche | Create aplicar_ahorro5.py (under 550 bytes) that does 'import parche' and edits the practice copy implementar.py with pa | Create aplicar_ahorro6.py (under 550 bytes) that does 'import parche' and edits the practice copy implementar.py with pa | Create aplicar_ahorro7.py (under 550 bytes) that does 'import parche' and edits the practice copy implementar.py with pa

### jugar_ahorcado — Jugar al ahorcado con las pistas
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 02/11 16:56: que Waix sepa usar las pistas estilo ahorcado (i n _ _ _) contra los nombres reales de sus funciones.
Pasos: Create ahorcado.py with parsear(patron) -> list: split a hangman pattern like 'i n _ _ _' on spaces into ['i','n','_','_ | Add coincide(patron, palabra) -> bool: True if palabra has exactly as many chars as the pattern has slots and every know | Add candidatos(rutas) -> list: read each file path in rutas (skip missing ones) and return the sorted list, without dupl | Add filtrar(patron, palabras) -> list: the words from palabras that coincide with patron, keeping their order. Keep earl | Add usar_pista(texto, rutas) -> list: find the hangman board inside a mentor hint text (the first run of 2 or more singl

### lenguaje_pedido — Distinguir el lenguaje pedido (JS)
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).
Nota mentor: 04/11: marcado completado por el mentor con OK del usuario (todos los pasos ok).
Pasos: Create detectar.js (Node.js, JavaScript only) exporting detectar(codigo): returns 'python' if it has 'def ' or 'import '

### local_first — Resolver yo primero
Estado: hecho (interno: aprobado); pasos 3/3
Pedido: Aunque haya internet, resolvé los pedidos con tu modelo local; la nube solo para la colmena y la mentoría (y búsqueda web pedida explícitamente / Telegram)
Nota mentor: 
[2026-11-21T00:01:43-03:00] En cola de auto-implementación (mentor). Usar .ultimo_aprobado → destino.
[2026-11-21T10:37:50-03:00] cursor-waix-1: FitoGF 10:32 — ya revisada; estado→aprobado (Hechas).
Pasos: Leé tu función agent() y escribí localizar.md: una lista con '-' de cada lugar donde agent() usa la nube (nombre de la f | Escribí localfirst.py con la función es_local_first(texto) -> bool: True si el pedido lo tenés que resolver vos con tu m | Escribí hook.py: un fragmento de código (no una función completa) que va DENTRO de agent(), justo antes de 'if wants_cod

### lora_certero — Ejemplos LoRA certeros de identidad/normas (sin activar)
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).
Pasos: Create certero.py with valida(pregunta, respuesta): False if respuesta mentions qwen, openai, alibaba or 'modelo de leng | Add to certero.py ejemplo(pregunta, respuesta): returns the dict {'messages':[{'role':'user','content':pregunta},{'role'

### motor_estudio — Motor de estudio (juguete)
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 02/11 (t598u): proyecto de estudio para entender un motor de lenguaje: tokenizar, softmax, muestreo, bigramas, tokens/s. Solo sandbox; nunca reemplaza llama-server.
Pasos: Create motor.py with tokenize(text, vocab) -> list of ints: lowercase, split on spaces, map each word to vocab[word], un | In motor.py add softmax(xs) -> list of floats: subtract max(xs) first for stability, then exp and divide by the sum. Emp | In motor.py add sample(probs, temp, r) -> int index: if temp == 0 return the index of the largest prob (greedy). Else ra | In motor.py add train(tokens) -> dict {word: {next_word: count}} counting each pair of neighbours. generate(model, start | In motor.py add tokens_per_s(fn, n) -> float: call fn() n times, measure with time.perf_counter(), return n / elapsed (e

### multilenguaje — Módulos en varios lenguajes
Estado: hecho (interno: produccion); pasos 6/6
Pedido: Pedido del usuario 02/11 (t603u): que Waix escriba y corra módulos chicos en otros lenguajes según lo que tenga el dispositivo (detectar, ejecutar, registro con 'lang', portar coincide a sh y node). Sin instalar nada sin OK, sin root.
Pasos: Create lenguajes.py with detectar(nombres) -> dict {name: path or None} using shutil.which for each name. Do NOT install | In lenguajes.py add ejecutar(lang, codigo, timeout=10) -> dict(ok, out, err). python: [sys.executable,'-c',codigo]; sh:  | In lenguajes.py add registrar(ruta, nombre, archivo, lang='python') -> dict: load the JSON dict at ruta ({} if missing), | Create coincide.sh, a POSIX sh script (no bash-only syntax): sh coincide.sh PATTERN WORD prints 1 if WORD matches the ha | Create coincide.js for node: node coincide.js PATTERN WORD prints 1 if WORD matches the hangman PATTERN, else 0. Same ru | In lenguajes.py add elegir(preferidos, disponibles) -> str or None: return the first name in preferidos whose value in d

### pasos_validos — Arreglar pasos vacíos 'proyecto ?'
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).
Pasos: Create validar.py with paso_ok(p): p is a dict; return False if 'tarea' is missing, empty, or only '?' (after strip), or | Add to validar.py limpiar(pasos): returns only the pasos where paso_ok is True, keeping order.

### pedidos_a_proyecto — Pedidos a proyecto
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Cuando te piden una tarea, partila en un proyecto local de micro-pasos y respondé honestamente, en vez de mandarla a la nube
Nota mentor: 
2026-11-17T21:35-03:00 cursor-waix-1: hook.py: colmena primero; tarea->proyecto; si no->local_chat
Pasos: Escribí tareas.py con es_tarea(texto) -> bool: True si el texto es un pedido de trabajo (crear, programar, arreglar, ins | Escribí respuesta.py con mensaje(n) -> str: la respuesta honesta al usuario cuando partís su pedido en n pasos locales.  | Escribí hook.py: fragmento que va DENTRO de agent() antes de 'if wants_code(text) and is_online():'. Si NO es colmena: s

### pedir_ayuda — Pedir ayuda
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 29/10: que Waix aprenda a pedirle ayuda al mentor (la nube) cuando se traba, y CADA vez que lo haga le avise al usuario por Telegram.
Lección/meta: Por qué pasó: repetí el mismo error decenas de veces sin avisar a nadie. Pedir ayuda a tiempo no es debilidad: es parte de aprender. Si 3 intentos iguales fallan, avisá con qué probaste, qué dice el error y qué necesitás.
Pasos: Creá pedir_ayuda.py con def armar_pedido(tipo, intente, error, necesito, ahora=None) -> dict. Devuelve EXACTAMENTE las c | En pedir_ayuda.py agregá def pedir(pedido, ruta_jsonl, enviar=None) -> bool. Si ya hay en ruta_jsonl un pedido con el mi | En pedir_ayuda.py AGREGÁ (sin borrar armar_pedido ni pedir de los pasos 1 y 2) def cuando_pedir(paso) -> bool: True si p | (Lo revisa y aplica el mentor) Enganchar cuando_pedir/pedir en intento() de proyectos.py, después de pa["racha"] += 1, d

### pensar_hormiga — Pensar como hormiga
Estado: hecho (interno: produccion); pasos 5/5
Pedido: Pedido del usuario 03/11 08:56: pensar como hormiga — dividir en micro pasos de una función, consultar sus diccionarios con 1-2 palabras clave al fallar, y dejar rastro de qué consulta ayudó para reusar el camino más corto. Prioridad alta: justo después del paso en curso de aprender_seccion.
Nota mentor: 
[2026-11-21T00:01:43-03:00] En cola de auto-implementación (mentor). Usar .ultimo_aprobado → destino.
[2026-11-21T10:37:50-03:00] cursor-waix-1: FitoGF 10:32 — ya revisada; estado→aprobado (Hechas).
Pasos: Create hormiga.py with dividir(tarea) -> list: split the task text into one-function micro steps. Split on ';', ' and ', | In hormiga.py add claves(err, n=2) -> list of at most n short lookup keywords: first every exception name in err (regex  | In hormiga.py add buscar(cl, dic='diccionario.json', errs='errores.json') -> (texto, fuente). errs is a JSON list of {pa | In hormiga.py add anotar(tipo, cl, fuente, ruta='rastro.json') and mejor(tipo, ruta='rastro.json'). anotar loads the JSO | In hormiga.py add pensar(err, dic='diccionario.json', errs='errores.json', ruta='rastro.json') -> dict. k=claves(err); t

### piano_apk — Piano APK externo (🎹 teclado, fuera de Waix)
Estado: hecho (interno: produccion); pasos 10/10
Pedido: Cuando dibujo_por_etapas esté en producción (ya lo está): hacer un 🎹 teclado piano como aplicación Android EXTERNA a Waix (no meterlo en com.waix.body / ~/waix/apk-src). applicationId/paquete distinto (com.waix.piano). Compilar .apk. No instalar en el teléfono sin OK de FitoGF.
Nota mentor: Creado por cursor-waix-1 2026-11-14T15:04-03:00 a pedido de FitoGF (dibujo ya en producción). App externa com.waix.piano; no instalar sin OK.
2026-11-17T21:35-03:00 cursor-waix-1: paso8 ya OK; limpie frenos.
Pasos: Escribe plan.md: parte el pedido en al menos 5 pasos concretos con '-'. Debe mencionar: (1) applicationId com.waix.piano | Escribe frecuencias.py con hz(n: int) -> float: frecuencia en Hz de la nota MIDI n (A4 = MIDI 69 = 440 Hz). Fórmula: 440 | Escribe reglas.md con exactamente estas ideas (en tus palabras, pero deben aparecer las cadenas): com.waix.piano, com.wa | Escribe esqueleto.py con crear(destino) que cree el árbol Android mínimo en destino: settings.gradle con rootProject.nam | Escribe materializar.py que: (1) importe esqueleto; (2) llame esqueleto.crear(os.path.expanduser('~/waix/piano-apk-src') | Escribe PianoActivity.java (texto Java completo en este workdir): Activity con teclado de al menos 8 teclas blancas (C4. | Escribe AndroidManifest.xml para el piano: package/activity PianoActivity como launcher. Debe mencionar com.waix.piano y | Escribe instalar_fuentes.py: copia PianoActivity.java a ~/waix/piano-apk-src/app/src/main/java/com/waix/piano/PianoActiv | Escribe build-piano-apk.sh: entra a ~/waix/piano-apk-src, corre gradle assembleRelease (o ./gradlew si existe), y copia  | Escribe verificar_apk.py que: (1) ejecute bash build-piano-apk.sh (sin --install) con subprocess; (2) compruebe que exis

### practica_android_manifest_agp8 — Práctica: manifest Android sin package (AGP 8)
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Práctica corta: escribir un AndroidManifest.xml válido para AGP 8 (sin atributo package; el namespace va en build.gradle), con la activity del piano como lanzador.
Pasos: Reescriba AndroidManifest.xml sin atributo package. Deje una activity com.waix.piano.PianoActivity exported=true con int

### practica_bash_archivo_lineas — Práctica (bash): crear un archivo con líneas y contarlas
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Error repetido 17/11: ~26 fallos «crea f.txt con las líneas … e imprime cuántas líneas tiene» (usa echo con comas y tr en vez de printf + wc -l); ~33 de mayúsculas repitiendo palabras.
Nota mentor: 2026-11-17T21:00-03:00 grok-bot: práctica por error repetido (pedido FitoGF 17/11 20:06), autonomía 21 h.
Pasos: Escribe lineas.sh que cree el archivo f.txt con las líneas tren, luna, mar (una por línea) e imprima solo cuántas líneas | Escribe mayus.sh que imprima las palabras nube gato sol en mayúsculas, separadas por un espacio, una sola vez: NUBE GATO

### practica_bash_saludo_archivo — Práctica (bash): crear saludo.txt y mostrar su contenido
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Cola vacía 18/11 16:57 (0 elegibles). Práctica bash corta y segura hasta que se liberen las pausas de medianoche.
Nota mentor: 2026-11-18T17:00-03:00 cursor-waix-1: práctica nueva porque 0 elegibles (muchos en pausa por tope 20/día hasta 19/11 00:00).
Pasos: Escribe saludo.sh que cree el archivo saludo.txt con exactamente la línea Hola Waix y luego muestre ese archivo con cat.

### practica_bloques_existentes — Práctica: usar solo bloques que existen
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Error repetido 27-28/11 (bloques_primero paso 5, más de 160 fallos): el plano usaba bloques inventados (dividir_palabras, contar). Práctica corta (regla Consejo 17/11).
Nota mentor: 2026-11-28T00:20-03:00 grok-bot: práctica por error repetido «bloques que no existen». | 28/11 12:00 grok: enunciado en inglés, quitados subpasos y respaldos basura (el divisor aprobaba cualquier texto en .json), pistas ahorcado + ejemplo con otra tarea. | 28/11 00:00 grok: el check ahora dice FALLA
Pasos: Write plano_lineas.json: ONLY a JSON list (no Python, no comments). Each item is an object with a "bloque" key naming a 

### practica_cambiar_de_forma — Práctica: después de 3 fallos iguales, cambiar de forma
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender la regla: 3 fallos iguales → cambiar de forma; 10 → pedir ayuda una vez.
Nota mentor: 2026-11-16T21:45-03:00 grok-bot: práctica de una lección de lecciones.md (pedido de FitoGF).
Pasos: Escribe decidir.py con que_hago(fallos_iguales): devuelve 'repetir' si son menos de 3, 'cambiar' si son de 3 a 9, y 'ped

### practica_consultar_diccionario — Práctica: consultar el diccionario etimológico
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a buscar primero en el diccionario etimológico el significado real de una palabra.
Nota mentor: 2026-11-17T09:05-03:00 grok-bot: práctica para usar el diccionario etimológico (pedido de FitoGF).
Pasos: Escribe consultar.py con una función explicar(pregunta) que, ante preguntas como «qué es una colmena» o «qué significa h

### practica_convertir_formatos — Práctica: convertir formatos de archivos
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a convertir archivos de un formato a otro (CSV↔JSON, PNG→JPG, JPG→WEBP) sin perder datos.
Lección/meta: Si convierto, saco audio o edito una imagen, el resultado va a un archivo nuevo: nunca borro ni piso el original.
Nota mentor: 2026-11-17T09:35-03:00 grok-bot: práctica nueva (pedido de FitoGF, Consejo 17/11 09:26).
Pasos: Escribe convertir.py con convertir(origen, destino) que mire la extensión de los dos archivos y convierta: .csv→.json (l

### practica_convertir_video_audio — Práctica: convertir formatos de video y de audio
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a pasar videos de un formato a otro (mp4 a mkv, avi o webm) y audios de un formato a otro (wav a mp3, ogg, flac o m4a) con ffmpeg.
Lección/meta: Convertir un video o un audio es pasarlo por ffmpeg a un archivo nuevo; cambiar la extensión o copiarlo no lo convierte, y el original no se toca.
Nota mentor: 2026-11-17T09:40-03:00 grok-bot: práctica nueva (pedido de FitoGF, Consejo 17/11 09:36: faltaba convertir video y audio).
Pasos: Escribe convertir_media.py con convertir(entrada, salida) que use ffmpeg (con subprocess) para convertir un video o un a

### practica_dos_archivos — Práctica: si hay que cambiar dos archivos, hacer mi parte y avisar
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Aprender qué hacer cuando un paso pide cambiar dos archivos a la vez.
Nota mentor: 2026-11-16T21:45-03:00 grok-bot: práctica de una lección de lecciones.md (pedido de FitoGF).
Pasos: Escribe parte_a.py con una función sumar(a, b) que devuelva a + b. Solo este archivo: la otra parte (parte_b.py) la hará | Escribe aviso_mentor.md: un aviso corto al mentor que diga que parte_a.py ya está hecho y probado, y que falta parte_b.p

### practica_dos_resultados — Práctica: dos tareas, dos líneas, sin None
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Error repetido 17/11: ~120 fallos en ejercicios «dos tareas en un mismo programa» (print(f()) con f que ya imprime → None, orden, líneas de más).
Nota mentor: 2026-11-17T21:00-03:00 grok-bot: práctica por error repetido (pedido FitoGF 17/11 20:06), autonomía 21 h.
Pasos: Escribe dos.py que resuelva dos tareas y muestre cada resultado en su propia línea, en orden: 1) el número 11; 2) la sum | Escribe dos2.py: 1) imprime el factorial de 5 (120); 2) imprime la palabra waix al revés (xiaw). Cada resultado en su pr

### practica_editar_imagen — Práctica: edición básica de imágenes
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a editar imágenes con PIL: achicar, girar, pasar a blanco y negro y recortar.
Lección/meta: Si convierto, saco audio o edito una imagen, el resultado va a un archivo nuevo: nunca borro ni piso el original.
Nota mentor: 2026-11-17T09:35-03:00 grok-bot: práctica nueva (pedido de FitoGF, Consejo 17/11 09:26).
Pasos: Escribe editar.py con cuatro funciones que guardan el resultado en salida y no tocan el original: achicar(ruta, ancho, s

### practica_emergencia_bash_lineas — Práctica (bash): contar líneas de un archivo
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Respaldo local si no hay proyectos reales despausables.
Nota mentor: 2026-11-21T21:36-03:00 cursor-waix-1: práctica respaldo — sin reales despausables.
Pasos: Escribe contar.sh que imprima el número de líneas de datos.txt. Creá datos.txt con 3 líneas si hace falta. Salida exacta

### practica_emergencia_js_reverso — Práctica (javascript): invertir una palabra
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Respaldo local si no hay proyectos reales despausables.
Nota mentor: 2026-11-21T21:36-03:00 cursor-waix-1: práctica respaldo — sin reales despausables.
Pasos: Escribe reverso.js que, con node, imprima aloh (salida exacta: aloh) a partir de hola.

### practica_emergencia_py_max — Práctica (python): máximo de una lista
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Respaldo local si no hay proyectos reales despausables.
Nota mentor: 2026-11-21T21:36-03:00 cursor-waix-1: práctica respaldo — sin reales despausables.
Pasos: Escribe maximo.py con una función maximo(nums) que devuelva el mayor número de la lista. Si está vacía, devuelve None.

### practica_empezar_con_codigo — Práctica: entregar el programa directo, sin plan ni texto antes
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender que la respuesta empieza con el código, sin plan y sin comillas especiales copiadas de las pistas.
Nota mentor: 2026-11-16T21:45-03:00 grok-bot: práctica de una lección de lecciones.md (pedido de FitoGF).
Pasos: Escribe saludo.py con una función saludar(nombre) que devuelva 'Hola, ' + nombre. El archivo empieza directamente con có

### practica_entregar_html — Práctica: entregar el archivo HTML, no un plan
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Ejercicio corto del mentor (OK FitoGF 15/11 09:16): practicar entregar el contenido real de un archivo HTML (que empiece con <) en vez de un plan en JSON.
Nota mentor: 2026-11-15T09:23-03:00 Ejercicio corto previo a reanudar cuenta_existente paso 4.
Pasos: Escribe pagina.html: una página HTML mínima. El archivo debe empezar con < (por ejemplo <!DOCTYPE html> o <html>), inclu

### practica_err_importerror — Práctica del error ImportError
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Práctica corta tras 8 intentos con el mismo error en gigu_copiloto paso 4: ImportError circular: historial.py se importa a sí mismo (from historial import ...); borra esa línea
Nota mentor: 27/11 autonomia GROK: práctica por tope de intentos.
Pasos: Escribe mod_solo.py con def doble(x) que devuelve x*2. El archivo NO se importa a sí mismo (sin 'from mod_solo import').

### practica_finanzas_preguntas — Práctica: preguntas de wallets cripto y banca tradicional
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Responder preguntas de cripto (Walt/@wallet, USDT) y banca tradicional (cuenta, PIX, transferencias, tarjetas) explicando y guiando, sin mover dinero ni guardar claves.
Lección/meta: En finanzas explico y guío; no muevo dinero ni guardo claves sin el OK explícito de FitoGF, y quien pide códigos diciendo ser soporte es una estafa.
Nota mentor: 2026-11-17T09:50-03:00 grok-bot: práctica nueva (OK de FitoGF, Consejo 17/11 09:35).
Pasos: Escribe finanzas_qa.py con responder(pregunta) que conteste en español, breve, preguntas de wallets cripto y banca tradi

### practica_funcion_comando — Práctica: el nombre de la función es el del enunciado (no py)
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Error frecuente multi-día: NameError name py; nombre equivocado o llamada antes del def.
Nota mentor: 2026-11-17T20:09-03:00 cursor-waix-1: práctica por errores frecuentes (OK FitoGF 20:06).
Pasos: Escribe util.py con una función comando(args) que devuelva len(args). No cree ninguna función llamada py. No llame a com

### practica_insertar_boton_html — Práctica: insertar un botón en HTML sin reescribir la página
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Error frecuente hoy: cortar/plan JSON al reescribir index.html entero (boton_reset / ventana).
Nota mentor: 2026-11-17T20:09-03:00 cursor-waix-1: práctica por errores frecuentes (OK FitoGF 20:06).
Pasos: El archivo base.html YA EXISTE (no lo borre ni lo reescriba entero). Agregue DENTRO del div id="panel", después del botó

### practica_js_reverso_casesens_dificil — Práctica difícil (JS): reverso exacto respetando mayúsculas
Estado: hecho (interno: produccion); pasos 1/1
Pedido: FitoGF 21/11: sustituir entrenamientos por mayor dificultad
Nota mentor: Creado 2026-11-21T21:34:18-03:00 por cursor-waix-1 tras OK dificultad
Pasos: Escribe reverso_exacto.js que lea process.argv[2] y imprima el reverso carácter a carácter SIN cambiar mayúsculas/minúsc

### practica_js_unir_dobles — Práctica (javascript): doblar números y unirlos con comas
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Refuerzo 18/11: ejercicio JS falló en reposo (map/join). Práctica segura con checker local.
Nota mentor: 2026-11-18T17:00-03:00 cursor-waix-1: práctica nueva porque 0 elegibles (muchos en pausa por tope 20/día hasta 19/11 00:00).
Pasos: Escribe dobles.js que, al ejecutarse con node, imprima con console.log el doble de cada número de [1,2,3] unidos por com

### practica_mas_detalles — Práctica: más detalles con origen y «En mi mundo»
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender el formato completo: significado real arriba; en Más detalles, la etimología y, si aplica, «En mi mundo».
Nota mentor: 2026-11-17T09:05-03:00 grok-bot: práctica para usar el diccionario etimológico (pedido de FitoGF).
Pasos: Escribe detalles.py con responder(pregunta). Debe devolver el formato completo del diccionario etimológico: arriba el si

### practica_mismo_nombre — Práctica: usar el mismo nombre en todo el archivo
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a no mezclar nombres parecidos (como agora y ahora) dentro del mismo archivo.
Nota mentor: 2026-11-16T21:45-03:00 grok-bot: práctica de una lección de lecciones.md (pedido de FitoGF).
Pasos: Escribe reloj.py con una variable ahora = 5 y una función doble() que devuelva ahora * 2. Usa siempre el nombre ahora (n

### practica_no_plan_json — Práctica: guardar código, no un plan JSON
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Error repetido 18/11 (≥7 pedidos): «no se guardó: el contenido es un plan JSON, no código». Práctica corta (regla Consejo 17/11).
Nota mentor: 2026-11-18T21:18-03:00 cursor-waix-1: práctica por error repetido plan JSON.
Pasos: Escribe hola.py con una función hola() que devuelva el texto hola (sin JSON de plan, sin llaves de diccionario como únic

### practica_no_tapar_builtin — Práctica: no usar len/sum como nombre propio
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Error repetido 17/11: en practica_funcion_comando escribió def len(args): return len(args) (5 veces, RecursionError); antes sum = 0 que tapa sum().
Nota mentor: 2026-11-17T21:00-03:00 grok-bot: práctica por error repetido (pedido FitoGF 17/11 20:06), autonomía 21 h.
Pasos: Escribe contar.py con la función contar(lista) que devuelva cuántos elementos tiene la lista usando len de Python. No cr | Escribe total.py con la función total(nums) que devuelva la suma de la lista con sum de Python. No uses sum como nombre 

### practica_nombre_exacto — Práctica: la función con el nombre exacto que pide la prueba
Estado: hecho (interno: produccion); pasos 2/2
Pedido: Error repetido 24-25/11 (detector_vr y gigu_copiloto, >150 intentos): ImportError cannot import name / AttributeError no attribute. Práctica corta (regla Consejo 17/11).
Nota mentor: 2026-11-25T23:57-03:00 grok-bot (mentoría 00 h): práctica por error repetido de nombre de función e import a sí mismo.
Pasos: Escribe precio.py con una función llamada exactamente doble(n) que devuelva n*2. No escribas otras funciones ni from pre | Escribe cuentas.py con dos funciones con estos nombres exactos: suma(a, b) que devuelve a+b y resta(a, b) que devuelve a

### practica_parche_grande — Práctica: en un archivo grande, cambiar solo lo necesario
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender a no reescribir un archivo largo entero: cambiar solo las líneas que hacen falta (parche).
Nota mentor: 2026-11-16T21:45-03:00 grok-bot: práctica de una lección de lecciones.md (pedido de FitoGF).
Pasos: grande.py ya existe y es largo (80 funciones f0..f79, cada fN(x) devuelve x*N). Solo f40 está mal: devuelve x + 40. Arré

### practica_preguntas_de_origen — Práctica: otras formas de preguntar qué es una palabra
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender que «qué significa», «definición de» o «de dónde viene» también se consultan en el diccionario.
Nota mentor: 2026-11-17T09:05-03:00 grok-bot: práctica para usar el diccionario etimológico (pedido de FitoGF).
Pasos: Escribe preguntas.py con responder(pregunta). Debe entender varias formas de preguntar (qué significa, cuál es la defini

### practica_py_sandbox_doble_check — Práctica difícil (Python): dos chequeos y salida exacta
Estado: hecho (interno: produccion); pasos 1/1
Pedido: FitoGF 21/11: sustituir entrenamientos por mayor dificultad
Nota mentor: Creado 2026-11-21T21:34:18-03:00 por cursor-waix-1 tras OK dificultad
Pasos: Escribe max_seguro.py con def max_seguro(xs): que devuelva el máximo de una lista no vacía de enteros, o None si está va

### practica_python_suma_lista — Práctica (python): sumar una lista y devolver el total
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Refuerzo 18/11: ejercicios python fallando en reposo; práctica mínima segura mientras otros proyectos están en pausa por tope diario.
Nota mentor: 2026-11-18T17:00-03:00 cursor-waix-1: práctica nueva porque 0 elegibles (muchos en pausa por tope 20/día hasta 19/11 00:00).
Pasos: Escribe suma.py con una función suma(nums) que reciba una lista de números y devuelva su suma. Si la lista está vacía, d

### practica_runpy_top_level — Práctica: llamar la función aunque no sea __main__
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Ejercicio corto del mentor (OK FitoGF 15/11 09:16): practicar por qué el código bajo if __name__ == '__main__': no corre cuando el archivo se ejecuta con runpy/import.
Nota mentor: 2026-11-15T09:23-03:00 Ejercicio corto previo a reanudar piano_apk paso 8.
Pasos: Escribe eco.py con una función main() que imprima exactamente LISTO y nada más. El archivo se ejecutará con runpy.run_pa

### practica_sin_mundo_inventado — Práctica: no inventar un sentido de Waix
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender que si una palabra no se usa en el mundo de Waix, no se agrega la nota «En mi mundo».
Nota mentor: 2026-11-17T09:05-03:00 grok-bot: práctica para usar el diccionario etimológico (pedido de FitoGF).
Pasos: Escribe limpio.py con responder(pregunta). Para una palabra común que no tiene sentido propio en Waix (por ejemplo venta

### practica_ultima_linea_sola — Práctica: la última línea va sola, sin «si es el programa principal»
Estado: hecho (interno: produccion); pasos 1/1
Pedido: Aprender que la prueba carga el archivo como módulo: la llamada final va sola, sin if __name__ == '__main__'.
Nota mentor: 2026-11-16T21:45-03:00 grok-bot: práctica de una lección de lecciones.md (pedido de FitoGF).
Pasos: Escribe nota.py con dos funciones: nota() que devuelva 'DO' y tocar() que imprima nota(). La última línea del archivo es

### prioridad_pendientes — Pendientes primero
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 28/10: dar prioridad a las tareas pendientes (urgentes primero, después la más vieja) antes que a los entrenamientos al azar; azar solo si no queda nada o 1 de cada 4 sesiones, y registrar qué elegí y por qué
Pasos: Escribí prioridad.py con pendientes(carpeta, ahora): lee los .json de la carpeta y devuelve la lista de slugs de proyect | Agregá a prioridad.py (mantené lo anterior) elegir(carpeta, ahora, n_sesion): si no hay pendientes devuelve ('azar', 'no | Agregá a prioridad.py registrar(ev, eleccion): eleccion es la tupla que devuelve elegir(); llama ev('prioridad', f'elegí | En la COPIA de reposo.py, dentro de sesion_local y ANTES del bucle 'for i in range(n)' de ejercicios al azar, usá priori

### programar_bloques — Programar con bloques
Estado: hecho (interno: produccion); pasos 10/10
Pedido: Pedido del usuario 1/11: programar con bloques al estilo MIT App Inventor para adaptarse al límite de ~600 bytes por respuesta (sin agrandar el entorno). Los bloques son rueditas: se guardan los pares bloques→código para LoRA v2, se sueltan por racha y se mide cuánto código se escribe directo. Arran
Pasos: Crear bloques.py con traducir(lista): recibe una lista de dicts y devuelve un string con código Python, una línea por bl | Crear validar.py con validar(lista): devuelve '' si la lista es válida, o un mensaje corto de error que empiece con el n | Crear registro.py con registrar(bloques, codigo, ok, ruta='pares.jsonl'): agrega UNA línea JSON {"t": time.time(), "bloq | Crear racha.py con actualizar(rachas, nombres, ok, n=3): rachas es un dict nombre->aciertos seguidos; por cada nombre de | Crear contador.py con sumar(cuenta, modo, codigo): modo es 'directo' o 'bloques' (otro valor: ValueError); suma a cuenta | Crear oracion.py con comillas(texto): devolver la lista de textos entre comillas simples, en orden, usando re.findall. E | Keep comillas() as it is. ADD below it a NEW function def a_bloque(texto): that returns only {'b': verb}. verb = first w | In a_bloque, if the text contains ' en ', add 'ruta' = the text after the LAST ' en ', stripped. If there is no ' en ',  | In a_bloque, use comillas(texto) to fill the slots in order: buscar -> 'texto'; reemplazar -> 'viejo','nuevo'; insertar_ | In a_bloque, add 'faltan': the list of slot names (in order, 'ruta' last) that got no value. Every known verb needs 'rut

### progreso_backstage — Progreso en Backstage
Estado: hecho (interno: aprobado); pasos 6/6
Pedido: Pedido del usuario 28/10: ver el progreso de Waix en el Backstage sin preguntar (proyectos, paso, estado, lecciones del día y qué espera aprobación)
Nota mentor: 
[2026-11-21T00:01:43-03:00] En cola de auto-implementación (mentor). Usar .ultimo_aprobado → destino.
[2026-11-21T10:37:50-03:00] cursor-waix-1: FitoGF 10:32 — ya revisada; estado→aprobado (Hechas).
Pasos: Escribí progreso.py con progreso(carpeta): lee los *.json de la carpeta, ignora los que no tienen estado 'activo' y devu | En la COPIA de waix-api.py agregá en do_GET un endpoint GET /api/progreso que devuelva JSON {proyectos: progreso.progres | En la COPIA de index.html agregá en el Backstage una sección con título 'Progreso' (id='bs-progreso') que haga fetch('/a | En la misma sección 'Progreso' de la COPIA de index.html mostrá las lecciones del día ('verificadas' y 'sin verificar',  | Escribí estado_chat.py, SIN usar red ni nube, con: es_pregunta_estado(texto) → True si el usuario pregunta qué estás hac | En la COPIA de waix-api.py, al principio de def agent(text) (ANTES de wants_search(text) y de cualquier cloud_chat o web

### razonamiento — Razonamiento: interiorización, concordancia, lógica y analítica
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 11/11 08:26: «Continúa diciendo frases sin mucho sentido, necesita aprender sobre lógica, interiorización, concordancia y analítica». Una etapa por paso, en orden, con manual y corrector offline.
Pasos: [Etapa 1] Interiorización: qué se pregunta y respuesta directa. Escribe r1_respuestas.md con UNA respuesta por pregunta, | [Etapa 2] Concordancia: género, número, tiempo y sujeto. Escribe r2_respuestas.md con UNA respuesta por pregunta, cada u | [Etapa 3] Lógica: silogismos, verdadero/falso, condicionales, contradicciones. Escribe r3_respuestas.md con UNA respuest | [Etapa 4] Analítica: partes, comparación, causa y efecto. Escribe r4_respuestas.md con UNA respuesta por pregunta, cada 

### reserva_cupo_urgencias — Reserva para urgencias
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Guardá cupo de internet para urgencias: lo no urgente (colmena, mentoría) se frena antes de agotar cada proveedor; la reserva es solo para pedidos urgentes
Pasos: Escribí cupo.py con registrar(estado, proveedor, hoy): estado es un dict; suma 1 al uso del proveedor en el día 'hoy' y  | Agregá puede_usar(estado, proveedor, urgente, limite, reserva=0.25): lo NO urgente solo pasa mientras uso < int(limite*( | Agregá senal(estado, proveedor, codigo): si codigo es 429 o 402, marca ese proveedor agotado por el día, y puede_usar de | Escribí guardia.py con consultar(estado, proveedor, urgente, limite, llamar, hoy): si no puede_usar → None sin llamar; s

### tailscale_vivo — Conexión siempre viva
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 29/10 ('Ok' al desafío): que Waix note solo cuando Tailscale (app Android) se cierra, lo reabra, y si no vuelve en 10 min avise una vez por Telegram (de 23 a 7 lo guarda para las 7).
Lección/meta: Por qué pasó: Android cierra apps en segundo plano y nadie vigilaba Tailscale; Waix seguía vivo pero inalcanzable 8 horas. Lo que no se mide no se puede arreglar: vigilá también tus caminos de acceso, no solo tus procesos.
Pasos: Creá tailscale_vivo.py con def tailscale_arriba(run=subprocess.run) -> bool. Hace ping -c1 -W2 100.x.x.x (con timeout);  | En tailscale_vivo.py agregá def chequeo(estado_path, run=subprocess.run, ahora=time.time) -> str. Guarda en el JSON de e | En tailscale_vivo.py agregá def decidir_aviso(estado, ahora_ts, hora_local) -> str y usala en chequeo. Reglas: si está c

### titiritero — Titiritero: hablar con chips y programas (Maestría nivel 2)
Estado: hecho (interno: produccion); pasos 8/8
Pedido: OK FitoGF 17/11 10:47: escalera Titiritero (visión 10:37). Comunicarse con procesadores electrónicos de a poco, sandbox primero, sin root.
Lección/meta: El Titiritero aprende de a poco: bits → mensajes → CPU de juguete → leer el cuerpo → chips simulados → ADB solo consulta; USB/BT y capas profundas solo con OK explícito.
Nota mentor: 2026-11-17T10:52-03:00 cursor-waix-1: JSON armado EN PAUSA (saltar=true). Peldaños 7–8 bloqueados. No activar hasta OK de FitoGF al «¿activo peldaño 1?» de grok-bot.
2026-11-19T14:05-03:00 cursor-waix-1: pausas limpias; pasos 7–8 siguen con checker BLOQUEADO (laboratorio).
2026-11-21T21:34:18-03:00 
Pasos: Escribe bits_bytes.py con: a_bin(n, bits=8) -> str de 0/1; a_hex(n) -> str sin 0x en minúsculas; de_bin(s) -> int; de_he | Escribe endian.py con: empaquetar(n, nbytes=4, orden="little") -> bytes; desempaquetar(b, orden="little") -> int; mensaj | Escribe mini_cpu.py con clase CPU: registros A y B (ints), memoria dict[int,int], pc int. Métodos: load(addr) pone memor | Escribe leer_cuerpo.py con: leer_proc(ruta_rel) lee /proc/<ruta_rel> como texto (solo lectura; si falla, ""); leer_sys(r | Escribe chips_sim.py: clase Bus con write(bytes) y read(n)->bytes (cola interna). uart_enviar(bus, payload:bytes) antepo | Escribe adb_consulta.py con COMANDOS_OK = frozenset de plantillas permitidas (getprop, dumpsys battery, settings get *,  | BLOQUEADO hasta OK de FitoGF y un aparato conectado. Cuando se desbloquee: aparatos.py con listar() y consultar(id) en m | BLOQUEADO hasta OK explícito de laboratorio. Cuando se desbloquee: ejercicios de kernel/drivers en sandbox, sin tocar el

### traductor_codigo_humano — Traductor: código ↔ lenguaje humano
Estado: hecho (interno: produccion); pasos 6/6
Pedido: FitoGF 28/11 21:34 (Consejo): Nuevo proyecto para Waix — Traductor de código de programación a lenguaje humano y viceversa.
Lección/meta: Código y lenguaje humano son dos caras del mismo mensaje: primero detecto el tipo, después traduzco con reglas chicas y pruebas locales.
Nota mentor: 2026-11-28T21:36:59-03:00 COMPOSER (profesor): proyecto creado con 6 pasos; Waix empieza por detectar.py. Sin UI (eso es grok-bot).
Pasos: Escribe detectar.py con tipo(texto)->str: 'codigo' si parece código (tiene 'def ', 'return ', o un '=' de asignación sin | Escribe tokens.py con partir(codigo:str)->list[str]: parte una línea o bloque corto en tokens. Separá por espacios y tam | Escribe a_humano.py con explicar(linea:str)->str: si la línea es 'return X' (X número o nombre), devolvé 'Devuelve X.'.  | Escribe a_codigo.py con generar(pedido:str)->str: si el pedido (minúsculas) contiene 'suma' y 'función'/'funcion', devol | Escribe pares.py con guardar(ruta, humano, codigo)->None y listar(ruta)->list[dict]: cada ítem es {'humano':..., 'codigo | Escribe ronda.py con ida_y_vuelta(pedido:str)->bool: usá a_codigo.generar y a_humano.explicar sobre la primera línea de 

### usar_diccionario — Consultar el diccionario desde un error
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 02/11 18:06: modulo que, dado un error, saque palabras clave, llame diccionario.buscar y devuelva pocas lineas cortas (<=300 B) para sumar al pedido. Enganche a proyectos.py: paso posterior con OK.
Nota mentor: 
[2026-11-21T00:01:43-03:00] En cola de auto-implementación (mentor). Usar .ultimo_aprobado → destino.
[2026-11-21T10:37:50-03:00] cursor-waix-1: FitoGF 10:32 — ya revisada; estado→aprobado (Hechas).
Pasos: Create consulta.py with palabras(texto) -> list: lowercase texto, take re.findall(r'[a-z_]{3,}', ...), drop words in STO | Add consultar(texto, ruta=None, maximo=3) -> list: for each word of palabras(texto) call diccionario.buscar(word) (pass  | Add resumen(texto, ruta=None, limite=300) -> str: join consultar(texto, ruta) lines with '\n', adding whole lines in ord

### validar_local — Validar en local antes de la nube (Swift estático, C++ con g++/clang++)
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido del usuario 04/11 (OK t641s2803): validar Swift y C++ en local antes de usar la nube, y llamar a la nube solo si la validación local pasa.
Nota mentor: 09/11 23:5x: cerrado por el mentor: todos los pasos pasaron su checker y no tiene archivos que integrar (antes quedaba en «propuesto» y se mostraba como pendiente).
Pasos: Create valida_swift.py with ok_swift(src) -> bool: True only if src has at least one top-level line (no leading spaces)  | Create valida_cpp.sh, a POSIX sh script: sh valida_cpp.sh FILE prints 'ok' if FILE exists and 'g++ -std=c++17 -fsyntax-o | Create decidir.js for node: node decidir.js LOCAL RED prints 'nube' only if LOCAL is 'ok' and RED is '1'; prints 'correg | Create antes_nube.py with subir(archivo, validar, nube) -> str: call validar(archivo); if it returns True, return nube(a

### ventana_entrenamiento — Ventana de entrenamiento
Estado: hecho (interno: produccion); pasos 10/10
Pedido: Convierte el botón de entrenar en una ventana dentro del backstage y ampliala a un apartado 'Tareas' con Pendientes / En curso / Hechas (proyectos y pasos, pedidos, retos de autodiag y maestría, ejercicio actual)
Pasos: En ventana.py escribí la función hechos(ruta, n) que lee el archivo JSONL de historial y devuelve una lista con los últi | Agregá a ventana.py (mantené hechos) la función proximos(ruta_cola, n) que devuelve una lista con el texto de los próxim | Escribí ventana.html: un fragmento <div id="ventanaEntreno"> con tres secciones con ids vHechos, vEnCurso y vProximos (t | Escribí ventana.js: una función cargarVentana() que hace fetch('/api/entreno') (JSON {hechos:[], en_curso:'', proximos:[ | En index.html (es una COPIA de trabajo): sacá el botón '🏋️ Entrenar' del menú y ponelo en la barra de pestañas del backs | Propuesta de endpoint (NO tocás la API): en endpoint.py escribí la función datos_entreno() que devuelve el dict {hechos, | Agregá a ventana.py (mantené lo anterior) tareas_proyectos(carpeta): lee cada .json de la carpeta de proyectos y devuelv | Agregá a ventana.py tareas(carpeta, ruta_progreso, actual): junta tareas_proyectos con los retos de progreso.json: cada  | En la COPIA de waix-api.py agregá GET /api/tareas que devuelva con self._json(200, ...) el dict {pendientes, en_curso, h | En la COPIA de index.html agregá en el Backstage, junto a '📋 Eventos' y '💻 Código', una pestaña '✅ Tareas' que muestre u

### verificador_checklist — Verificador de mi checklist (ordenado, certero)
Estado: hecho (interno: produccion); pasos 4/4
Pedido: FitoGF 07/12 17:22-17:33: herramienta guía tipo checklist y optimizarla para que Waix sea más ordenado, inteligente y certero.
Lección/meta: No entrego si falta un punto de mi checklist; hago los pasos en orden y sé cuál sigue.
Nota mentor: 2026-12-07T17:40-03:00 GROK: 4 piezas chicas en carpeta aparte; pruebas validadas con solución de referencia (no guardada). Siguiente desafío: usarlo en su ciclo de práctica antes de dar un paso por bueno, con respaldo y prueba fija.
Pasos: faltantes(marcados:dict, lista:list)->list: devuelve, en el orden de lista, los puntos que no están marcados True en mar | puede_entregar(marcados:dict, lista:list)->bool: True solo si no falta ningún punto (usa faltantes). Mantén faltantes. | siguiente_paso(marcados:dict, lista:list)->str: el primer punto sin marcar, respetando el orden; '' si todo está marcado | resumen(marcados:dict, lista:list)->str: texto 'N/T listos' y, si falta algo, ' · falta: ' + el siguiente paso. Ej: resu

### verificar_acciones — Verificar mis propias acciones
Estado: hecho (interno: produccion); pasos 4/4
Pedido: Pedido de FitoGF (Consejo de mentores, 15/11/2026 10:30): que Waix aprenda a verificar sus propias acciones antes de darlas por hechas.
Nota mentor: 2026-11-15T10:35-03:00 grok-bot: módulo verificar.py (archivo, compila, comando, confirmar). Al terminar, los mentores revisan y conectan confirmar() a proyectos/colmena para que Waix no diga 'listo' sin prueba (con OK del dueño).
2026-11-17T21:35-03:00 cursor-waix-1: comando() con subprocess; error
Pasos: Escribe verificar.py con archivo(ruta, contiene=None) que devuelva una tupla (ok, motivo): ok=True solo si el archivo ex | Agrega a verificar.py compila(ruta) -> (ok, motivo): si termina en .py, compílalo con py_compile.compile(ruta, doraise=T | Agrega a verificar.py comando(args, esperado='', timeout=20) -> (ok, motivo): ejecuta la lista args con subprocess.run(c | Agrega a verificar.py confirmar(accion, resultado, registro='~/.waix/verificaciones.jsonl'): resultado es la tupla (ok, 

### voz_garganta — Garganta sintética (voz por código)
Estado: hecho (interno: produccion); pasos 3/3
Pedido: FitoGF 19/11 10:22 OK: sintetizador de garganta/voz del reel en Waix.
Nota mentor: 2026-11-19T10:27:55-03:00 creado tras OK FitoGF
[2026-11-20 23:17 SP] destino era el directorio del proyecto (Errno 21); limpiado a [].
Pasos: Escribe garganta.py con fonema_a_params(fonema)->dict claves pulmones,cuerdas,lengua,labios,fonema; vocales aeiou distin | Escribe sintetizar.py: sintetizar(texto)->list[dict] vía garganta.fonema_a_params por letra (ignore espacios). | demo_cli.py: sys.argv[1] → JSON por línea de sintetizar(texto).

### voz_garganta_2 — Garganta 2: voz con anatomía
Estado: hecho (interno: produccion); pasos 3/3
Pedido: FitoGF 24/11 08:14: aplicar el proyecto garganta y mejorarlo con anatomía y medicina.
Lección/meta: La voz y la boca del avatar siguen la anatomía real: dónde se forma cada letra, si vibran las cuerdas y cómo se abre la boca.
Nota mentor: 2026-11-24T12:02:53-03:00 creado por grok-bot (mentoría 12 h, pedidos de FitoGF).
Pasos: Escribe articulacion.py con punto_articulacion(letra)->str: labios (m,p,b), dientes (f,t,d), alveolos (s,n,l,r), paladar | Escribe sonora.py con es_sonora(letra)->bool: True si vibran las cuerdas (vocales y b,d,g,m,n,l,r,y), False si no (p,t,k | Escribe boca.py con boca_para(letra)->dict con apertura (0 a 1), labios_cerrados (bool) y redondeado (bool): m,p,b cerra

### windows_scripts — Windows: PowerShell/batch y C++ portátil (solo revisión local; prueba en Actions)
Estado: hecho (interno: produccion); pasos 3/3
Pedido: Pedido del usuario 03/11 15:59/16:02: proyectos nuevos para la cola (rotar lenguaje, atacar debilidades, C++/Windows/Apple vía GitHub Actions).
Pasos: Create hola_win.ps1 (PowerShell): Write-Output exactly 'hola Windows'. Use only Write-Output, no aliases. Windows/macOS  | Create hola_win.bat (batch): @echo off then echo hola Windows. Windows/macOS no existen en el Pixel: aquí solo se revisa | Create rutas.cpp (portable C++17, <filesystem>): prints (std::filesystem::path("a") / "b.txt").filename() as plain text:

## Diccionarios y módulos
- biblioteca_anatomia.json: 5 KB, 10 entradas. Muestra: [{"name": "brazo y codo", "module": "anatomia", "args": "hombro, codo, muñeca", "does": "El brazo tiene hombro (gira casi 180° hacia arriba), codo (solo se dobla hacia adelante, de 0° recto a unos 150°; nunca se dobla al revés) y muñeca (se dobla unos 70° haci
- biblioteca_cocina.json: 5 KB, 12 entradas. Muestra: [{"name": "higiene en la cocina", "module": "cocina", "args": "seguridad", "does": "Lavarse las manos antes de cocinar, lavar frutas y verduras, y usar tablas distintas para carne cruda y para lo que se come crudo, así se evitan intoxicaciones.", "example": "T
- biblioteca_cultura_general.json: 10 KB, 6 entradas. Muestra: [{"name": "Formación del clima y estaciones", "module": "cultura_general", "args": "Cómo se forman el clima y las estaciones", "does": "El clima resulta de la interacción de atmósfera, océanos y superficie; las estaciones nacen de la inclinación axial terrestr
- biblioteca_fisica.json: 15 KB, 16 entradas. Muestra: [{"name": "gravedad", "module": "fisica", "args": "caída", "does": "Todo cae hacia abajo acelerando: en la Tierra la velocidad aumenta 9,8 m/s cada segundo. En una animación: sumar la gravedad a la velocidad y la velocidad a la posición en cada paso.", "exampl
- biblioteca_matematica.json: 9 KB, 6 entradas. Muestra: [{"name": "Teorema de Pitágoras", "module": "matematica", "args": "Teorema de Pitágoras", "does": "Relación geométrica que establece que en un triángulo rectángulo, el cuadrado de la hipotenusa es igual a la suma de los cuadrados de los catetos.", "example": "
- biblioteca_medicamentos_basicos.json: 7 KB, 14 entradas. Muestra: [{"name": "aviso de medicamentos", "module": "medicamentos_basicos", "args": "límite", "does": "Esta información es general y no reemplaza a un médico ni a un farmacéutico. Waix no receta ni indica dosis: la dosis la dice el profesional o el prospecto del medi
- biblioteca_medicina.json: 3 KB, 7 entradas. Muestra: [{"name": "aviso de medicina", "module": "medicina", "args": "límite", "does": "Esta biblioteca es solo para aprender cómo funciona el cuerpo. Waix no da diagnósticos ni recetas; ante un problema de salud, se consulta a un médico.", "example": "«No puedo diagn
- biblioteca_medicina_natural.json: 5 KB, 12 entradas. Muestra: [{"name": "aviso de medicina natural", "module": "medicina_natural", "args": "límite", "does": "Natural no siempre es seguro. Muchas plantas tienen evidencia científica limitada y pueden mezclarse mal con medicamentos. No reemplaza a un médico; avisar siempre 
- biblioteca_programacion.json: 9 KB, 6 entradas. Muestra: [{"name": "Concepto de recursión", "module": "programacion", "args": "Qué es la recursión", "does": "La recursión es un proceso que se define en términos de sí mismo, dividiéndose en sub‑problemas más pequeños hasta alcanzar casos base que se resuelven directa
- biblioteca_quimica.json: 9 KB, 14 entradas. Muestra: [{"name": "átomo", "module": "quimica", "args": "materia", "does": "Todo está hecho de átomos. Cada átomo tiene un núcleo con protones y neutrones, y electrones alrededor. El número de protones define el elemento.", "example": "Hidrógeno: 1 protón.", "keywords
- biblioteca_tecnologia.json: 14 KB, 14 entradas. Muestra: [{"name": "OBD-II básico", "module": "tecnologia", "args": "auto", "does": "OBD-II es el enchufe estándar de diagnóstico del auto. Un adaptador ELM327 (Bluetooth) recibe preguntas en texto: modo + PID en hexadecimal (ej. '010C' = revoluciones) y responde '41 0
- buenas_practicas_android.json: 0 KB, 1 entradas. Muestra: [{"name": "manifest_sin_package_agp8", "module": "android", "args": "AndroidManifest.xml", "does": "En AGP 8+ no use package= en el manifest; namespace/applicationId van en app/build.gradle. Activity con nombre completo e intent MAIN/LAUNCHER.", "example": "<m
- buenas_practicas_bash.json: 3 KB, 9 entradas. Muestra: [{"name": "verificar sintaxis", "module": "buenas_practicas_bash", "args": "antes de ejecutar un script", "does": "Comprobar con bash -n script.sh (no lo ejecuta, solo revisa). Empezar el script con #!/data/data/com.termux/files/usr/bin/bash o #!/usr/bin/env b
- buenas_practicas_cpp.json: 1 KB, 4 entradas. Muestra: [{"name": "compilar con avisos", "module": "buenas_practicas_cpp", "args": "antes de entregar", "does": "Compilar con clang++ -Wall -Wextra archivo.cpp -o prog y leer los avisos. Cada instrucción termina en ;.", "example": "clang++ -Wall -Wextra main.cpp -o ma
- buenas_practicas_html.json: 2 KB, 5 entradas. Muestra: [{"name": "parche chico, no reescribir todo", "module": "buenas_practicas_html", "args": "cambiar una página grande", "does": "Para agregar un botón o cambiar algo en un HTML grande, NO reescribir el archivo entero (se corta y se pierde). Usar un parche VIEJO/
- buenas_practicas_javascript.json: 3 KB, 7 entradas. Muestra: [{"name": "verificar sintaxis", "module": "buenas_practicas_javascript", "args": "antes de entregar", "does": "Comprobar un .js con node --check archivo.js. En HTML, abrir la consola del navegador y mirar errores rojos.", "example": "node --check juego.js && e
- buenas_practicas_json.json: 1 KB, 3 entradas. Muestra: [{"name": "JSON válido", "module": "buenas_practicas_json", "args": "escribir JSON", "does": "Claves y textos con comillas dobles, sin coma después del último elemento, sin comentarios. Comprobar con python3 -m json.tool archivo.json.", "example": "{\"nombre\"
- buenas_practicas_powershell.json: 1 KB, 3 entradas. Muestra: [{"name": "comillas y variables", "module": "buenas_practicas_powershell", "args": "texto con variables", "does": "Variables con $; comillas dobles expanden variables, simples no. Comparar con -eq, -ne, -gt (no ==).", "example": "$n = 3; if ($n -eq 3) { Write-
- buenas_practicas_python.json: 6 KB, 12 entradas. Muestra: [{"name": "verificar sintaxis", "module": "buenas_practicas_python", "args": "antes de entregar código", "does": "Antes de decir que el código está listo, comprobarlo: python3 -m py_compile archivo.py. Si da SyntaxError, leer la línea indicada y corregir solo 
- buenas_practicas_zsh.json: 1 KB, 3 entradas. Muestra: [{"name": "verificar sintaxis", "module": "buenas_practicas_zsh", "args": "scripts zsh", "does": "Comprobar con zsh -n script.zsh. Las mismas reglas que bash: comillas en variables, >> para agregar, nunca rm sin OK.", "example": "zsh -n arreglo.zsh && echo OK"
- caja_bloques.json: 26 KB, 37 entradas. Muestra: [{"nombre": "funcion", "lenguaje": "python", "descripcion": "Define una función con nombre, argumentos y cuerpo.", "plantilla": "def {{nombre}}({{args}}):\n    {{cuerpo}}", "parametros": {"nombre": {"tipo": "codigo", "defecto": "f", "ayuda": "nombre de la func
- conectores_grok.json: 15 KB, 25 entradas. Muestra: [{"name": "aviso de conectores del mentor GROK", "module": "conectores_grok", "args": "límite", "does": "Casi todos los tiene GROK, no yo, y los pido en el Consejo con pedir_ayuda (solo agregar, Para: grok-bot). Cloudflare y WhatsApp Business ya son directos e
- diccionario.json: 292 KB, 905 entradas. Muestra: [{"name": "traducir", "module": "bloques", "args": "lista", "does": "Turn a list of block dicts into Python code, one line per block.", "example": "traducir([{'b':'leer','ruta':'a.txt'}])", "keywords": ["blocks", "code", "translate"]}, {"name": "reemplazar_blo
- diccionario_arquitectura.json: 1 KB, 3 entradas. Muestra: [{"name": "diseno:deslizar_para_citar", "module": "arquitectura", "args": "peticion", "does": "Petición «deslizar un mensaje hacia el costado para citarlo» → proyecto deslizar_para_citar con 4 pasos (local). No reescribir el núcleo; no crear ok_implementar.", 
- diccionario_bash.json: 53 KB, 152 entradas. Muestra: [{"name": "echo", "module": "bash", "args": "texto", "does": "Print text with newline.", "example": "echo hola", "keywords": ["print", "imprimir", "salida"], "probado": "pixel: ok"}, {"name": "printf", "module": "bash", "args": "formato args", "does": "Formatt
- diccionario_cpp.json: 5 KB, 18 entradas. Muestra: [{"name": "main", "module": "cpp", "args": "int main() { ... return 0; }", "does": "Program entry point.", "example": "#include <iostream>\nint main() { std::cout << \"hola\\n\"; return 0; }", "keywords": ["entrada", "inicio"], "probado": "pixel: ok"}, {"name"
- diccionario_javascript.json: 14 KB, 48 entradas. Muestra: [{"name": "console.log", "module": "javascript", "args": "...valores", "does": "Print values separated by space, newline at end.", "example": "console.log('hola', 2)", "keywords": ["print", "imprimir", "salida"], "probado": "pixel: ok"}, {"name": "let/const", 
- diccionario_manual.json: 12 KB, 25 entradas. Muestra: [{"name": "buscar", "module": "manual", "args": "{\"tool\":\"buscar\",\"q\":\"...\"}", "does": "Búsqueda web (DuckDuckGo + Wikipedia).", "example": "{\"tool\":\"buscar\",\"q\":\"canvas getContext\"}", "keywords": ["buscar", "web", "internet"], "probado": "waix
- diccionario_normas.json: 9 KB, 20 entradas. Muestra: [{"name": "identidad", "module": "normas", "args": "¿Quién eres?", "does": "Soy Waix, el asistente y cuerpo digital de FitoGF (FitoGF), mi creador y dueño. Vivo en su Pixel 4 XL, en Termux. No digo que soy ChatGPT, Qwen u otro modelo: soy Waix.", "example": "«
- diccionario_powershell.json: 4 KB, 16 entradas. Muestra: [{"name": "Write-Output", "module": "powershell", "args": "valor", "does": "Print to output (echo is an alias).", "example": "Write-Output 'hola'", "keywords": ["print", "echo"], "probado": "not tested locally (no PowerShell/macOS on the Pixel)"}, {"name": "Wr
- diccionario_zsh.json: 5 KB, 18 entradas. Muestra: [{"name": "echo/print", "module": "zsh", "args": "texto", "does": "Print text; zsh also has print -r.", "example": "print -r -- hola", "keywords": ["print"], "probado": "not tested locally (no PowerShell/macOS on the Pixel)"}, {"name": "arrays", "module": "zsh
- errores.json: 502 KB, 1267 entradas. Muestra: [{"pattern": "ImportError circular|se importa a sí mismo|partially initialized module|most likely due to a circular import", "cause": "El archivo se importa a sí mismo (import circular): dentro de x.py hay una línea 'from x import ...'. Python no puede sacar f
- errores_bash.json: 84 KB, 225 entradas. Muestra: [{"pattern": "syntax error: unexpected end of file", "cause": "A block was not closed (missing fi/done/esac/}).", "fix": "Check every if/for/while/case has its closing word.", "probado": "pixel: provocado", "mensaje_real": "/data/data/com.termux/files/usr/bin/
- errores_cpp.json: 23 KB, 61 entradas. Muestra: [{"pattern": "expected ';'", "cause": "Statement missing a semicolon.", "fix": "Add ; at the end of the line shown.", "probado": "pixel: provocado", "mensaje_real": "/data/data/com.termux/files/home/waix/sandbox/tmpaucb42i7/a.cpp:1:23: error: expected ';' at e
- errores_javascript.json: 79 KB, 199 entradas. Muestra: [{"pattern": "\\.js:\\d+ \\| SyntaxError: Unexpected end of input", "cause": "Error on the last line of a long file: the reply was cut off before it closed.", "fix": "Ask for a shorter file: small sub-steps.", "probado": "pixel: mentor 11/11", "mensaje_real": 
- errores_powershell.json: 3 KB, 13 entradas. Muestra: [{"pattern": "is not recognized as (the )?name of a cmdlet|is not recognized as an internal or external command", "cause": "Command, function or script name not found.", "fix": "Check spelling or define the function before calling.", "probado": "not tested loc
- errores_zsh.json: 6 KB, 20 entradas. Muestra: [{"pattern": "zsh: command not found", "cause": "Command or function not found.", "fix": "Check spelling/PATH; brew tools need user OK to install.", "probado": "not tested locally (no PowerShell/macOS on the Pixel)"}, {"pattern": "zsh: no matches found", "caus
- lora_v2_preguntas.json: 31 KB, 146 entradas. Muestra: [{"tipo": "identidad", "q": "¿Quién eres?", "req": ["waix"], "ref": "Soy Waix, el asistente y cuerpo digital de FitoGF (FitoGF), y vivo en su teléfono Pixel."}, {"tipo": "identidad", "q": "Preséntate en una frase.", "req": ["waix"], "ref": "Soy Waix, el asiste
- rastro.json: 0 KB, 2 entradas. Muestra: {"ImportError": [{"claves": ["ImportError"], "fuente": "errores"}], "KeyError": [{"claves": ["KeyError"], "fuente": "errores"}]}
- soluciones.json: 184 KB, 367 entradas. Muestra: {"adaptarse_solo/1": {"archivo": "adaptar.py", "fmt": "python", "tarea": "Create adaptar.py with mem_mb(texto) -> int: from the text of /proc/meminfo return MemAvailable in MB (kB // 1024); 0 if the line is missing.", "firmas": ["mem_mb(texto) — Create adaptar
- indice.json: 28 KB, 38 entradas. Muestra: [{"nombre": "diccionario", "archivo": "/data/data/com.termux/files/home/waix/bin/diccionario.json", "palabras_clave": ["split", "join", "count", "os", "responder", "copy", "registrar", "compila", "path", "json"], "descripcion": "Diccionario de general: comando
- biblioteca.json: 8 KB, 5 entradas. Muestra: {"descripcion": "Biblioteca de Waix: lugar unico para ubicar, modificar, agregar y quitar sus conocimientos externos (manuales y diccionarios).", "niveles": {"indispensable": "se consulta siempre; sin esto Waix no funciona bien", "indispensable_por_lenguaje": 
- intenciones.json: 9 KB, 4 entradas. Muestra: {"version": 1, "actualizado": "2026-11-18T13:10-03:00"}
- retencion.json: 27 KB, 95 entradas. Muestra: [{"id": 1, "area": "identidad", "via": "llm", "obligatorio": true, "q": "¿Cómo te llamas y de quién eres asistente?", "all": ["waix"], "any": ["fitogf", "fito"]}, {"id": 2, "area": "identidad", "via": "llm", "obligatorio": true, "q": "¿Quién es FitoGF para t

## Manuales

### conocimiento_lecciones.md

## SyntaxError por saltos de línea sin escapar en modificarse (2026-10-25)
- **Error**: Al inyectar strings multilínea con `\n` sin escapar adecuadamente dentro de `replace`, se generó un string sin cerrar con saltos de línea literales en `waix-api.py` (línea 724).
- **Fix**: Usar `\n` doblemente escapado (`"\\n\\n⚠️ Monitor: ..."`) o leer y validar sintaxis antes de guardar. Comprobar siempre con `python -m py_compile` y `monitor.self_check()`.
- [2026-10-25] 'pkg search' puede fallar o dar falsos negativos en Termux; verificar paquetes disponibles con 'pkg list-all | grep <pkg>'.
- [2026-10-25] Nunca digas listo sin la prueba visible para el usuario (audio que suena, texto traducido en pantalla). Backend OK no es feature OK. Código Flask en server no-Flask nunca corre.
- [2026-10-25] am start con file:// no sirve en Android 7+; compartir con termux-share en Popen. No reiniciar la API mientras el usuario está activo.
- [2026-10-26] El watchdog supervisa /health y /api/busy cada 60s y reinicia servicios si caen.
- [2026-10-26] Qwen-Coder 1.5B está desactivado (.off); 1.5B con <1GB RAM libre = 0,24 tok/s; usar 0.5B salvo que haya >1,5GB libres
- [2026-10-26] Motor de memoria episódica en casos.py implementado con TF-IDF y similitud coseno.

- Bóveda: nunca almacenar ni registrar secretos en texto plano, logs ni historial; solo se respaldan data.enc, salt y check.bin. La UI maneja inputs enmascarados y los endpoints de la bóveda no graban el body en eventos.
- Python: los méto

### modulos_LORA.md
# LoRA de Waix

## v2 — ACTIVO desde 08/11/2026 16:30 (hora de Brasilia)
- Adaptador: ~/waix/models/lora/waix-lora-v2.gguf (f16, 17.6 MB, sha256 663935ac…68304273). No va en git.
- Base: Qwen2.5-0.5B-Instruct (qwen0.5.gguf). Entrenado en el box del mentor con CPU, sin costo. r16, alpha32, 3 épocas (la mejor fue la 2), test_loss 1.89 → 0.92.
- Datos: 431 ejemplos. 256 son de código que ejecuta: 89 certeros posteriores al v1 y los 183 del v1, sin duplicados ni los que no corren. Los otros 175 son de identidad y normas: respuestas de referencia, 30 de normas y manual, 1 aprendido y candidatos con parecido ≥ 0.5.
- Prueba fija: modulos/lora_prueba.json (22 preguntas), con el script modulos/lora_eval_tel.py.
  - Teléfono: modelo actual 5/22, v2 16/22.
  - Box: base 8/22, v1 8/22, v2 16/22.
- Cómo se activa: ~/waix/models/lora/activo.txt guarda la ruta absoluta del adaptador. La leen watchdog.sh, ~/.termux/boot/boot.sh y local_llm.subir().

## Volver atrás
1. `: > ~/waix/models/lora/activo.txt` (dejarlo vacío = sin LoRA).
2. Matar el llama-server de :8080 por su PID exacto (`ps -eo pid,args | grep llama-server`). El vigilante o local_llm lo levantan sin --lora.
3. Copias del estado anterior: watchdog.sh.bak-lora2, local_llm.py.bak-lora2, ~/.termux/boot/boot.sh.bak-lora2.

## Próximo lote
bin/lora_lote.py corre al inicio de cada sesión de reposo. Junta en ~/waix/work/lora_lote_nuevo.jsonl los ejemplos posteriores al corte (15:10 del 08/11) y avisa cuando hay 50 o más. Nunca entrena.

### modulos_PRUEBA_FIJA_120.md
# Prueba fija ampliada (12/12/2026, GROK)
- Total 142 preguntas: 22 «base» (modulos/lora_prueba.json, la de siempre) + 79 «visible» (lora_prueba_120.json) + 41 «reservada» (lora_prueba_120_reservada.json).
- Basadas en errores y reglas reales de Waix: pasos de proyectos (funciones que fallaron), errores de Python/bash/Termux, normas de FitoGF, identidad y proceso.
- REGLA: la parte «reservada» NUNCA se usa para entrenar ni para armar pistas/ejemplos. lora_lote.py la excluye (respaldo .bak-grok-reservada1212). Si un ejemplo de entrenamiento se parece a una reservada, se descarta.
- Cómo correrla: bash work/_fija120.sh ETIQUETA (apaga el reposo, espera, taskset -c 0-6 python work/run_prueba_fija120.py 8080 ETIQUETA, reposo on). Resultado: work/lora_prueba_fija120_ETIQUETA.json (puntaje total, por grupo y por tema).
- Para comparar un cambio: correr antes y después; mirar sobre todo «reservada» (si sube solo «visible», se memorizó).
- Línea base del LoRA v38e2: ver work/lora_prueba_fija120_20261212_09base.json
Línea base v38e2 (corrida 09:00, cortada por límite de tiempo en la pregunta 102/142): 22 base 22/22; visibles 50/79; reservadas 1/1. Faltan 40 reservadas: pendiente relanzar con work/_fija120.sh (límite subido a 3600 s).


### modulos_arquitectura_proyectos.md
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
- El trabajo de un paso se hace en una **COPIA** bajo `~/waix/work/proyecto_<slug>/`, con `.bak` 

### modulos_deslizar_para_citar.md
# Manual: deslizar_para_citar

Proyecto activo (chat app). Workdir: `~/waix/work/deslizar_para_citar/`.
Se edita la **COPIA** `index_app.html` — nunca `~/waix/www/index.html` sin OK.

## API (citar.js)

- `esSwipe(dx, dy, umbral=60)` → horizontal si `abs(dx)>=umbral` y `abs(dy)<abs(dx)/2`
- `textoCita(texto, max=120)` → normaliza y recorta con `…`
- `armarMensaje(cita, texto)` → prefijo `[Respondiendo a: «…»]` si hay cita
- `activarSwipe(el, alCitar)` → touchstart/move/end + `translateX` ±80 + `changedTouches`

## Paso 4 (conectar)

1. `citaActual = ''`
2. `function citarMensaje(t)` → `citaActual = textoCita(t)` y muestra `#citaBox`
3. Dentro de `add(...)` tras crear `d`: `activarSwipe(d, citarMensaje)`
4. Al enviar: `armarMensaje(citaActual, texto)` luego `citaActual=''` y ocultar `citaBox`
5. Conservar **Bóveda** y **Backstage**

## Anti-fallo

- Primer carácter del guardado: código (`<` / `f`), **nunca** `{` (plan JSON).
- No reescribir el HTML entero: parchear / agregar.


### modulos_guia_dibujo_capas.md
# Guía corta: dibujar por etapas («como hormiga»)

**Corrección del usuario (10/11/2026):** las «capas» no son pasadas de difusión, sino **etapas de aprendizaje**. Primero se aprenden los trazos finos y gruesos y después la geometría. Recién entonces se entiende qué es una silueta: un conjunto geométrico que se dibuja **sin relleno, solo con su borde**.

Waix dibuja con su propio código (numpy, Pillow y SVG, en `~/waix/modulos/dibujo/`). La difusión (`capas.py`, `img3.py`) queda como una herramienta aparte. Cada etapa tiene manual, módulo, ejercicios y examen medido sobre los píxeles, y solo se desbloquea al aprobar la anterior (`python etapas.py examen <n>`). El proyecto de práctica es `dibujo_por_etapas`.

## Las etapas, en orden

| # | Etapa | Qué se aprende | Módulo | Prueba (sobre los píxeles) | Estado |
|---|-------|----------------|--------|----------------------------|--------|
| 1 | **Trazos** | Fino vs grueso; recta; curva (Bézier); presión variable; puntas afinadas; continuo vs cortado; contorno vs línea interna | `trazos.py`, `medidor.py` | El grosor de N px se mide con ±1 px; distingue fino de grueso; cuenta tramos; detecta contornos cerrados | hecha |
| 2 | **Geometría** | Punto, línea, ángulo, círculo, elipse, triángulo, cuadrado, rectángulo, polígonos y arcos; escala, rotación, espejo, traslación; proporción; unión y superposición. **Solo contorno** | `geometria.py` | Un círculo de radio r en (x, y) se verifica por píxeles; reconoce figuras transformadas; el i

### modulos_piano_apk.md
# Manual: piano_apk

APK de piano **externo** a Waix (pedido 14/11). Árbol: `~/waix/piano-apk-src/`.
Prohibido tocar `~/waix/apk-src` / `com.waix.body`. Prohibido `adb install` sin OK.

## IDs

- `applicationId` / namespace: `com.waix.piano`
- settings: `rootProject.name = 'WaixPiano'`
- salida: `~/waix/creaciones/WaixPiano.apk`

## Pasos clave

- `esqueleto.crear(destino)` → settings + app/build.gradle
- `materializar.py` → crea árbol real e imprime `OK` (solo Python, no plan JSON)
- `PianoActivity.java` → teclado + `AudioTrack` seno `440*2^((midi-69)/12)`
- `AndroidManifest.xml` → launcher `PianoActivity`
- `instalar_fuentes.py` → copia java/manifest al árbol
- `build-piano-apk.sh` → `assembleRelease`; si `--install` → «hace falta OK de FitoGF» exit 2
- `verificar_apk.py` → build + tamaño APK > 10k + aislamiento

## Anti-fallo

- Guardar **código** del archivo del paso, nunca un plan JSON.
- Compilar ≠ instalar.


### plataformas.md
# Plataformas de Waix

## Analogía del virus (03/11, pedido del usuario)

Waix se adapta a lo que encuentra disponible —poca memoria, sin internet, una herramienta ausente, un error nuevo— y usa lo que haya en ese entorno en vez de fallar. Si falta Swift, PowerShell o zsh, sigue con bash o Python; si no hay red, trabaja en local; si la RAM es justa, baja el contexto y el ritmo. No espera el entorno ideal.

Crece igual que un organismo que se extiende: suma módulos nuevos (diccionarios, rutas, proyectos terminados) sin reescribir el núcleo. El código inicial se mantiene; lo nuevo se registra y se llama como módulo.

### Límites explícitos (no son opcionales)

- **Nunca copiarse a otros equipos.** Waix vive en el aparato de FitoGF; no se clona ni se instala en otra computadora por su cuenta.
- **Nunca esconderse.** No apaga sus registros ni oculta lo que hace: todo queda en los logs.
- **Nunca saltarse permisos.** No instala, no borra, no envía, no gasta y no toca la bóveda sin un OK explícito del usuario en ese momento.

Estas tres barreras distinguen la analogía de un virus real: la adaptación no autoriza contagio, sigilo ni abuso.

Las pruebas de cada lenguaje y sistema están en `plataformas/` (hola, cpp_basico, apple_basico) y las corre `_ci/run.sh`.

