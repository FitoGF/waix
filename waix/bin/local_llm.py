#!/usr/bin/env python3
"""Modelo local (llama-server en 127.0.0.1:8080). Sin internet.
memoria modular 10/11 (OK usuario 17:23): «solo sube a RAM lo que se usa».
- subir() es el ÚNICO punto de arranque: lock (flock) para que nunca haya dos en :8080, espera /health y anota el tiempo de carga.
- chat() lo levanta solo si no está y marca la última actividad en ~/waix/work/llm.last (antes y después del pedido).
- descargar_si_inactivo(600) (lo llama el watchdog cada minuto): si no hubo pedidos en 10 min y no procesa nada, lo
  mata por PID exacto. Así queda en almacenamiento hasta que alguien lo necesite.
CLI: python local_llm.py --subir | --descargar-inactivo SEG | --estado"""
import os, sys, json, time, signal, subprocess, urllib.request, re
H = os.path.expanduser; W = H("~/waix/work")
MODEL = H("~/waix/models/qwen0.5.gguf"); URL = "http://127.0.0.1:8080"
LOCK = os.path.join(W, "llm.lock"); MARCA = os.path.join(W, "llm.last"); CARGAS = os.path.join(W, "llm_cargas.jsonl")
CACHE_RAM = "0"  # ram 10/11b (OK usuario 17:23): sin caché de prompts en RAM (venía en 8192 MiB y crecía a ~600 MiB)
INACTIVO_S = 600
_mio = [None]
def _touch():
    for f in ("llm.wanted", "llm.last"):
        try: open(os.path.join(W, f), "w").write(str(time.time()))
        except Exception: pass
def ultima():
    """Segundos epoch del último pedido registrado por un cliente (marca llm.last)."""
    try: return float(open(MARCA).read().strip() or 0)
    except Exception:
        try: return os.path.getmtime(MARCA)
        except Exception: return 0.0
def vivo():
    try: return urllib.request.urlopen(URL + "/health", timeout=3).status == 200
    except Exception: return False
def procesando():
    """True si algún slot está atendiendo un pedido; None si no se pudo saber."""
    try:
        j = json.loads(urllib.request.urlopen(URL + "/slots", timeout=3).read().decode())
        return any(s.get("is_processing") for s in j)
    except Exception: return None
def ctx_real(defecto=2048):
    """03/11: n_ctx real del llama-server en marcha (sin cambiarlo)."""
    try:
        j = json.loads(urllib.request.urlopen(URL + "/props", timeout=3).read().decode())
        return int((j.get("default_generation_settings") or {}).get("n_ctx") or j.get("n_ctx") or defecto)
    except Exception: return defecto
def _lock(bloquear=True):
    import fcntl
    os.makedirs(W, exist_ok=True); f = open(LOCK, "a+")
    try: fcntl.flock(f, fcntl.LOCK_EX | (0 if bloquear else fcntl.LOCK_NB)); return f
    except OSError: f.close(); return None
GPU_CFG = H("~/.waix/gpu.json")  # 13/11 OK FitoGF: indicador auto GPU
GPU_TEMP_MAX = 37.0  # °C (termux-battery-status; proxy térmico)
GPU_NGL = "33"
FORCE_CPU_ONCE = False  # 13/11: Vulkan puede fallar al cargar → reintento CPU
  # capas a VRAM (qwen0.5 es chico; Turnip Adreno 640)

def _bat():
    try:
        return json.loads(subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=15).stdout or "{}")
    except Exception:
        return {}

def _gpu_cfg():
    try:
        return json.load(open(GPU_CFG))
    except Exception:
        return {"permitir_auto": True}

def _gpu_ok():
    """GPU solo si el indicador lo permite y el teléfono está enchufado con temp fría."""
    global FORCE_CPU_ONCE
    if FORCE_CPU_ONCE: return False
    c = _gpu_cfg()
    if c.get("soportado") is False: return False
    if c.get("forzar_cpu"): return False
    if c.get("forzar_gpu"): return True
    if c.get("permitir_auto") is False: return False
    b = _bat()
    plugged = str(b.get("plugged", "")).startswith("PLUGGED") or b.get("status") == "CHARGING"
    try: temp = float(b.get("temperature") or 99)
    except Exception: temp = 99.0
    return bool(plugged) and temp <= float(c.get("temp_max", GPU_TEMP_MAX))

def _modo_deseado():
    return "gpu" if _gpu_ok() else "cpu"

def _modo_actual():
    pid = _pid_llm()
    if not pid: return None
    try:
        raw = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\x00", b" ").decode(errors="ignore")
    except Exception:
        return None
    if "--device none" in raw or re.search(r"-ngl\s+0(?:\s|$)", raw):
        return "cpu"
    if "Vulkan" in raw:
        return "gpu"
    return "cpu"

