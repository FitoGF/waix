import parche as p
r='index.html'
print(p.insertar_despues(r,'🔐 Bóveda</button>\n','        <button class="btn-top" onclick="fetch(\'/api/ahorro\',{method:\'POST\',body:JSON.stringify({on:true})}).then(r=>r.json()).then(d=>alert(d));toggleMenuDropdown()" style="width:100%%;text-align:left">🔋 Modo ahorro</button>\n'),p.reemplazar_bloque(r,'👤 Cuentas</button>\n','👤 Cuentas</button> \n'))
