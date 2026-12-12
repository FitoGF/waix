#!/usr/bin/env python3
"""Waix mente colmena: varias IAs responden en paralelo y un juez compara. Solo stdlib."""
import json, os, sys, time, threading, urllib.request

TIMEOUT = 40
SYS = "Responde en español neutro, sin voseo, claro y conciso (máx. 150 palabras)."
# 04/11 (OK usuario): enfriar proveedores con 402 (sin créditos) ~6 h
COOLF = os.path.expanduser("~/.waix/colmena_cool.json")
COOL_402 = 6 * 3600
COOL_429 = 15 * 60
def _cool_load():
    try: return json.load(open(COOLF))
    except Exception: return {}
def cool_ok(name):
    return _cool_load().get(name, 0) < time.time()
def cool_set(name, secs=COOL_402):
    d = _cool_load(); d[name] = time.time() + secs
    try: json.dump(d, open(COOLF, "w"))
    except Exception: pass
def _es402(e): return "402" in str(e)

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

OR_FALLBACK = ["nvidia/nemotron-3.5-lightning:free", "nvidia/nemotron-3.5-super-vl:free", "deepseek/deepseek-chat-v3-0324:free", "qwen/qwen3-235b-a22b:free", "meta-llama/llama-3.3-70b-instruct:free"]
# 05/12 (OK FitoGF; reintento 21:15): Lightning y Super VL :free de NVIDIA.
# Super VL admite imagen/video; la ruta de visión (media.py) los prioriza si aparecen.
# 12/12 (OK FitoGF 10:40): Nemotron 3 Ultra :free (550B) sube al 3.er lugar de preferencia y es el primero para pistas difíciles (WaixOS).
OR_PREF = ("nvidia/nemotron-3.5-lightning", "nvidia/nemotron-3.5-super-vl", "nvidia/nemotron-3-ultra", "deepseek/", "qwen/", "meta-llama/", "nvidia/nemotron-3-super", "nvidia/nemotron-3-ultra", "google/gemma-4-31b", "google/gemma", "mistralai/")
ULTRA = "nvidia/nemotron-3-ultra-550b-a55b:free"
def pista_dificil(prompt, system=SYS, max_tokens=2500):
    """12/12: pistas para proyectos difíciles (p. ej. WaixOS): Nemotron 3 Ultra primero; si falla, los siguientes de OpenRouter.
    Devuelve (texto, modelo). Lanza excepción si todos fallan (el llamador cae a Groq/Gemini)."""
    k = load_keys()
    if not k.get("OPENROUTER_API_KEY"): raise RuntimeError("sin clave OpenRouter")
    ms = [ULTRA] + [m for m in openrouter_models() if m != ULTRA][:3]
    return try_models(ms, lambda m: ask_openai(OR_URL, k["OPENROUTER_API_KEY"], m, prompt, system, extra=OR_H, max_tokens=max_tokens))

def openrouter_models():
    raw = _models("or", lambda: [m["id"] for m in _req("https://openrouter.ai/api/v1/models", timeout=15).get("data", [])
                                if m["id"].endswith(":free")])
    pref = lambda m: any(m.startswith(p) for p in OR_PREF)
    ms = [m for m in raw if pref(m) or not any(x in m for x in BAD)]  # preferidos (p. ej. Super VL) no caen por el filtro "vl"
    rank = lambda m: next((i for i, p in enumerate(OR_PREF) if m.startswith(p)), 99)
    ms.sort(key=rank)
    # sin duplicar los de reserva
    seen, out = set(), []
    for m in [x for x in ms if rank(x) < 99] + OR_FALLBACK + [x for x in ms if rank(x) == 99]:
        if m not in seen:
            seen.add(m); out.append(m)
    return out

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

def ask_openai(url, key, model, prompt, system=SYS, extra=None, max_tokens=1200):
    h = {"Authorization": f"Bearer {key}"}; h.update(extra or {})
    r = _req(url, {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                   "max_tokens": max_tokens, "temperature": 0.4}, h)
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

def _con_ctx(q, conv="", objetivo=""):
    if not conv: return q
    return (f"HISTORIAL RECIENTE (solo contexto):\n{conv[-4000:]}\n\n" + (f"OBJETIVO ACTUAL: {objetivo}\n\n" if objetivo else "")
            + f"MENSAJE ACTUAL (responde a esto usando el historial):\n{q}")
