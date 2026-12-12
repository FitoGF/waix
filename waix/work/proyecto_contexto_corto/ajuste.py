import ctx

def ajustar(msgs, ctx_size=2048, maxt=700):
    if ctx.cabe(msgs, ctx_size, maxt):
        return msgs
    
    total_tokens = sum(ctx.tokens_aprox(m.get('content', '')) for m in msgs)
    disponible = ctx_size - maxt - (total_tokens - ctx.tokens_aprox(msgs[-1].get('content', '')))
    
    if disponible < 0:
        disponible = 0
        
    nuevo_msgs = []
    for m in msgs:
        nuevo_msgs.append(dict(m))
        
    ultimo_user_idx = -1
    for i in range(len(nuevo_msgs) - 1, -1, -1):
        if nuevo_msgs[i].get('role') == 'user':
            ultimo_user_idx = i
            break
            
    if ultimo_user_idx != -1:
        texto_original = nuevo_msgs[ultimo_user_idx].get('content', '')
        nuevo_texto = ctx.recortar(texto_original, disponible, '')
        nuevo_msgs[ultimo_user_idx] = dict(nuevo_msgs[ultimo_user_idx])
        nuevo_msgs[ultimo_user_idx]['content'] = nuevo_texto
        
    return nuevo_msgs
