# يجلب المطاعم الموسومة حلال حول كل منطقة من OpenStreetMap ويحدّث data/osm.json
# التشغيل من جذر المستودع: python data/fetch_osm.py [--missing]
#  بدون خيار: يحدّث كل المناطق، وإذا فشلت منطقة تبقى بياناتها القديمة كما هي
#  --missing: يجلب فقط المناطق غير الموجودة
try:
  import truststore;truststore.inject_into_ssl()
except ImportError:pass
import json,re,time,urllib.request,urllib.parse,math,sys
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,"data","osm.json")
s=open(os.path.join(ROOT,"core.html"),encoding="utf-8").read()
import regions;REG=regions.load()
LL=dict(re.findall(r'"([^"]+)":\[([-\d.]+),([-\d.]+)\]',s[s.find("const LL="):s.find("const LL=")+8000]) and [(a,(float(b),float(c))) for a,b,c in re.findall(r'"([^"]+)":\[([-\d.]+),([-\d.]+)\]',s[s.find("const LL="):s.find("const LL=")+8000])])
out=json.load(open(OUT,encoding="utf-8")) if os.path.exists(OUT) else {}
ONLY_MISSING="--missing" in sys.argv
import zlib;PART="--part" in sys.argv;WEEK=int(time.time()//604800)  # --part: ربع المناطق كل أسبوع حتى لا يتجاوز وقت التشغيل
ok=fail=0
EP=["https://overpass.kumi.systems/api/interpreter","https://overpass-api.de/api/interpreter","https://overpass.private.coffee/api/interpreter"]
FIX={"venice":(45.4371,12.3326),"seychelles":(-4.6191,55.4513)}
def center(r):
  if r["k"] in FIX:return FIX[r["k"]]
  if r.get("ll"):return r["ll"]
  if r.get("city") in LL:return LL[r["city"]]
  pts=[x["ll"] for x in r.get("h",[])+r.get("s",[]) if x.get("ll") and all(isinstance(v,(int,float)) for v in x["ll"])]
  if r.get("ll"):return r["ll"]
  if not pts:return None
  return (sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts))
def dist(a,b):
  R=6371;la1,lo1,la2,lo2=map(math.radians,[a[0],a[1],b[0],b[1]])
  return 2*R*math.asin(math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
for c,L in REG.items():
  for r in L:
    k=r["k"]
    if ONLY_MISSING and k in out:continue
    if PART and k in out and zlib.crc32(k.encode())%4!=WEEK%4:continue
    ce=center(r)
    if not ce:print("nocenter",k);continue
    a=f"(around:10000,{ce[0]},{ce[1]})"
    q=f'[out:json][timeout:45];(nwr["diet:halal"~"yes|only"]["amenity"~"restaurant|fast_food|cafe"]{a};);out center tags 200;'
    for t in range(10):
      try:
        req=urllib.request.Request(EP[t%len(EP)],data=urllib.parse.urlencode({"data":q}).encode(),headers={"User-Agent":"rahhal-app/1.0"})
        js=json.load(urllib.request.urlopen(req,timeout=70));break
      except Exception as e:print("retry",k,e);time.sleep(5)
    else:
      fail+=1;print("failed, keeping old:",k);continue
    H,M=[],[]
    for e in js["elements"]:
      tg=e.get("tags",{});ll=(e.get("lat") or e["center"]["lat"],e.get("lon") or e["center"]["lon"])
      nm=tg.get("name:ar") or tg.get("name:en") or tg.get("name")
      if not nm:continue
      d=round(dist(ce,ll),1);o={"n":nm,"ll":[round(ll[0],5),round(ll[1],5)],"d":d}
      if tg.get("amenity")=="place_of_worship":M.append(o)
      else:
        if tg.get("website") or tg.get("contact:website"):o["u"]=tg.get("website") or tg.get("contact:website")
        if tg.get("cuisine"):o["cu"]=tg["cuisine"].split(";")[0]
        H.append(o)
    H.sort(key=lambda x:x["d"]);M.sort(key=lambda x:x["d"])
    out[k]={"c":[round(ce[0],4),round(ce[1],4)],"h":H[:20],"nh":len(H)}
    print(k,len(H),flush=True)
    json.dump(out,open(OUT,"w",encoding="utf-8"),ensure_ascii=False);ok+=1
    time.sleep(4)
if ok and not ONLY_MISSING:  # تاريخ آخر جلب ناجح، يظهر في قسم المطاعم الحلال
  out["_date"]=time.strftime("%Y-%m-%d");json.dump(out,open(OUT,"w",encoding="utf-8"),ensure_ascii=False)
print(f"done: {ok} updated, {fail} kept old")
