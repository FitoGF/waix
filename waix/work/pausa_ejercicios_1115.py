#!/usr/bin/env python3
"""Pausa 24 h de piano_apk paso 8 y cuenta_existente paso 4 (OK FitoGF 15/11 09:16)
y alta de dos ejercicios cortos. Respaldo .bak antes de editar; JSON vía temp+replace."""
import os, sys, json, time, shutil

sys.path.insert(0, os.path.expanduser("~/waix/bin"))
import proyectos as PR

TAG = ".bak-pausa1115"
PDIR = PR.PDIR
PM = PR.PM
CANAL = os.path.expanduser("~/.waix/equipo/canal.md")
NOW = time.time()
HASTA = NOW + 86400
TZ = "São Paulo"
ts_iso = time.strftime("%Y-%m-%dT%H:%M-03:00", time.localtime(NOW))
ts_human = time.strftime("%Y-%m-%d %H:%M", time.localtime(NOW))
hasta_human = time.strftime("%Y-%m-%d %H:%M", time.localtime(HASTA))
hasta_corto = time.strftime("%d/%m %H:%M", time.localtime(HASTA))
ts_corto = time.strftime("%d/%m %H:%M", time.localtime(NOW))

def bak(path):
    dest = path + TAG
    if not os.path.exists(dest):
        shutil.copy2(path, dest)
        print("bak:", dest)
    else:
        # no pisar el primer respaldo de esta operación
        print("bak ya existía:", dest)

def dump_atomic(path, obj):
    tmp = path + ".tmp-pausa1115"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")
    with open(tmp, encoding="utf-8") as f:
        json.load(f)  # validar
    os.replace(tmp, path)

REACTIVAR = (
    f"A partir de {hasta_human} (hora de {TZ}): restaurar estado='activo' "
    f"(el valor de estado_antes_pausa). El paso pendiente reanuda solo si "
    f"time.time() >= pausa_hasta (ya vencido a esa hora). "
    f"Para reanudar antes: estado='activo' y, en el paso pendiente, pausa_hasta=0. "
    f"No hace falta borrar el bloque pausa ni nota_pausa."
)

PAUSAS = [
    ("piano_apk", 8,
     "instalar_fuentes.py sigue con if __name__ == '__main__': y la prueba usa runpy (~220+ intentos)"),
    ("cuenta_existente", 4,
     "entrega un plan JSON en vez de index.html (~70+ intentos)"),
]

changed = []
for slug, pid, motivo in PAUSAS:
    path = os.path.join(PDIR, slug + ".json")
    if not os.path.exists(path):
        raise SystemExit("no existe " + path)
    bak(path)
    pr = json.load(open(path, encoding="utf-8"))
    pa = next((x for x in pr["pasos"] if x.get("id") == pid), None)
    if not pa or pa.get("estado") != "pendiente":
        raise SystemExit(f"{slug} paso {pid} no está pendiente: {pa and pa.get('estado')}")
    prev = pr.get("estado") or "activo"
    if pr.get("estado") == "pausado" and pr.get("pausa", {}).get("hasta_epoch") and pa.get("pausa_hasta", 0) >= NOW + 80000:
        print(f"{slug}: ya estaba pausado 24 h, no reescribo hasta")
        continue
    pr["estado_antes_pausa"] = prev if prev != "pausado" else (pr.get("estado_antes_pausa") or "activo")
    pr["estado"] = "pausado"
    pr["nota_pausa"] = (
        f"{ts_iso} OK FitoGF: pausa 24 h del paso {pid} ({motivo}). "
        f"Reanuda {hasta_human} (hora de {TZ}) restaurando estado=activo. "
        f"Antes de tiempo: estado=activo y paso {pid}.pausa_hasta=0."
    )
    pr["pausa"] = {
        "t": ts_human,
        "hasta": hasta_human,
        "hasta_epoch": HASTA,
        "por": "mentor (OK de FitoGF 15/11 09:16)",
        "motivo": motivo,
        "paso": pid,
        "reactivar": REACTIVAR,
        "no_reactivar_auto": True,
    }
    # No setear pausa_firma_mentor: _reanudar_pausas lo usaría para despertar al llegar una pista.
    pa["pausa_hasta"] = HASTA
    dump_atomic(path, pr)
    PR._sync_status(pr)
    changed.append((slug, pid, pa.get("intentos"), pa.get("racha"), prev))
    print(f"pausado {slug} paso {pid} (intentos={pa.get('intentos')} racha={pa.get('racha')} estado {prev}->pausado) hasta {hasta_human}")