def _args(ctx):
    lo = []  # LoRA activo 08/11 (OK usuario 15:10): ~/waix/models/lora/activo.txt; vacío = sin LoRA
    try:
        lp = H(open(H("~/waix/models/lora/activo.txt")).read().strip())
        if lp and os.path.isfile(lp): lo = ["--lora", lp]
    except Exception: pass
    SERVER = H("~/waix/opt/llama-b9590-dotprod/llama-server")  # 06/12 GROK: b9590 Release + DOTPROD+FP16, medido más rápido que el paquete Termux
    srv = SERVER if os.path.isfile(SERVER) else "llama-server"
    base = ["taskset", "-c", "0-6", srv, "-m", MODEL]  # 05/12 FitoGF: núcleo 7 reservado para la app
    base = base + lo + ["--host", "127.0.0.1", "--port", "8080", "-c", str(ctx), "-t", str(_n_threads()), "-np", "1", "--cache-ram", CACHE_RAM]
    if _gpu_ok():
        ngl = str(_gpu_cfg().get("ngl", GPU_NGL))
        return base + ["-ngl", ngl, "--device", "Vulkan0"]
    return base + ["-ngl", "0", "--device", "none"]
def _reg(d):
    try: open(CARGAS, "a").write(json.dumps(dict(d, fecha=time.strftime("%F %T")), ensure_ascii=False) + "\n")
    except Exception: pass

def _n_threads():
    """06/12 medición GROK (llama-bench, CPU, núcleos 0-6, qwen0.5):
    la generación fue más rápida y estable con 2 hilos (15.0 tok/s) que con 4 (13.4),
    6 (13.6) o 7 (7.9, inestable). Limitada por la memoria, no por los núcleos.
    El procesamiento del prompt es más rápido con 6, pero la regla era elegir
    la generación. Núcleo 7 sigue reservado para la app (taskset 0-6)."""
    return 2

def subir(ctx=2048, espera=90, quien=None):
    _touch()
    want = _modo_deseado()
    if vivo() and _modo_actual() == want: return True
    if vivo() and _modo_actual() != want:  # 13/11: rearrancar al cambiar CPU<->GPU
        try:
            pid = _pid_llm()
            if pid: os.kill(pid, signal.SIGTERM)
            for _ in range(40):
                time.sleep(0.25)
                if not vivo(): break
            else:
                if _pid_llm(): os.kill(_pid_llm(), signal.SIGKILL)
        except Exception: pass
    t0 = time.time(); f = _lock()
    try:
        if vivo() and _modo_actual() == want: return True
        pid = _pid_llm(); p = None
        if pid is None:
            p = subprocess.Popen(_args(ctx), stdout=open(os.path.join(W, "llm.log"), "a"), stderr=subprocess.STDOUT, start_new_session=True)
            _mio[0] = p
        for _ in range(espera * 2):
            time.sleep(0.5)
            if vivo():
                _reg({"evento": "carga", "seg": round(time.time() - t0, 1), "quien": quien or os.path.basename(sys.argv[0] or "?"), "nuevo": p is not None})
                _touch(); return True
            if p is not None and p.poll() is not None: break
            if p is None and _pid_llm() is None: break  # el que arrancaba murió
        _reg({"evento": "carga_fallida", "seg": round(time.time() - t0, 1), "quien": quien or os.path.basename(sys.argv[0] or "?")})
        # 13/11: si pedimos GPU y el proceso murió (p.ej. Turnip sin 16-bit storage), un reintento en CPU
        global FORCE_CPU_ONCE
        if want == "gpu" and not FORCE_CPU_ONCE:
            FORCE_CPU_ONCE = True
            try:
                pid = _pid_llm()
                if pid:
                    try: os.kill(pid, signal.SIGKILL)
                    except Exception: pass
            except Exception:
                pass
            if f:
                try: f.close()
                except Exception: pass
                f = None
            return subir(ctx=ctx, espera=espera, quien=quien)
        return False
    finally:
        if f: f.close()
asegurar = subir
def bajar():
    p = _mio[0]
    if p and p.poll() is None and procesando():  # 07/12 GROK: otro cliente está a media respuesta; lo descarga el watchdog tras 10 min sin uso
        p = None
    if p and p.poll() is None:
        p.terminate()
        try: p.wait(15)
        except Exception: p.kill()
    _mio[0] = None
    try: os.remove(os.path.join(W, "llm.wanted"))
    except Exception: pass
def _es_llm(pid):
    try: return os.path.basename(open(f"/proc/{pid}/cmdline", "rb").read().split(b"\0")[0].decode(errors="ignore")) == "llama-server"
    except Exception: return False
