# 10/11: generador de imagen local (bk-sdm-tiny + TAESD, MNN CPU) con guardia de memoria.
# Config por defecto elegida en la matriz de ajustes del 10/11 (ETAPA 1): 384 px, 15 pasos, CFG 7.5, prompt negativo, relleno EOS, ids CLIP de clip_tok.py (SD_IDS_FILE), CPU.
# Uso: python img3.py [backend 0|3] [latente 48] [pasos 15] [salida.jpg] [min_mb 300] ["prompt"]
# Variables: MODELO_IMG (carpeta del modelo; por defecto ~/waix/modelos/imagen/bksdm_tiny_taesd_<px>), SD_CFG, SD_NEG ("" = sin negativo).
import subprocess, sys, time, os, json, signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import clip_tok  # ids CLIP correctos (el tokenizer.mtok de MNN falla)
A = sys.argv[1:] + [None] * 6
B = A[0] or "0"; L = A[1] or "48"; N = A[2] or "15"
OUT = A[3] or os.path.expanduser(f"~/waix/work/medios/img_{time.strftime('%Y%m%d_%H%M%S')}.jpg"); MIN = int(A[4] or 300)
H = os.path.expanduser; D = H("~/waix/work/proyecto_generador_medios/mnn")
M = H(os.environ.get("MODELO_IMG", f"~/waix/modelos/imagen/bksdm_tiny_taesd_{int(L) * 8}"))
P = A[5] or "comic book style, clean ink lines, flat colors, a round friendly beetle creature with glowing antennae, cute, simple background"
NEG = "blurry, noisy, deformed, extra limbs, text, watermark, photo, realistic"
env = dict(os.environ, LD_LIBRARY_PATH=D + ":/vendor/lib64:" + os.environ.get("PREFIX", "") + "/lib", SD_LATENT=L, SD_CFG=os.environ.get("SD_CFG", "7.5"))
env["SD_NEG"] = os.environ.get("SD_NEG", NEG)
if not env["SD_NEG"]: del env["SD_NEG"]
IDF = OUT + ".ids"; open(IDF, "w").write(" ".join(map(str, clip_tok.encode(env.get("SD_NEG", "")) + clip_tok.encode(P))))
if os.environ.get("SD_TOK_MNN") != "1": env["SD_IDS_FILE"] = IDF  # SD_TOK_MNN=1 vuelve al tokenizador interno (malo)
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
r = {"backend": "OpenCL" if B == "3" else "CPU", "px": int(L) * 8, "pasos": int(N), "cfg": float(env["SD_CFG"]), "neg": "SD_NEG" in env, "rc": p.returncode,
     "abortado_por_memoria": abortado, "seg": round(time.time() - t0, 1), "pico_rss_mb": pico, "ram_disp_antes_mb": av0, "ram_disp_min_mb": minav,
     "modelo": M, "imagen": OUT if os.path.exists(OUT) else None, "t": time.strftime("%H:%M:%S")}
log.close(); r["log_cola"] = open(OUT + ".log", errors="ignore").read()[-500:]
open(H("~/waix/work/medios/mnn_pruebas.jsonl"), "a").write(json.dumps(r, ensure_ascii=False) + "\n"); print(json.dumps(r, ensure_ascii=False), flush=True)
sys.exit(0 if (r["imagen"] and p.returncode == 0) else 1)
