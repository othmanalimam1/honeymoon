# يولّد country_data.html من بيانات OpenStreetMap وأسعار الفنادق
import json,sys,datetime
osm,pr=sys.argv[1],sys.argv[2]
O=json.load(open(osm,encoding="utf-8"));O["_date"]=datetime.date.today().isoformat()
P=json.load(open(pr,encoding="utf-8"));P.pop("tiers",None)
open("country_data.html","w",encoding="utf-8").write("<script>const OSM="+json.dumps(O,ensure_ascii=False,separators=(",",":"))+";const PR="+json.dumps(P,ensure_ascii=False,separators=(",",":"))+";</script>\n")
print("ok",len(O)-1)
