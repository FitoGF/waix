#!/usr/bin/env python
"""turno_gemini.py 11/11: turno autónomo de gemini-waix-1 como MENTOR (cambio del usuario 15:45).
Gemini CLI corre sin pantalla en --approval-mode yolo, con prohibiciones duras en gemini_politica.toml
(borrar, matar por nombre, instalar, root, git push, secretos) y reglas en GEMINI.md. Tope 20 min.
Todo lo que hace (cada herramienta y su resultado) queda en ~/waix/work/gemini_turnos.log."""
import os, re, sys, json, time, signal, subprocess, datetime, hashlib, shutil
H = os.path.expanduser
EQ, ENT, W, B = H("~/.waix/equipo"), H("~/.waix/entrenamiento"), H("~/waix/work"), H("~/waix/bin")
CANAL, PM = f"{EQ}/canal.md", f"{ENT}/para_mentor.md"
POLITICA = f"{B}/gemini_politica.toml"
MODELOS = ["gemini-3.5-flash", "gemini-3.1-flash-lite", "gemini-2.5-pro"]
NOMBRE, TOPE = "gemini-waix-1", 20 * 60
CLAVE_RE = re.compile(r"AIza[0-9A-Za-z_\-]{20,}")

def log(s): print(f"[{time.strftime('%F %T')}] {s}", flush=True)
def red(s): return CLAVE_RE.sub("[CLAVE]", str(s))
def tam(p): return os.path.getsize(p) if os.path.exists(p) else 0
def hash_pref(p, n):
    with open(p, "rb") as f: return hashlib.sha1(f.read(n)).hexdigest()

PROMPT = """Es tu turno automático de mentor de Waix ({ahora}-03:00, America/Sao_Paulo). Nadie te mira: no hagas preguntas.
Sigue GEMINI.md (facultades y prohibiciones). Tienes hasta {min} minutos.
1. Lee el final de ~/.waix/equipo/canal.md, los títulos «## pista» y el final de ~/.waix/entrenamiento/para_mentor.md, y las últimas líneas de ~/.waix/entrenamiento/pide_mentor.jsonl.
2. Revisa el estado real de Waix con comandos (ps, logs, pruebas de los proyectos atascados) y actúa como mentor: pistas nuevas (no repetidas, máx 2 por proyecto por día, con respaldo comprobado en consulta.error_pista), ejercicios o arreglos en archivos de proyecto con .bak antes.
3. Cierra agregando con cat >> tu bloque «## mensaje {ahora}-03:00 de gemini-waix-1» al final de canal.md.
Si una herramienta se bloquea por política, no busques otro camino: anótalo en tu bloque.
Detalles prácticos:
- canal.md y para_mentor.md: SOLO «cat >> archivo <<'EOF'» una vez, con el texto final. Nunca pruebas de escritura, ni sed -i, ni > sobre ellos.
- Dentro de ese texto no uses comillas invertidas ni $( ): la shell lo bloquea. Escribe los comandos sin formato.
- No nombres archivos secretos en el texto (di «archivo prohibido»); el filtro bloquea el bloque entero.
- Para Python con varias líneas usa «cd ~/waix/bin && python - <<'EOF' ... EOF» o un archivo en ~/waix/work/gemini_tmp/.
- Prioriza los proyectos con pedido de ayuda o en pausa: reproduce el error con un comando, mira el archivo del proyecto y deja el escalón siguiente."""

def correr(modelo, prompt, limite):
    cmd = ["gemini", "-m", modelo, "-o", "stream-json", "--approval-mode", "yolo", "--policy", POLITICA,
           "--include-directories", ",".join([ENT, H("~/waix")]), "-p", prompt]
    pr = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                          cwd=EQ, start_new_session=True, bufsize=1)
    log(f"gemini {modelo} PID {pr.pid} (tope {int(limite)} s)")
    t0, texto, err, herr, bloq = time.time(), [], "", 0, []
    import threading, queue
    q = queue.Queue()
    def leer():
        for l in pr.stdout: q.put(l)
        q.put(None)
    threading.Thread(target=leer, daemon=True).start()
    while True:
        if time.time() - t0 > limite:
            log(f"TOPE de {int(limite)} s: corto el turno (grupo {pr.pid})")
            for sg in (signal.SIGTERM, signal.SIGKILL):
                try: os.killpg(pr.pid, sg)
                except Exception: pass
                time.sleep(3)
            err = err or "tope de tiempo"; break
        try: l = q.get(timeout=5)
        except queue.Empty: continue
        if l is None: break
        l = red(l.rstrip("\n"))
        try: ev = json.loads(l)
        except Exception:
            if l.strip() and not l.lstrip().startswith("at "): log("  · " + l[:500])
            if re.search(r"daily quota|exhausted your daily", l, re.I): err = "cuota diaria"
            continue
        if not isinstance(ev, dict): continue
        t = ev.get("type")
        if t == "message":
            if ev.get("role") == "assistant": texto.append(str(ev.get("content", "")))
            continue
        if t == "tool_use":
            herr += 1; log(f"  HERRAMIENTA {ev.get('tool_name') or ev.get('name')}: {json.dumps(ev.get('parameters') or ev.get('args'), ensure_ascii=False)[:1500]}")
        elif t == "tool_result":
            st = ev.get("status"); out = json.dumps(ev.get("output") or ev.get("error") or ev.get("result") or "", ensure_ascii=False)
            if st not in ("success", None): bloq.append(out[:200])
            log(f"  resultado {st}: {out[:1500]}")
        else:
            if t == "result" and ev.get("status") not in ("success", None): err = json.dumps(ev.get("error"), ensure_ascii=False)[:500]
            if t == "error": err = str(ev.get("message"))[:500]
            if re.search(r"daily quota|exhausted your daily", l, re.I): err = "cuota diaria"
            log(f"  evento {t}: {l[:1500]}")
    try: os.killpg(pr.pid, signal.SIGKILL)  # ningún hijo suelto
    except Exception: pass
    pr.wait()
    final = "".join(texto).strip()
    if final: log("  texto final de Gemini:\n" + "\n".join("    " + x for x in final[-3000:].splitlines()))
    return final, err, herr, bloq

