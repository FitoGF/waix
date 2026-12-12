const fs=require('fs'),path=require('path'),vm=require('vm');
const P=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>0:(k==='length'?0:P),apply:()=>P,construct:()=>P,set:()=>true});
const ctx2d=new Proxy({},{get:(t,k)=>k in t?t[k]:(k==='measureText'?()=>({width:10}):function(){return P}),set:(t,k,v)=>{t[k]=v;return true}});
const canvas={width:320,height:480,style:{},getContext:()=>ctx2d,addEventListener(){},getBoundingClientRect:()=>({left:0,top:0,width:320,height:480})};
const store={};
const sb={console,Math,JSON,Date,Array,Object,String,Number,Boolean,Error,setTimeout:()=>0,setInterval:()=>0,clearInterval(){},clearTimeout(){},
 requestAnimationFrame:()=>0,cancelAnimationFrame:()=>0,
 localStorage:{getItem:k=>k in store?store[k]:null,setItem:(k,v)=>{store[k]=String(v)},removeItem:k=>{delete store[k]}},
 document:{getElementById:()=>canvas,querySelector:()=>canvas,createElement:()=>canvas,addEventListener(){},body:{appendChild(){}}},
 innerWidth:320,innerHeight:480,addEventListener(){},alert(){},Image:function(){return {}}};
sb.window=sb;sb.globalThis=sb;vm.createContext(sb);
const scripts=['hogar.js','guardar.js','mapa.js','encuentro.js','combate.js','captura.js','game.js'];
for (const s of scripts){vm.runInContext(fs.readFileSync(path.join(__dirname,s),'utf8'),sb,{filename:s});}
if (typeof sb.guardarPartida==='function'){try{sb.guardarPartida({nivel:2,oro:10});}catch(e){sb.guardarPartida();}}
if (typeof sb.cargarPartida==='function') sb.cargarPartida();
if (typeof sb.iniciarEncuentro==='function') sb.iniciarEncuentro(); else if (typeof sb.revisarEncuentro==='function') sb.revisarEncuentro();
if (!Array.isArray(sb.equipo)) throw new Error('equipo');
if (typeof sb.setup!=='function') throw new Error('setup');
try{sb.setup();}catch(e){}
console.log('OK');
