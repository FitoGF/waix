import json,re,subprocess,urllib.request,sys,os
SYS_CHAT="Eres Waix, el cuerpo local del Pixel. Español breve y útil. Responde siempre en español neutro, tratando de tú y sin voseo."
SYS_CODE="Eres Waix, un agente en Termux (Android). Responde SOLO con un bloque de código ```{l} ... ``` que resuelva la tarea, imprimiendo exactamente la salida pedida, sin explicaciones."
T=json.load(open(sys.argv[1]))
def gen(port,s,q):
  d=json.dumps({"messages":[{"role":"system","content":s},{"role":"user","content":q}],"max_tokens":160,"temperature":0,"repeat_penalty":1.1}).encode()
  r=urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",d,{"Content-Type":"application/json"})
  return json.loads(urllib.request.urlopen(r,timeout=180).read())["choices"][0]["message"]["content"]
def run(l,c):
  cmd={'bash':['bash','-c'],'python':['python','-c'],'javascript':['node','-e']}[l]
  try: return subprocess.run(['timeout','5']+cmd+[c],capture_output=True,text=True,stdin=subprocess.DEVNULL,cwd=os.path.expanduser('~/waix/sandbox')).stdout.strip()
  except Exception: return ''
# 08/11 21:00: el bloque de código se extrae igual que en waix-api (tolera "```bash " con espacio)
def ok(x,a):
  if 'out' in x:
    c=re.search(r'```[ \t]*[A-Za-z0-9_+-]*[ \t]*\r?\n(.*?)```',a,re.S); return bool(c) and run(x['t'],c.group(1))==x['out']
  t=a.lower()
  return all(k in t for k in x.get('all',[])) and (not x.get('any') or any(k in t for k in x['any'])) and not any(k in t for k in x.get('none',[])) and not (x.get('bad') and re.search(x['bad'],t))
out={}
# 09/11: puertos por argumento: archivo puerto:nombre ...
for name,port in [(p.split(':')[1],int(p.split(':')[0])) for p in sys.argv[2:]]:
  R=[]
  for x in T:
    s=SYS_CODE.format(l=x['t']) if 'out' in x else SYS_CHAT
    a=gen(port,s,x['q']);R.append((x['t'],x['q'],ok(x,a),a[:200]))
  out[name]=R;print(name,sum(r[2] for r in R),'/',len(R),{t:sum(r[2] for r in R if r[0]==t) for t in dict.fromkeys(r[0] for r in R)},flush=True)
json.dump(out,open(os.path.expanduser(os.environ.get('EVAL_OUT','~/waix/work/lora_eval_uno.json')),'w'),ensure_ascii=False,indent=1)
