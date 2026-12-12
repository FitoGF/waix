import json, os, shutil, time, sys
H = os.path.expanduser; E = H("~/.waix/entrenamiento"); B = H("~/waix/bin"); EJ = H("~/waix/modulos/ejemplos_resueltos")
TAG = "bak-ejemplos1110"
cod1 = open(os.path.join(EJ, "ejemplo_ayudante_consulta.py"), encoding="utf-8").read()
cod2 = open(os.path.join(EJ, "ejemplo_ruta_mezcla.py"), encoding="utf-8").read()
P1 = ("Ejemplo resuelto (caso parecido, NO es tu paso: adáptalo). Completo en tu diccionario: ejemplo_ayudante_consulta.\n"
      "import sys,os,json,re,types\nsys.path.insert(0,os.path.expanduser('~/waix/bin'))  # ANTES de import consulta\nimport consulta\n"
      "C=types.SimpleNamespace(ruta_err=lambda l: js if l=='javascript' else gen, error_pista=consulta.error_pista, nombre_error=consulta.nombre_error, agregar_error=consulta.agregar_error)\n"
      "registrar(err,'python',C)\nreturn (len(json.load(open(js))),len(json.load(open(gen))))\n"
      "Tu _aprender_error recibe (err, code, lang, C), en ese orden. En el .py va solo Python.")
P2 = ("Ejemplo resuelto (otra ruta, NO es tu paso: adáptalo). Completo en tu diccionario: ejemplo_ruta_mezcla_ordenada. Todo DENTRO del if de la ruta:\n"
      "if self.path.startswith('/api/notas'):\n  since=float((q.get('since') or ['0'])[0] or 0)\n  items=notas_desde(since)\n  try:\n"
      "    for l in open(os.path.expanduser('~/.waix/notas_extra.jsonl')):\n      r=json.loads(l)\n      if r.get('t',0)>since: items.append(r)\n  except Exception: pass\n"
      "  items.sort(key=lambda r: r.get('ts', r.get('t',0)))\n  return self._json(200,{'notas':items})")
P3 = ("Paso 8 de dibujo_por_etapas (pedidos 13:41, 13:55 y 14:47). Error: AttributeError 'Image' object has no attribute 'shape'. geometria.dibujar no dibuja sobre una Image de PIL: necesita el lienzo de trazos. "
      "Cambia crear_imagen() por trazos.lienzo(200, 200) y guarda con trazos.guardar(img, 'e2_triangulo.png') en vez de img.save(...). Mira cómo lo hiciste en e2_circulo.py, que ya pasó. "
      "En tu diccionario: buscar ['trazo'] (dibujo_trazos) y ['geometria'] (dibujo_geometria).")
for p in (P1, P2, P3): assert len(p) <= 600, len(p)
# 1) diccionario (temporal + mover, .bak)
F = os.path.join(B, "diccionario.json"); src = open(F, encoding="utf-8").read(); assert len(src) > 1000; shutil.copy2(F, F + "." + TAG)
ES = [{"name": "ejemplo_ayudante_consulta", "module": "ejemplo resuelto (modulos/ejemplos_resueltos/ejemplo_ayudante_consulta.py)", "args": "d (carpeta de prueba)",
       "does": "EJEMPLO RESUELTO, análogo a errores_limpios paso 3 (no es la solución): probar_js(d) crea listas JSON vacías, arma un AYUDANTE types.SimpleNamespace cuya ruta_err(lang) apunta a la carpeta de prueba y que reusa consulta.error_pista, consulta.nombre_error y consulta.agregar_error; llama registrar(err, lang, C) con los argumentos en su orden y devuelve (len(json.load(js)), len(json.load(gen))) -> (0, 1). Clave: sys.path.insert(0, os.path.expanduser('~/waix/bin')) ANTES de import consulta (si no: ModuleNotFoundError: No module named 'consulta'). Cópialo y adáptalo a tu paso.",
       "example": cod1, "keywords": ["ejemplo resuelto", "ayudante", "simplenamespace", "helper", "no module named 'consulta'", "modulenotfounderror", "ruta_err", "probar", "errores_limpios"],
       "probado": "10/11 15:2x en el Pixel: probar_js -> (0, 1)"},
      {"name": "ejemplo_ruta_mezcla_ordenada", "module": "ejemplo resuelto (modulos/ejemplos_resueltos/ejemplo_ruta_mezcla.py)", "args": "GET /api/notas?since=",
       "does": "EJEMPLO RESUELTO, análogo a backstage_completo paso 4 (no es la solución): dentro del MISMO bloque 'if self.path.startswith(\"/api/notas\")' toma la fuente 1 (notas_desde(since)), agrega la fuente 2 leyendo un .jsonl de fondo con try (puede no existir) solo las líneas con t > since, ORDENA con items.sort(key=lambda r: r.get('ts', r.get('t', 0))) y responde con self._json. Lo importante: leer el archivo de fondo y el sort van cerca de la ruta (no al principio del archivo). Servidor de prueba completo: ['a', 'b', 'c'].",
       "example": cod2, "keywords": ["ejemplo resuelto", "mezclar", "mezcla", "ordenar", "sort", "jsonl", "ruta", "/api/events", "eventos", "backstage_completo"],
       "probado": "10/11 en la caja y en el Pixel: imprime ['a', 'b', 'c']"}]
