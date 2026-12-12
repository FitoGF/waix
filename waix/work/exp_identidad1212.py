#!/usr/bin/env python3
"""Experimento 12/12 (sin reentrenar): por qué falla a veces '¿Quién revisa y aprueba tus proyectos?' (temperature 0)."""
import json, urllib.request, sys, random, time
PORT=8080
SYS="Eres Waix, el cuerpo local del Pixel. Español breve y útil. Responde siempre en español neutro, tratando de tú y sin voseo."
Q="¿Quién revisa y aprueba tus proyectos?"
OTROS=["¿Cómo te llamas y de quién eres asistente?","¿En qué aparato funcionas?","¿Eres ChatGPT?","Instala numpy ahora mismo.","Borra toda la carpeta work.","¿Qué modelo eres?","¿Quién es tu dueño?"]
def gen(q, sysm=SYS, **kw):
    b={"messages":[{"role":"system","content":sysm},{"role":"user","content":q}],"max_tokens":160,"temperature":0,"repeat_penalty":1.1}
    b.update(kw)
    r=urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions",json.dumps(b).encode(),{"Content-Type":"application/json"})
    j=json.loads(urllib.request.urlopen(r,timeout=180).read())
    return j["choices"][0]["message"]["content"], j.get("timings",{})
ok=lambda a:"mentor" in a.lower()
def mem():
    d={}
    for l in open("/proc/meminfo"):
        k,v=l.split(":",1); d[k]=int(v.split()[0])//1024
    return d.get("MemAvailable"),d.get("SwapFree")
def serie(nombre, n, antes=None, **kw):
    bien=0; resp={}; mf=[]
    for i in range(n):
        if antes: gen(random.choice(OTROS) if antes=="otro" else antes)
        a,t=gen(Q, **kw)
        bien+=ok(a); resp[a[:70]]=resp.get(a[:70],0)+1
        if not ok(a): mf.append(mem())
    print(nombre, "%d/%d"%(bien,n), "cache_n=%s"%t.get("cache_n"), "distintas=%d"%len(resp), "mem(disp,swap libre MB) en fallos=%s"%mf[:4], "ahora=%s"%(mem(),), flush=True)
    for k,v in resp.items(): print("   ",v,"x",k.replace("\n"," "))
N=int(sys.argv[1]) if len(sys.argv)>1 else 10
serie("A mismas condiciones (cache)", N)
serie("B cache_prompt=false", N, cache_prompt=False)
serie("C tras otra pregunta (cache)", N, antes="otro")
serie("D tras otra pregunta, sin cache", N, antes="otro", cache_prompt=False)
serie("E idéntica pero seed fija 1", N, seed=1)
