#!/usr/bin/env python3
import os
import json
import time
import math
import re
import unicodedata
from collections import Counter

DEFAULT_CASOS_PATH = os.path.expanduser("~/.waix/casos.jsonl")

def normalizar(texto):
    if not texto:
        return []
    sin_acentos = unicodedata.normalize('NFKD', str(texto)).encode('ASCII', 'ignore').decode('utf-8')
    return re.findall(r'[a-z0-9]{3,}', sin_acentos.lower())

def guardar(problema, solucion, fuente, archivo=DEFAULT_CASOS_PATH):
    os.makedirs(os.path.dirname(os.path.abspath(archivo)), exist_ok=True)
    registro = {
        "ts": int(time.time()),
        "problema": problema,
        "solucion": solucion,
        "fuente": fuente
    }
    with open(archivo, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro

def buscar(consulta, k=3, archivo=DEFAULT_CASOS_PATH):
    if not os.path.exists(archivo):
        return []

    casos = []
    with open(archivo, "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            try:
                casos.append(json.loads(linea))
            except Exception:
                continue

    if not casos:
        return []

    q_tokens = normalizar(consulta)
    if not q_tokens:
        return []

    doc_tokens = [normalizar(c.get("problema", "")) for c in casos]
    n_docs = len(casos)

    df = Counter()
    for d in doc_tokens:
        for term in set(d):
            df[term] += 1

    vocab = set(q_tokens)
    idf = {}
    for term in vocab:
        df_term = df.get(term, 0)
        idf[term] = math.log((1 + n_docs) / (1 + df_term)) + 1.0

    q_counter = Counter(q_tokens)
    q_vec = {t: (cnt / len(q_tokens)) * idf[t] for t, cnt in q_counter.items()}
    q_norm = math.sqrt(sum(v * v for v in q_vec.values()))
    if q_norm == 0:
        return []

    puntuados = []
    for idx, (caso, d_toks) in enumerate(zip(casos, doc_tokens)):
        if not d_toks:
            continue
        d_counter = Counter(d_toks)
        doc_vec = {}
        for t in set(d_toks):
            if t in idf:
                doc_vec[t] = (d_counter[t] / len(d_toks)) * idf[t]
            else:
                doc_vec[t] = (d_counter[t] / len(d_toks)) * (math.log((1 + n_docs) / (1 + df[t])) + 1.0)

        d_norm = math.sqrt(sum(v * v for v in doc_vec.values()))
        if d_norm == 0:
            continue

        dot = sum(q_vec.get(t, 0) * doc_vec.get(t, 0) for t in q_vec)
        cos_sim = dot / (q_norm * d_norm)
        if cos_sim > 0.1:
            res_caso = dict(caso)
            res_caso["score"] = round(cos_sim, 4)
            puntuados.append((cos_sim, res_caso))

    puntuados.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in puntuados[:k]]

if __name__ == "__main__":
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w+", delete=False) as tmp:
        tmp_file = tmp.name

    try:
        guardar("Fallo de edge-tts por rate parameter error sintaxis", "Usar -8% y comillas adecuadas", "tts", archivo=tmp_file)
        guardar("Error OOM al arrancar llama-server en Termux", "Cambiar modelo a 0.5B", "watchdog", archivo=tmp_file)
        res = buscar("edge-tts rate error", k=3, archivo=tmp_file)
        print(f"TEST_RESULTS_COUNT: {len(res)}")
        if res:
            print(f"TOP_PROBLEMA: {res[0].get('problema')}")
            print(f"TOP_SCORE: {res[0].get('score')}")
            assert "edge-tts" in res[0].get("problema", "").lower(), "El primer resultado debe ser el de edge-tts"
            print("TEST_STATUS: SUCCESS")
        else:
            print("TEST_STATUS: FAILED")
    finally:
        if os.path.exists(tmp_file):
            os.remove(tmp_file)