d = json.loads(src); n0 = len(d); d = [x for x in d if x.get("name") not in {e["name"] for e in ES}] + ES
txt = json.dumps(d, ensure_ascii=False, indent=1) if src.startswith("[\n") else json.dumps(d, ensure_ascii=False, separators=(",", ":"))
tmp = F + ".tmp-ejemplos"; open(tmp, "w", encoding="utf-8").write(txt); assert len(json.load(open(tmp, encoding="utf-8"))) == n0 + 2; os.replace(tmp, F)
print("diccionario", n0, "->", n0 + 2)
# 2) pistas del proyecto (.bak, temporal + mover) y reactivar backstage
for slug, pid, pista in (("errores_limpios", 3, P1), ("backstage_completo", 4, P2)):
    f = os.path.join(E, "proyectos", slug + ".json"); shutil.copy2(f, f + "." + TAG); pr = json.load(open(f, encoding="utf-8"))
    pa = next(x for x in pr["pasos"] if x["id"] == pid)
    if pista not in pa["pistas"]: pa["pistas"].append(pista)
    info = ""
    if (pa.get("pausa_hasta") or 0) > time.time():
        info = f"pausa_hasta {time.strftime('%d/%m %H:%M', time.localtime(pa['pausa_hasta']))} -> 0"; pa["pausa_hasta_antes"] = pa["pausa_hasta"]; pa["pausa_hasta"] = 0
        pa["reactivado_ejemplo"] = time.strftime("%Y-%m-%d %H:%M")
    if pr.get("estado") != "activo": info += f" estado {pr.get('estado')} -> activo"; pr["estado"] = "activo"
    tmp = f + ".tmp-ejemplos"; json.dump(pr, open(tmp, "w"), ensure_ascii=False, indent=1); json.load(open(tmp)); os.replace(tmp, f)
    print(slug, pid, "pistas", len(pa["pistas"]), info or "sin pausa")
# 3) respuestas del mentor en pide_mentor.jsonl (.bak) + para_mentor.md
PM = os.path.join(E, "pide_mentor.jsonl"); shutil.copy2(PM, PM + "." + TAG)
t = time.strftime("%Y-%m-%dT%H:%M:%S"); tz = time.strftime("%Y-%m-%dT%H:%M-03:00")
R = [("errores_limpios_3", "2026-11-10T12:32, 13:49 y 14:42", "ejemplo", P1),
     ("backstage_completo_4", "2026-11-10T12:29", "ejemplo", P2),
     ("dibujo_por_etapas_8", "2026-11-10T13:41, 13:55 y 14:47", 1, P3)]
with open(PM, "a", encoding="utf-8") as fh:
    for i, p, esc, txt in R: fh.write(json.dumps({"hora": t, "de": "mentor", "tipo": "respuesta", "t": tz, "id": i, "pedido": p, "escalon": esc, "pista": txt}, ensure_ascii=False) + "\n")
M = os.path.join(E, "para_mentor.md"); shutil.copy2(M, M + "." + TAG)
with open(M, "a", encoding="utf-8") as fh:
    fh.write(f"\n## [{time.strftime('%d/%m %H:%M')}] Pistas del mentor (llamado urgente; ejemplos resueltos aprobados por el usuario)\n" + "".join(f"- {i} (escalón {e}): {x}\n" for i, _, e, x in R))
print("respuestas", len(R))
