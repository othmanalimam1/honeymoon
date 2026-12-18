# يولّد country_data.html من بيانات OpenStreetMap وأسعار الفنادق
import json,sys,datetime
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
osm=sys.argv[1] if len(sys.argv)>2 else os.path.join(ROOT,"data","osm.json")
pr=sys.argv[2] if len(sys.argv)>2 else os.path.join(ROOT,"data","prices.json")
O=json.load(open(osm,encoding="utf-8"));O["_date"]=datetime.date.today().isoformat()
P=json.load(open(pr,encoding="utf-8"));P.pop("tiers",None)
open(os.path.join(ROOT,"country_data.html"),"w",encoding="utf-8").write("<script>const OSM="+json.dumps(O,ensure_ascii=False,separators=(",",":"))+";const PR="+json.dumps(P,ensure_ascii=False,separators=(",",":"))+";</script>\n")
print("ok",len(O)-1)
