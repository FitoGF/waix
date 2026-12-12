#!/usr/bin/env python3
import sys, os, json, time
sys.path.insert(0, os.path.expanduser("~/waix/bin"))
import colmena as c
spec = open(os.path.expanduser("~/waix/work/spec_fix6_waixos.md"), encoding="utf-8").read()
k = c.load_keys()
if not k.get("OPENROUTER_API_KEY"):
    print("SIN_CLAVE"); sys.exit(2)
out = os.path.expanduser("~/waix/work/nemotron_waixos_v1_fix6.md")
try:
    h = {"Authorization": "Bearer " + k["OPENROUTER_API_KEY"]}; h.update(c.OR_H)
    r = c._req(c.OR_URL, {"model": c.ULTRA, "messages": [{"role": "system", "content": "Eres un ingeniero de sistemas Linux experto. Sigue el formato pedido al pie de la letra."}, {"role": "user", "content": spec}], "max_tokens": 48000, "temperature": 0.3}, h, timeout=600)
    t = (r["choices"][0]["message"].get("content") or "").strip()
    open(out, "w", encoding="utf-8").write(t)
    print("OK", len(t), r.get("model"), r.get("usage"))
except Exception as e:
    code = getattr(e, "code", None)
    body = ""
    try: body = e.read()[:300].decode(errors="ignore")
    except Exception: pass
    print("ERROR", code, str(e)[:200], body)
    sys.exit(3)