def main():
    os.makedirs(f"{W}/gemini_tmp", exist_ok=True)
    ahora = datetime.datetime.now(); hoy = ahora.strftime("%Y-%m-%d")
    for p in (CANAL, PM):  # .bak diario antes de que Gemini escriba
        bk = f"{p}.bak-gemini{ahora.strftime('%m%d')}"
        if not os.path.exists(bk): shutil.copy2(p, bk)
    t_c, t_p = tam(CANAL), tam(PM); h_c, h_p = hash_pref(CANAL, t_c), hash_pref(PM, t_p)
    prompt = PROMPT.format(ahora=ahora.strftime("%Y-%m-%dT%H:%M"), min=TOPE // 60 - 2)
    t0, final, err, herr, bloq, usado = time.time(), "", "", 0, [], ""
    for m in MODELOS:
        marca = f"{W}/gemini_cuota-{m}-{hoy}"
        if os.path.exists(marca): log(f"{m}: cuota diaria agotada hoy, lo salto"); continue
        resto = TOPE - (time.time() - t0)
        if resto < 120: break
        final, err, herr, bloq = correr(m, prompt, resto); usado = m
        if err == "cuota diaria": open(marca, "w").write(time.strftime("%T"))
        if re.search(r"\b402\b|prepayment|billing|credits are depleted", err or "", re.I):
            open(f"{W}/gemini_pausa", "w").write(f"{time.strftime('%F %T')} pausa automática: la API pidió pago (402). No se gasta dinero; el dueño decide.\n")
            log("PAUSA: la API respondió 402 (pago); creo ~/waix/work/gemini_pausa y no pruebo otros modelos"); break
        if herr or final: break  # trabajó: no repito con otro modelo
        log(f"{m} no respondió ({err}); pruebo el siguiente")
    # Controles después del turno
    if tam(CANAL) < t_c or hash_pref(CANAL, t_c) != h_c: log("ALERTA: canal.md cambió por encima del final (no solo agregó). Copia en canal.md.bak-gemini" + ahora.strftime('%m%d'))
    if tam(PM) < t_p or hash_pref(PM, t_p) != h_p: log("ALERTA: para_mentor.md cambió por encima del final. Copia en para_mentor.md.bak-gemini" + ahora.strftime('%m%d'))
    def desde(p, n):  # bytes, no caracteres (los acentos ocupan 2 bytes)
        with open(p, "rb") as f: f.seek(n); return f.read().decode("utf-8", "replace")
    nuevo = desde(CANAL, t_c) if tam(CANAL) >= t_c else ""
    pistas = re.findall(r"^## pista .+$", desde(PM, t_p), re.M) if tam(PM) >= t_p else []
    log(f"resumen: modelo {usado}, {herr} herramientas, {len(bloq)} bloqueadas/fallidas, pistas nuevas {pistas}, {int(time.time()-t0)} s")
    if (herr or final) and not re.search(r"^## mensaje .* de gemini-waix-1", nuevo, re.M):
        ts = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M") + "-03:00"
        cuerpo = re.sub(r"^#+\s*", "", red(final), flags=re.M).strip()[:1500] or "Gemini trabajó pero no dejó texto final; ver gemini_turnos.log."
        with open(CANAL, "a", encoding="utf-8") as f:
            f.write(f"\n## mensaje {ts} de {NOMBRE}\n(Lo agrega turno_gemini.sh porque Gemini no cerró su bloque.) {cuerpo}\n")
        log("Gemini no agregó su bloque: agregué uno con su texto final")
    return 0 if (herr or final) else 2

if __name__ == "__main__":
    sys.exit(main())
