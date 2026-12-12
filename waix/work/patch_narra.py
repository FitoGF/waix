import os,re,shutil,time
p=os.path.expanduser("~/waix/bin/waix-api.py")
shutil.copy(p,p+".bak-narra-%d"%time.time())
s=open(p,encoding="utf-8").read()
old_find=s[s.index("def _find_tool(t):"):s.index("def _looks_tool(t)")]
new_find='''def _try_obj(src):
    import ast
    for f in (lambda x: _DEC.raw_decode(x)[0], lambda x: json.JSONDecoder(strict=False).raw_decode(x)[0]):
        try: return f(src)
        except Exception: pass
    # tolerante: comas finales, comillas simples, True/False/None
    end = _match_brace(src)
    if end is None: return None
    frag = src[:end+1]
    fx = re.sub(r",\\s*([}\\]])", r"\\1", frag)
    for f in (lambda x: json.loads(x, strict=False), lambda x: ast.literal_eval(x),
              lambda x: ast.literal_eval(x.replace("true","True").replace("false","False").replace("null","None"))):
        try: return f(fx)
        except Exception: pass
    return None
def _match_brace(src):
    d = 0; q = None; esc = False
    for i, ch in enumerate(src):
        if q:
            if esc: esc = False
            elif ch == "\\\\": esc = True
            elif ch == q: q = None
            continue
        if ch in "\\"'": q = ch
        elif ch == "{": d += 1
        elif ch == "}":
            d -= 1
            if d == 0: return i
    return None
def _find_tool(t):
    """Primer objeto JSON con "tool" (tolerante: ```json, comillas simples, comas finales)."""
    t = t or ""
    cands = re.findall(r"```(?:json|JSON)?\\s*(\\{[\\s\\S]*?\\})\\s*```", t) + [t]
    for c in cands:
        for i, ch in enumerate(c):
            if ch != "{": continue
            o = _try_obj(c[i:])
            if isinstance(o, dict) and "tool" in o: return o
    return None
'''
s=s.replace(old_find,new_find)
s=s.replace('''def _looks_tool(t): return '"tool"' in t''','''def _looks_tool(t): return bool(re.search(r"[\\"']tool[\\"']\\s*:", t or ""))
NARRA_RE = re.compile(r"(?i)(\\b(voy a|vamos a|ahora (voy|mismo)|ya mismo|procedo|proceder[eé]|me pongo a|arranco|empiezo|a continuaci[oó]n|primero|enseguida|dejame|déjame|i will|i'll|let me)\\b|(^|[\\n.!:¡]\\s*|\\b(ya|ahora)\\s+)(reviso|ejecuto|modifico|inspecciono|actualizo|corrijo|arreglo|creo|implemento|parcheo|ajusto|verifico|compruebo|leo|busco|instalo|configuro|reinicio|edito|agrego|cambio)\\b|\\b(iré|revisaré|ejecutaré|modificaré|crearé|implementaré|corregiré|arreglaré|buscaré|leeré|verificaré|instalaré|configuraré|ajustaré|actualizaré)\\b)")''')
# invalid JSON: retry 2 times then honest
s=s.replace('''            out2 = _ask(prompt + "\\nTu respuesta anterior tenía JSON de herramienta inválido. Respondé SOLO con UNA línea JSON válida (escapá saltos de línea como \\\\n), sin texto ni ```.\\n", system)
            t = _find_tool(out2 or "")
            if not t:
                reply = "No pude ejecutar la herramienta (JSON inválido del modelo). Probá reformular."; break''','''            for _r in range(2):
                ev("narra", f"JSON inválido, reintento {_r+1}/2")
                out2 = _ask(prompt + f"\\nWaix: {out[:400]}\\nSISTEMA: tu JSON de herramienta era inválido. Respondé SOLO con UNA línea JSON válida, sin texto ni ```. Escapá saltos de línea como \\\\n. Si el contenido es largo (scripts), escribilo en pasos cortos (printf/echo >> archivo) en vez de heredoc.\\n", system)
                t = _find_tool(out2 or "")
                if t: break
            if not t:
                reply = "No pude ejecutarlo: el modelo devolvió JSON de herramienta inválido 3 veces. Pedímelo en pasos más chicos."; break''')
old_n=s[s.index("        if not t and max_steps >= 8 and step < max_steps - 1 and nudges < 4"):s.index("        if not t: reply = out; break")]
new_n='''        if not t and step < max_steps - 1 and NARRA_RE.search(out) and (not used_turn or NARRA_RE.search(out.strip()[-250:])):
            if nudges < 2:
                nudges += 1
                ev("narra", f"narración sin herramienta, reintento {nudges}/2: " + out.strip()[:100].replace("\\n", " "))
                prompt += f"\\nWaix: {out[:600]}\\nSISTEMA: Anunciaste una acción pero NO llamaste ninguna herramienta. No narres: respondé AHORA SOLO con la línea JSON de la herramienta (ej. {{\\"tool\\": \\"ejecutar\\", \\"cmd\\": \\"...\\"}}). Texto solo cuando la tarea esté hecha y comprobada con resultados reales.\\n"
                continue
            reply = "No pude ejecutarlo: el modelo describió la acción 3 veces sin llamar a ninguna herramienta. Lo que dijo fue: " + out.strip()[:300]
            break
'''
s=s.replace(old_n,new_n)
s=s.replace("    reply = None; nudges = 0\n","    reply = None; nudges = 0; used_turn = []\n")
s=s.replace('''        used.append(t.get("tool", "?"))\n        _arg''','''        used.append(t.get("tool", "?")); used_turn.append(t.get("tool", "?"))\n        _arg''')
# no fabricar resultados: avisar
s=s.replace('''        prompt += f"\\nWaix: {json.dumps(t, ensure_ascii=False)}\\nRESULTADO {t.get('tool')}:\\n{res[:4000]}\\n"''','''        prompt += f"\\nWaix: {json.dumps(t, ensure_ascii=False)}\\nRESULTADO REAL {t.get('tool')} (solo el sistema escribe RESULTADO; vos nunca lo inventes):\\n{res[:4000]}\\n"''')
# audio: transcribir sin personalidad Waix
s=s.replace('''    sysm = CLOUD_SYS + "\\n\\nMEMORIA:\\n" + mem_text()[-4000:]''','''    sysm = ("Sos un transcriptor. Devolvé solo la transcripción literal, sin responder." if kind == "audio" else CLOUD_SYS + "\\n\\nMEMORIA:\\n" + mem_text()[-4000:])''')
open(p,"w",encoding="utf-8").write(s)
for k in ["def _try_obj","NARRA_RE = ","reintento {_r+1}","used_turn = []","RESULTADO REAL","Sos un transcriptor"]:
    print(k, k in s)
