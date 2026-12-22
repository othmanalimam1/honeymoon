"""مناخ شهري (متوسط الحرارة العظمى وأيام المطر ≥1 مم) من أرشيف Open-Meteo (ERA5) لآخر 10 سنوات كاملة، بلا مفتاح.
يحفظ في data/climate.json، وmake_country_data.py يكمل به الناقص فقط: جداول ويكيبيديا (محطات فعلية) لها الأولوية.
الاستخدام: python -X utf8 data/fetch_climate.py            المناطق الناقصة فقط
           python -X utf8 data/fetch_climate.py --only=k1,k2  مناطق محددة (للمقارنة، تُطبع ولا تُحفظ)
الحد المجاني 5000 وحدة في الساعة و10000 في اليوم، ومنطقة واحدة ≈ 260 وحدة: أي 19 منطقة في الساعة تقريبًا."""
try:
  import truststore;truststore.inject_into_ssl()
except ImportError:pass
import datetime,json,os,sys,time,urllib.error,urllib.parse,urllib.request
import regions
OUT=os.path.join(regions.ROOT,"data","climate.json")
rd=lambda p:json.load(open(p,encoding="utf-8")) if os.path.exists(p) else {}
out=rd(OUT);OSM=rd(os.path.join(regions.ROOT,"data","osm.json"))
ONLY=next((a.split("=",1)[1].split(",") for a in sys.argv if a.startswith("--only=")),None)
Y2=datetime.date.today().year-1;Y1=Y2-9
def fetch(ll):
  q=urllib.parse.urlencode({"latitude":ll[0],"longitude":ll[1],"start_date":f"{Y1}-01-01","end_date":f"{Y2}-12-31","daily":"temperature_2m_max,precipitation_sum","timezone":"auto"})
  for t in range(3):
    try:return json.load(urllib.request.urlopen(urllib.request.Request("https://archive-api.open-meteo.com/v1/archive?"+q,headers={"User-Agent":"rahhal-app/1.0"}),timeout=60))["daily"]
    except urllib.error.HTTPError as e:
      if e.code==429:print("429: وصلنا الحد المجاني، أكمل لاحقًا (المحفوظ باقٍ)");sys.exit(0)
      time.sleep(5*(t+1))
    except Exception as e:print("  retry",str(e)[:60]);time.sleep(5*(t+1))
  return None
def monthly(d):
  T=[[] for _ in range(12)];R=[0]*12
  for day,t,p in zip(d["time"],d["temperature_2m_max"],d["precipitation_sum"]):
    m=int(day[5:7])-1
    if t is not None:T[m].append(t)
    if p is not None and p>=1:R[m]+=1
  if any(len(x)<250 for x in T):return None  # بيانات ناقصة
  return {"t":[round(sum(x)/len(x)) for x in T],"r":[round(x/(Y2-Y1+1)) for x in R]}
n=0
for c,L in regions.load().items():
  for r in L:
    k=r["k"];need=not r.get("city") and not(r.get("t") and r.get("r"))
    if (k not in ONLY) if ONLY else (not need or k in out):continue
    ll=(OSM.get(k) or {}).get("c") or r.get("ll")
    if not ll:print("بلا إحداثيات",k);continue
    d=fetch(ll);m=d and monthly(d);time.sleep(2)
    if not m:print("فشل",k);continue
    if ONLY:print(k,"\n  جديد t",m["t"],"\n  ويكي t",r.get("t"),"\n  جديد r",m["r"],"\n  ويكي r",r.get("r"));continue
    out[k]={**m,"st":f"تقدير من نموذج ERA5 لإحداثيات المنطقة ({Y1}–{Y2})","u":"https://open-meteo.com/en/docs/historical-weather-api"};n+=1
    print(c,k,m["r"],"| t",m["t"],"ويكي",r.get("t"),flush=True)
    json.dump(out,open(OUT,"w",encoding="utf-8",newline="\n"),ensure_ascii=False,indent=0)
print("done",n)
