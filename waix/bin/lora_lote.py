#!/usr/bin/env python3
"""lora_lote.py — 08/11 (OK usuario 15:10): junta ejemplos nuevos para el próximo lote LoRA y avisa con 50 o más.
NUNCA entrena ni activa nada: el lote siguiente necesita la prueba fija (modulos/lora_prueba.json) antes de activarse."""
import os, json, time, hashlib
H = os.path.expanduser
E = H("~/.waix/entrenamiento"); EST = os.path.join(E, "lora_lote.json"); OUT = H("~/waix/work/lora_lote_nuevo.jsonl")
UMBRAL = 50
def _estado():
    try: return json.load(open(EST))
    except Exception: return {"corte": 1794161400.0, "avisado": 0, "lote": "v3"}  # corte = datos tomados para el v2 (08/11 15:10)
# 09/11: filtro de ejemplos pobres (auto-generados con datos inventados o código que no hace la tarea)
import re as _re
_MALAS = ("nvidia", "gtx", "waixgf", "verifero", "reinoco", "paquets", "进", "bóxers", "neural core", "pkill", "(FitoGF), el asistente y cuerpo digital de fitogf (FitoGF)")
def _pobre(ms):
    try:
        q = ms[-2]["content"]; a = ms[-1]["content"]; al = a.lower()
        if any(m in al for m in _MALAS) and "sin pkill" not in al: return True
        f = _re.search(r"archivo\s+([\w.\-]+\.\w+)", q)
        if "```" in a and f and f.group(1) not in a: return True  # pide un archivo y el código ni lo nombra
    except Exception: return False
    return False
# 12/12 GROK: preguntas RESERVADAS de la prueba fija ampliada (modulos/lora_prueba_120_reservada.json): NUNCA entran a un lote de entrenamiento
def _reservadas():
    try:
        import json as _j
        return {" ".join(x["q"].lower().split()) for x in _j.load(open(H("~/waix/modulos/lora_prueba_120_reservada.json"), encoding="utf-8"))}
    except Exception: return set()
_RES = _reservadas()
def _es_reservada(ms):
    try: return " ".join(ms[-2]["content"].lower().split()) in _RES
    except Exception: return False
def juntar():
    s = _estado(); c = s["corte"]; vistos = set(); out = []
    def add(ms, fuente):
        if _pobre(ms): return
        if _es_reservada(ms): return
        k = hashlib.sha256(json.dumps(ms, ensure_ascii=False).encode()).hexdigest()
        if k not in vistos: vistos.add(k); out.append({"messages": ms, "fuente": fuente})
    try:
        for l in open(os.path.join(E, "dataset.jsonl"), encoding="utf-8"):
            try: d = json.loads(l)
            except Exception: continue
            if d.get("corregido") is True and d.get("t", 0) >= c: add(d["messages"], "certero")
    except Exception: pass
    try:
        for l in open(os.path.join(E, "lora_local_candidatos.jsonl"), encoding="utf-8"):
            try: r = json.loads(l)
            except Exception: continue
            if r.get("t", 0) >= c and not r.get("descartado") and (r.get("verificado") in ("normas_manual", "aprendido", "ejecutado_tel", "creador_dueno", "permiso_ok") or (r.get("parecido_ref") or 0) >= 0.6): add(r["messages"], r.get("tipo", "?"))
    except Exception: pass
    return s, out
def revisar(avisar=True):
    s, out = juntar()
    with open(OUT + ".tmp", "w", encoding="utf-8") as f:
        for x in out: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    os.replace(OUT + ".tmp", OUT)
    if avisar and len(out) >= UMBRAL and time.time() - s.get("avisado", 0) > 86400:
        try:
            import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from notify import notificar
            notificar(f"🧠 LoRA: hay {len(out)} ejemplos nuevos para el lote {s.get('lote','v3')} (en {OUT}). Falta entrenar y pasar la prueba fija antes de activar.", "tarea")
        except Exception: pass
        s["avisado"] = time.time(); json.dump(s, open(EST, "w"))
    return len(out)
if __name__ == "__main__":
    print("ejemplos nuevos:", revisar(avisar=False))
