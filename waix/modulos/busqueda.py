"""Búsqueda por sentido en los diccionarios de Waix (06/12 GROK, «que encuentre por sentido y no solo por palabras exactas»).
Índice APARTE y reconstruible; los diccionarios no se tocan.
 - Fase A: SQLite FTS5 + BM25 (acentos, plurales, CamelCase) -> ~/waix/modulos/busqueda.sqlite (se rehace solo si cambia algún diccionario).
 - Fase B: vectores de embeddinggemma-300M (Q8, 768d, float16) en ~/waix/modulos/busqueda_vec.sqlite (por hash del texto, así solo se embeben las entradas nuevas).
   El embedder es un llama-server --embeddings (puerto 8091, --no-repack: ~65 MB de RAM propia) que se arranca solo cuando hace falta
   y se apaga a los 15 min (timeout). Sin él, las consultas ya vistas usan su vector guardado y las nuevas usan solo BM25.
 - Híbrido: coseno + 0.05 * BM25 normalizado. Todo está envuelto: si algo falla, quien llama sigue con el camino viejo."""
import hashlib, json, os, re, socket, sqlite3, subprocess, time, urllib.request
H = os.path.expanduser
MOD = H("~/waix/modulos"); IDX = os.path.join(MOD, "indice.json"); DB = os.path.join(MOD, "busqueda.sqlite"); VDB = os.path.join(MOD, "busqueda_vec.sqlite")
PORT = 8091; EMB_SH = H("~/waix/bin/embedder.sh"); LOCK = H("~/waix/work/embedder.lock"); DIM = 768; ALFA = 0.05
SKIP = {"intenciones", "arquitectura_proyectos", "investigar"}
STOP = set("""a al algo ante con como cual cuales cuando de del desde donde el ella en entre era es esa ese eso esta este esto estoy fue ha hacer hay la las le les lo los me mi mis mucho muy nada ni no nos o otro para pero por porque que quien quiero se si sin sobre su sus te tengo tu tus un una uno unos unas y ya yo puedo puede necesito quisiera favor dame dime sabes hago hace haz
the and for not with from that this you are was has have its into out can how what when where which who why will would use used""".split())
def _sa(s): return (s or "").lower().translate(str.maketrans("áéíóúüñ", "aeiouun"))
_SUF = ("aciones", "iciones", "amiento", "imiento", "mente", "ciones", "cion", "iendo", "ando", "ados", "adas", "idos", "idas", "ado", "ada", "ido", "ida", "ing", "ed", "es", "os", "as", "ar", "er", "ir", "s")
def _stem(w):
    if len(w) <= 4: return w
    for s in _SUF:
        if w.endswith(s) and len(w) - len(s) >= 4: return w[:-len(s)]
    return w
def tokens(texto, quitar_stop=True):
    t = _sa(re.sub(r"([a-z])([A-Z])", r"\1 \2", texto or ""))
    return [_stem(w) for w in re.findall(r"[a-z0-9]+", t) if not (quitar_stop and (w in STOP or len(w) < 2))]
def _unesc(s): return re.sub(r"\\(.)", r"\1", s or "")
def emb_text(e):
    """Texto que se embebe (formato de documento de embeddinggemma)."""
    if "pattern" in e and "name" not in e:
        return "title: %s | text: %s %s" % (_unesc(str(e.get("pattern", "")))[:120], str(e.get("cause", ""))[:200], str(e.get("fix", ""))[:200])
    return "title: %s | text: %s %s %s" % (str(e.get("name", ""))[:80], str(e.get("module", "")), str(e.get("does", ""))[:350], " ".join(k for k in e.get("keywords", []) if isinstance(k, str))[:100])
def _linea(stem, e):
    if "pattern" in e and "name" not in e:
        s = "%s: %s: %s Arreglo: %s" % (stem.upper(), _unesc(str(e.get("pattern", "")))[:60], e.get("cause", ""), e.get("fix", ""))
    elif stem.startswith(("biblioteca_", "conectores", "buenas_practicas", "diccionario_normas")):
        s = "%s: %s: %s" % (stem.replace("biblioteca_", "").upper(), e.get("name", ""), e.get("does", ""))
    else:
        s = "%s: %s.%s(%s): %s" % (stem.upper(), e.get("module", ""), e.get("name", ""), str(e.get("args", ""))[:50], e.get("does", ""))
    return re.sub(r"\s+", " ", s)[:240]
