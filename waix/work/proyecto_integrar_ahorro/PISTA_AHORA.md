# Pista ahora — integrar paso 4

Paso 4 integrar_ahorro (esc.3+) — CÓMO DESTRABARSE:
1) NO escriba plan JSON. Primera línea: import parche as p
2) Script <550 B. NO redefina funciones. Use el módulo parche.
3) Receta que YA pasa el check (copiar tal cual a aplicar_ahorro4.py):
import parche as p
r='index.html'
print(p.insertar_despues(r,'🔐 Bóveda</button>\n','        <button class="btn-top" onclick="fetch(\'/api/ahorro\',{method:\'POST\',body:JSON.stringify({on:true})}).then(r=>r.json()).then(d=>alert(d));toggleMenuDropdown()" style="width:100%%;text-align:left">🔋 Modo ahorro</button>\n'),p.reemplazar_bloque(r,'👤 Cuentas</button>\n','👤 Cuentas</button> \n'))
4) También en EJEMPLO_MENTOR_aplicar_ahorro4.py del workdir.

