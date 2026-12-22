// يقرأ بيانات التطبيق من index.html بدون طباعتها
import fs from "fs"; import vm from "vm"; import path from "path"; import {fileURLToPath} from "url";
export const ROOT=path.dirname(path.dirname(fileURLToPath(import.meta.url)));
export const scripts=()=>[...fs.readFileSync(path.join(ROOT,"index.html"),"utf8").matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
export function load(){
  const js=scripts().join("\n;\n"), out={};
  for(const n of ["D","REG","IMG","OSM","WD","PR","AIR","FLP"]){
    const i=js.search(new RegExp("\\bconst "+n+"=")); if(i<0) throw Error("missing const "+n);
    const s=js.indexOf("=",i)+1; out[n]=evalStub("("+js.slice(s,end(js,s))+")");
  }
  return out;
}
function evalStub(code){ // دوال مساعدة مثل W() تُستبدل ببديل يعيد مدخله
  const ctx={};
  for(;;)try{return vm.runInNewContext(code,ctx)}catch(e){
    const m=/^(\S+) is not defined$/.exec(e.message); if(!m||m[1] in ctx)throw e; ctx[m[1]]=x=>x;}
}
function end(js,s){ // نهاية القيمة: توازن الأقواس مع تجاهل النصوص
  let d=0,q=null;
  for(let i=s;i<js.length;i++){const c=js[i];
    if(q){if(c==="\\")i++;else if(c===q)q=null;continue}
    if(c==='"'||c==="'"||c==="`")q=c;
    else if(c==="["||c==="{")d++;
    else if((c==="]"||c==="}")&&--d===0)return i+1;}
  throw Error("unbalanced");
}