# para_mentor.md
bak(PM)
with open(PM, "a", encoding="utf-8") as f:
    f.write(
        f"\n- [{ts_corto}] Pausa 24h (OK FitoGF): proyecto piano_apk paso 8 "
        f"({PAUSAS[0][2]}). Reanuda el {hasta_corto} (hora de {TZ}) restaurando estado=activo. "
        f"Para reanudar antes: estado=activo y pausa_hasta=0 en el paso.\n"
        f"\n- [{ts_corto}] Pausa 24h (OK FitoGF): proyecto cuenta_existente paso 4 "
        f"({PAUSAS[1][2]}). Reanuda el {hasta_corto} (hora de {TZ}) restaurando estado=activo. "
        f"Para reanudar antes: estado=activo y pausa_hasta=0 en el paso.\n"
        f"\n- [{ts_corto}] Mientras tanto, dos ejercicios cortos activos: "
        f"practica_runpy_top_level (llamar la función a nivel de módulo; la prueba usa runpy) "
        f"y practica_entregar_html (entregar HTML que empiece con <, no un plan JSON).\n"
    )
print("anotado para_mentor.md")

def paso(i, tarea, archivo, fmt, chk, contexto, pistas, resumen=""):
    d = dict(
        id=i, tarea=tarea, archivo=archivo, fmt=fmt, check=chk,
        contexto=contexto, pistas=pistas, estado="pendiente",
        racha=0, pistas_dadas=0, intentos=0,
    )
    if resumen:
        d["resumen"] = resumen
        d["meta"] = resumen
    return d

CTX_RUNPY = (
    "Ejercicio corto del mentor (OK FitoGF 15/11 09:16), para practicar el mismo "
    "fallo de piano_apk paso 8. Trabajá solo en el directorio de este proyecto. "
    "La prueba ejecuta el archivo con runpy.run_path (como un import: __name__ no es '__main__')."
)
CTX_HTML = (
    "Ejercicio corto del mentor (OK FitoGF 15/11 09:16), para practicar el mismo "
    "fallo de cuenta_existente paso 4. Trabajá solo en el directorio de este proyecto. "
    "Hay que entregar el contenido real del archivo, no un plan."
)

pr1 = dict(
    slug="practica_runpy_top_level",
    nombre="Práctica: llamar la función aunque no sea __main__",
    prioridad=1.2,
    urgente=False,
    pedido="Ejercicio corto del mentor (OK FitoGF 15/11 09:16): practicar por qué el código bajo if __name__ == '__main__': no corre cuando el archivo se ejecuta con runpy/import.",
    creado=NOW,
    estado="activo",
    copiar=[],
    destino=[],
    saltar=False,
    ult_t=0,
    nota_mentor=f"{ts_iso} Ejercicio corto previo a reanudar piano_apk paso 8.",
    pasos=[paso(
        1,
        "Escribe eco.py con una función main() que imprima exactamente LISTO y nada más. El archivo se ejecutará con runpy.run_path, que no asigna __name__ == '__main__' (es como importar el módulo). Por eso hay que llamar main() a nivel de módulo, no solo dentro de if __name__ == '__main__'.",
        "eco.py", "python",
        dict(tipo="py_func", prueba="import runpy;runpy.run_path('eco.py')", esperado="LISTO"),
        CTX_RUNPY,
        [
            "¿Tu función se ejecuta cuando el archivo se carga como módulo, no como programa principal?",
            "runpy.run_path no deja __name__ igual a '__main__'; el bloque if no corre.",
            "Llama a main() al final del archivo, a nivel de módulo, sin envolverla en if __name__ == '__main__'.",
        ],
        "eco.py imprime LISTO al cargarse con runpy",
    )],
)

