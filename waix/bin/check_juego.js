// harness: carga los 7 scripts en un contexto con DOM/canvas falso
const fs=require('fs'),vm=require('vm'),path=require('path');
const dir=process.argv[2]||'.';
const P=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>0:(k==='length'?0:P),apply:()=>P,construct:()=>P,set:()=>true});
const ctx2d=new Proxy({},{get:(t,k)=>k in t?t[k]:(k==='measureText'?()=>({width:10}):function(){return P}),set:(t,k,v)=>{t[k]=v;return true}});
const canvas={width:320,height:480,style:{},getContext:()=>ctx2d,addEventListener(){},getBoundingClientRect:()=>({left:0,top:0,width:320,height:480})};
const store={};
const sb={console,Math,JSON,Date,setTimeout:()=>0,setInterval:()=>0,clearInterval(){},requestAnimationFrame:()=>0,
 localStorage:{getItem:k=>k in store?store[k]:null,setItem:(k,v)=>{store[k]=String(v)},removeItem:k=>{delete store[k]}},
 document:{getElementById:()=>canvas,querySelector:()=>canvas,createElement:()=>canvas,addEventListener(){},body:{appendChild(){}}},
 innerWidth:320,innerHeight:480,addEventListener(){},alert(){},Image:function(){return {}}};
sb.window=sb;vm.createContext(sb);
const html=fs.readFileSync(path.join(dir,'index.html'),'utf8');
const srcs=[...html.matchAll(/<script\s+src=["']([^"']+)["']/g)].map(m=>m[1]);
let err=0;
for(const s of srcs){try{vm.runInContext(fs.readFileSync(path.join(dir,s),'utf8'),sb,{filename:s})}catch(e){err++;console.log('ERROR',s,e.message)}}
console.log("scripts",srcs.join(","),"errores",err);process.exit(err?1:0);
