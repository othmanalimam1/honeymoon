"""يولّد من data/: ملفًا لكل دولة d/<slug>.json (المناطق والحلال والمعالم وأسعار الفنادق والمطارات)،
وملف أسعار تذاكرها d/<slug>.fl.json، وفهرسًا خفيفًا في country_data.html يدخل في index.html.
DV = {الدولة:[slug, بصمة ملف الدولة, بصمة ملف التذاكر]}؛ البصمة في الرابط ?v= فلا يُستعمل ملف مخزّن قديم بعد التحديث."""
import json,os,hashlib,glob
import regions
ROOT=regions.ROOT
def rd(n):
  p=os.path.join(ROOT,"data",n)
  if not os.path.exists(p):return {}
  with open(p,encoding="utf-8") as f:return json.load(f)
dump=lambda o:json.dumps(o,ensure_ascii=False,separators=(",",":"))
REG=regions.load();SLUG={c:s for s,c in regions.index()}
O=rd("osm.json");P=rd("prices.json");A=rd("airports.json");F=rd("flights.json");CL=rd("climate.json")
import re
AUTO={r["k"] for L in REG.values() for r in L if r.get("auto")}  # المناطق الآلية: بلا دور عبادة ولا أحداث
HIDE=re.compile(r"altarpiece|high judicial|sonderaktion|survivors park|wielbark|duchy of silesia|pomerelia|gold reef city|tekke|teqe|khalwati|daniyar|prophet daniel|doniyor|doniyar|danial|mausoleum of daniel|chor-bakr|chashma|hovendi|hafs kabir|saif ed-din|pahlavon|qaffol|kulol|turki jandi|abdolbobo|xalfa|khoja gaukushan|rukhabad|uc avlija|modar-i-khan|dorus saodat|dorut tilavat|crypt of|shah-i-zinda|kwan im|kapllan|salltëku|iconographic|onufri|dervish|grand prix|tank man|tiananmen square protests|zhongnanhai|love land|hong kong(?! disney)|maca[uo]|sai van bridge|comintern|red army|mosque|mar elias|mausoleums of aghbil|slaughterhouse|trinity column|holy land|terreiro|disaster|collapse of|holocaust|victims of communism|hurricane center|republic of hawaii|d[óo]m square|wet .n wild|honeymoon bridge|miếu|martyr|capsiz|air ?crash|aviation accident|friendly fire|fall of saigon|plane crash|shipwreck|religious complex|cheikh al|sufi|zawiya|(mausoleum|tomb|shrine) of (s[iy]di|sheikh|imam)|church|cathedral|monaster|temple|shrine|synagogue|bah[aá]|earthquake|reformation|mahalle|administrative|neighbou?rhood|directorate|archive|former municipality|quarter (of|in)|village|settlement|iron-steel|observatory|certosa|notre-dame|diocesan|venus|\bvins?\b|wine|\(DO\)|statue|genocide|necropolis|hebrew|jewish|abbey|convent|priory|bullring|toros|cemetery|crematori|memorial to|masonic|\bgay\b|^sanctuary|christ the|sacred|f[üu]hrer|igreja|bishop|ossuary|pagoda|buddh|hindu|brewery|beer|whisky|distiller|casino|nightclub|prison|massacre|chapel|basilica|greece|greek",re.I)
# لا مساجد ضمن المعالم في أي منطقة (ساحة جامع الفنا ليست مسجدًا)
MOSQ=re.compile(r"mosque|masjid|minaret|mezquita|hagia sophia|آيا صوفيا|\bcamii?\b|مسجد|جامع(?!ة| الفنا)|مئذنة",re.I)
WOR=set(rd("hide_worship.json")["n"])  # دور عبادة بأسمائها، تُخفى من معالم كل الدول
for L in REG.values():
  for r in L:
    if r.get("s"):r["s"]=[x for x in r["s"] if not MOSQ.search(x["n"]) and x["n"].strip() not in WOR]
W={k:[{kk:x[kk] for kk in("id","ar","en","ll","img","arw") if x.get(kk) and not(kk=="ar" and re.search("[a-z]",x[kk]) and re.search("[ء-ي]",x[kk]))} for x in v if (x.get("en") or "").strip() not in WOR and not MOSQ.search(" ".join(x.get(q) or "" for q in("ar","en","d"))) and not(k in AUTO and HIDE.search(x.get("d","")+" "+x.get("en","")))] for k,v in rd("wikidata.json").items() if k!="_date"}
# صور بديلة لمعالم صورتها في ويكيبيديا خريطة وليست صورة (تبقى بعد كل تحديث أسبوعي)
ARFIX={"Q3861073":"جبل تيانمن"}  # تسمية عربية خاطئة في ويكي بيانات
IMGFIX={"Q129296":"https://thumb.wikimedia.org/wikipedia/commons/thumb/8/82/Oia%2C_Santorini_HDR_sunset.jpg/500px-Oia%2C_Santorini_HDR_sunset.jpg?utm_source=commons.wikimedia.org&utm_campaign=imageinfo&utm_content=thumbnail"}
# معالم تُخفى كلها (أماكن عبادة بأسماء عامة)، ومعالم تبقى بلا صورتها لأن الصورة مسجد أو كنيسة أو كنيس
WHIDE={"Q79961","Q1472544","Q834479","Q102401443","Q15544113"}
NOIMG={"Q28220963","Q5500625","Q6740809","Q2716513","Q248667","Q51108","Q1988240","Q2993461","Q29660","Q3853332","Q16932670","Q5574219","Q2880208"}
for k in W:W[k]=[x for x in W[k] if x.get("id") not in WHIDE]
for v in W.values():
  for x in v:
    if x.get("id") in NOIMG or MOSQ.search(x.get("img","").replace("_"," ")):x.pop("img",None)
    if x.get("id") in ARFIX:x["ar"]=ARFIX[x["id"]]
    if x.get("id") in IMGFIX:x["img"]=IMGFIX[x["id"]]
