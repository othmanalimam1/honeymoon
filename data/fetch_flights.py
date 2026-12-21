"""أرخص أسعار تذاكر رصدها Aviasales (عبر Travelpayouts Data API) من جدة والمدينة والرياض والدمام
إلى أقرب مطار لكل منطقة، لكل شهر من الأشهر الـ12 القادمة. الأسعار مخزنة عندهم من بحث المستخدمين
خلال آخر يومين إلى 7 أيام، فهي تقريبية. المفتاح يُقرأ من متغير البيئة TRAVELPAYOUTS_TOKEN
(سرّ في GitHub) ولا يُكتب في أي ملف. لا تُرسل أي بيانات عن الزوار.
الاستخدام: TRAVELPAYOUTS_TOKEN=... python data/fetch_flights.py"""
try:
  import truststore;truststore.inject_into_ssl()
except ImportError:pass
import datetime,json,os,sys,time,urllib.parse,urllib.request
TOK=os.environ.get("TRAVELPAYOUTS_TOKEN","").strip()
if not TOK:print("لا يوجد مفتاح TRAVELPAYOUTS_TOKEN — تخطّي");sys.exit(0)
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AP=json.load(open(os.path.join(ROOT,"data","airports.json"),encoding="utf-8"))
ORG=["JED","MED","RUH","DMM"]
dest=sorted({v[0][0] for v in AP.values() if v})
today=datetime.date.today()
months=[(today.replace(day=1)+datetime.timedelta(days=32*i)).strftime("%Y-%m") for i in range(12)]
def get(o,a,m):
  q=urllib.parse.urlencode({"origin":o,"destination":a,"departure_at":m,"one_way":"false","sorting":"price","direct":"false","currency":"sar","cy":"sar","limit":1,"page":1,"unique":"false"})
  req=urllib.request.Request("https://api.travelpayouts.com/aviasales/v3/prices_for_dates?"+q,headers={"X-Access-Token":TOK,"Accept-Encoding":"identity","User-Agent":"rahhal-honeymoon-app"})
  for t in range(3):
    try:
      d=json.load(urllib.request.urlopen(req,timeout=30))
      return d.get("data") or [] if d.get("success") else []
    except urllib.error.HTTPError as e:
      if e.code in(401,403):print("المفتاح مرفوض",e.code);sys.exit(1)
      time.sleep(5*(t+1))
    except Exception:time.sleep(5*(t+1))
  return []
out={};n=0
for o in ORG:
  for a in dest:
    if a==o:continue
    row={}
    for m in months:
      x=get(o,a,m);n+=1;time.sleep(0.12)
      if x:
        x=x[0];row[m]=[round(x["price"]),x.get("departure_at","")[:10],(x.get("return_at") or "")[:10],x.get("transfers",0),x.get("return_transfers",0),x.get("airline",""),x.get("link","")]
    if row:out[o+"-"+a]=row
  print(o,"done",len(out),"routes",n,"calls",flush=True)
if not out:print("لا نتائج — أبقي الملف القديم");sys.exit(0)
out["_date"]=today.isoformat()
json.dump(out,open(os.path.join(ROOT,"data","flights.json"),"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print("routes with prices:",len(out)-1)
