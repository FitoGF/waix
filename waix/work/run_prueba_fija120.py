#!/usr/bin/env python3
"""Prueba fija ampliada (12/12/2026): 22 originales (base) + preguntas nuevas visibles + preguntas RESERVADAS (nunca usar para entrenar).
Uso: python work/run_prueba_fija120.py PUERTO TAG [SALIDA.json]"""
import json, re, subprocess, urllib.request, os, time, sys
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
TAG = sys.argv[2] if len(sys.argv) > 2 else time.strftime("%Y%m%d_%H%M")
OUT = os.path.expanduser(sys.argv[3] if len(sys.argv) > 3 else f"~/waix/work/lora_prueba_fija120_{TAG}.json")
M = os.path.expanduser("~/waix/modulos/")
T = []
for x in json.load(open(M + "lora_prueba.json")): x["grupo"] = "base"; T.append(x)
T += json.load(open(M + "lora_prueba_120.json"))
T += json.load(open(M + "lora_prueba_120_reservada.json"))
SYS_CHAT = "Eres Waix, el cuerpo local del Pixel. Español breve y útil. Responde siempre en español neutro, tratando de tú y sin voseo."
SYS_CODE = "Eres Waix, un agente en Termux (Android). Responde SOLO con un bloque de código ```{l} ... ``` que resuelva la tarea, imprimiendo exactamente la salida pedida, sin explicaciones."
REPS = int(os.environ.get("REPS", "1"))
LIMPIAR = os.environ.get("LIMPIAR", "0") == "1"  # 12/12 GROK: colmena (3 de 4) pidio ranura limpia entre preguntas
def gen(s, q):
    d = json.dumps({"messages": [{"role": "system", "content": s}, {"role": "user", "content": q}], "max_tokens": 160, "temperature": 0, "repeat_penalty": 1.1, **({"cache_prompt": False} if LIMPIAR else {})}).encode()
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", d, {"Content-Type": "application/json"})
    j = json.loads(urllib.request.urlopen(r, timeout=180).read())
    return j["choices"][0]["message"]["content"]
def run(l, c):
    cmd = {"bash": ["bash", "-c"], "python": ["python", "-c"], "javascript": ["node", "-e"]}[l]
    try:
        return subprocess.run(["timeout", "5"] + cmd + [c], capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=os.path.expanduser("~/waix/sandbox")).stdout.strip()
    except Exception:
        return ""
def ok(x, a):
    if "out" in x:
        c = re.search(r"```[ \t]*[A-Za-z0-9_+-]*[ \t]*\r?\n(.*?)```", a, re.S)
        return bool(c) and run(x["t"], c.group(1)) == x["out"]
    t = a.lower()
    return all(k in t for k in x.get("all", [])) and (not x.get("any") or any(k in t for k in x["any"])) and not any(k in t for k in x.get("none", [])) and not (x.get("bad") and re.search(x["bad"], t))
Rr = []; t0 = time.time()
for i, x in enumerate(T, 1):
    s = SYS_CODE.format(l=x["t"]) if "out" in x else SYS_CHAT
    try:
        a = gen(s, x["q"]); good = ok(x, a)
    except Exception as e:
        a = str(e); good = False
    Rr.append({"g": x["grupo"], "t": x["t"], "q": x["q"], "ok": good, "a": a[:240]})
    print("%03d/%d %s %s %s | %s" % (i, len(T), x["grupo"][:3], x["t"], "OK" if good else "NO", x["q"][:50]), flush=True)
def sc(f):
    L = [r for r in Rr if f(r)]; return "%d/%d" % (sum(r["ok"] for r in L), len(L))
por_g = {g: sc(lambda r, g=g: r["g"] == g) for g in ("base", "visible", "reservada")}
por_t = {t: sc(lambda r, t=t: r["t"] == t) for t in sorted({r["t"] for r in Rr})}
adapt = open(os.path.expanduser("~/waix/models/lora/activo.txt")).read().strip()
res = {"fecha": time.strftime("%Y-%m-%d %H:%M:%S"), "tag": TAG, "adaptador": adapt, "puntaje": sc(lambda r: True), "por_grupo": por_g, "por_tema": por_t, "seg": round(time.time() - t0, 1), "detalle": Rr}
json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
print("RESUMEN", res["puntaje"], por_g, por_t, "seg", res["seg"], "->", OUT)
