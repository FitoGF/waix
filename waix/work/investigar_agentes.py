import urllib.request, json

topics = ['Prompt_engineering', 'Software_agent', 'Reinforcement_learning_from_human_feedback']
for t in topics:
    try:
        url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{t}'
        req = urllib.request.Request(url, headers={'User-Agent': 'Waix/1.0'})
        with urllib.request.urlopen(req, timeout=5) as r:
            d = json.loads(r.read())
            print(f'=== {t} ===')
            print(d.get('extract', '')[:200])
    except Exception as e:
        print(f'Error en {t}:', e)
