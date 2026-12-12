#!/usr/bin/env python3
"""Waix mente colmena: varias IAs responden en paralelo y un juez compara. Solo stdlib."""
import json, os, sys, time, threading, urllib.request

TIMEOUT = 40
SYS = "Respondé en español, claro y conciso (máx. 150 palabras)."

def load_keys():
    p = os.path.expanduser("~/.waix/keys.env")
    if os.path.isfile(p):
        for line in open(p):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"\''))
    return {k: os.environ.get(k, "") for k in ("GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY")}

def _req(url, data=None, headers=None, timeout=TIMEOUT):
    h = {"Content-Type": "application/json", "User-Agent": "waix-colmena/1"}
    h.update(headers or {})
    body = json.dumps(data).encode() if data is not None else None
    with urllib.request.urlopen(urllib.request.Request(url, body, h), timeout=timeout) as r:
        return json.loads(r.read().decode())

_cache = {}
def _models(name, fn):
    if name not in _cache:
        try: _cache[name] = fn()
        except Exception: _cache[name] = []
    return _cache[name]

import re
def _ver(m):
    v = re.search(r"(\d+(?:\.\d+)?)", m); return float(v.group(1)) if v else 0.0
BAD = ("lite", "tts", "image", "guard", "safety", "whisper", "orpheus", "embed", "code", "nano", "mini", "small", "xs-", "2.6b", "vl")

def gemini_models(key):
    ms = _models("gemini", lambda: [m["name"].split("/")[-1] for m in _req(
        f"https://generativelanguage.googleapis.com/v1beta/models?key={key}&pageSize=200", timeout=15).get("models", [])
        if "generateContent" in m.get("supportedGenerationMethods", [])])
    fl = [m for m in ms if "flash" in m and not any(x in m for x in BAD)]
    fl.sort(key=lambda m: (_ver(m), "preview" not in m), reverse=True)
    return (fl + ["gemini-flash-latest"])[:4]

def groq_models(key):
    ms = _models("groq", lambda: [m["id"] for m in _req("https://api.groq.com/openai/v1/models",
        headers={"Authorization": f"Bearer {key}"}, timeout=15).get("data", [])])
    ok = [m for m in ms if not any(x in m.lower() for x in BAD + ("allam", "20b"))]
    ok.sort(key=lambda m: (0 if "llama" in m else 1 if "120b" in m else 2 if "qwen" in m else 3))
    return ok or ["llama-3.3-70b-versatile"]

OR_FALLBACK = ["deepseek/deepseek-chat-v3-0324:free", "qwen/qwen3-235b-a22b:free", "meta-llama/llama-3.3-70b-instruct:free"]
OR_PREF = ("deepseek/", "qwen/", "meta-llama/", "nvidia/nemotron-3-super", "nvidia/nemotron-3-ultra", "google/gemma-4-31b", "google/gemma", "mistralai/")
def openrouter_models():
    ms = _models("or", lambda: [m["id"] for m in _req("https://openrouter.ai/api/v1/models", timeout=15).get("data", [])
                                if m["id"].endswith(":free")])
    ms = [m for m in ms if not any(x in m for x in BAD)]
    rank = lambda m: next((i for i, p in enumerate(OR_PREF) if m.startswith(p)), 99)
    ms.sort(key=rank)
    return [m for m in ms if rank(m) < 99] + OR_FALLBACK + [m for m in ms if rank(m) == 99]

def try_models(models, call):
    """Prueba modelos en orden; devuelve (texto, modelo usado)."""
    err = None; t0 = time.time()
    for m in models:
        if time.time() - t0 > TIMEOUT: break
        try:
            t = call(m)
            if t: return t, m
        except Exception as e:
            err = e
            try: err = RuntimeError(f"{m}: {e} {e.read()[:120].decode(errors='ignore')}")
            except Exception: pass
    raise err or RuntimeError("sin respuesta")

def ask_gemini(key, model, prompt, system=SYS):
    r = _req(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
             {"systemInstruction": {"parts": [{"text": system}]}, "contents": [{"role": "user", "parts": [{"text": prompt}]}]})
    return "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"]).strip()

