// يقرأ بيانات التطبيق من index.html وd/ بدون طباعتها
import fs from "fs"; import vm from "vm"; import path from "path"; import {fileURLToPath} from "url";
export const ROOT=path.dirname(path.dirname(fileURLToPath(import.meta.url)));
export const scripts=()=>[...fs.readFileSync(path.join(ROOT,"index.html"),"utf8").matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
export function load(){ // الفهرس من index.html + تفاصيل كل دولة من d/
  const js=scripts().join("\n;\n"), out={RES:{},OSM:{},WD:{},AIR:{},FLP:{}};
  for(const n of ["D","REG","IMG","DV","PR"]){
    const i=js.search(new RegExp("\\bconst "+n+"=")); if(i<0) throw Error("missing const "+n);
    const s=js.indexOf("=",i)+1; out[n]=evalStub("("+js.slice(s,end(js,s))+")");
  }
  out.LIGHT={...out.REG};
  const rd=f=>JSON.parse(fs.readFileSync(path.join(ROOT,"d",f),"utf8"));
  for(const [c,[slug]] of Object.entries(out.DV)){
    const j=rd(slug+".json"), f=rd(slug+".fl.json");
    out.REG[c]=j.r; for(const [to,from] of [["OSM",j.o],["WD",j.w],["AIR",j.a],["FLP",f.f]]) Object.assign(out[to],from);
    Object.assign(out.PR.hotel,j.p); for(const r of j.r) if(r.res) out.RES[r.k]=r.res;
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
