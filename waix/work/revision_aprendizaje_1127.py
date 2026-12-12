"""Revisión de solo lectura (grok-bot 27/11): ¿Waix aprende del error? Últimas ~24 h."""
import json, os, re, sys, time, shutil, tempfile, collections, datetime
H = os.path.expanduser
sys.path.insert(0, H("~/waix/bin"))
AHORA = datetime.datetime.now(); DESDE = AHORA - datetime.timedelta(hours=24)
R = {}

# 1) uso de la hormiga por intento
uso = []
for l in open(H("~/waix/work/pensar_hormiga/uso.log"), errors="ignore"):
    m = re.match(r"(\d\d)/(\d\d) (\d\d:\d\d:\d\d) origen=(\w+) hormiga=(si|no) ok=(\w+)\s*(.*)", l)
    if not m: continue
    t = datetime.datetime.strptime(f"2026-{m.group(2)}-{m.group(1)} {m.group(3)}", "%Y-%m-%d %H:%M:%S")
    if t >= DESDE: uso.append(dict(origen=m.group(4), h=m.group(5) == "si", ok=m.group(6) == "True", extra=m.group(7)))
c = collections.Counter((u["origen"], u["h"], u["ok"]) for u in uso)
R["uso_hormiga"] = {f"{o} hormiga={'si' if h else 'no'} ok={ok}": n for (o, h, ok), n in sorted(c.items())}
fallos = [u for u in uso if not u["ok"]]
R["intentos_24h"] = len(uso); R["fallos_24h"] = len(fallos)
R["fallos_con_hormiga_pct"] = round(100 * sum(u["h"] for u in fallos) / max(1, len(fallos)), 1)
for o in ("proyecto", "local", "maestria"):
    xs = [u for u in uso if u["origen"] == o]
    if xs:
        si = [u for u in xs if u["h"]]; no = [u for u in xs if not u["h"]]
        R[f"ok_pct_{o}"] = dict(con_hormiga=f"{sum(u['ok'] for u in si)}/{len(si)}", sin_hormiga=f"{sum(u['ok'] for u in no)}/{len(no)}")
R["pasos_mas_intentados"] = collections.Counter(u["extra"] for u in uso if u["origen"] == "proyecto").most_common(6)

# 2) caminos cerrados (pista que se repitió y no sirvió) en 24 h, y de dónde salió la pista
cer = json.load(open(H("~/waix/work/pensar_hormiga/cerrados.json")))
rec = {k: v for k, v in cer.items() if v.get("ultimo", "") >= DESDE.strftime("%Y-%m-%d %H:%M")}
E = {}
for f in os.listdir(H("~/waix/bin")):
    if re.match(r"^errores(_\w+)?\.json$", f):
        try: E[f] = json.load(open(H("~/waix/bin/" + f), encoding="utf-8"))
        except Exception: pass
def origen_pista(txt):
    for f, L in E.items():
        for e in L:
            if isinstance(e, dict) and txt and (e.get("cause", "") + " " + e.get("fix", "")).strip()[:100] == txt.strip()[:100]:
                p = e.get("pattern", ""); pr = str(e.get("probado", ""))
                tipo = "patrón basura (<12 letras)" if len(p) < 12 else ("aprendido de otro proyecto" if pr.startswith("aprendido") else "entrada verificada")
                return f, p[:50], tipo
    return "", "", "diccionario/otro"
tipos = collections.Counter(); ejemplos = []
for k, v in rec.items():
    f, p, tipo = origen_pista(v.get("pista", ""))
    tipos[tipo] += 1
    if tipo != "entrada verificada" and len(ejemplos) < 8: ejemplos.append(dict(error=k.split(" || ")[0][:90], pattern=p, archivo=f, fallos=v.get("fallos")))
R["caminos_cerrados_24h"] = len(rec); R["cerrados_fallos>=2"] = sum(1 for v in rec.values() if v.get("fallos", 0) >= 2)
R["origen_pistas_que_fallaron"] = dict(tipos); R["ejemplos_pista_mala"] = ejemplos

