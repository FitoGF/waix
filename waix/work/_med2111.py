import json,os,collections
H=os.path.expanduser
T=[json.loads(l) for l in open(H("~/waix/work/tiempos.jsonl")) if l.strip()]
def res(rows,lab):
    c=collections.Counter((r.get("via"),r.get("fuente")) for r in rows)
    n=len(rows); loc=sum(1 for r in rows if r.get("fuente")=="local"); okl=sum(1 for r in rows if r.get("fuente")=="local" and r.get("ok"))
    okall=sum(1 for r in rows if r.get("ok"))
    print(lab,"n",n,"local",loc,f"({100*loc//max(n,1)}%)","ok_local",okl,"ok_total",okall, f"resueltas_local={100*okl//max(okall,1)}% de las ok")
    print("  ",dict(c))
res([r for r in T if r.get("fecha","").startswith("2026-11-11")],"hoy")
res([r for r in T if r.get("fecha","").startswith("2026-11-11") and r.get("via")!="proyecto"],"hoy chat")
res([r for r in T if r.get("fecha","")>="2026-11-05"],"7d")
M=[json.loads(l) for l in open(H("~/.waix/modulos_uso.jsonl")) if l.strip()]
h=[m for m in M if m.get("fecha","").startswith("2026-11-11")]
print("modulos_uso hoy",len(h),"sirvio",collections.Counter(str(m.get("sirvio")) for m in h))
print(collections.Counter(x for m in h for x in m.get("modulos",[])).most_common(8))
E=0;V=collections.Counter()
for l in open(H("~/.waix/events.jsonl")):
    if "voto" in l or "👍" in l or "👎" in l:
        try: r=json.loads(l)
        except: continue
        V[(r.get("kind"),str(r.get("msg",""))[:12])]+=1
print("votos",V.most_common(6))
