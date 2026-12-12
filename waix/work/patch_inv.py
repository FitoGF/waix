import os,re
p=os.path.expanduser("~/waix/modulos/local_rutas.py")
s=open(p,encoding="utf-8").read()
old='''    pr = _P.desde_pedido(titulo)  # slug corto y legible; el pedido completo va en pedido/contexto
    if pr.get("pedido") == titulo:'''
new='''    # 10/11: diseño con investigar.disenar (manual arquitectura_proyectos.md; local primero, Colmena 1 vez solo si falta,
    # cupo 500/día y máx. 2/proyecto/día). Si falla, plantilla desde_pedido como antes.
    _d = _disenar_proyecto(pedido, _P._slug(titulo), _P)
    if _d and _d[0] == "existente":
        return _d[1]
    if _d and _d[0] == "nuevo":
        pr, fuente = _d[1], _d[2]
        return (f"Listo: lo registré como proyecto propio «{pr['slug']}» con {len(pr['pasos'])} pasos chicos, "
                f"diseñado según mi manual de arquitectura ({'local' if fuente == 'local' else 'local + una consulta a la Colmena'}). "
                "Lo programo yo en local, en mi ciclo de proyectos, trabajando en copias; cuando pase sus pruebas te lo dejo para revisar."), f"proyecto_nuevo (diseño {fuente}, investigar)"
    pr = _P.desde_pedido(titulo)  # slug corto y legible; el pedido completo va en pedido/contexto
    if pr.get("pedido") == titulo:'''
assert s.count(old)==1
s=s.replace(old,new)
helper='''
def _log_disenar(det):
    try: open(H("~/waix/work/investigar_ruta.log"), "a", encoding="utf-8").write(time.strftime("%d/%m %H:%M:%S ") + det[:300] + "\\n")
    except Exception: pass

def _disenar_proyecto(pedido, slug, _P):
    """investigar.disenar -> ('existente', (resp, herr)) | ('nuevo', pr, fuente) | None (usar plantilla)."""
    try:
        import sys as _s
        if H("~/waix/modulos") not in _s.path: _s.path.insert(0, H("~/waix/modulos"))
        import investigar as _I
        r = _I.disenar(pedido, nube=True, registrar=False, slug=slug)
    except Exception as e:
        _log_disenar(f"{slug}: error {type(e).__name__}: {e}"); return None
    if not isinstance(r, dict):
        _log_disenar(f"{slug}: respuesta no dict"); return None
    if r.get("existente"):
        pr = _I.proyecto_existente(slug)
        if not pr:
            _log_disenar(f"{slug}: existente pero ilegible"); return None
        ok = sum(1 for x in pr.get("pasos") or [] if x.get("estado") == "ok")
        if pr.get("estado") in ("en_espera", "pendiente", "propuesto") and ok < len(pr.get("pasos") or []):
            pr["estado"] = "activo"; pr["ult_t"] = 0; _P.guardar(pr)
        _log_disenar(f"{slug}: existente ({ok}/{len(pr.get('pasos') or [])})")
        return "existente", ((f"Eso ya es un proyecto mío: «{pr['slug']}» ({ok}/{len(pr.get('pasos') or [])} pasos hechos). "
                "Lo trabajo yo en local, paso a paso, en una copia (sin tocar la app en uso), y lo puse primero en la cola."), "proyecto_existente (local, investigar)")
    pr = r.get("proyecto")
    if not r.get("ok") or not isinstance(pr, dict) or not pr.get("pasos"):
        _log_disenar(f"{slug}: sin diseño válido ({r.get('det')})"); return None
    try:
        pr["slug"] = slug
        pr["estado"] = "activo"; pr["ult_t"] = 0
        pr["pedido"] = "Pedido del usuario " + time.strftime("%d/%m %H:%M") + ": " + pedido
        pr.setdefault("creado", time.time()); pr.setdefault("copiar", []); pr.setdefault("destino", [])
        pr["diseno"] = {"fuente": r.get("fuente"), "consultas_nube": r.get("consultas_nube", 0), "t": time.time()}
        for x in pr["pasos"]:
            c = x.get("contexto") or ""
            if "Pedido del usuario" not in c: x["contexto"] = (c + " Pedido del usuario: " + pedido).strip()
            for k, v in (("estado", "pendiente"), ("racha", 0), ("pistas_dadas", 0), ("intentos", 0), ("pistas", [])): x.setdefault(k, v)
        pr = _P.crear(pr)
    except Exception as e:
        _log_disenar(f"{slug}: error al registrar {type(e).__name__}: {e}"); return None
    _log_disenar(f"{slug}: nuevo {len(pr.get('pasos') or [])} pasos, fuente={r.get('fuente')}, nube={r.get('consultas_nube', 0)}")
    return "nuevo", pr, r.get("fuente") or "local"
'''
s=s.replace("\ndef ruta_implementar(text):", helper+"\ndef ruta_implementar(text):",1)
open(p,"w",encoding="utf-8").write(s)
