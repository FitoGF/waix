#!/usr/bin/env python3
"""Auto-pausa: un proyecto trabado se pausa tras 20 intentos en un día (antes 50).

16/11 OK FitoGF («Ok, todo»). 19/11 FitoGF: el aviso operativo YA NO va al Consejo (canal.md);
va a log + pide_mentor + Telegram. Reanuda a medianoche local (São Paulo).
La pausa no se levanta con autopista el mismo día.
"""
import os, json, time

H = os.path.expanduser
REP = H("~/.waix/entrenamiento")
INTENTOS_DIA_MAX = 20  # 17/11 21:29 OK FitoGF: tope bajado de 50 a 20
PAUSA_ON = False  # 27/11 sintopes GROK (FitoGF 11:40 «elimina todos los topes»): ya no pausa por intentos/día; solo cuenta (estadística)
INTENTOS_DIA = os.path.join(REP, "intentos_proyecto_dia.json")
CANAL = H("~/.waix/equipo/canal.md")


def hoy_local(ts=None):
    return time.strftime("%Y-%m-%d", time.localtime(ts if ts is not None else time.time()))


def proxima_medianoche(ts=None):
    t = ts if ts is not None else time.time()
    lt = time.localtime(t)
    return time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1)) + 86400


def _cargar():
    try:
        d = json.load(open(INTENTOS_DIA, encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _guardar(d):
    os.makedirs(os.path.dirname(INTENTOS_DIA), exist_ok=True)
    tmp = INTENTOS_DIA + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, INTENTOS_DIA)


def registrar(slug, ts=None):
    """Suma un intento del proyecto en el día local y devuelve el total de hoy."""
    dia = hoy_local(ts)
    d = _cargar()
    dia_map = d.get(dia) if isinstance(d.get(dia), dict) else {}
    n = int(dia_map.get(slug, 0) or 0) + 1
    dia_map[slug] = n
    d[dia] = dia_map
    dias = sorted(k for k in d if isinstance(k, str) and len(k) == 10 and k[4] == "-")
    for k in dias[:-14]:
        d.pop(k, None)
    try:
        _guardar(d)
    except Exception:
        pass
    return n


def cuenta(slug, ts=None):
    dia = hoy_local(ts)
    d = _cargar()
    dia_map = d.get(dia) if isinstance(d.get(dia), dict) else {}
    try:
        return int(dia_map.get(slug, 0) or 0)
    except Exception:
        return 0


def activa(pr, pa=None, ts=None):
    """True si este proyecto está en pausa por el tope de intentos de hoy."""
    if not PAUSA_ON:
        return False
    t = ts if ts is not None else time.time()
    dia = hoy_local(t)
    if (pr or {}).get("pausa_intentos_dia") == dia:
        hasta = 0
        if pa is not None:
            hasta = pa.get("pausa_hasta") or 0
        if not hasta:
            for x in (pr.get("pasos") or []):
                if x.get("pausa_intentos_dia") == dia:
                    hasta = max(hasta, x.get("pausa_hasta") or 0)
        return t < (hasta or proxima_medianoche(t))
    if pa is not None and pa.get("pausa_intentos_dia") == dia:
        return t < (pa.get("pausa_hasta") or proxima_medianoche(t))
    return False


def avisar_operativo(corto, detalles, de="waix"):
    """19/11 FitoGF: avisos operativos de Waix NO van al Consejo (canal.md).
    Van a log + pide_mentor.jsonl + Telegram.
    """
    import sys
    ts = time.strftime("%Y-%m-%dT%H:%M:%S-03:00", time.localtime())
    corto = (corto or "").strip()
    detalles = (detalles or "").strip()
    try:
        logp = H("~/waix/logs/waix_avisos_operativos.log")
        os.makedirs(os.path.dirname(logp), exist_ok=True)
        with open(logp, "a", encoding="utf-8") as f:
            f.write("%s\n%s\n%s\n---\n" % (ts, corto, detalles))
    except Exception:
        pass
    try:
        pm = os.path.join(REP, "pide_mentor.jsonl")
        with open(pm, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "hora": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "de": de,
                "tipo": "aviso_pausa",
                "texto": corto,
                "detalles": detalles,
                "estado": "info",
            }, ensure_ascii=False) + "\n")
    except Exception:
        pass
    try:
        sys_path = H("~/waix/bin")
        if sys_path not in sys.path:
            sys.path.insert(0, sys_path)
        import proyectos as _P
        if hasattr(_P, "_avisar_tg"):
            _P._avisar_tg("⏸ " + corto)
    except Exception:
        try:
            from notify import notificar
            notificar("⏸ " + corto, "alerta")
        except Exception:
            pass


def avisar_canal(corto, detalles, de="waix"):
    """Compat: ya NO escribe en canal.md (Consejo)."""
    return avisar_operativo(corto, detalles, de=de)



def aplicar(pr, pa, n, ts=None):
    """Si n llegó al tope y aún no se avisó hoy: pausa hasta medianoche y avisa. True si acaba de pausar."""
    if not PAUSA_ON:
        return False
    if n < INTENTOS_DIA_MAX:
        return False
    t = ts if ts is not None else time.time()
    dia = hoy_local(t)
    # Ya pausado hoy, o ya se avisó hoy (aunque un rescate haya limpiado la pausa): no repetir aviso
    if (pa or {}).get("pausa_intentos_dia") == dia or (pr or {}).get("pausa_intentos_dia") == dia:
        return False
    ya_aviso = (pr or {}).get("aviso_tope_intentos_dia") == dia
    hasta = proxima_medianoche(t)
    prev = pa.get("pausa_hasta") or 0
    pa["pausa_hasta"] = max(prev, hasta)
    pa["pausa_intentos_dia"] = dia
    pr["pausa_intentos_dia"] = dia
    pr["aviso_tope_intentos_dia"] = dia  # 18/11: sobrevive al rescate; evita spam de avisos
    pr["nota_pausa_intentos"] = f"{dia}: {n} intentos; reanuda tras medianoche local."
    # Evita que una autopista del mismo día la levante
    pa["autopista_bloqueada_por_tope_dia"] = True
    if ya_aviso:
        return True  # re-pausa silenciosa
    hora = time.strftime("%H:%M", time.localtime(hasta))
    fecha = time.strftime("%d/%m", time.localtime(hasta))
    nombre = pr.get("nombre") or pr.get("slug")
    try:
        avisar_canal(
            f"Pausé hasta mañana el proyecto «{nombre}», porque hoy ya lo intenté {INTENTOS_DIA_MAX} veces sin terminar el paso. Mañana lo retomo solo.",
            f"- Proyecto: {pr.get('slug')} (paso {pa.get('id')})\n"
            f"- Intentos de hoy: {n} (tope {INTENTOS_DIA_MAX})\n"
            f"- Lo retomo el {fecha} a las 00:00 (hora de São Paulo; la marca interna llega a las {hora})\n"
            f"- No se borró ningún avance.",
            de="waix",
        )
    except Exception:
        pass
    return True
