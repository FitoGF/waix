"""03/11 (OK usuario 16:02): 'computador virtual' en GitHub Actions (Linux/Windows/macOS).
subir(nombre, archivos) copia archivos a ~/waix/plataformas/<nombre>/, hace commit SOLO de esa carpeta y push por SSH.
resultado(sha) lee la rama ci-resultados por git (sin token, sin API). Nunca sube nada fuera de plataformas/."""
import os, re, time, subprocess, shutil
REPO = os.path.expanduser("~/waix"); PLAT = os.path.join(REPO, "plataformas")
_SECRETO = re.compile(r"(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|-----BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}|xox[baprs]-|sk-[A-Za-z0-9]{20,}|\d{8,10}:[A-Za-z0-9_-]{30,}|TELEGRAM_TOKEN|vault|boveda|rclone|ayuda_enlace|\.waix/)", re.I)
_EXT = (".cpp", ".hpp", ".h", ".sh", ".zsh", ".swift", ".ps1", ".bat", ".cmd", ".txt")
def _git(*a, to=60):
    r = subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, timeout=to); return r.returncode, (r.stdout + r.stderr).strip()
def subir(nombre, archivos):
    """archivos: {nombre_archivo: texto}. Devuelve (ok, sha_o_error)."""
    if not re.fullmatch(r"[a-z0-9_]{1,40}", nombre) or nombre == "_ci": return False, "nombre inválido"
    d = os.path.join(PLAT, nombre); os.makedirs(d, exist_ok=True)
    for fn, txt in archivos.items():
        if "/" in fn or not fn.endswith(_EXT) or len(txt) > 20000: return False, f"archivo no permitido: {fn}"
        if _SECRETO.search(txt): return False, f"posible secreto en {fn}; no se sube"
        open(os.path.join(d, fn), "w").write(txt)
    _git("add", "--", f"plataformas/{nombre}")
    rc, st = _git("diff", "--cached", "--name-only")
    if any(not x.startswith(f"plataformas/{nombre}/") for x in st.split()): _git("reset", "-q"); return False, "hay otros cambios en staging; no se sube"
    if not st.strip():  # 04/11 (OK usuario): sin cambios -> reutilizo el último commit de esa carpeta (y su resultado)
        rc, h = _git("log", "-1", "--format=%H", "--", f"plataformas/{nombre}")
        return (True, h) if rc == 0 and h else (False, "sin cambios")
    rc, o = _git("commit", "-qm", f"plataformas/{nombre}: prueba multiplataforma", "--", f"plataformas/{nombre}")
    if rc: return False, o[-200:]
    rc, o = _git("push", "-q", "origin", "HEAD:main", to=120)
    if rc: return False, "push falló: " + o[-200:]
    return True, _git("rev-parse", "HEAD")[1]
SOS = ("Linux", "Windows", "macOS")
def _carpeta_de(sha):
    rc, m = _git("log", "-1", "--format=%s", sha); mm = re.match(r"plataformas/([a-z0-9_]+):", m) if rc == 0 else None
    return mm.group(1) if mm else None
def _arbol(sha, carpeta):
    rc, h = _git("rev-parse", f"{sha}:plataformas/{carpeta}"); return h if rc == 0 else None
def _seccion(texto, carpeta, so):
    m = re.search(rf"^== {re.escape(carpeta)} \({so}\)\n(.*?)(?=^== |^RESUMEN |\Z)", texto, re.M | re.S)
    return m.group(1) if m else None
def juzgar(texto, carpeta):
    """04/11 (OK usuario): veredicto SOLO de las secciones '== carpeta (SO)' de cada SO que terminó (tiene RESUMEN). None si falta algún SO."""
    st, det = {}, []
    for so in SOS:
        if f"RESUMEN {so} " not in texto: continue
        c = _seccion(texto, carpeta, so)
        if c is None: continue
        st[so] = "FALLO" not in c; det.append(f"== {carpeta} ({so})\n{c.strip()}")
        if so == "Windows":
            c2 = _seccion(texto, carpeta, "Windows-ps1")
            if c2 is not None: st[so] = st[so] and "FALLO" not in c2; det.append(f"== {carpeta} (Windows-ps1)\n{c2.strip()}")
    if set(st) != set(SOS): return None
    return dict(ok=all(st.values()), por_so=st, texto="\n".join(det)[:3000])
def resultado(sha, esperar=900, cada=60, carpeta=None):
    """Espera un resultado de la carpeta del commit; acepta cualquier corrida con el árbol plataformas/<carpeta> idéntico
    (sin cambios = reutiliza el resultado anterior). Si no sé la carpeta, juzgo todo como antes."""
    carpeta = carpeta or _carpeta_de(sha); arbol = _arbol(sha, carpeta) if carpeta else None
    fin = time.time() + esperar
    while True:
        _git("fetch", "-q", "origin", "ci-resultados", to=120)
        if not arbol:
            rc, o = _git("show", f"origin/ci-resultados:resultados/{sha}.txt")
            if rc == 0:
                st = {s: ("RESUMEN " + s + " fallos=0") in o for s in SOS}
                return dict(ok=all(st.values()) and "FALLO" not in o, por_so=st, texto=o[:3000])
        else:
            rc, ls = _git("ls-tree", "--name-only", "origin/ci-resultados", "resultados/")
            cands = sorted([x[11:-4] for x in ls.split() if re.fullmatch(r"resultados/[0-9a-f]{40}\.txt", x)], key=lambda h: h != sha)
            for h in cands:
                if h != sha and _arbol(h, carpeta) != arbol: continue
                rc, o = _git("show", f"origin/ci-resultados:resultados/{h}.txt")
                r = juzgar(o, carpeta) if rc == 0 else None
                if r: r["sha_resultado"] = h; return r
        if time.time() > fin: return None
        time.sleep(cada)
if __name__ == "__main__":
    import sys, json
    if len(sys.argv) > 2 and sys.argv[1] == "resultado": print(json.dumps(resultado(sys.argv[2], esperar=0, carpeta=(sys.argv[3] if len(sys.argv) > 3 else None)), ensure_ascii=False, indent=1))
