import parche as p
r='waix-api.py'
print(p.insertar_despues(r,'ROOT = os.path.expanduser("~/waix")\n','import ahorro,endpoint_ahorro\n'),p.reemplazar_bloque(r,'        if self.path.startswith("/api/busy"):\n','        if self.path.startswith("/api/ahorro"):\n            return self._json(200,{"on":ahorro.activo("f.json"),"m":"manejar"})\n        if self.path.startswith("/api/busy"):\n'))