def ask_openai(url, key, model, prompt, system=SYS, extra=None):
    h = {"Authorization": f"Bearer {key}"}; h.update(extra or {})
    r = _req(url, {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                   "max_tokens": 1200, "temperature": 0.4}, h)
    return (r["choices"][0]["message"].get("content") or "").strip()

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
OR_URL = "https://openrouter.ai/api/v1/chat/completions"
OR_H = {"HTTP-Referer": "https://waix.local", "X-Title": "Waix Colmena"}

def _unused(slot, ia, model, fn):
    t = time.time()
    try:
        txt = fn(); ok = bool(txt)
    except Exception as e:
        txt, ok = f"(error: {str(e)[:160]})", False
    slot.update(ia=ia, model=model, text=txt or "(vacío)", ms=int((time.time() - t) * 1000), ok=ok)

def colmena(q):
    k = load_keys()
    jobs = []
    if k["GEMINI_API_KEY"]:
        jobs.append(("Gemini", gemini_models(k["GEMINI_API_KEY"]), lambda m: ask_gemini(k["GEMINI_API_KEY"], m, q)))
    if k["GROQ_API_KEY"]:
        jobs.append(("Groq", groq_models(k["GROQ_API_KEY"]), lambda m: ask_openai(GROQ_URL, k["GROQ_API_KEY"], m, q)))
    if k["OPENROUTER_API_KEY"]:
        c = openrouter_models()
        orf = lambda m: ask_openai(OR_URL, k["OPENROUTER_API_KEY"], m, q, extra=OR_H)
        jobs.append(("OpenRouter1", c[0::2], orf)); jobs.append(("OpenRouter2", c[1::2], orf))
    answers = [{} for _ in jobs]
    def run(slot, ia, models, call):
        t = time.time()
        try: txt, m, ok = *try_models(models, call), True
        except Exception as e: txt, m, ok = f"(error: {str(e)[:200]})", models[0] if models else "?", False
        slot.update(ia=ia, model=m, text=txt, ms=int((time.time() - t) * 1000), ok=ok)
    th = [threading.Thread(target=run, args=(answers[i], *j), daemon=True) for i, j in enumerate(jobs)]
    for t in th: t.start()
    for t in th: t.join(TIMEOUT * 2 + 10)
    for i, j in enumerate(jobs):
        if not answers[i]: answers[i] = dict(ia=j[0], model=j[1][0], text="(timeout)", ms=TIMEOUT * 1000, ok=False)
    good = [a for a in answers if a["ok"]]
    veredicto = "Ninguna IA respondió." if not good else judge(q, good, k)
    return {"question": q, "answers": answers, "veredicto": veredicto}

def judge(q, good, k):
    listing = "\n\n".join(f"### {a['ia']} ({a['model']}):\n{a['text']}" for a in good)
    p = (f"Pregunta: {q}\n\nRespuestas de varias IAs:\n{listing}\n\n"
         "Sos el juez de una mente colmena. En español y breve, con estas secciones:\n"
         "Consenso: ...\nDesacuerdos: ...\nPosible error: (qué IA y por qué, o 'ninguna')\nRespuesta final: ...")
    sysj = "Sos un juez imparcial y riguroso. Respondé en español."
    try:
        if k["GEMINI_API_KEY"]: return try_models(gemini_models(k["GEMINI_API_KEY"]), lambda m: ask_gemini(k["GEMINI_API_KEY"], m, p, sysj))[0]
    except Exception: pass
    try:
        if k["GROQ_API_KEY"]: return try_models(groq_models(k["GROQ_API_KEY"]), lambda m: ask_openai(GROQ_URL, k["GROQ_API_KEY"], m, p, sysj))[0]
    except Exception as e: return f"(juez falló: {str(e)[:120]})"
    return "(sin juez disponible)"

if __name__ == "__main__":
    q = " ".join(sys.argv[1:]).strip() or sys.stdin.read().strip()
    if not q: sys.exit("uso: colmena.py 'pregunta'  (--json para JSON)")
    js = q.startswith("--json ")
    r = colmena(q[7:] if js else q)
    if js: print(json.dumps(r, ensure_ascii=False, indent=1)); sys.exit()
    for a in r["answers"]:
        print(f"\n== {a['ia']} · {a['model']} · {a['ms']} ms · {'OK' if a['ok'] else 'FALLO'}\n{a['text']}")
    print("\n===== VEREDICTO =====\n" + r["veredicto"])
