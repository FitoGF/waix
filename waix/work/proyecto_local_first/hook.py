from localfirst import es_local_first
if es_local_first(text):
    r = local_chat((ctx + text) if ctx else text)
    if r:
        return {"reply": r, "tools": notes}
