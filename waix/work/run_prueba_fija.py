#!/usr/bin/env python3
"""Prueba fija local (22 preguntas) contra llama-server en 127.0.0.1:PORT."""
import json, re, subprocess, urllib.request, os, time, sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
TAG = sys.argv[2] if len(sys.argv) > 2 else time.strftime("%Y%m%d_%H%M")
OUT = os.path.expanduser(sys.argv[3] if len(sys.argv) > 3 else f"~/waix/work/lora_prueba_fija_{TAG}.json")
T = json.load(open(os.path.expanduser("~/waix/modulos/lora_prueba.json")))
SYS_CHAT = "Eres Waix, el cuerpo local del Pixel. Español breve y útil. Responde siempre en español neutro, tratando de tú y sin voseo."
SYS_CODE = "Eres Waix, un agente en Termux (Android). Responde SOLO con un bloque de código ```{l} ... ``` que resuelva la tarea, imprimiendo exactamente la salida pedida, sin explicaciones."

def gen(s, q):
    d = json.dumps({
        "messages": [{"role": "system", "content": s}, {"role": "user", "content": q}],
        "max_tokens": 160, "temperature": 0, "repeat_penalty": 1.1,
    }).encode()
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", d, {"Content-Type": "application/json"})
    j = json.loads(urllib.request.urlopen(r, timeout=180).read())
    a = j["choices"][0]["message"]["content"]
    return a, j.get("timings") or j.get("usage") or {}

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

R = []
t0 = time.time()
for i, x in enumerate(T, 1):
    s = SYS_CODE.format(l=x["t"]) if "out" in x else SYS_CHAT
    tm = {}
    try:
        a, tm = gen(s, x["q"])
        good = ok(x, a)
    except Exception as e:
        a = str(e)
        good = False
    R.append({"t": x["t"], "q": x["q"], "ok": good, "a": a[:240], "timings": tm})
    print("%02d/22 %s %s | %s" % (i, x["t"], "OK" if good else "NO", x["q"][:50]), flush=True)

por = {}
for r in R:
    por.setdefault(r["t"], [0, 0])
    por[r["t"]][1] += 1
    if r["ok"]:
        por[r["t"]][0] += 1

adapt = open(os.path.expanduser("~/waix/models/lora/activo.txt")).read().strip()
res = {
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "tag": TAG,
    "port": PORT,
    "adaptador": adapt,
    "puntaje": "%d/%d" % (sum(1 for r in R if r["ok"]), len(R)),
    "seg": round(time.time() - t0, 1),
    "por_tema": {k: "%d/%d" % (v[0], v[1]) for k, v in por.items()},
    "detalle": R,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
print("RESUMEN", res["puntaje"], res["por_tema"], "seg", res["seg"], "->", OUT)
