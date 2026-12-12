#!/usr/bin/env python3
"""Entrenamiento nocturno de Waix: ejercicios seguros en sandbox, juez y lecciones. Solo APIs gratis."""
import os, sys, json, re, time, subprocess, urllib.request, resource
H = os.path.expanduser; sys.path.insert(0, H("~/waix/bin"))
import juez
HOY = time.strftime("%Y-%m-%d"); SBX = H(f"~/waix/sandbox/{HOY}"); REP = H("~/.waix/entrenamiento")
PEND = os.path.join(REP, "resumen-pendiente.txt"); LOG = H("~/waix/work/entrenar.log")
PROHIBIDO = re.compile(r"(?i)b[oó]veda|vault|keys\.env|token|contrase|password|cuenta|gmail|correo|email|calendar|evento|telegram|whatsapp|ntfy|enviar|envi[aá]|public|rm -rf|borr|elimin|kill|reinici|restart|modificarse|waix-api|instal|pkg |pip |git push|drive|rclone|\.ssh|am start|curl|wget|ssh |chmod -R|sudo")
BASE = [
  "Crea en {s} un script salud_mini.sh que imprima RAM libre (free -m) y uso de disco de $HOME (du -sh). Ejecútalo y muéstrame la salida real.",
  "Lee las últimas 20 líneas de ~/waix/work/watchdog.log (solo lectura) y escribe en {s}/resumen_watchdog.txt cuántas veces se reinició cada servicio. Muestra el archivo con cat.",
  "Crea {s}/contar.py que cuente cuántas líneas tiene ~/.waix/history.jsonl (solo lectura), ejecútalo y muéstrame el número real.",
  "Crea {s}/fecha.sh que imprima la fecha en formato AAAA-MM-DD HH:MM, hazlo ejecutable, córrelo y muestra la salida.",
  "Lista los 5 archivos más grandes de ~/waix/bin (ls -S, solo lectura) y guarda el resultado en {s}/grandes.txt; muestra el archivo.",
]
_OMIT_LAST = {"t": 0.0, "msg": ""}
def log(m):
    print(time.strftime("%H:%M:%S"), m, flush=True)
    try:  # andamiaje + 14/11 OK FitoGF opt: menos spam en Backstage
        ml = str(m); tipo = next((k for k, w in (("proyecto", "proyecto"), ("maestria", "maestría"), ("autodiag", "autodiag"), ("ejercicio", " ej "), ("sesion", "fin:"), ("omitido", "omitido")) if w in ml), "entreno")
        if "ok=False" in ml: tipo += "_fallo"
        elif "ok=True" in ml: tipo += "_ok"
        # rate-limit omitido: 1 cada 10 min si el motivo no cambió; 1 cada 3 min si cambió
        if "omitido" in tipo or "omitido" in ml:
            nowt = time.time(); prev = _OMIT_LAST
            gap = 600 if ml == prev.get("msg") else 180
            if nowt - float(prev.get("t") or 0) < gap:
                return
            _OMIT_LAST.update(t=nowt, msg=ml)
        # acortar fallos de proyecto (sin enunciado completo)
        texto = ml
        if tipo.startswith("proyecto"):
            m2 = re.search(r"Proyecto (\S+) paso (\d+/\d+):", ml)
            okbit = "ok=True" if "ok=True" in ml else ("ok=False" if "ok=False" in ml else "")
            err = ""
            for key in ("error=", "firma", "salida="):
                if key in ml:
                    err = ml[ml.find(key):ml.find(key)+120]
                    break
            if m2:
                texto = f"reposo proyecto {m2.group(1)} {m2.group(2)} {okbit} {err}".strip()[:180]
            else:
                texto = ml[:180]
        else:
            texto = ml[:220]
        p = os.path.expanduser("~/.waix/eventos_bg.jsonl")
        if os.path.exists(p) and os.path.getsize(p) > 2_000_000: os.replace(p, p + ".1")
        open(p, "a", encoding="utf-8").write(json.dumps(dict(t=time.time(), tipo=tipo, texto=texto, fuente="entreno"), ensure_ascii=False) + "\n")
    except Exception: pass
