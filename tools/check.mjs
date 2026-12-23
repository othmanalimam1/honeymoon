// بناء + فحص سريع بسطر واحد عند النجاح:  node tools/check.mjs   (--no-build للفحص فقط)
import {execFileSync} from "child_process"; import vm from "vm"; import {createHash} from "crypto"; import fs from "fs"; import path from "path";
import {ROOT,scripts,load} from "./lib.mjs";
const bad=[];
try{
  if(!process.argv.includes("--no-build")) for(const f of ["data/make_country_data.py","build.py"]) execFileSync("python",["-X","utf8",f],{cwd:ROOT,stdio:"pipe"});
  new vm.Script(scripts().join("\n;\n"),{filename:"index.js"});
  new vm.Script(fs.readFileSync(path.join(ROOT,"sw.js"),"utf8"),{filename:"sw.js"});
  const {REG,LIGHT,DV,OSM,FLP}=load(), all=Object.values(REG).flat(), seen=new Set();
  for(const r of all){ if(seen.has(r.k))bad.push("مفتاح مكرر "+r.k); seen.add(r.k); if(!r.n)bad.push("بلا اسم "+r.k); if(!/^[nbhsapwk]+$/.test(r.ct||""))bad.push("بلا تصنيف في data/categories.json: "+r.k); if(!OSM[r.k]){if(r.auto)console.log("تنبيه: بلا مطاعم بعد (يكملها التحديث الأسبوعي) "+r.k);else bad.push("بلا بيانات خريطة "+r.k)} }
  const hash=f=>createHash("sha256").update(fs.readFileSync(path.join(ROOT,"d",f))).digest("hex").slice(0,10);
  for(const [c,[s,a,b]] of Object.entries(DV)){ if(hash(s+".json")!==a||hash(s+".fl.json")!==b)bad.push("بصمة لا تطابق ملف "+s);
    if(LIGHT[c].map(r=>r.k).join()!==REG[c].map(r=>r.k).join())bad.push("الفهرس لا يطابق "+s); }
  if(!bad.length) console.log(`OK دول ${Object.keys(REG).length} · مناطق ${all.length} · مسارات ${Object.keys(FLP).filter(k=>k.includes("-")).length}`);
}catch(e){bad.push(String(e.stderr||e.stack||e).split("\n").filter(l=>!/^\s+at /.test(l)).map(l=>l.slice(0,160)).join("\n").slice(-600))}
if(bad.length){console.error("FAIL "+bad.length+"\n"+bad.slice(0,15).join("\n"));process.exit(1)}
