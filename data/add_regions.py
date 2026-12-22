# يضيف مناطق جديدة إلى data/regions/ من ملف مواصفات (JSON) كتبناه من نتائج البحث المعمّق
# الاستخدام: python data/add_regions.py data/new_regions.json
# لكل منطقة: الفنادق المذكورة في البحث + فنادق ومعالم ويكي فوياج بإحداثياتها + جدول المناخ من ويكيبيديا + صورة حرة
import json,re,sys
from wv import *
from wv import raw,listings,fl,url_ok,wtier,climate,image
spec=json.load(open(sys.argv[1],encoding="utf-8"))
import regions;REG=regions.load()
have={r["k"] for L in REG.values() for r in L}
for sp in spec:
  k=sp["k"]
  if k in have:print("skip (exists)",k);continue
  L=[];pages=[]
  for t in sp.get("wv",[]):
    txt=raw(t,"en.wikivoyage.org")
    if txt:L+=listings(txt);pages.append(t)
  H=[{"n":h["n"],"tier":h["tier"],"p":h.get("p","")[:70],"u":h.get("u",""),"su":h.get("su",""),"ll":None} for h in sp.get("hotels",[])]
  names={h["n"].lower() for h in H}
  sl=[l for l in L if l["sec"].lower()=="sleep" and l["name"] and l["name"].lower() not in names]
  for t in (1,2,3):
    if sum(1 for h in H if h["tier"]==t)>=2:continue
    for l in [l for l in sl if wtier(l)==t and fl(l["lat"]) is not None][:2-sum(1 for h in H if h["tier"]==t)]:
      H.append({"n":l["name"],"tier":t,"p":l["price"][:60],"u":url_ok(l["url"]),"ll":[fl(l["lat"]),fl(l["long"])]});names.add(l["name"].lower())
  for h in H:  # أضف الإحداثيات للفنادق المذكورة في البحث إن وُجدت في ويكي فوياج
    if not h["ll"]:
      m=[l for l in L if l["name"].lower()==h["n"].lower() and fl(l["lat"]) is not None]
      if m:h["ll"]=[fl(m[0]["lat"]),fl(m[0]["long"])]
  H.sort(key=lambda h:h["tier"])
  see=[{"n":l["name"],"ll":[fl(l["lat"]),fl(l["long"])]} for l in L if l["sec"].lower() in("see","do") and l["name"] and fl(l["lat"]) is not None and fl(l["long"]) is not None][:6]
  r={"k":k,"n":sp["n"],"city":sp.get("city"),"ll":sp["ll"],"f":sp["f"],"v":sp["v"],"pro":sp["pro"],"con":sp["con"],"src":sp["src"],"h":H,"s":see,
     "wv":["https://en.wikivoyage.org/wiki/"+t.replace(" ","_") for t in pages] or ["https://en.wikivoyage.org/wiki/"+sp["n"]]}
  for kk in("hl","tr","bm","ev"):
    if sp.get(kk):r[kk]=sp[kk]
  c=None
  if not r["city"]:
    for t in sp.get("clim",[]):
      c=climate(t)
      if c:break
    if c:r.update(c)
    else:  # بلا جدول مناخ: استعمل مدينة الدولة الأولى
      r["city"]=next((x["city"] for x in REG[sp["c"]] if x.get("city")),None)
  img=image(sp.get("img") or sp["n"])
  if img:r["img"]=img
  REG.setdefault(sp["c"],[]).append(r)
  res=[{"n":l["name"],"p":l["price"][:50],"u":url_ok(l["url"]),"a":"","q":l["name"]+" "+(pages[0] if pages else sp["n"])} for l in L if l["sec"].lower()=="sleep" and re.search(r"resort|villa",l["name"]+" "+(l["sub"] or ""),re.I)][:4]
  for x in sp.get("resorts",[]):res.insert(0,{"n":x["n"],"p":x.get("p",""),"u":x.get("u",""),"a":"","q":x["n"]+" "+sp["n"].split(" — ")[0]})
  if res:r["res"]=res[:5]
  print(f"{sp['c']} | {k}: hotels {len(H)} sights {len(see)} climate {'own' if r.get('t') else ('city '+str(r.get('city')))} img {'yes' if img else 'no'}",flush=True)
# إعادة الكتابة
regions.save(REG);print("data/regions updated")
