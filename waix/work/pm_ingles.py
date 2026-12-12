import json,shutil,os,time
P=os.path.expanduser("~/.waix/entrenamiento/pide_mentor.jsonl"); shutil.copy(P,P+".bak-ingles1101")
now=time.strftime("%Y-%m-%dT%H:%M-03:00")
H={"programar_bloques_7":("2026-11-01T19:02-03:00","5","Step 5. Same NameError: your file still has a line outside def a_bloque that calls leer_texto, and that name does not exist. Delete everything outside the function (keep only import re and the def). Inside a_bloque, get the quoted texts with re.f i n d _ _ _ (7 letters). Example with another text: re.findall(\"'(.*?)'\", \"hola 'a' y 'b'\") returns ['a', 'b']."),
"editar_parcial_4":("2026-11-01T19:06-03:00","3","Step 3. Still the same: the fifth check is False because you import parche but never call it, so telegram_practica.py does not change. After the import, call parche.r e _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ (17 letters) with the file, the old text and the new text."),
"integrar_ahorro_1":("2026-11-01T19:38-03:00","3","Step 3. The first two False remain because your working telegram.py is rewritten and short. Copy the full original as is and add only the new part with your editar_parcial function: i n _ _ _ _ _ _ _ _ _ _ _ _ _ _ (16 letters), anchored on a unique line near the sleep of the main loop."),
"hablar_sin_tailscale_4":("2026-11-01T19:28-03:00","1","Step 1. New error: the message tells you which name is missing. Look at the top of enlace_mentor.py: when you added the new function, did you lose something that was there before?")}
with open(P,"a",encoding="utf-8") as f:
  for k,(pt,e,txt) in H.items():
    f.write(json.dumps(dict(hora=time.strftime("%Y-%m-%dT%H:%M:%S"),de="mentor",tipo="respuesta",id=k,pedido_t=pt,t=now,escalon=e,pista=txt,nota="traducida al inglés 1/11"),ensure_ascii=False)+"\n")
print("ok",now)