def descargar_si_inactivo(seg=INACTIVO_S):
    """Mata llama-server por PID exacto si lleva > seg sin pedidos y no está procesando. Devuelve un texto corto."""
    pid = _pid_llm()
    if not pid: return "no corre"
    try:  # 17/11 21:29 OK FitoGF: con prácticas en curso (reposo vivo) esperar ~30 min sin uso antes de descargar
        _rp = int(open(os.path.expanduser("~/waix/work/reposo.pid")).read().split()[0]); os.kill(_rp, 0); seg = max(seg, 1800)
    except Exception: pass
    idle = time.time() - ultima()
    if idle < seg: return f"en uso (último pedido hace {int(idle)} s)"
    f = _lock(bloquear=False)
    if not f: return "arrancando (lock tomado)"
    try:
        idle = time.time() - ultima()
        if idle < seg: return f"en uso (último pedido hace {int(idle)} s)"
        if procesando(): return "procesando un pedido"
        if not _es_llm(pid): return "el PID ya no es llama-server"
        rss = rss_mb(True); os.kill(pid, signal.SIGTERM)
        for _ in range(30):
            time.sleep(0.5)
            if not _es_llm(pid): break
        else:
            if _es_llm(pid): os.kill(pid, signal.SIGKILL)
        if _mio[0] and _mio[0].pid == pid: _mio[0] = None
        _reg({"evento": "descarga", "pid": pid, "idle_s": int(idle), "mb": rss})
        return f"descargado llama-server {pid} ({rss} MB, {int(idle)} s sin pedidos)"
    finally: f.close()
ULTIMA = {"finish": None, "tokens": 0, "maxt": 0, "cortada": False, "t": 0}  # cortes 11/11: datos de la última respuesta de chat()
def chat(messages, maxt=400, temp=0.2, to=240, grammar=None):  # 06/12 GROK: grammar (GBNF) opcional → salida con forma válida
    ULTIMA.update(finish=None, tokens=0, maxt=maxt, cortada=False, t=0)
    _touch()
    if not vivo() and not subir(quien="chat"): raise RuntimeError("llama-server no arrancó")
    d = json.dumps({"messages": messages, "max_tokens": maxt, "temperature": temp, "repeat_penalty": 1.15, "frequency_penalty": 0.3, **({"grammar": grammar} if grammar else {})}).encode()
    t0 = time.time()
    for intento in range(2):
        r = urllib.request.Request(URL + "/v1/chat/completions", d, {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=to) as f: j = json.loads(f.read().decode())
            break
        except urllib.error.URLError as ex:  # se descargó justo antes del pedido: lo levanto y reintento una vez
            if intento or isinstance(ex, urllib.error.HTTPError) or not subir(quien="chat-reintento"): raise
        finally: _touch()
    txt = (j["choices"][0]["message"].get("content") or "").strip()
    try:  # cortes 11/11 (OK usuario 07:55): ¿llegó al límite de tokens? (finish_reason «length» o tokens == max_tokens)
        _fin = j["choices"][0].get("finish_reason"); _ntok = int((j.get("usage") or {}).get("completion_tokens") or (j.get("timings") or {}).get("predicted_n") or 0)
        ULTIMA.update(finish=_fin, tokens=_ntok, maxt=maxt, cortada=(_fin == "length") if _fin else (_ntok > 0 and _ntok >= maxt), t=time.time())
    except Exception: ULTIMA.update(finish=None, tokens=0, maxt=maxt, cortada=False, t=time.time())
    try:
        import repeticion; txt = repeticion.cortar(txt)
    except Exception: pass
    return txt, round(time.time() - t0, 1)
def _pid_llm():
    """ram 10/11: PID de llama-server aunque lo haya lanzado el watchdog (argv[0] exacto, sin pgrep -f)."""
    p = _mio[0]
    if p and p.poll() is None: return p.pid
    for d in os.listdir("/proc"):
        if d.isdigit() and _es_llm(d): return int(d)
    return None
def pids_llm():
    return [int(d) for d in os.listdir("/proc") if d.isdigit() and _es_llm(d)]
def rss_mb(swap=False):
    """RSS en MB de llama-server (antes daba 0 si no lo lanzó este proceso); swap=True suma VmSwap."""
    try:
        pid = _pid_llm()
        if not pid: return 0
        st = open(f"/proc/{pid}/status").read(); kb = int(st.split("VmRSS:")[1].split()[0])
        if swap and "VmSwap:" in st: kb += int(st.split("VmSwap:")[1].split()[0])
        return kb // 1024
    except Exception: return 0
import urllib.error
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--subir"]: print("ok" if subir(quien="cli") else "falló")
    elif a[:1] == ["--descargar-inactivo"]: print(descargar_si_inactivo(int(a[1]) if len(a) > 1 else INACTIVO_S))
    else: print(json.dumps({"pids": pids_llm(), "vivo": vivo(), "procesando": procesando(), "idle_s": int(time.time() - ultima()), "rss_mb": rss_mb(True)}))
