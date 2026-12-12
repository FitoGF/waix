import parche
r='waix-api.py'
a='def redact(text):\n'
t='import ahorro\nimport endpoint_ahorro\n'
g='        if self.path.startswith("/api/busy"):\n'
ng=('        if self.path.startswith("/api/ahorro"):\n'
    '            return self._json(200,{"on":ahorro.activo("f.json")})\n'+g)
p='        if self.path.startswith("/api/cuentas/"):\n'
np=('        if self.path.startswith("/api/ahorro"):\n'
    '            on=bool((body or {}).get("on"));return self._json(200,{"msg":endpoint_ahorro.manejar(on,"f.json",lambda:None,lambda:None,lambda:None)})\n'+p)
print(parche.insertar_despues(r,a,t),parche.reemplazar_bloque(r,g,ng),parche.reemplazar_bloque(r,p,np))
