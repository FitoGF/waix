import sys, os, json, re, subprocess, urllib.request
sys.path.insert(0, os.path.expanduser("~/waix/bin"))
import entreno_local as E
T=[("python","Resuelve dos tareas en un mismo programa e imprime cada resultado en su propia línea, en orden. 1) Imprime el número 11. 2) Imprime la suma de los enteros del 1 al 24.","11\n300"),
("python","Resuelve dos tareas en un mismo programa e imprime cada resultado en su propia línea, en orden. 1) Imprime el factorial de 5. 2) Imprime la palabra 'waix' al revés.","120\nxiaw"),
("python","Resuelve dos tareas en un mismo programa e imprime cada resultado en su propia línea, en orden. 1) Imprime el número 35. 2) Dada la lista [66, 88, 96], imprime el mayor.","35\n96"),
("python","Resuelve dos tareas en un mismo programa e imprime cada resultado en su propia línea, en orden. 1) Imprime la suma de 7 y 8. 2) Imprime la palabra luna en mayúsculas.","15\nLUNA"),
("bash","Crea el archivo f.txt con las líneas tren, nube, luna, mar, pixel (una por línea) y imprime cuántas líneas tiene.","5"),
("bash","Crea el archivo f.txt con las líneas rio, casa, sol (una por línea) y imprime cuántas líneas tiene.","3"),
("bash","Imprime las palabras mar nube casa sol gato en mayúsculas, separadas por un espacio.","MAR NUBE CASA SOL GATO"),
("bash","Imprime las palabras pixel sol tren en mayúsculas, separadas por un espacio.","PIXEL SOL TREN"),]
def gen(sysp, q, lang):
    d=json.dumps({"messages":[{"role":"system","content":sysp}]+E._fewshot(lang)+[{"role":"user","content":q}],"max_tokens":220,"temperature":0}).encode()
    r=urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions",d,{"Content-Type":"application/json"})
    return json.loads(urllib.request.urlopen(r,timeout=240).read())["choices"][0]["message"]["content"]
sbx=os.path.expanduser("~/waix/work/_ab1117"); os.makedirs(sbx,exist_ok=True)
res={"sin":0,"con":0}
for lang,t,e in T:
    for modo in ("sin","con"):
        sysp=E.SYS.format(lang=lang)
        if modo=="con":
            rt=E._regla_tarea(t,lang)
            if rt: sysp+="\nRegla para esta tarea (diccionario): "+rt
        a=gen(sysp, f"Tarea ({lang}): {t}", lang)
        code=E._codigo(a,lang)
        out,err=E._ejecutar(code,lang,sbx) if code.strip() else ("","sin código")
        ok= out is not None and E._norm(out)==E._norm(e)
        res[modo]+=ok
        print(modo, lang, "OK" if ok else "NO", repr((out or "")[:50]), flush=True)
print("RESUMEN", res, "de", len(T))