pr2 = dict(
    slug="practica_entregar_html",
    nombre="Práctica: entregar el archivo HTML, no un plan",
    prioridad=1.25,
    urgente=False,
    pedido="Ejercicio corto del mentor (OK FitoGF 15/11 09:16): practicar entregar el contenido real de un archivo HTML (que empiece con <) en vez de un plan en JSON.",
    creado=NOW,
    estado="activo",
    copiar=[],
    destino=[],
    saltar=False,
    ult_t=0,
    nota_mentor=f"{ts_iso} Ejercicio corto previo a reanudar cuenta_existente paso 4.",
    pasos=[paso(
        1,
        "Escribe pagina.html: una página HTML mínima. El archivo debe empezar con < (por ejemplo <!DOCTYPE html> o <html>), incluir un <h1>Hola</h1> y no ser un plan ni un objeto JSON. Entrega el contenido real del archivo, no una lista de pasos ni un JSON con claves como tarea o plan.",
        "pagina.html", "html",
        dict(
            tipo="regex",
            si=[r"^\s*<", r"<h1>\s*Hola\s*</h1>", r"(?i)html"],
            no=[r"^\s*[\{\[]"],
        ),
        CTX_HTML,
        [
            "La primera línea del archivo que entregue, ¿empieza con < o con {?",
            "No entregue un plan con claves como pasos o tarea: entregue el HTML completo.",
            "El archivo tiene que empezar con <!DOCTYPE html> o <html> y contener <h1>Hola</h1>.",
        ],
        "pagina.html empieza con < y tiene un h1 Hola",
    )],
)

for pr in (pr1, pr2):
    path = os.path.join(PDIR, pr["slug"] + ".json")
    if os.path.exists(path):
        existing = json.load(open(path, encoding="utf-8"))
        print("ya existía", pr["slug"], "estado=", existing.get("estado"), "— no lo pisé")
        continue
    out = PR.crear(pr)
    # crear() escribe con guardar(); verificar
    got = json.load(open(path, encoding="utf-8"))
    assert got["slug"] == pr["slug"] and got["estado"] == "activo"
    assert got["pasos"][0]["archivo"] == pr["pasos"][0]["archivo"]
    print("creado proyecto", pr["slug"], "prio", pr["prioridad"], "wd", PR._wd(got))

# canal.md
bak(CANAL)
msg = f"""
## mensaje {ts_iso} de grok-bot
OK de FitoGF (09:16, hora de São Paulo): pausé 24 h piano_apk paso 8 y cuenta_existente paso 4. No escalar más pistas en esos dos mientras dure la pausa.

- Ambos quedaron en estado `pausado` (antes `activo`, guardado en `estado_antes_pausa`). En el paso pendiente, `pausa_hasta` vence el {hasta_human} (hora de São Paulo). No puse `pausa_firma_mentor`, para que una pista nueva no los reanude antes de tiempo; `pausa.no_reactivar_auto` = true, y al estar `pausado` la autopista tampoco los despierta.
- El vencimiento de `pausa_hasta` deja el paso listo, pero el estado `pausado` no vuelve solo a `activo`. A partir de esa hora hay que restaurar `estado=activo` (el de `estado_antes_pausa`). Para reanudar antes: `estado=activo` y `pausa_hasta=0` en el paso. Detalle en `nota_pausa` / bloque `pausa` de cada JSON y en para_mentor.md.
- Mientras tanto le dejé dos ejercicios cortos (proyectos activos) para practicar el concepto antes de volver a esos pasos:
  1) `practica_runpy_top_level` (prioridad 1.2): eco.py; la prueba usa runpy.run_path; debe llamar main() a nivel de módulo, no solo bajo if __name__ == "__main__":.
  2) `practica_entregar_html` (prioridad 1.25): pagina.html debe empezar con < (HTML real), no un plan JSON.

No toqué activo.txt ni LoRA. Sin push.
"""
with open(CANAL, "a", encoding="utf-8") as f:
    f.write(msg if msg.startswith("\n") else "\n" + msg)
    if not msg.endswith("\n"):
        f.write("\n")
print("anotado canal.md")

# verificación rápida
for slug, pid, *_ in PAUSAS:
    pr = json.load(open(os.path.join(PDIR, slug + ".json"), encoding="utf-8"))
    pa = next(x for x in pr["pasos"] if x["id"] == pid)
    print("CHECK", slug, "estado=", pr["estado"], "pausa_hasta=", time.strftime("%Y-%m-%d %H:%M", time.localtime(pa["pausa_hasta"])), "firma_mentor=", pa.get("pausa_firma_mentor"), "STATUS=", open(os.path.join(PR._wd(pr), "STATUS")).read().strip() if os.path.exists(os.path.join(PR._wd(pr), "STATUS")) else "?")

print("OK", "now", ts_human, "hasta", hasta_human)
