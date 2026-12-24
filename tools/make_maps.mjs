// يولّد data/maps/<slug>.json: شكل الدولة + مساحة لكل منطقة سياحية (للخريطة التفاعلية في صفحة الدولة).
//   node tools/make_maps.mjs <ne_10m_admin_1_states_provinces.geojson> <مجلد node_modules/mapshaper> [slug ...]
// المصدر: Natural Earth (ملك عام) https://github.com/nvkelso/natural-earth-vector (geojson/). شغّله عند إضافة منطقة أو دولة، ثم check.mjs.
// مساحة المنطقة = المحافظة التي تقع فيها، وإذا اشتركت مناطق في محافظة تُقسم بينها حسب الأقرب. تقريبية وليست حدودًا رسمية.
import fs from "fs"; import path from "path"; import {createRequire} from "module"; import {ROOT,load} from "./lib.mjs";
const [src,msDir,...only]=process.argv.slice(2), ms=createRequire(import.meta.url)(path.resolve(msDir));
const {REG,DV,OSM}=load(), CAP=JSON.parse(fs.readFileSync(path.join(ROOT,"data/capitals.json"),"utf8")), OUT=path.join(ROOT,"data/maps");
const NE=JSON.parse(fs.readFileSync(src,"utf8")).features.map(f=>({n:f.properties.name,a:f.properties.adm0_a3,P:f.geometry.type==="Polygon"?[f.geometry.coordinates]:f.geometry.coordinates}));
// أراضٍ بعيدة لا تُرسم حتى لا تصغر الخريطة: [غرب, جنوب, شرق, شمال]
const BOX={FRA:[-6,41,10,52],PRT:[-20,30,-5,43],USA:[-180,15,-60,72],AUS:[110,-45,155,-9],ZAF:[15,-36,34,-21],SYC:[55,-5,56.5,-3.5],MUS:[57,-21,58.2,-19.5],BRA:[-75,-35,-32,6],JPN:[122,24,150,46]};
const FIX={uae_hatta:"Dubay",thailand_kophiphi:"-"}; // المحافظة الصحيحة إذا أخطأ المصدر، و"-" بلا مساحة
const COAST=new Set(["my_kotakinabalu","vietnam_halongbay","poland_leba"]); // ساحلية ونقطتها في البحر
const ISLE=new Set(["qa_banana","japan_naoshima","thailand_kosamet","indonesia_nusalembongan","indonesia_gili"]); // جزر قريبة لا تصلها سيارة
const BRIDGE=new Set(["miami","penang"]); // جزر يربطها جسر
const inR=(p,R)=>{let c=false;for(let i=0,j=R.length-1;i<R.length;j=i++){const [a,b]=R[i],[d,e]=R[j];if((b>p[1])!==(e>p[1])&&p[0]<(d-a)*(p[1]-b)/(e-b)+a)c=!c;}return c;};
const has=(P,p)=>P.some(q=>inR(p,q[0])&&!q.slice(1).some(h=>inR(p,h)));
const dist=(P,p)=>{const k=Math.cos(p[1]*Math.PI/180);let m=1e9;for(const q of P)for(const v of q[0])m=Math.min(m,Math.hypot((v[0]-p[0])*k,v[1]-p[1]));return m*111;};
// المناطق التي لا يربطها بر (أو مضيق أضيق من 3.5 كم) بالعاصمة: لا يُعرض لها وقت السيارة
function islands(P,cap,pts){
  const seg=(p,a,b)=>{const k=Math.cos(p[1]*Math.PI/180),ax=(a[0]-p[0])*k,ay=a[1]-p[1],dx=(b[0]-a[0])*k,dy=b[1]-a[1],t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy||1)));return Math.hypot(ax+dx*t,ay+dy*t)*111;};
  const d=(q,p)=>{if(inR(p,q))return 0;let m=1e9;for(let i=1;i<q.length;i++)m=Math.min(m,seg(p,q[i-1],q[i]));return m;};
  const R=P.map(q=>q[0]),bb=R.map(q=>[Math.min(...q.map(v=>v[0])),Math.min(...q.map(v=>v[1])),Math.max(...q.map(v=>v[0])),Math.max(...q.map(v=>v[1]))]),far=(a,b)=>a[0]-b[2]>.1||b[0]-a[2]>.1||a[1]-b[3]>.1||b[1]-a[3]>.1;
  const near=p=>R.map((q,i)=>[d(q,p),i]).sort((a,b)=>a[0]-b[0])[0], ok=new Set([near(cap)[1]]),Q=[...ok];
  while(Q.length){const i=Q.pop();R.forEach((q,j)=>{if(ok.has(j)||far(bb[i],bb[j]))return;if(q.some(p=>d(R[i],p)<3.5)||R[i].some(p=>d(q,p)<3.5)){ok.add(j);Q.push(j);}});}
  return pts.filter(({p})=>{const[m,i]=near(p);return m>4.5||!ok.has(i);}).map(x=>x.k);
}
const feat=(P,properties={})=>({type:"Feature",properties,geometry:{type:"MultiPolygon",coordinates:P}}), fc=features=>JSON.stringify({type:"FeatureCollection",features});
const run=async(cmd,inp)=>ms.applyCommands(cmd,inp);
function cell(p,others,k){ // خلية الأقرب: مربع كبير يُقص بمنتصف المسافة مع كل منطقة مجاورة
  let R=[[-60,-60],[60,-60],[60,60],[-60,60]];
  for(const o of others){const nx=(o[0]-p[0])*k,ny=o[1]-p[1],m=(nx*nx+ny*ny)/2,s=v=>v[0]*nx+v[1]*ny-m,N=[];
    R.forEach((v,i)=>{const w=R[(i+1)%R.length],a=s(v),b=s(w);if(a<=0)N.push(v);if((a<0&&b>0)||(a>0&&b<0)){const t=a/(a-b);N.push([v[0]+(w[0]-v[0])*t,v[1]+(w[1]-v[1])*t]);}});R=N;}
  R=R.map(v=>[v[0]/k+p[0],v[1]+p[1]]);return [[...R,R[0]]];
}
async function make(c){
  const slug=DV[c][0],[,,,code]=CAP[slug],B=BOX[code];
  let U=NE.filter(f=>f.a===code).map(f=>({...f,P:B?f.P.filter(q=>{let x=0,y=0;for(const v of q[0]){x+=v[0];y+=v[1];}x/=q[0].length;y/=q[0].length;return x>=B[0]&&x<=B[2]&&y>=B[1]&&y<=B[3];}):f.P})).filter(f=>f.P.length);
  const by=new Map(),none=[];
  for(const r of REG[c]){const ll=(OSM[r.k]&&OSM[r.k].c)||r.ll,p=[ll[1],ll[0]];let f;
    if(FIX[r.k]){f=U.find(u=>u.n===FIX[r.k]);if(!f&&FIX[r.k]!=="-")throw Error("FIX "+r.k+": "+U.map(u=>u.n));}
    else{f=U.find(u=>has(u.P,p));if(!f){let m=COAST.has(r.k)?15:4.5;for(const u of U){const d=dist(u.P,p);if(d<m){m=d;f=u;}}}}
    if(f)by.set(f,[...(by.get(f)||[]),{k:r.k,p}]);else none.push(r.k);}
  const F=[];
  for(const [f,L] of by){
    if(L.length===1){F.push(feat(f.P,{k:L[0].k}));continue;}
    const k=Math.cos(L[0].p[1]*Math.PI/180);
    for(const a of L){const o=await run(`-i u.json -clip c.json -o o.json format=geojson`,{"u.json":fc([feat(f.P)]),"c.json":fc([feat([cell(a.p,L.filter(b=>b!==a).map(b=>b.p),k)])])});
      const g=JSON.parse(o["o.json"]),G=(g.features?g.features.map(x=>x.geometry):g.geometries||[g]).filter(Boolean);
      if(!G.length){none.push(a.k);continue;}
      F.push(feat(G.flatMap(x=>x.type==="Polygon"?[x.coordinates]:x.coordinates),{k:a.k}));}}
  for(const u of U)if(!by.has(u))F.push(feat(u.P,{k:""}));
  const o=await run(`-i m.json snap -dissolve k copy-fields=k -simplify weighted resolution=520x520 keep-shapes -filter-islands min-vertices=4 remove-empty -clean -o m.topo.json format=topojson quantization=4000`,{"m.json":fc(F)});
  const t=JSON.parse(o["m.topo.json"]),g=Object.values(t.objects)[0].geometries,a={};
  for(const x of g)if(x.type)a[x.properties.k||"_"]=x.type==="Polygon"?[x.arcs]:x.arcs;
  const lost=REG[c].map(r=>r.k).filter(k=>!a[k]&&!none.includes(k));
  const w=JSON.parse((await run(`-i m.json snap -dissolve -simplify weighted resolution=2000x2000 keep-shapes -explode -o w.json format=geojson`,{"m.json":fc(F)}))["w.json"]);
  const WP=(w.features?w.features.map(x=>x.geometry):w.geometries).filter(Boolean).flatMap(x=>x.type==="Polygon"?[x.coordinates]:x.coordinates);
  const at=r=>{const ll=(OSM[r.k]&&OSM[r.k].c)||r.ll;return{k:r.k,p:[ll[1],ll[0]]};};
  const i=[...new Set([...islands(WP,[CAP[slug][2],CAP[slug][1]],REG[c].filter(r=>!COAST.has(r.k)&&!BRIDGE.has(r.k)).map(at)),...REG[c].map(r=>r.k).filter(k=>ISLE.has(k))])];
  const s=JSON.stringify({i,s:t.transform.scale.map(v=>+v.toPrecision(7)),t:t.transform.translate.map(v=>+v.toFixed(6)),a:t.arcs,g:a});
  fs.writeFileSync(path.join(OUT,slug+".json"),s+"\n");
  return `${slug}${i.length?" جزر: "+i:""} ${(s.length/1024).toFixed(1)}KB${none.length?" بلا مساحة: "+none:""}${lost.length?" !! ضاعت: "+lost:""}`;
}
fs.mkdirSync(OUT,{recursive:true});
for(const c in REG)if(!only.length||only.includes(DV[c][0]))console.log(await make(c));
