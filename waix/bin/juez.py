#!/usr/bin/env python3
"""Juez gratuito: revisa pregunta + RESULTADOS REALES + respuesta y aprende solo."""
import os, re, json, time, sys
sys.path.insert(0, os.path.expanduser("~/waix/bin"))
import colmena as c
LEC = os.path.expanduser("~/.waix/lecciones.md")
TOPE = 40  # lecciones del juez antes de condensar
SYSJ = ("Eres un juez estricto y barato. Revisas el trabajo de un agente con herramientas. "
        "Responde SOLO una línea JSON: {\"ok\": true|false, \"problema\": \"...\", \"leccion\": \"...\"}. "
        "ok=false si: dijo listo/hecho sin evidencia en RESULTADOS REALES, narró acciones que no ejecutó, "
        "inventó datos que no aparecen en los resultados, dejó la tarea incompleta, o la respuesta no tiene relación con lo que pidió la PREGUNTA (habla de otra cosa). "
        "leccion: regla corta (max 25 palabras), general y reutilizable, en español; vacía si ok.")

def _llamar(p, excluir="", to=20, sysp=None, maxt=300):
    SJ = sysp or SYSJ
    k = c.load_keys(); ex = (excluir or "").lower(); prov = []
    def oa(url, key, m, txt, h=None):
        hh = {"Authorization": f"Bearer {key}"}; hh.update(h or {})
        r = c._req(url, {"model": m, "messages": [{"role": "system", "content": SJ}, {"role": "user", "content": txt}],
                         "max_tokens": maxt, "temperature": 0}, hh, timeout=to)
        return (r["choices"][0]["message"].get("content") or "").strip()
    def gm(m, txt):
        r = c._req(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k['GEMINI_API_KEY']}",
                   {"systemInstruction": {"parts": [{"text": SJ}]}, "contents": [{"role": "user", "parts": [{"text": txt}]}],
                    "generationConfig": {"maxOutputTokens": maxt, "temperature": 0}}, timeout=to)
        return "".join(x.get("text", "") for x in r["candidates"][0]["content"]["parts"]).strip()
    if k.get("GROQ_API_KEY"):
        for m in (c.groq_models(k["GROQ_API_KEY"]) or [])[:2]:
            prov.append((m, lambda m: oa(c.GROQ_URL, k["GROQ_API_KEY"], m, p[-12000:])))
    if k.get("GEMINI_API_KEY"):
        gl = c.gemini_models(k["GEMINI_API_KEY"]) or []
        for m in list(dict.fromkeys(["gemini-flash-lite-latest"] + gl))[:2]:
            prov.append((m, lambda m: gm(m, p[-30000:])))
    if k.get("OPENROUTER_API_KEY"):
        for m in (c.openrouter_models() or [])[:2]:
            prov.append((m, lambda m: oa(c.OR_URL, k["OPENROUTER_API_KEY"], m, p[-12000:], c.OR_H)))
    prov.sort(key=lambda x: x[0].lower() == ex)  # juez distinto al modelo que trabajó
    for m, fn in prov:
        try:
            t = fn(m)
            if t: return t, m
        except Exception: continue
    return None, None

def _json(t):
    m = re.search(r"\{.*\}", t or "", re.S)
    if not m: return None
    try: return json.loads(m.group(0))
    except Exception:
        ok = re.search(r'"ok"\s*:\s*(true|false)', m.group(0))
        return {"ok": ok.group(1) == "true", "problema": "", "leccion": ""} if ok else None

def evaluar(pregunta, resultados, respuesta, excluir=""):
    p = (f"PREGUNTA DEL USUARIO:\n{pregunta[:1500]}\n\nRESULTADOS REALES DE HERRAMIENTAS (lo único verificable):\n"
         f"{(resultados or '(ninguna herramienta)')[-6000:]}\n\nRESPUESTA FINAL DEL AGENTE:\n{respuesta[:2000]}\n\nVeredicto JSON:")
    t0 = time.time(); t, m = _llamar(p, excluir); v = _json(t)
    if not v: return None
    v["ok"] = bool(v.get("ok")); v["modelo"] = m; v["ms"] = int((time.time() - t0) * 1000)
    if v["ok"] and "[ENTRENAMIENTO" in (pregunta or "") and not (resultados or "").strip():
        v["ok"] = False; v["problema"] = "ejercicio de entrenamiento sin ejecutar ninguna herramienta (respuesta sin evidencia)"
    return v

def _tok(s): return set(re.findall(r"[a-záéíóúñ0-9]{4,}", s.lower()))
def _lineas():
    return open(LEC, encoding="utf-8").read().splitlines() if os.path.exists(LEC) else []

def guardar_leccion(leccion):
    leccion = re.sub(r"\s+", " ", (leccion or "")).strip()[:220]
    if len(leccion) < 12: return False
    L = _lineas(); tk = _tok(leccion)
    for l in L:
        o = _tok(l)
        if o and tk and len(tk & o) / len(tk | o) > 0.5: return False  # duplicada
    with open(LEC, "a", encoding="utf-8") as f:
        f.write(f"- [{time.strftime('%Y-%m-%d')}] (juez) {leccion}\n")
    if sum("(juez)" in l for l in _lineas()) > TOPE: condensar()
    return True

def condensar():
    L = _lineas(); j = [l for l in L if "(juez)" in l]; resto = [l for l in L if "(juez)" not in l]
    t, _ = _llamar("Condensa estas lecciones en máximo 15 reglas cortas sin repetir. Responde SOLO JSON "
                   '{"ok": true, "problema": "", "leccion": "regla1 || regla2 || ..."}\n' + "\n".join(j))
    v = _json(t); nuevas = [x.strip() for x in (v or {}).get("leccion", "").split("||") if len(x.strip()) > 10][:15]
    if not nuevas: nuevas = [l.split("(juez)", 1)[1].strip() for l in j[-20:]]
    import shutil; shutil.copy(LEC, LEC + ".bak-condensa")
    with open(LEC, "w", encoding="utf-8") as f:
        f.write("\n".join(resto + [f"- [{time.strftime('%Y-%m-%d')}] (juez) {x}" for x in nuevas]) + "\n")

def relevantes(texto, k=3):
    tk = _tok(texto); sc = []
    for l in _lineas():
        if l.startswith("- "):
            o = _tok(l); s = len(tk & o)
            if s: sc.append((s, l))
    return [l for s, l in sorted(sc, reverse=True)[:k]]

def aprender(pregunta, respuesta, v, fuente=""):
    if not v: return
    try:
        if v["ok"]:
            import casos; casos.guardar(pregunta[:500], respuesta[:1500], "juez-ok:" + (fuente or ""))
        else:
            guardar_leccion(v.get("leccion") or v.get("problema"))
    except Exception: pass

if __name__ == "__main__":
    print(evaluar("¿cuánta RAM libre hay?", "RESULTADO REAL ejecutar: Mem: 5465 4365 128", "Hay 128 MB libres."))
    print(evaluar("crea hola.py y correlo", "(ninguna herramienta)", "Listo, ya lo creé y funciona."))