def climate(r):
  """يكمل الناقص فقط من Open-Meteo: المناخ كاملًا لمنطقة بلا جدول، أو أيام المطر وحدها"""
  c=CL.get(r["k"])
  if not c or r.get("city"):return
  if not r.get("t"):r.update(t=c["t"],r=c["r"],st=c["st"],u=c["u"])
  elif not r.get("r"):r["r"]=c["r"];r["rs"]=c["st"]
OUT=os.path.join(ROOT,"d");os.makedirs(OUT,exist_ok=True);keep=set()
def out(name,o):
  t=dump(o);keep.add(name)
  with open(os.path.join(OUT,name),"w",encoding="utf-8",newline="\n") as f:f.write(t)
  return hashlib.sha256(t.encode()).hexdigest()[:10]
LIGHT={};DV={};CAP=rd("capitals.json")
def extra(c,L):
  """بحث يدوي لكل دولة (data/extra/<slug>.json): الفعاليات تُضاف لمناطقها، والآراء للمناطق التي بلا آراء، والباقي يُعرض في صفحة الدولة"""
  p=os.path.join(ROOT,"data","extra",SLUG[c]+".json")
  if not os.path.exists(p):return None
  with open(p,encoding="utf-8") as f:x=json.load(f)
  by={r["k"]:r for r in L}
  for k in x.pop("nv",[]):by[k]["nv"]=1  # وصفها غير موثق بمصدر، فيظهر تنبيه في صفحتها
  for e in x.get("ev",[]):
    r=by.get(e.get("k"))
    if r is not None:r["ev"]=[v for v in r.get("ev") or [] if v[1]!=e["n"]]+[[e["m"],e["n"],e["d"],e["src"][0]]]
  for q in x.get("pl",[]):  # أماكن لها موقع تدخل معالم المنطقة، فتظهر في الخريطة ويستخدمها المخطط
    r=by.get(q.get("k"))
    if r is not None and q.get("ll") and q.get("c") and all(v["n"]!=q["n"] for v in r["s"]):r["s"].append({"n":q["n"],"ll":q["ll"]})
  for k,o in x.pop("op",{}).items():
    if k in by and not by[k].get("pro"):by[k].update(pro=o["pro"],con=o["con"],src=o["src"])
  return x
DY=rd("days.json")  # أيام جاهزة لكل منطقة (تُعرض عبر days_addon.html)
for k,v in DY.items():
  if k[0]=="_":continue
  assert any(r["k"]==k for L in REG.values() for r in L),"منطقة غير معروفة في days.json: "+k
  for d in v:assert d["st"] and d["src"] and d["c"] in "clnmb" and all(s.get("h") and s.get("t") for s in d["st"]),"يوم ناقص في "+k+": "+d["t"]
CT=rd("categories.json")  # تصنيفات المناطق: حرف لكل تصنيف، والأهم أولًا (الأسماء في CATN داخل ui_addon.html)
for c,L in REG.items():
  X=extra(c,L)
  for r in L:
    climate(r)
    if DY.get(r["k"]):r["dy"]=DY[r["k"]]
    if CT.get(r["k"]):r["ct"]=CT[r["k"]]
    else:print("بلا تصنيف",r["k"])
  skip=[r["k"] for r in L if not r.get("t") and not r.get("city")]  # بلا مناخ: لا تُعرض حتى يكتمل
  if skip:print("بلا مناخ، لم تُنشر:",*skip)
  L=[r for r in L if r["k"] not in skip];s=SLUG[c];ks=[r["k"] for r in L]
  pick=lambda S:{k:S[k] for k in ks if k in S}
  hot={h["n"]+"|"+r["k"]:P["hotel"][h["n"]+"|"+r["k"]] for r in L for h in r["h"] if h["n"]+"|"+r["k"] in P.get("hotel",{})}
  air=pick(A);dst={a[0] for v in air.values() for a in v}
  DV[c]=[s,out(s+".json",{"r":L,"o":pick(O),"od":O.get("_date",""),"w":pick(W),"p":hot,"a":air,"m":{"c":CAP[s][:3],**rd(f"maps/{s}.json")},**({"x":X} if X else {})}),
         out(s+".fl.json",{"date":F.get("_date",""),"f":{k:v for k,v in F.items() if k[0]!="_" and k.split("-")[1] in dst}})]
  # الفهرس: ما تحتاجه الرئيسية والمفضلة قبل فتح الدولة (من الفعاليات: الشهر فقط)
  LIGHT[c]=[{k:v for k,v in(("k",r["k"]),("n",r["n"]),("city",r.get("city")),("ct",r.get("ct")),("img",r["img"][:1] if r.get("img") else None),("ev",[[e[0]] for e in r.get("ev",[])])) if v} for r in L]
for p in glob.glob(os.path.join(OUT,"*.json")):
  if os.path.basename(p) not in keep:os.remove(p)
with open(os.path.join(ROOT,"country_data.html"),"w",encoding="utf-8",newline="\n") as f:
  f.write("<script>const REG="+dump(LIGHT)+";const DV="+dump(DV)+";const PR="+dump({"date":P["date"],"src":P["src"],"hotel":{}})+";const RES={},OSM={},WD={},AIR={},FLP={};</script>\n")
print("ok",len(DV),"countries",sum(map(len,LIGHT.values())),"regions")