# 3) errores reales de proyectos en 24 h (entrenar.log) y si YA había entrada para ellos
lines = open(H("~/waix/work/entrenar.log"), errors="ignore").read().splitlines()
sel = []; dia = AHORA.date(); prev = None
for l in reversed(lines):
    m = re.match(r"^(\d\d):(\d\d):(\d\d) (.*)$", l)
    if not m: continue
    t = datetime.time(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    if prev and t > prev: dia -= datetime.timedelta(days=1)
    prev = t; dt = datetime.datetime.combine(dia, t)
    if dt < DESDE: break
    sel.append((dt, m.group(4)))
sel.reverse()
errs = []
for dt, s in sel:
    if "ok=False" not in s or not re.search(r"reposo (proyecto|forzado|local|maestr)", s): continue
    m = re.search(r"error=['\"](.*?)['\"]\s*$", s) or re.search(r"error=(.*)$", s)
    e = (m.group(1) if m else "").strip()
    slug = (re.search(r"Proyecto (\w+) paso (\d+)", s) or re.search(r"forzado (\w+)", s))
    errs.append(dict(t=dt.strftime("%d/%m %H:%M"), slug=slug.group(1) if slug else "?", err=e[:300], linea=s[:160]))
R["fallos_registrados_entrenar_log"] = len(errs)
import consulta as CQ
def firma(e):
    e = re.sub(r"\d+", "N", e); e = re.sub(r"'[^']*'", "'X'", e); return e[:120]
def tiene_entrada(e, lang=None):
    ln = [x for x in re.split(r"\s*\|\s*|\n", e) if x.strip()]
    for L in E.values():
        for x in L:
            p = x.get("pattern", "") if isinstance(x, dict) else ""
            if len(p) < 20: continue
            try:
                if any(re.search(p, y, re.I) for y in ln + [e]): return p[:60]
            except re.error: pass
    return ""
cnt = collections.Counter(firma(x["err"]) for x in errs if x["err"])
rep = []
for fz, n in cnt.most_common():
    ej = next(x for x in errs if x["err"] and firma(x["err"]) == fz)
    pe = tiene_entrada(ej["err"])
    rep.append(dict(veces=n, error=ej["err"][:110], proyecto=ej["slug"], ya_habia_entrada=bool(pe), entrada=pe))
R["errores_distintos_24h"] = len(rep)
R["errores_repetidos_con_entrada"] = sum(1 for r in rep if r["veces"] >= 2 and r["ya_habia_entrada"])
R["repeticiones_de_errores_con_entrada"] = sum(r["veces"] - 1 for r in rep if r["veces"] >= 2 and r["ya_habia_entrada"])
R["fallos_sin_texto_de_error"] = sum(1 for x in errs if not x["err"])
R["top_errores"] = rep[:12]

# 4) herramientas en proyectos (no solo maestría)
src = open(H("~/waix/bin/proyectos.py"), errors="ignore").read()
R["proyectos_usa"] = {k: bool(re.search(p, src)) for k, p in {"mochila_antes_del_1er_intento": r"mochila", "bloques": r"_BQ\.para_tarea", "dividir_paso": r"_DP\.(sugerir_en_prompt|aplicar)",
                      "diccionario_consulta": r"_CQ\.para_pedido_lang", "hormiga": r"_hormiga\(", "diccionario_en_1er_intento": r"_CQ\.para_pedido_lang\([^\n]*tarea[^\n]*\)\s*#?.*primer"}.items()}
pt = [l for l in open(H("~/waix/work/pedido_tam.log"), errors="ignore") if l.startswith(AHORA.strftime("%d/%m")) or l.startswith(DESDE.strftime("%d/%m"))]
R["pedido_tam_24h"] = dict(lineas=len(pt), dic_con_bytes=sum(1 for l in pt if re.search(r"dic_bytes=[1-9]", l)), err_con_bytes=sum(1 for l in pt if re.search(r"err_bytes=[1-9]", l)))
try:
    pm = open(H("~/.waix/para_mentor.md"), errors="ignore").read() if os.path.exists(H("~/.waix/para_mentor.md")) else ""
except Exception: pm = ""
R["subpasos_aplicados_hoy"] = len(re.findall(r"\[" + AHORA.strftime("%d/%m") + r" [\d:]+\] Aplicados subpasos", pm))
print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
