path = '/data/data/com.termux/files/home/waix/bin/waix-api.py'
with open(path, 'r') as f:
    content = f.read()

target = 'if self.path.startswith("/api/rates"):'
addition = '''if self.path.startswith("/api/code"):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            fname = (q.get("file") or [""])[0]
            allowed = {"waix-api.py": f"{ROOT}/bin/waix-api.py", "colmena.py": f"{ROOT}/bin/colmena.py", "index.html": f"{ROOT}/www/index.html"}
            fpath = allowed.get(fname)
            if not fpath or not os.path.isfile(fpath):
                return self._json(404, {"error": "Archivo no encontrado o no permitido"})
            try:
                with open(fpath, "r", encoding="utf-8") as cf:
                    code = cf.read()
                return self._json(200, {"code": code})
            except Exception as e:
                return self._json(500, {"error": str(e)})
        '''

if target in content and 'api/code' not in content:
    content = content.replace(target, addition + target)
    with open(path, 'w') as f:
        f.write(content)
    print('Endpoint /api/code añadido con éxito')
else:
    print('No se pudo añadir o ya existe')