def _marca(e):
    if "pattern" in e and "name" not in e: return str(e.get("cause", ""))[:30], str(e.get("fix", ""))[:30]
    return str(e.get("name", "")), str(e.get("does", ""))[:30]
def _carga():
    out = []
    try: ix = json.load(open(IDX, encoding="utf-8"))
    except Exception: return out
    for m in ix:
        stem = m.get("nombre", "")
        if stem in SKIP or not str(m.get("archivo", "")).endswith(".json"): continue
        try: d = json.load(open(m["archivo"], encoding="utf-8"))
        except Exception: continue
        if not isinstance(d, list): continue
        for i, e in enumerate(d):
            if not isinstance(e, dict): continue
            key = str(e.get("name") or e.get("pattern") or "")
            if not key: continue
            if "pattern" in e and "name" not in e:
                key_t = _unesc(key); text = " ".join(str(e.get(k, "")) for k in ("cause", "fix", "mensaje_real"))
            else:
                key_t = key; text = " ".join([str(e.get("module", "")), str(e.get("args", "")), str(e.get("does", "")), " ".join(k for k in e.get("keywords", []) if isinstance(k, str))])
            et = emb_text(e); m1, m2 = _marca(e)
            out.append((stem, i, key, key_t, text, hashlib.sha1(et.encode()).hexdigest()[:16], _linea(stem, e), m1, m2, et))
    return out
def firma():
    s = []
    try:
        for m in json.load(open(IDX, encoding="utf-8")):
            a = m.get("archivo", "")
            if m.get("nombre") in SKIP or not a.endswith(".json"): continue
            try: st = os.stat(a); s.append("%s:%d:%d" % (os.path.basename(a), int(st.st_mtime), st.st_size))
            except OSError: pass
        st = os.stat(IDX); s.append("idx:%d:%d" % (int(st.st_mtime), st.st_size))
    except Exception: pass
    return "|".join(s)
def construir(db=DB, docs=None):
    t0 = time.time(); docs = docs if docs is not None else _carga()
    tmp = db + ".tmp"
    if os.path.exists(tmp): os.remove(tmp)
    c = sqlite3.connect(tmp)
    c.execute("create table meta(k text primary key, v text)")
    c.execute("create table docs(id integer primary key, stem text, i integer, key text, h text, linea text, m1 text, m2 text, et text)")
    c.execute("create virtual table fts using fts5(nom, txt, tokenize='unicode61 remove_diacritics 2')")
    for n, (stem, i, key, key_t, text, h, linea, m1, m2, et) in enumerate(docs):
        c.execute("insert into docs values(?,?,?,?,?,?,?,?,?)", (n, stem, i, key, h, linea, m1, m2, et))
        c.execute("insert into fts(rowid,nom,txt) values(?,?,?)", (n, " ".join(tokens(key_t, False)), " ".join(tokens(text))))
    c.execute("insert into meta values('firma',?)", (firma(),)); c.execute("insert into meta values('n',?)", (str(len(docs)),))
    c.commit(); c.close(); os.replace(tmp, db)
    _G.clear()
    return len(docs), round(time.time() - t0, 2)
_G = {}
def asegurar(db=DB):
    """Reconstruye el índice si falta o cambió algún diccionario (mtime/tamaño). True si reconstruyó."""
    f = firma()
    if _G.get("firma") == f and os.path.exists(db): return False
    try:
        c = sqlite3.connect(db); r = c.execute("select v from meta where k='firma'").fetchone(); c.close()
        if r and r[0] == f: _G["firma"] = f; return False
    except Exception: pass
    construir(db); _G["firma"] = f; return True
def _con(db):
    k = "c" + db
    if k not in _G: _G[k] = sqlite3.connect(db, check_same_thread=False)
    return _G[k]
def bm25(q, k=20, db=DB, pesos=(4.0, 1.0)):
    """[(id, score)] por BM25 (OR de términos)."""
    tk = list(dict.fromkeys(tokens(q)))
    if not tk: return []
    m = " OR ".join('"%s"' % t for t in tk)
    try: return _con(db).execute("select rowid,-bm25(fts,?,?) from fts where fts match ? order by bm25(fts,?,?) limit ?", (pesos[0], pesos[1], m, pesos[0], pesos[1], k)).fetchall()
    except Exception: return []
