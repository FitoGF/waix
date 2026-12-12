p="/data/data/com.termux/files/home/waix/www/index.html"; s=open(p).read()
old="""    b.onclick=ev=>{ev.stopPropagation();speakEl(m,b);};m.appendChild(b);
  });"""
new="""    b.onclick=ev=>{ev.stopPropagation();speakEl(m,b);};b.style.display='inline-block';m.appendChild(b);
    // 16/11/2026 (pedido de FitoGF): «Más detalles» también en el chat con Waix
    const d=document.createElement('button');d.type='button';d.className='spk';d.textContent='📖 Más detalles';d.title='Más detalles';
    d.style.cssText='display:inline-block;font-size:0.8rem;margin-left:10px;';
    d.onclick=ev=>{ev.stopPropagation();detallesWaix(m);};m.appendChild(d);
  });"""
assert s.count(old)==1; s=s.replace(old,new)
old2="let _spkT=null;"
new2="""function detallesWaix(m){
  const t=msgText(m); if(!t) return;
  const corto=t.length>200?t.slice(0,200)+'…':t;
  inp.value='📖 Más detalles, por favor: explícame con calma y en palabras sencillas tu mensaje: «'+corto+'»';
  submitText();
}
let _spkT=null;"""
assert s.count(old2)==1; s=s.replace(old2,new2,1)
open(p,"w").write(s); print("ok")
