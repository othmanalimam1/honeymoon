# يحوّل أسعار الفنادق المذكورة في ويكي فوياج إلى ريال بسعر الصرف الحالي ويكتب data/prices.json
try:
  import truststore;truststore.inject_into_ssl()
except ImportError:pass
import json,re,urllib.request,statistics,datetime,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R=json.load(urllib.request.urlopen("https://open.er-api.com/v6/latest/SAR"))
rates=R["rates"];date=datetime.datetime.fromtimestamp(R["time_last_update_unix"],datetime.timezone.utc).strftime("%Y-%m-%d")
import regions;REG=regions.load()
LOC={"تركيا":"TRY","فرنسا":"EUR","المملكة المتحدة":"GBP","سويسرا":"CHF","إيطاليا":"EUR","إسبانيا":"EUR","اليونان":"EUR","النمسا":"EUR","البرتغال":"EUR","المجر":"HUF","التشيك":"CZK","ماليزيا":"MYR","إندونيسيا":"IDR","تايلاند":"THB","المالديف":"USD","اليابان":"JPY","كوريا الجنوبية":"KRW","سنغافورة":"SGD","فيتنام":"VND","سريلانكا":"LKR","المغرب":"MAD","مصر":"EGP","الأردن":"JOD","الإمارات":"AED","قطر":"QAR","عُمان":"OMR","جورجيا":"GEL","أذربيجان":"AZN","البوسنة والهرسك":"BAM","تنزانيا":"USD","جنوب أفريقيا":"ZAR","موريشيوس":"MUR","سيشل":"SCR","أستراليا":"AUD","نيوزيلندا":"NZD","الولايات المتحدة":"USD","كندا":"CAD","السعودية":"SAR","البرازيل":"BRL","أوزبكستان":"UZS","كازاخستان":"KZT","الصين":"CNY","ألبانيا":"ALL","بولندا":"PLN"}
SYM=[(r"US\$|USD",'USD'),(r"€|euro|EUR",'EUR'),(r"£|GBP",'GBP'),(r"\bTL\b|TRY|lira",'TRY'),(r"\bRM\b|MYR",'MYR'),(r"₩|KRW",'KRW'),(r"baht|THB|฿",'THB'),(r"lari|GEL",'GEL'),(r"manat|AZN",'AZN'),(r"\bJD\b|JOD",'JOD'),(r"\bQR\b|QAR",'QAR'),(r"¥|yen|JPY",'JPY'),(r"dong|VND|₫",'VND'),(r"LKR|Rs",'LKR'),(r"CHF|Fr\.",'CHF'),(r"AED|Dhs?|dirham",'AED'),(r"MAD|\bDH\b",'MAD'),(r"EGP|LE\b|E£",'EGP'),(r"IDR|\bRp",'IDR'),(r"HUF|Ft\b",'HUF'),(r"CZK|Kč",'CZK'),(r"PLN|zł|zloty",'PLN'),(r"\bR\s?\d",'ZAR'),(r"OMR|\bRO\b",'OMR'),(r"KM\b|BAM",'BAM'),(r"MUR",'MUR'),(r"SCR",'SCR'),(r"SAR|ريال سعودي",'SAR'),(r"ريال قطري",'QAR'),(r"فورنت",'HUF'),(r"ريال برازيلي|R\$",'BRL')]
def parse(p,c):
  t=p.replace("&nbsp;"," ")
  if re.search(r"dorm|per person|p\.p|للشخص",t,re.I) and not re.search(r"double",t,re.I):return None
  cur=None
  for rx,cc in SYM:
    if re.search(rx,t,re.I):cur=cc;break
  if cur=="JPY" and c=="الصين":cur="CNY"  # الرمز ¥ مشترك
  if not cur:
    if "$" in t:cur={"أستراليا":"AUD","نيوزيلندا":"NZD","كندا":"CAD","سنغافورة":"SGD"}.get(c,"USD")
    else:cur=LOC.get(c)
  m=re.search(r"double[^0-9]{0,12}([\d][\d,.]*)",t,re.I) or re.search(r"(\d[\d,]*(?:\.\d+)?)",t)
  if not m or not cur or cur not in rates:return None
  v=float(m.group(1).replace(",","").rstrip("."))
  if v<=0:return None
  sar=v/rates[cur]
  if sar<40 or sar>20000:return None
  return round(sar)
out={};per={}
for c,L in REG.items():
  T={1:[],2:[],3:[]}
  for r in L:
    for h in r["h"]:
      if h.get("p"):
        v=parse(h["p"],c)
        if v:T[h["tier"]].append(v);per[h["n"]+"|"+r["k"]]=v
  out[c]={t:round(statistics.median(v)) for t,v in T.items() if v}
json.dump({"date":date,"src":"https://open.er-api.com","tiers":out,"hotel":per},open(os.path.join(ROOT,"data","prices.json"),"w",encoding="utf-8"),ensure_ascii=False)
print("rates",date,"hotels priced:",len(per))
