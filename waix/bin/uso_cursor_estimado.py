#!/usr/bin/env python3
"""Actualiza el cupo estimado de cursor-waix-1 en ~/waix/www/uso_mentores.json
a partir de la última captura real + ritmo (%/h). Marca estimado=true.
Uso:
  uso_cursor_estimado.py              # recalcular
  uso_cursor_estimado.py --real 34 --hora 2026-11-18T13:17:00-03:00
  uso_cursor_estimado.py --bump 0.08  # sumar actividad (mentor_estado)
"""
import json, os, sys
from datetime import datetime, timezone, timedelta

SP = timezone(timedelta(hours=-3))
USO = os.path.expanduser("~/waix/www/uso_mentores.json")
BASE = os.path.expanduser("~/.waix/equipo/uso_cursor_base.json")

def now():
    return datetime.now(SP)

def now_s():
    return now().strftime("%Y-%m-%dT%H:%M:%S-03:00")

def parse_ts(s):
    s = str(s or "").strip()
    if s.endswith("-03:00"):
        s = s[:-6]
    s = s.replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=SP)
        except Exception:
            pass
    return now()

def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)

def ritmo_desde(caps):
    if len(caps) < 2:
        return 0.26
    a, b = caps[0], caps[-1]
    dt = (parse_ts(b["hora"]) - parse_ts(a["hora"])).total_seconds() / 3600.0
    if dt < 0.1:
        return 0.26
    r = (float(b["pct"]) - float(a["pct"])) / dt
    return max(0.05, min(2.0, r))

def actualizar(real=None, hora=None, bump=0.0):
    base = load_json(BASE, {"capturas_reales": [], "ritmo_pct_por_hora": 0.26, "actividad_extra_pct": 0.0})
    caps = list(base.get("capturas_reales") or [])
    if real is not None:
        caps.append({"hora": hora or now_s(), "pct": float(real), "fuente": "captura FitoGF"})
        # keep last 12
        caps = caps[-12:]
        base["capturas_reales"] = caps
        base["actividad_extra_pct"] = 0.0
    if bump:
        base["actividad_extra_pct"] = float(base.get("actividad_extra_pct") or 0) + float(bump)
    base["ritmo_pct_por_hora"] = round(ritmo_desde(caps), 4)
    save_json(BASE, base)

    if not caps:
        return None
    last = caps[-1]
    pct_real = float(last["pct"])
    t0 = parse_ts(last["hora"])
    horas = max(0.0, (now() - t0).total_seconds() / 3600.0)
    ritmo = float(base.get("ritmo_pct_por_hora") or 0.26)
    extra = float(base.get("actividad_extra_pct") or 0)
    pct_est = pct_real + ritmo * horas + extra
    pct_est = round(max(0.0, min(99.9, pct_est)), 1)
    estimado = horas > 0.02 or extra > 0  # just after real capture, still mark if we want always clear
    # Always label as estimado unless refreshed within 2 min of real and no bump
    estimado = not (horas < (2 / 60.0) and extra <= 0)

    uso = load_json(USO, {})
    uso["actualizado"] = now_s()
    gb = uso.get("grok_bot") if isinstance(uso.get("grok_bot"), dict) else {}
    # 27/11 FitoGF: cupo Premium unificado GROK+COMPOSER — no pisar con estimación vieja solo-COMPOSER
    prem = uso.get("premium") if isinstance(uso.get("premium"), dict) else {}
    if prem.get("compartido") or (gb.get("reinicio") or gb.get("reinicio_texto")):
        # mantener barra unificada; opcionalmente refrescar pct si --real
        if real is not None:
            pct = float(real)
            prem = dict(prem or {})
            prem.update({
                "pct_usado": pct,
                "actualizado": now_s(),
                "compartido": True,
                "mentores": ["grok-bot", "cursor-waix-1"],
                "nota": "Cupo Premium unificado GROK+COMPOSER (captura real).",
            })
            if gb.get("reinicio"):
                prem["reinicio"] = gb.get("reinicio")
                prem["reinicio_texto"] = gb.get("reinicio_texto")
            uso["premium"] = prem
            for key in ("grok_bot", "cursor_waix_1"):
                u = dict(uso.get(key) or {})
                u["pct_usado"] = pct
                u["cupo_unificado"] = True
                u["actualizado"] = now_s()
                if prem.get("reinicio"):
                    u["reinicio"] = prem.get("reinicio")
                    u["reinicio_texto"] = prem.get("reinicio_texto")
                for k in ("estimado", "pct_real", "captura_hora", "ritmo_pct_por_hora",
                          "horas_desde_captura", "ciclo_aparente", "fuente", "nota",
                          "sin_cupo", "modo_ahorro"):
                    u.pop(k, None)
                uso[key] = u
            save_json(USO, uso)
            return uso.get("cursor_waix_1")
        # sin captura nueva: no reescribir estimación divergente
        return uso.get("cursor_waix_1") or uso.get("premium") or gb
    cur = {
        "pct_usado": pct_est if estimado else pct_real,
        "estimado": True if estimado else False,
        "pct_real": pct_real,
        "captura_hora": last.get("hora"),
        "ritmo_pct_por_hora": ritmo,
        "horas_desde_captura": round(horas, 2),
        "ciclo_aparente": "mensual (sin fecha de renovación confirmada)",
        "fuente": last.get("fuente") or "captura FitoGF",
        "nota": (
            ("Estimado: %s%% (desde captura real %s%% a las %s; ritmo ~%s%%/h)."
             % (pct_est, pct_real, str(last.get("hora") or "")[11:16], ritmo))
            if estimado else
            ("Dato real de captura: %s%% (%s)." % (pct_real, last.get("hora")))
        ),
    }
    # if within 2 min of capture, show real but still note method exists
    if not estimado:
        cur["pct_usado"] = pct_real
        cur["estimado"] = False
        cur["nota"] = "Dato real de captura %s%% (%s). Luego se estima sola sin nueva captura." % (
            pct_real, str(last.get("hora") or "")[11:16]
        )
    uso["cursor_waix_1"] = cur
    if gb:
        uso["grok_bot"] = gb
    save_json(USO, uso)
    return cur

def main():
    args = sys.argv[1:]
    real = None
    hora = None
    bump = 0.0
    i = 0
    while i < len(args):
        if args[i] == "--real" and i + 1 < len(args):
            real = float(args[i + 1]); i += 2
        elif args[i] == "--hora" and i + 1 < len(args):
            hora = args[i + 1]; i += 2
        elif args[i] == "--bump" and i + 1 < len(args):
            bump = float(args[i + 1]); i += 2
        else:
            i += 1
    cur = actualizar(real=real, hora=hora, bump=bump)
    print(json.dumps(cur or {}, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
