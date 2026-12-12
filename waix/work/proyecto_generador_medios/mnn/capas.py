# 10/11: generador de imagen POR CAPAS ("como hormiga"): B/N -> valores -> colores planos -> sombras/luces -> texto.
# Reutiliza bk-sdm-tiny + TAESD (MNN CPU, 384 px), los ids CLIP de clip_tok.py y img2img (SD_INIT_IMG + vae_encoder.mnn).
# Uso: python capas.py "<sujeto en inglés>" "<texto del globo>" <carpeta_salida> [semilla]
# Requisito de memoria: como img3.py (pausar llama-server :8080 antes; pico ~700 MB).
import subprocess, sys, os, time, json, signal
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from collections import deque
H = os.path.expanduser; D = H("~/waix/work/proyecto_generador_medios/mnn"); sys.path.insert(0, D); import clip_tok
M = H(os.environ.get("MODELO_IMG", "~/waix/modelos/imagen/bksdm_tiny_taesd_384")); PX = 384
NEG = "blurry, noisy, deformed, extra limbs, text, watermark, photo, realistic"
PROMPT_BN = "black and white ink line art, no color, comic book style, clean bold outlines, {s}, white background"
NEG_BN = NEG + ", color, colors, colorful, gray, shading"
PROMPT_COLOR = "comic book style, clean ink lines, flat colors, vibrant, {s}, simple background"
FUERZA = float(os.environ.get("CAPAS_FUERZA", "0.8"))  # 0.55 dejaba la imagen casi en B/N
# Fuente de color: "txt2img" (por defecto: misma semilla, prompt de color; en el teléfono da más color) o "img2img" (sobre los valores)
COLOR = os.environ.get("CAPAS_COLOR", "txt2img")
# Capa 0 opcional: silueta del diccionario de prediseños (~/waix/modulos/siluetas) como base de composición (img2img del B/N)
SIL_DIR = H("~/waix/modulos/siluetas"); SIL_FUERZA = float(os.environ.get("CAPAS_SIL_FUERZA", "0.85"))

def capa0_silueta(silueta, mods, out):
    os.makedirs(out, exist_ok=True); sys.path.insert(0, SIL_DIR); import siluetas as S
    ids = [silueta] if silueta in [x["id"] for x in S.cargar()] else S.buscar(silueta)
    if not ids: raise KeyError("silueta no encontrada: " + silueta)
    p = os.path.join(out, "capa0_silueta.png"); S.copia(ids[0], p, dict(mods or {}, tam=PX))
    m = np.asarray(Image.open(p).convert("L"), np.float32) < 128  # gris medio sobre fondo claro: deja libertad al modelo
    base = Image.fromarray(np.where(m, 110, 235).astype(np.uint8)).convert("RGB"); base.save(os.path.join(out, "capa0_base_img2img.png"))
    return ids[0], Image.open(p).convert("L"), base

def mavail():
    return {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}["MemAvailable"] // 1024

