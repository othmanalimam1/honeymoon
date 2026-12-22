// عرض مختصر للبيانات:  node tools/show.mjs            قائمة الدول
//                       node tools/show.mjs تركيا      مناطق دولة
//                       node tools/show.mjs istanbul [حقل]  منطقة واحدة
import {load} from "./lib.mjs";
const {REG,OSM,WD}=load(), [a,f]=process.argv.slice(2);
const cut=(v,n=160)=>{const s=typeof v==="string"?v:JSON.stringify(v);return s.length>n?s.slice(0,n)+`… (${s.length})`:s};
const cnt=o=>Array.isArray(o)?o.length:Object.entries(o||{}).filter(([,v])=>Array.isArray(v)&&typeof v[0]==="object").map(([k,v])=>k+":"+v.length).join(" ");
if(!a) for(const [c,r] of Object.entries(REG)) console.log(c,r.length,r.map(x=>x.k).join(","));
else if(REG[a]) for(const r of REG[a]) console.log(r.k,"|",r.n,"| osm",cnt(OSM[r.k])||0,"| معالم",cnt(WD[r.k])||0);
else{
  const r=Object.values(REG).flat().find(x=>x.k===a); if(!r){console.error("غير موجود:",a);process.exit(1)}
  if(f) console.log(JSON.stringify(r[f]??OSM[a]?.[f]??null,null,1));
  else{for(const [k,v] of Object.entries(r))console.log(k+":",cut(v)); console.log("osm:",cnt(OSM[a])||0,"| معالم:",cnt(WD[a])||0)}
}
