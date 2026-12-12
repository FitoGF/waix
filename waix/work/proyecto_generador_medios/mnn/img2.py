# 10/11 06:xx: prueba MNN SD1.5 con guardia de memoria. Uso: python img2.py <backend 3|0> <latente> <pasos> <salida.jpg> [min_mb]
import subprocess, sys, time, os, json, signal
B, L, N, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]; MIN = int(sys.argv[5]) if len(sys.argv) > 5 else 300
H = os.path.expanduser; D = H("~/waix/work/proyecto_generador_medios/mnn"); M = H("~/waix/modelos/imagen/sd15_mnn")
P = "flat vector cartoon vignette, friendly round guild mascot ant holding a tiny glowing seed, bright pastel colors, thick outlines, simple background"
env = dict(os.environ, LD_LIBRARY_PATH=D + ":/vendor/lib64:" + os.environ.get("PREFIX", "") + "/lib", SD_LATENT=L)
def mavail():
    return {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}["MemAvailable"] // 1024
log = open(OUT + ".log", "w"); t0 = time.time()
p = subprocess.Popen([D + "/diffusion_demo", M, "0", "0", B, N, "42", OUT, P], cwd=D, env=env, stdout=log, stderr=subprocess.STDOUT)
pico = 0; av0 = mavail(); minav = av0; abortado = False
while p.poll() is None:
    try:
        for l in open(f"/proc/{p.pid}/status"):
            if l.startswith("VmHWM"): pico = max(pico, int(l.split()[1]) // 1024)
    except Exception: pass
    a = mavail(); minav = min(minav, a)
    if a < MIN:
        abortado = True; os.kill(p.pid, signal.SIGKILL); p.wait(); break
    time.sleep(0.2)
r = {"backend": "OpenCL" if B == "3" else "CPU", "px": int(L) * 8, "pasos": int(N), "rc": p.returncode, "abortado_por_memoria": abortado,
     "seg": round(time.time() - t0, 1), "pico_rss_mb": pico, "ram_disp_antes_mb": av0, "ram_disp_min_mb": minav,
     "imagen": OUT if os.path.exists(OUT) else None, "t": time.strftime("%H:%M:%S")}
log.close(); r["log_cola"] = open(OUT + ".log", errors="ignore").read()[-500:]
open(H("~/waix/work/medios/mnn_pruebas.jsonl"), "a").write(json.dumps(r, ensure_ascii=False) + "\n"); print(json.dumps(r, ensure_ascii=False), flush=True)
sys.exit(0 if (r["imagen"] and p.returncode == 0) else 1)
