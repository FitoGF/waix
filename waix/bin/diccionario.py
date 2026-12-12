"""Waix dictionary: real functions I can use. buscar(word) -> short matches; agregar(entry) adds without deleting."""
import json, os, shutil, time
RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diccionario.json")
CAMPOS = ("name", "module", "args", "does", "example", "keywords")

def cargar(ruta=RUTA):
    return json.load(open(ruta)) if os.path.exists(ruta) else []

_ALIAS_LANG = {"sh": "bash", "bash": "bash", "shell": "bash", "js": "javascript", "javascript": "javascript", "node": "javascript",
          "cpp": "cpp", "c++": "cpp", "cxx": "cpp", "g++": "cpp", "clang++": "cpp", "powershell": "powershell", "ps1": "powershell", "pwsh": "powershell",
          "zsh": "zsh", "macos": "zsh", "mac": "zsh", "apple": "zsh", "swift": "zsh", "cc": "cpp"}
def _ruta_dic_lang(lang):
    """Path to diccionario_<lang>.json if it exists; else None. No import of consulta (avoids cycles)."""
    key = _ALIAS_LANG.get((lang or "").strip().lower(), "")
    if not key: return None
    p = os.path.join(os.path.dirname(RUTA), "diccionario_" + key + ".json")
    return p if os.path.exists(p) else None
def _fmt_entry(e):
    return (f"{e['module']}.{e['name']}({e['args']}): {e['does']} e.g. {e['example']}" if "." not in e["name"]
            else f"{e['name']}({e['args']}): {e['does']} e.g. {e['example']}")
def buscar(palabra, ruta=RUTA, maximo=5, lang=None):
    """Entries whose name, module, does or keywords contain palabra (case-insensitive).
    If lang is set, search diccionario_<lang>.json first, then `ruta` (default general). At most `maximo`."""
    w = (palabra or "").lower(); r = []; seen = set()
    rutas = []
    lp = _ruta_dic_lang(lang)
    if lp: rutas.append(lp)
    rutas.append(ruta or RUTA)
    # dedupe paths preserving order
    seen_p = set(); rutas = [p for p in rutas if not (p in seen_p or seen_p.add(p))]
    for path in rutas:
        for e in cargar(path):
            try:  # 06/12 GROK: entradas sin module/name o con None rompían TODA la búsqueda (KeyError/TypeError)
                txt = " ".join([e.get("name",""), e.get("module",""), e.get("does","")] + e.get("keywords", [])).lower()
                line = _fmt_entry(e) if (w and w in txt) else None
            except (KeyError, TypeError): continue
            if w and w in txt:
                if line not in seen:
                    seen.add(line); r.append(line)
                    if len(r) >= maximo: return r
    return r[:maximo]

def agregar(entrada, ruta=RUTA):
    """Add one entry (all CAMPOS required). Never deletes: same name+module is rejected. Makes a dated backup first. Returns True/False."""
    if not isinstance(entrada, dict) or any(k not in entrada for k in CAMPOS): return False
    d = cargar(ruta)
    if any(e.get("name") == entrada["name"] and e.get("module") == entrada["module"] for e in d): return False  # 27/11 GROK: hay entradas de otro formato (sin name/module)
    if os.path.exists(ruta):
        b = ruta + ".bak-" + time.strftime("%Y%m%d%H%M%S"); n = 1
        while os.path.exists(b): b = ruta + ".bak-" + time.strftime("%Y%m%d%H%M%S") + "_" + str(n); n += 1
        shutil.copy2(ruta, b)
    d.append({k: entrada[k] for k in CAMPOS})
    tmp = ruta + ".tmp"; json.dump(d, open(tmp, "w"), ensure_ascii=False, separators=(",", ":")); os.replace(tmp, ruta)
    return True