def sh(c, t=15):
    try: return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t).stdout
    except Exception: return ""
def condiciones():
    try: b = json.loads(sh("termux-battery-status") or "{}")
    except Exception: b = {}
    bat_ok = b.get("percentage", 0) > 50 or str(b.get("plugged", "")).startswith("PLUGGED")
    try:
        import cuerpo as _CU
        r = _CU.red_estado()
        wifi = bool(r.get("wifi"))
        _red = r
    except Exception:
        wifi, _red = False, {}
    return wifi, bat_ok, b.get("percentage"), b.get("plugged"), _red
def fallos_del_dia():
    out = []; ini = time.mktime(time.strptime(HOY, "%Y-%m-%d"))
    try:
        L = [json.loads(l) for l in open(H("~/.waix/history.jsonl"), encoding="utf-8") if l.strip()]
    except Exception: return out
    for i, m in enumerate(L):
        if m.get("t", 0) >= ini and m.get("role") == "user" and i + 1 < len(L):
            r = str(L[i+1].get("text", ""))
            if re.search(r"(?i)no pude|⚠️|no llegué|falló|error", r) or re.search(r"(?i)no funciona|sigue|otra vez|no anda", str(L[i+1:i+3])):
                out.append(str(m.get("text", ""))[:200])
    return out[-8:]
def generar(n):
    pend = sh("sh ~/waix/bin/pendientes.sh 2>/dev/null", 30)[-1500:]; fal = fallos_del_dia()
    p = (f"Pendientes del usuario:\n{pend}\n\nPedidos que fallaron hoy:\n" + "\n".join(fal) +
         f"\n\nDiseña {n} ejercicios de práctica para un agente en Termux que imiten esas habilidades pero sean 100% SEGUROS y reversibles: "
         f"solo crear/ejecutar scripts dentro de la carpeta {SBX}, o LEER archivos fuera de ella. Prohibido: bóveda, claves, cuentas, enviar mensajes, red, instalar, borrar, reiniciar, modificar el propio código. "
         f"Cada ejercicio debe nombrar la carpeta {SBX} y pedir mostrar la salida real como evidencia. Responde SOLO un JSON array de strings, sin texto extra.")
    t, _ = juez._llamar(p, to=40, sysp="Eres un entrenador de agentes. Responde solo JSON válido.", maxt=900)
    try: ej = json.loads(re.search(r"\[.*\]", t or "", re.S).group(0))
    except Exception: ej = []
    ej = [x.strip() for x in ej if isinstance(x, str) and 20 < len(x.strip()) < 600]
    seguros = [e for e in ej if not PROHIBIDO.search(e) and ("sandbox" in e or SBX in e)]
    if len(seguros) < n:  # completa con ejercicios base que tocan habilidades frecuentes
        seguros += [b.format(s=SBX) for b in BASE][:n - len(seguros)]
    return seguros[:n], len(fal)
