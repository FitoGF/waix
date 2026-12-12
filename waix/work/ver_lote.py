import json,os
for l in open(os.path.expanduser("~/waix/work/lora_lote_nuevo.jsonl")):
  x=json.loads(l); print(x["fuente"],"|",x["messages"][-1]["content"][:70].replace("\n"," "))
