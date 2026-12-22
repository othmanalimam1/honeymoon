# يولّد country_data.html من بيانات OpenStreetMap وأسعار الفنادق
import json,sys,datetime
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
osm=sys.argv[1] if len(sys.argv)>2 else os.path.join(ROOT,"data","osm.json")
pr=sys.argv[2] if len(sys.argv)>2 else os.path.join(ROOT,"data","prices.json")
O=json.load(open(osm,encoding="utf-8"));O["_date"]=datetime.date.today().isoformat()
P=json.load(open(pr,encoding="utf-8"));P.pop("tiers",None)
wp=os.path.join(ROOT,"data","wikidata.json")
W=json.load(open(wp,encoding="utf-8")) if os.path.exists(wp) else {}
ap=os.path.join(ROOT,"data","airports.json")
AIR=json.load(open(ap,encoding="utf-8")) if os.path.exists(ap) else {}
fp=os.path.join(ROOT,"data","flights.json")
FLP=json.load(open(fp,encoding="utf-8")) if os.path.exists(fp) else {}
W={k:[{kk:x[kk] for kk in("id","ar","en","ll","img","arw") if x.get(kk)} for x in v] for k,v in W.items() if k!="_date"}
# صور بديلة لمعالم صورتها في ويكيبيديا خريطة وليست صورة (تبقى بعد كل تحديث أسبوعي)
IMGFIX={"Q129296":"https://thumb.wikimedia.org/wikipedia/commons/thumb/8/82/Oia%2C_Santorini_HDR_sunset.jpg/500px-Oia%2C_Santorini_HDR_sunset.jpg?utm_source=commons.wikimedia.org&utm_campaign=imageinfo&utm_content=thumbnail"}
for v in W.values():
  for x in v:
    if x.get("id") in IMGFIX:x["img"]=IMGFIX[x["id"]]
open(os.path.join(ROOT,"country_data.html"),"w",encoding="utf-8").write("<script>const OSM="+json.dumps(O,ensure_ascii=False,separators=(",",":"))+";const WD="+json.dumps(W,ensure_ascii=False,separators=(",",":"))+";const PR="+json.dumps(P,ensure_ascii=False,separators=(",",":"))+";const AIR="+json.dumps(AIR,ensure_ascii=False,separators=(",",":"))+";const FLP="+json.dumps(FLP,ensure_ascii=False,separators=(",",":"))+";</script>\n")
print("ok",len(O)-1)