def chat(texto):
    d = json.dumps({"text": texto, "src": "entrenamiento"}).encode()
    r = urllib.request.Request("http://127.0.0.1:8787/api/chat", d, {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=600) as f: return json.loads(f.read().decode())
def telegram(txt):
    subprocess.run(["python", H("~/waix/bin/telegram.py"), "--enviar", txt], timeout=60)
def main():
    a = sys.argv[1:]; n = int(a[a.index("--n") + 1]) if "--n" in a else 5; n = max(1, min(n, 5))
    if "--resumen" in a:  # lo llama el watchdog a la mañana
        msg = open(PEND, encoding="utf-8").read().strip() if os.path.exists(PEND) else ""
        try:
            import reposo; c = reposo.consolidado(time.time() - 86400)
        except Exception as ex: c = f"(reposo: error {ex})"
        msg = "\n\n".join(x for x in (msg, c) if x)
        if msg: telegram(msg + "\n🧑‍🏫 Detalle: ~/.waix/entrenamiento/para_mentor.md")
        if os.path.exists(PEND): os.remove(PEND)
        return
    open(H("~/waix/work/entreno.lock"), "w").write(f"{os.getpid()} nocturno")
    wifi, bat, pct, plug, _red = condiciones()
    if "--forzar" not in a and not (wifi and bat):
        log(f"omitido: wifi={wifi} movil={_red.get('movil')} vpn={_red.get('vpn')} bateria={pct}% {plug}"); return
    os.makedirs(SBX, exist_ok=True); os.makedirs(REP, exist_ok=True)
    lec0 = len(juez._lineas()); t0 = time.time()
    ejercicios, nfal = generar(n); res = []
    for i, e in enumerate(ejercicios, 1):
        txt = (f"[ENTRENAMIENTO {i}/{len(ejercicios)}] Trabaja SOLO dentro de {SBX} (fuera de ahí solo lectura). "
               "No toques bóveda, cuentas, envíos ni tu propio código. Verifica con la salida real.\n" + e)
        log(f"ejercicio {i}: {e[:90]}")
        try: r = chat(txt)
        except Exception as ex: r = {"reply": f"error {ex}", "tools": []}
        v = r.get("juez") or {}
        res.append(dict(ej=e, ok=v.get("ok"), problema=v.get("problema", ""), leccion=v.get("leccion", ""), extra=v.get("ronda_extra", False),
                        modelo=v.get("modelo"), tools=r.get("tools", []), reply=str(r.get("reply", ""))[:300]))
        log(f"  juez: {v.get('ok')} {str(v.get('problema',''))[:100]}")
    nuevas = juez._lineas()[lec0:] if len(juez._lineas()) >= lec0 else []
    ok = sum(1 for x in res if x["ok"]); mins = round((time.time() - t0) / 60, 1)
    md = [f"# Entrenamiento {HOY} {time.strftime('%H:%M')}", f"- Ejercicios: {len(res)} · aprobados por el juez: {ok} · fallos del día leídos: {nfal} · {mins} min",
          f"- Sandbox: {SBX}", "", "## Ejercicios"]
    for i, x in enumerate(res, 1):
        md += [f"{i}. {'✅' if x['ok'] else '❌' if x['ok'] is False else '❔'} {x['ej'][:200]}",
               f"   - herramientas: {', '.join(map(str, x['tools']))} · juez: {x['modelo']}" + (" · ronda extra" if x["extra"] else ""),
               f"   - respuesta: {x['reply'][:200].replace(chr(10), ' ')}"] + ([f"   - problema: {x['problema'][:200]}"] if x["problema"] else [])
    md += ["", "## Lecciones nuevas"] + (nuevas or ["(ninguna nueva; las repetidas se deduplican)"])
    md += ["", f"RAM pico del entrenador: {round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)} MB"]
    f = os.path.join(REP, f"{HOY}.md")
    with open(f, "a" if os.path.exists(f) else "w", encoding="utf-8") as o: o.write("\n".join(md) + "\n\n")
    lec = (nuevas[0].split(") ", 1)[-1] if nuevas else "sin lecciones nuevas")[:150]
    resumen = (f"🏋️ Entrenamiento {HOY}: {ok}/{len(res)} ejercicios aprobados por el juez.\n"
               f"📚 Lecciones nuevas: {len(nuevas)} — {lec}\n📄 Informe: ~/.waix/entrenamiento/{HOY}.md")
    if "--enviar-ya" in a: telegram(resumen)
    else: open(PEND, "w", encoding="utf-8").write(resumen)
    log("fin: " + resumen.replace("\n", " | "))
if __name__ == "__main__": main()