def difundir(prompt, neg, salida, semilla, pasos=15, init=None, minmb=300, fuerza=None):
    """Una corrida de diffusion_demo con guardia de memoria. init = imagen PIL para img2img."""
    env = dict(os.environ, LD_LIBRARY_PATH=D, SD_LATENT=str(PX // 8), SD_CFG="7.5", SD_NEG=neg)
    idf = salida + ".ids"; open(idf, "w").write(" ".join(map(str, clip_tok.encode(neg) + clip_tok.encode(prompt)))); env["SD_IDS_FILE"] = idf
    if init is not None:
        a = np.asarray(init.convert("RGB").resize((PX, PX)), np.float32) / 127.5 - 1
        raw = salida + ".init.f32"; a.transpose(2, 0, 1)[None].astype(np.float32).tofile(raw)
        env["SD_INIT_IMG"] = raw; env["SD_STRENGTH"] = str(fuerza or FUERZA)
    log = open(salida + ".log", "w"); t0 = time.time(); pico = 0; minav = mavail(); ab = False
    p = subprocess.Popen([D + "/diffusion_demo", M, "0", "0", "0", str(pasos), str(semilla), salida, prompt], cwd=D, env=env, stdout=log, stderr=subprocess.STDOUT)
    while p.poll() is None:
        try:
            for l in open(f"/proc/{p.pid}/status"):
                if l.startswith("VmHWM"): pico = max(pico, int(l.split()[1]) // 1024)
        except Exception: pass
        a = mavail(); minav = min(minav, a)
        if a < minmb: ab = True; os.kill(p.pid, signal.SIGKILL); p.wait(); break
        time.sleep(0.2)
    log.close()
    r = {"salida": salida, "rc": p.returncode, "seg": round(time.time() - t0, 1), "pico_rss_mb": pico, "ram_disp_min_mb": minav, "abortado_por_memoria": ab,
         "img2img": init is not None, "log_img2img": [l.strip() for l in open(salida + ".log", errors="ignore") if "img2img" in l]}
    if p.returncode != 0 or not os.path.exists(salida): raise RuntimeError(json.dumps(r))
    return r

def caja(a, r):  # desenfoque de caja (numpy, sin scipy)
    k = 2 * r + 1; p = np.pad(a, r, mode="edge").astype(np.float32); c = p.cumsum(0).cumsum(1)
    c = np.pad(c, ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)

def lineas(img):
    """Capa de entintado: negro donde el gris es oscuro o más oscuro que su vecindad (bordes)."""
    g = np.asarray(img.convert("L"), np.float32)
    borde = g - caja(g, 4) < -18; oscuro = g < 80
    m = borde | oscuro
    m = caja(m.astype(np.float32), 1) > 0.45  # limpia puntitos sueltos
    return Image.fromarray(np.where(m, 0, 255).astype(np.uint8), "L")

def valores(img, niveles=(255, 200, 140, 70)):
    """Capa de valores: grises posterizados (notan de 4 niveles), suavizados."""
    g = caja(np.asarray(img.convert("L"), np.float32), 3)
    out = np.full(g.shape, niveles[0], np.float32)
    out[g < 235] = niveles[1]; out[g < 170] = niveles[2]; out[g < 100] = niveles[3]
    return Image.fromarray(out.astype(np.uint8), "L")

def con_lineas(base, lin):
    b = np.asarray(base.convert("RGB"), np.float32); l = np.asarray(lin, np.float32)[..., None] / 255
    return Image.fromarray((b * l).astype(np.uint8))

def colores_planos(lin, fuente_color, min_area=40, saturacion=1.6):
    """Colores planos POR REGIONES: cada zona cerrada por las líneas toma el color mediano de la fuente de color
    (img2img); las zonas muy chicas conservan el color de la fuente. Luego se sube la saturación."""
    m = np.asarray(lin) > 127; h, w = m.shape; lab = np.full(h * w, -1, np.int32); mf = m.ravel(); n = 0
    src = np.asarray(fuente_color.convert("RGB").resize((w, h)), np.uint8).reshape(-1, 3); out = src.copy()
    for s0 in np.flatnonzero(mf):
        if lab[s0] >= 0: continue
        q = deque([s0]); lab[s0] = n; px = [s0]
        while q:
            p = q.popleft(); y, x = divmod(int(p), w)
            for nb in ((p - w) if y else -1, (p + w) if y < h - 1 else -1, (p - 1) if x else -1, (p + 1) if x < w - 1 else -1):
                if nb >= 0 and mf[nb] and lab[nb] < 0: lab[nb] = n; q.append(nb); px.append(nb)
        if len(px) >= min_area: out[px] = np.median(src[px], axis=0)
        n += 1
    return ImageEnhance.Color(Image.fromarray(out.reshape(h, w, 3))).enhance(saturacion)

def sombras_luces(planos, val):
    v = np.asarray(val, np.float32); f = np.select([v <= 70, v <= 140, v >= 255], [0.62, 0.82, 1.08], 1.0)[..., None]
    return Image.fromarray(np.clip(np.asarray(planos, np.float32) * f, 0, 255).astype(np.uint8))

def fuente(t):
    for f in ("/system/fonts/Roboto-Regular.ttf", "/system/fonts/NotoSans-Regular.ttf", "DejaVuSans.ttf"):
        try: return ImageFont.truetype(f, t)
        except Exception: pass
    return ImageFont.load_default()

def globo(img, texto):
    """Capa de texto: globo de diálogo arriba a la derecha con cola hacia abajo."""
    c = img.convert("RGB").copy(); d = ImageDraw.Draw(c); f = fuente(16)
    pal = texto.split(); lin = [""]
    for w in pal:
        if d.textlength((lin[-1] + " " + w).strip(), font=f) > 170: lin.append(w)
        else: lin[-1] = (lin[-1] + " " + w).strip()
    h = 22 * len(lin) + 26; x0, y0, x1, y1 = 180, 10, 374, 10 + h
    d.polygon([(x0 + 50, y1 - 6), (x0 + 30, y1 + 34), (x0 + 85, y1 - 6)], fill="white", outline="black")
    d.ellipse([x0, y0, x1, y1], fill="white", outline="black", width=3)
    d.polygon([(x0 + 52, y1 - 8), (x0 + 33, y1 + 29), (x0 + 82, y1 - 8)], fill="white")
    for i, t in enumerate(lin): d.text(((x0 + x1) / 2, y0 + 13 + 11 + 22 * i), t, fill="black", font=f, anchor="mm")
    d.rectangle([0, 0, c.width - 1, c.height - 1], outline="black", width=6)
    return c

def svg_vineta(png, texto, salida):
    try:
        sys.path.insert(0, H("~/waix/work/medios_validar/ref")); from vineta import vineta; import base64
        s = open(vineta(texto, salida), encoding="utf-8").read()
        b64 = base64.b64encode(open(png, "rb").read()).decode()
        s = s.replace('<circle cx="140"', f'<image x="16" y="112" width="256" height="256" href="data:image/png;base64,{b64}"/>\n<circle cx="-999"', 1)
        s = s.replace('<ellipse cx="140" cy="300"', '<ellipse cx="-999" cy="300"', 1)
        open(salida, "w", encoding="utf-8").write(s); return salida
    except Exception as e:
        return f"sin svg: {e}"

def hoja(capas, salida, titulo):
    S = 256; f = fuente(14); g = Image.new("RGB", (S * len(capas), S + 46), "white"); d = ImageDraw.Draw(g)
    d.text((4, 2), titulo[:110], fill="black", font=f)
    for i, (n, im) in enumerate(capas):
        g.paste(im.convert("RGB").resize((S, S)), (i * S, 22)); d.text((i * S + 4, S + 26), n, fill="black", font=f)
    g.save(salida)

def generar(sujeto, texto, out, semilla=42, silueta=None, mods=None):
    os.makedirs(out, exist_ok=True); t0 = time.time(); reg = {"sujeto": sujeto, "semilla": semilla, "fuerza_img2img": FUERZA, "corridas": []}
    capas0 = []; base0 = None
    if silueta:  # Capa 0: silueta (prediseño) como guía de composición
        sid, sil_img, base0 = capa0_silueta(silueta, mods, out); reg["silueta"] = {"id": sid, "mods": mods, "fuerza": SIL_FUERZA}; capas0 = [("0 silueta " + sid, sil_img)]
    # Capa 1: B/N (difusión en blanco y negro, sobre la silueta si hay) -> entintado limpio
    bn = os.path.join(out, "capa1a_bn_difusion.jpg")
    reg["corridas"].append(difundir(PROMPT_BN.format(s=sujeto), NEG_BN, bn, semilla, init=base0, fuerza=SIL_FUERZA))
    bn_img = Image.open(bn).convert("L"); lin = lineas(bn_img); lin.save(os.path.join(out, "capa1b_entintado.png"))
    # Capa 2: valores (grises) con las líneas encima
    val = valores(bn_img); val_l = con_lineas(val, lin); val_l.save(os.path.join(out, "capa2_valores.png"))
    # Capa 3: color por img2img sobre los valores, luego colores planos + líneas encima
    col = os.path.join(out, f"capa3a_color_{COLOR}.jpg"); reg["fuente_color"] = COLOR
    reg["corridas"].append(difundir(PROMPT_COLOR.format(s=sujeto), NEG, col, semilla, init=val_l if COLOR == "img2img" else None))
    planos = colores_planos(lin, Image.open(col)); pl_l = con_lineas(planos, lin); pl_l.save(os.path.join(out, "capa3b_colores_planos.png"))
    # Capa 4: sombras y luces según los valores, líneas encima
    sl = con_lineas(sombras_luces(planos, val), lin); sl.save(os.path.join(out, "capa4_sombras_luces.png"))
    # Capa 5: texto / globo
    fin = globo(sl, texto); fp = os.path.join(out, "capa5_texto.png"); fin.save(fp)
    reg["svg"] = svg_vineta(os.path.join(out, "capa4_sombras_luces.png"), texto, os.path.join(out, "capa5_vineta.svg"))
    hoja(capas0 + [("1a B/N difusión", bn_img), ("1b entintado", lin), ("2 valores", val_l), (f"3a color {COLOR}", Image.open(col)),
          ("3b colores planos", pl_l), ("4 sombras/luces", sl), ("5 texto", fin)], os.path.join(out, "hoja_capas.png"), f"{sujeto} (semilla {semilla})")
    reg["seg_total"] = round(time.time() - t0, 1); reg["pico_rss_mb"] = max(c["pico_rss_mb"] for c in reg["corridas"])
    reg["archivos"] = sorted(os.listdir(out)); json.dump(reg, open(os.path.join(out, "capas.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: reg[k] for k in ("sujeto", "seg_total", "pico_rss_mb")}, ensure_ascii=False), flush=True)
    return reg

def generar_desde(imagen, texto, out):
    """Modo sin difusión (rápido, sin RAM extra): arma las capas a partir de una imagen ya existente."""
    os.makedirs(out, exist_ok=True); t0 = time.time(); src = Image.open(imagen).convert("RGB").resize((PX, PX))
    bn = src.convert("L"); lin = lineas(bn); lin.save(os.path.join(out, "capa1b_entintado.png"))
    val = valores(bn); val_l = con_lineas(val, lin); val_l.save(os.path.join(out, "capa2_valores.png"))
    planos = colores_planos(lin, src); pl_l = con_lineas(planos, lin); pl_l.save(os.path.join(out, "capa3b_colores_planos.png"))
    sl = con_lineas(sombras_luces(planos, val), lin); sl.save(os.path.join(out, "capa4_sombras_luces.png"))
    fin = globo(sl, texto); fin.save(os.path.join(out, "capa5_texto.png"))
    hoja([("1b entintado", lin), ("2 valores", val_l), ("3b colores planos", pl_l), ("4 sombras/luces", sl), ("5 texto", fin)], os.path.join(out, "hoja_capas.png"), "desde " + os.path.basename(imagen))
    reg = {"desde": imagen, "seg_total": round(time.time() - t0, 1), "archivos": sorted(os.listdir(out))}
    json.dump(reg, open(os.path.join(out, "capas.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(reg, ensure_ascii=False), flush=True)
    return reg

if __name__ == "__main__":
    # python capas.py "<sujeto>" "<texto>" <carpeta> [semilla]      -> genera con difusión (2 corridas, ~2,5 min)
    # python capas.py --desde <imagen> "<texto>" <carpeta>          -> solo capas, sin difusión (segundos)
    if len(sys.argv) >= 5 and sys.argv[1] == "--desde": generar_desde(sys.argv[2], sys.argv[3], sys.argv[4]); sys.exit(0)
    if len(sys.argv) < 4: print("uso: capas.py sujeto texto carpeta [semilla] | capas.py --desde imagen texto carpeta"); sys.exit(2)
    # SILUETA=<id o palabra> y SILUETA_MODS='{"espejo":true}' activan la capa 0
    generar(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 42,
            os.environ.get("SILUETA"), json.loads(os.environ.get("SILUETA_MODS", "{}")))
