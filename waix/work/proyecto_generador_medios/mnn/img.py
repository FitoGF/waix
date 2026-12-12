# 10/11: prueba MNN SD1.5. Uso: python img.py <backend 3|0> <latente 32|64> <salida.jpg>
import subprocess, sys, time, os, json
B, L, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
H = os.path.expanduser; D = H("~/waix/work/proyecto_generador_medios/mnn"); M = H("~/waix/modelos/imagen/sd15_mnn")
P = "flat vector cartoon vignette, friendly round guild mascot ant holding a tiny glowing seed, bright pastel colors, thick outlines, simple background"
env = dict(os.environ, LD_LIBRARY_PATH=D + ":/vendor/lib64:" + os.environ.get("PREFIX", "") + "/lib", SD_LATENT=L)
def mavail():
    return {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}["MemAvailable"] // 1024
log = open(OUT + ".log", "w"); t0 = time.time()
p = subprocess.Popen([D + "/diffusion_demo", M, "0", "0", B, "10", "42", OUT, P], cwd=D, env=env, stdout=log, stderr=subprocess.STDOUT)
pico = 0; minav = mavail(); av0 = minav
while p.poll() is None:
    try:
        for l in open(f"/proc/{p.pid}/status"):
            if l.startswith("VmHWM"): pico = max(pico, int(l.split()[1]) // 1024)
    except Exception: pass
    minav = min(minav, mavail()); time.sleep(0.5)
r = {"backend": "OpenCL" if B == "3" else "CPU", "latente": int(L), "px": int(L) * 8, "rc": p.returncode, "seg": round(time.time() - t0, 1),
     "pico_rss_mb": pico, "ram_disp_antes_mb": av0, "ram_disp_min_mb": minav, "imagen": OUT if os.path.exists(OUT) else None}
log.close(); r["log_cola"] = open(OUT + ".log", errors="ignore").read()[-600:]
open(H("~/waix/work/medios/mnn_pruebas.jsonl"), "a").write(json.dumps(r, ensure_ascii=False) + "\n"); print(json.dumps(r, ensure_ascii=False))