# ---------- vectores ----------
def _vdb():
    c = _con(VDB); c.execute("create table if not exists vec(h text primary key, v blob, t real)"); c.execute("create table if not exists q(h text primary key, v blob, t real)"); return c
def _np():
    import numpy as np; return np
def ram_libre_mb():
    try:
        for l in open("/proc/meminfo"):
            if l.startswith("MemAvailable:"): return int(l.split()[1]) // 1024
    except Exception: pass
    return 0
def servidor_vivo(t=0.25):
    try:
        s = socket.create_connection(("127.0.0.1", PORT), timeout=t); s.close(); return True
    except Exception: return False
def arrancar_async(segundos=900):
    """Lanza el embedder en segundo plano (no espera). Solo si hay RAM libre y no se lanzó hace <90 s. Sale solo tras `segundos`."""
    try:
        if servidor_vivo() or ram_libre_mb() < 350 or not os.path.exists(EMB_SH): return False
        if os.path.exists(LOCK) and time.time() - os.path.getmtime(LOCK) < 90: return False
        open(LOCK, "w").write(str(time.time()))
        subprocess.Popen(["bash", EMB_SH, "2", str(segundos), "--no-repack"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except Exception: return False
def embeber(textos, timeout=20):
    d = json.dumps({"input": textos, "model": "e"}).encode()
    r = urllib.request.Request("http://127.0.0.1:%d/v1/embeddings" % PORT, d, {"Content-Type": "application/json"})
    j = json.loads(urllib.request.urlopen(r, timeout=timeout).read())
    np = _np(); return np.array([x["embedding"] for x in sorted(j["data"], key=lambda x: x["index"])], dtype=np.float32)
def _norm(v):
    np = _np(); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def vec_consulta(q, esperar=0.0):
    """Vector (768, float32 normalizado) de la consulta: del caché, o del embedder si está vivo; None si no hay (y lo arranca si hay RAM)."""
    np = _np(); qq = "task: search result | query: " + re.sub(r"\s+", " ", q or "").strip()[:400]
    h = hashlib.sha1(qq.encode()).hexdigest()[:16]
    try:
        r = _vdb().execute("select v from q where h=?", (h,)).fetchone()
        if r: return np.frombuffer(r[0], dtype=np.float16).astype(np.float32)
    except Exception: pass
    if not servidor_vivo():
        arrancar_async()
        t0 = time.time()
        while esperar and time.time() - t0 < esperar and not servidor_vivo(0.3): time.sleep(0.5)
        if not servidor_vivo(): return None
    try:
        v = _norm(embeber([qq], 5)[0][:DIM])
        c = _vdb(); c.execute("insert or replace into q values(?,?,?)", (h, v.astype(np.float16).tobytes(), time.time()))
        c.execute("delete from q where h in (select h from q order by t desc limit -1 offset 4000)"); c.commit()
        return v
    except Exception: return None
def matriz():
    """(M float32 [N,768] normalizada, tiene [N] bool) alineada con docs; las entradas sin vector guardado quedan en cero."""
    asegurar(); f = _G.get("firma")
    if _G.get("mfirma") == f and "M" in _G: return _G["M"], _G["tiene"]
    np = _np(); rows = _con(DB).execute("select id,h from docs order by id").fetchall()
    M = np.zeros((len(rows), DIM), np.float32); tiene = np.zeros(len(rows), bool)
    try:
        vv = dict(_vdb().execute("select h,v from vec").fetchall())
        for n, h in rows:
            b = vv.get(h)
            if b: M[n] = np.frombuffer(b, dtype=np.float16).astype(np.float32); tiene[n] = True
    except Exception: pass
    _G["M"], _G["tiene"], _G["mfirma"] = M, tiene, f
    return M, tiene
def faltan_vectores():
    asegurar(); vv = {r[0] for r in _vdb().execute("select h from vec")}
    return [(n, h, et) for n, h, et in _con(DB).execute("select id,h,et from docs") if h not in vv]
def completar_vectores(max_n=100000, lote=8):
    """Embebe lo que falta (necesita el embedder vivo). Devuelve cuántos agregó."""
    np = _np(); f = faltan_vectores()[:max_n]; c = _vdb(); n = 0
    for i in range(0, len(f), lote):
        ch = f[i:i + lote]; V = _norm(embeber([x[2] for x in ch], 60)[:, :DIM])
        for (_, h, _), v in zip(ch, V): c.execute("insert or replace into vec values(?,?,?)", (h, v.astype(np.float16).tobytes(), time.time()))
        c.commit(); n += len(ch)
    _G.pop("mfirma", None); return n
def buscar(q, k=5, vec=True, esperar=0.0):
    """[{id,stem,i,key,linea,score,cos,bm,modo}] mejores k. modo: 'hibrido' (coseno+BM25) o 'bm25'."""
    asegurar(); np = _np(); b = bm25(q, 20); bmx = b[0][1] if b else 1.0
    v = vec_consulta(q, esperar) if vec else None; sc = {}; cosd = {}
    if v is not None:
        M, tiene = matriz()
        if tiene.any():
            s = M @ v; cosd = s
            top = np.argpartition(-s, min(60, len(s) - 1))[:60]
            for i in top: sc[int(i)] = float(s[i])
            for i, x in b: sc[i] = sc.get(i, float(s[i])) + ALFA * x / bmx
            modo = "hibrido"
    if not sc:
        sc = {i: x / bmx for i, x in b}; modo = "bm25"
    top = sorted(sc.items(), key=lambda t: -t[1])[:k]; out = []
    for i, s_ in top:
        r = _con(DB).execute("select stem,i,key,linea,m1,m2 from docs where id=?", (i,)).fetchone()
        out.append({"id": i, "stem": r[0], "i": r[1], "key": r[2], "linea": r[3], "m": (r[4], r[5]), "score": s_, "cos": float(cosd[i]) if len(cosd) else None, "bm": dict(b).get(i), "modo": modo})
    return out
APAGADO = H("~/waix/work/busqueda.off")  # interruptor: si existe este archivo no se agrega nada (camino viejo puro)
VLOCK = H("~/waix/work/busqueda_vec.lock")
def _completar_en_segundo_plano():
    """Si hay entradas sin vector y el embedder está vivo, lanza `busqueda.py vectores` (una vez cada 10 min)."""
    try:
        if os.path.exists(VLOCK) and time.time() - os.path.getmtime(VLOCK) < 600: return
        open(VLOCK, "w").write(str(time.time()))
        subprocess.Popen(["python", os.path.join(MOD, "busqueda.py"), "vectores"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except Exception: pass
def extra(q, ya_texto="", n=2, umbral=0.45, esperar=0.0):
    """Hasta n líneas del híbrido que aún no están en `ya_texto` y superan el umbral (coseno+BM25). [] si nada o si falla."""
    try:
        if os.path.exists(APAGADO): return []
        res = buscar(q, 6, esperar=esperar); out = []
        try:
            if not _G.get("tiene_todo", True) or (_G.get("tiene") is not None and not _G["tiene"].all()):
                if servidor_vivo(): _completar_en_segundo_plano()
        except Exception: pass
        for r in res:
            if r["modo"] == "hibrido" and r["score"] < umbral: continue
            if r["modo"] == "bm25": continue  # solo BM25 no basta: demasiado ruido sin vectores (ver medición)
            a, b2 = r["m"]
            if a and b2 and a in ya_texto and b2 in ya_texto: continue
            out.append(r["linea"])
            if len(out) >= n: break
        return out
    except Exception: return []
if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    if a[:1] == ["reconstruir"]: print(construir())
    elif a[:1] == ["vectores"]:
        print("faltan", len(faltan_vectores()))
        if faltan_vectores():  # (quien nos lanzó ya puso VLOCK)
            if not servidor_vivo(): arrancar_async(600)
            t0 = time.time()
            while not servidor_vivo(0.3) and time.time() - t0 < 90: time.sleep(1)
            print("agregados", completar_vectores())
    elif a[:1] == ["estado"]:
        asegurar(); M, t = matriz(); print("docs", len(t), "con vector", int(t.sum()), "embedder", servidor_vivo(), "ram libre MB", ram_libre_mb())
    else:
        q = " ".join(a) or "hola"
        for r in buscar(q, 5, esperar=12): print("%.3f %s %s | %s" % (r["score"], r["modo"], r["stem"], r["linea"][:110]))
