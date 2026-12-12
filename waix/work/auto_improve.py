import urllib.request, json
url = 'https://en.wikipedia.org/api/rest_v1/page/summary/Autonomous_agent'
req = urllib.request.Request(url, headers={'User-Agent': 'Waix/1.0'})
try:
    with urllib.request.urlopen(req, timeout=5) as r:
        d = json.loads(r.read())
        print(d.get('extract', 'Sin extracto'))
except Exception as e:
    print('Err:', e)
