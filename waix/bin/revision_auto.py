#!/usr/bin/env python3
"""Revisión automática de proyectos terminados (pedido FitoGF 25/11/2026 09:00).
Vuelve a probar cada paso con su checker sobre el archivo actual. Si todo pasa y el código
no está "hecho trampa" (imprimir la respuesta fija), lo aprueba (mentor_revisado.ok).
Si algo falla, reabre esos pasos para que Waix los rehaga. No borra nada; guarda copia del JSON.
Uso: python ~/waix/bin/revision_auto.py [--slug X] [--dry-run]
"""
import os, sys, json, time, shutil, re, argparse
HOME = os.path.expanduser("~")
sys.path.insert(0, os.path.join(HOME, "waix", "bin"))
PDIR = os.path.join(HOME, ".waix", "entrenamiento", "proyectos")
LOG = os.path.join(HOME, "waix", "work", "revision_auto.jsonl")

def _trampa(paso, wd):
    c = paso.get("check") or {}
    esp = str(c.get("esperado") or "").strip()
    f = os.path.join(wd, paso.get("archivo") or "")
    if c.get("tipo") != "py_func" or len(esp) < 4 or not os.path.isfile(f):
        return ""
    src = open(f, errors="ignore").read()
    for lin in src.splitlines():
        l = lin.strip()
        if l.startswith("print(") and esp in l:
            return "imprime la respuesta fija en vez de calcularla"
    return ""

def revisar(slug=None, dry=False):
    import proyectos as P
    res = []
    for name in sorted(os.listdir(PDIR)):
        if not name.endswith(".json"): continue
        s = name[:-5]
        if slug and s != slug: continue
        path = os.path.join(PDIR, name)
        try: pr = json.load(open(path, encoding="utf-8"))
        except Exception: continue
        pr["slug"] = pr.get("slug") or s
        mr = pr.get("mentor_revisado") if isinstance(pr.get("mentor_revisado"), dict) else {}
        if not pr.get("revision_pendiente") or mr.get("ok"): continue
        pasos = pr.get("pasos") or []
        if not pasos or not all(p.get("estado") == "ok" for p in pasos): continue
        wd = P._wd(pr)
        fallos = []
        for i, pa in enumerate(pasos, 1):
            try:
                ok, det = P.check(pa, wd)
            except Exception as e:
                ok, det = False, f"error al probar: {e}"
            t = _trampa(pa, wd) if ok else ""
            if not ok or t:
                fallos.append({"paso": i, "titulo": pa.get("titulo", ""), "motivo": t or str(det)[:300]})
        r = {"slug": s, "t": time.time(), "pasos": len(pasos), "fallos": fallos}
        res.append(r)
        if dry: continue
        shutil.copy2(path, path + ".bak-revauto-" + time.strftime("%Y%m%d%H%M%S"))
        if not fallos:
            pr["mentor_revisado"] = {"ok": True, "por": "revision_auto", "t": time.time(),
                                     "nota": f"{len(pasos)} pasos vueltos a probar: todos OK"}
            pr["revision_pendiente"] = False
            if pr.get("estado") not in ("produccion", "aprobado") and not pr.get("destino"):
                pr["estado"] = "produccion"
            pr.setdefault("completado_t", time.time())
            try:  # 25/11 regla FitoGF: sin forma de uso → «sin uso» para que el mentor le busque uno
                import mis_proyectos as _MP
                if _MP.registrar(s): pr.pop("sin_uso", None)
                else: _MP.marcar_sin_uso(pr)
            except Exception: pass
        else:
            for fx in fallos:
                pa = pasos[fx["paso"] - 1]
                pa["estado"] = "pendiente"; pa["racha"] = 0
                pa["ult"] = "[revisión automática] " + fx["motivo"]
            pr["estado"] = "activo"
            pr.pop("completado_t", None)
            pr["revision_pendiente"] = False
            pr["mentor_revisado"] = {"ok": False, "por": "revision_auto", "t": time.time(),
                                     "nota": "reabierto: " + "; ".join(f"paso {f['paso']}: {f['motivo'][:80]}" for f in fallos)}
        P.guardar(pr)
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        open(LOG, "a", encoding="utf-8").write(json.dumps(r, ensure_ascii=False) + "\n")
    return res

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--slug"); a.add_argument("--dry-run", action="store_true")
    x = a.parse_args()
    print(json.dumps(revisar(x.slug, x.dry_run), ensure_ascii=False, indent=1))