def colmena(q, conv="", objetivo=""):
    k = load_keys()
    jobs = []
    qq = q; q = _con_ctx(q, conv, objetivo)
    if k["GEMINI_API_KEY"] and cool_ok("Gemini"):
        jobs.append(("Gemini", gemini_models(k["GEMINI_API_KEY"]), lambda m: ask_gemini(k["GEMINI_API_KEY"], m, q)))
    if k["GROQ_API_KEY"] and cool_ok("Groq"):
        jobs.append(("Groq", groq_models(k["GROQ_API_KEY"]), lambda m: ask_openai(GROQ_URL, k["GROQ_API_KEY"], m, q)))
    if k["OPENROUTER_API_KEY"]:
        c = openrouter_models()
        orf = lambda m: ask_openai(OR_URL, k["OPENROUTER_API_KEY"], m, q, extra=OR_H)
        if cool_ok("OpenRouter1"): jobs.append(("OpenRouter1", c[0::2], orf))
        if cool_ok("OpenRouter2"): jobs.append(("OpenRouter2", c[1::2], orf))
    # 09/12 (OK FitoGF 11:49): sin cupo propio. La colmena ya no limita consultas por contador diario
    # (antes: cupo.puede_usar con WAIX_CUPO_LIM=60 y reserva 25 %). Solo se respeta el enfriamiento
    # cuando el propio proveedor responde 402/429 (ver cool_set más abajo).
    if os.environ.get("WAIX_SIMULAR_APIS_AGOTADAS") == "1":  # prueba: todas las APIs responden 429
        def _agotada(m): raise RuntimeError("HTTP Error 429: Too Many Requests (simulado)")
        jobs = [(ia, ms, _agotada) for ia, ms, _c in jobs]
    answers = [{} for _ in jobs]
    def run(slot, ia, models, call):
        t = time.time()
        try: txt, m, ok = *try_models(models, call), True
        except Exception as e:
            txt, m, ok = f"(error: {str(e)[:200]})", models[0] if models else "?", False
            if ia == "Gemini" and _es402(e): cool_set("Gemini")
            try:  # 09/12: 429 real del proveedor → enfriamiento corto (15 min) de esa IA
                if "429" in str(e) and os.environ.get("WAIX_SIMULAR_APIS_AGOTADAS") != "1":
                    cool_set(ia, COOL_429)
            except Exception: pass
            try:
                import cupo as _CU
                _cf = os.path.expanduser("~/.waix/cupo_estado.json")
                try: _cst = json.load(open(_cf, encoding="utf-8"))
                except Exception: _cst = {}
                _fam = "gemini" if ia == "Gemini" else ("groq" if ia == "Groq" else "openrouter")
                _code = 402 if _es402(e) else (429 if "429" in str(e) else None)
                if _code:
                    _CU.senal(_cst, _fam, _code)
                    try: json.dump(_cst, open(_cf, "w", encoding="utf-8"), ensure_ascii=False)
                    except Exception: pass
            except Exception:
                pass
        slot.update(ia=ia, model=m, text=txt, ms=int((time.time() - t) * 1000), ok=ok)
    th = [threading.Thread(target=run, args=(answers[i], *j), daemon=True) for i, j in enumerate(jobs)]
    for t in th: t.start()
    for t in th: t.join(TIMEOUT * 2 + 10)
    for i, j in enumerate(jobs):
        if not answers[i]: answers[i] = dict(ia=j[0], model=j[1][0], text="(timeout)", ms=TIMEOUT * 1000, ok=False)
    good = [a for a in answers if a["ok"]]
    if not good and os.environ.get("WAIX_COLMENA_WEB", "1") != "0":  # 09/12 OK FitoGF: chat web solo si fallan TODAS las APIs
        try:
            import colmena_web as _CW
            _w = _CW.consultar(q); answers.append(_w)
            if _w["ok"]: good = [_w]
        except Exception as _e:
            answers.append(dict(ia="ChatWeb", model="duck.ai", text=f"(error: {str(_e)[:160]})", ms=0, ok=False))
    answers = [a for a in answers if not (a["ia"] == "Gemini" and not a["ok"] and "402" in a["text"])]
    veredicto = "Ninguna IA respondió." if not good else (good[0]["text"] if good[0]["ia"] == "ChatWeb" else judge(q, good, k))
    return {"question": qq, "answers": answers, "veredicto": veredicto}

def judge(q, good, k):
    listing = "\n\n".join(f"### {a['ia']} ({a['model']}):\n{a['text']}" for a in good)
    p = (f"Pregunta: {q}\n\nRespuestas de varias IAs:\n{listing}\n\n"
         "Eres el juez de una mente colmena. Si hay historial, juzga según el OBJETIVO ACTUAL. En español neutro, sin voseo, y breve, con estas secciones:\n"
         "Consenso: ...\nDesacuerdos: ...\nPosible error: (qué IA y por qué, o 'ninguna')\nRespuesta final: ...")
    sysj = "Eres un juez imparcial y riguroso. Responde en español neutro, sin voseo."
    try:
        if k["GEMINI_API_KEY"] and cool_ok("Gemini"): return try_models(gemini_models(k["GEMINI_API_KEY"]), lambda m: ask_gemini(k["GEMINI_API_KEY"], m, p, sysj))[0]
    except Exception as e:
        if _es402(e): cool_set("Gemini")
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
