# 10/11: tokenizador CLIP (BPE) en Python puro para el generador de imagen MNN del teléfono.
# El tokenizer.mtok de MNN no aplica el fin de palabra "</w>" de CLIP y da ids incorrectos (el prompt casi no influía).
# Uso: python clip_tok.py "<negativo>" "<prompt>" > ids.txt   (2 líneas de 77 ids)
import json, re, sys, os, html, functools
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clip_tokenizer")
ENC = json.load(open(os.path.join(DIR, "vocab.json"), encoding="utf-8"))
MERGES = [tuple(l.split()) for l in open(os.path.join(DIR, "merges.txt"), encoding="utf-8").read().split("\n")[1:49152 - 256 - 2 + 1] if l.strip()]
RANK = {m: i for i, m in enumerate(MERGES)}
def _b2u():
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1)); cs = bs[:]; n = 0
    for b in range(256):
        if b not in bs: bs.append(b); cs.append(256 + n); n += 1
    return dict(zip(bs, map(chr, cs)))
B2U = _b2u()
PAT = re.compile(r"<\|startoftext\|>|<\|endoftext\|>|'s|'t|'re|'ve|'m|'ll|'d|[^\W\d_]+|\d|[^\s\w]+", re.IGNORECASE)
@functools.lru_cache(maxsize=10000)
def bpe(tok):
    w = tuple(tok[:-1]) + (tok[-1] + "</w>",)
    if len(w) == 1: return w[0]
    while True:
        pares = {(w[i], w[i + 1]) for i in range(len(w) - 1)}
        par = min(pares, key=lambda p: RANK.get(p, 1e12))
        if par not in RANK: break
        a, b = par; nw = []; i = 0
        while i < len(w):
            if i < len(w) - 1 and w[i] == a and w[i + 1] == b: nw.append(a + b); i += 2
            else: nw.append(w[i]); i += 1
        w = tuple(nw)
        if len(w) == 1: break
    return " ".join(w)
def encode(texto, maxlen=77):
    t = re.sub(r"\s+", " ", html.unescape(html.unescape(texto))).strip().lower(); ids = []
    for tok in PAT.findall(t):
        tok = "".join(B2U[b] for b in tok.encode("utf-8"))
        ids += [ENC[p] for p in bpe(tok).split(" ")]
    ids = [49406] + ids[:maxlen - 2] + [49407]
    return ids + [49407] * (maxlen - len(ids))
if __name__ == "__main__":
    for s in sys.argv[1:3]: print(" ".join(map(str, encode(s))))
