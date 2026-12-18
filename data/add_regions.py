# يضيف مناطق جديدة إلى core.html من ملف مواصفات (JSON) كتبناه من نتائج البحث المعمّق
# الاستخدام: python data/add_regions.py data/new_regions.json
# لكل منطقة: الفنادق المذكورة في البحث + فنادق ومعالم ويكي فوياج بإحداثياتها + جدول المناخ من ويكيبيديا + صورة حرة
try:
  import truststore;truststore.inject_into_ssl()
except ImportError:pass
import json,re,sys,os,time,urllib.request,urllib.parse
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA={"User-Agent":"rahhal-honeymoon-app/1.0 (personal project)"}
M="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def get(url):
  for i in range(4):
    try:return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30).read().decode("utf-8")
    except Exception as e:
      if "429" in str(e):time.sleep(10*(i+1));continue
      return ""
  return ""
def raw(title,site):
  time.sleep(1.5);t=get(f"https://{site}/w/index.php?action=raw&title="+urllib.parse.quote(title))
  m=re.match(r"#REDIRECT\s*\[\[([^\]#]+)",t,re.I)
  return raw(m.group(1),site) if m else t
def tpl_end(t,i):
  d=0
  while i<len(t):
    if t.startswith("{{",i):d+=1;i+=2;continue
    if t.startswith("}}",i):
      d-=1;i+=2
      if d==0:return i
      continue
    i+=1
  return i
def fields(s):
  s=s[2:-2];out={};parts=[];d=0;cur=""
  for j,ch in enumerate(s):
    if s.startswith("{{",j) or s.startswith("[[",j):d+=1
    if s.startswith("}}",j) or s.startswith("]]",j):d-=1
    if ch=="|" and d==0:parts.append(cur);cur=""
    else:cur+=ch
  parts.append(cur);out["_type"]=parts[0].strip().lower()
  for p in parts[1:]:
    if "=" in p:k,v=p.split("=",1);out[k.strip().lower()]=v.strip()
  return out
clean=lambda s:re.sub(r"\s+"," ",re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]|\{\{[^}]*\}\}|'''?|<[^>]+>",lambda m:m.group(1) or "",s or "")).strip()
def listings(t):
  res=[];sec="";sub=""
  for m in re.finditer(r"^(==+)\s*([^=]+?)\s*\1\s*$|\{\{\s*(see|do|sleep|listing|eat|buy|drink)\b",t,re.M|re.I):
    if m.group(1):
      if len(m.group(1))==2:sec=m.group(2).strip();sub=""
      else:sub=m.group(2).strip()
      continue
    f=fields(t[m.start():tpl_end(t,m.start())])
    res.append({"sec":sec,"sub":sub,"name":clean(f.get("name")),"lat":f.get("lat"),"long":f.get("long"),"url":f.get("url"),"price":clean(f.get("price")),"content":clean(f.get("content"))[:300]})
  return res
def fl(x):
  try:return round(float(x),5)
  except:return None
def url_ok(u):return u if u and re.match(r"^https?://[^/\s]+\.[^/\s]+",u) and "{" not in u else ""
def wtier(l):
  s=(l["sub"] or "").lower()
  if re.search(r"budget|hostel|camping|guest",s):return 1
  if re.search(r"splurge|luxury|resort",s):return 3
  return 2
def boxes(text):
  out,i=[],0;rx=re.compile(r"\{\{(#invoke:)?weather box",re.I)
  while True:
    m=rx.search(text,i)
    if not m:return out
    e=tpl_end(text,m.start());out.append(text[m.start():e]);i=e
def val(box,key):
  m=re.search(r"\|\s*"+key+r"\s*=\s*([-−\d.]+)",box)
  return round(float(m.group(1).replace("−","-"))+1e-9) if m else None
def climate(title):
  txt=raw(title,"en.wikipedia.org");bs=boxes(txt)
  if not bs:
    for tm in re.findall(r"\{\{([^{}|]*?weatherbox[^{}|]*)",txt,re.I):bs+=boxes(raw("Template:"+tm.strip(),"en.wikipedia.org"))
  for b in bs:
    hi=[val(b,f"{m} high C") for m in M]
    if None in hi:
      f=[val(b,f"{m} high F") for m in M]
      if None not in f:hi=[round((x-32)*5/9) for x in f]
    if None in hi:continue
    rd=[val(b,f"{m} precipitation days") for m in M]
    if None in rd:rd=[val(b,f"{m} rain days") for m in M]
    loc=re.search(r"\|\s*location\s*=\s*([^\n]+)",b);src=re.search(r"\|\s*source(?:\s*1)?\s*=\s*(.+)",b)
    cl=lambda s:re.sub(r"<ref.*?(</ref>|/>)|<ref[^>]*>.*|\{\{[^}]*\}\}|''|\[\[(?:[^|\]]*\|)?([^\]]*)\]\]",lambda m:m.group(2) or "",s).strip()
    return {"t":hi,"r":None if None in rd else rd,"st":(cl(loc.group(1))[:80] if loc else title)+" — "+(cl(src.group(1))[:90] if src else "Wikipedia"),
            "u":"https://en.wikipedia.org/wiki/"+title.replace(" ","_")+"#Climate"}
  return None
def image(title):
  q=urllib.parse.urlencode({"action":"query","format":"json","redirects":1,"prop":"pageimages","piprop":"thumbnail|name","pithumbsize":640,"pilicense":"free","titles":title})
  try:d=json.loads(get("https://en.wikipedia.org/w/api.php?"+q))
  except:return None
  for p in d["query"]["pages"].values():
    if "thumbnail" in p:return[p["thumbnail"]["source"],"https://commons.wikimedia.org/wiki/File:"+urllib.parse.quote(p["pageimage"])]
  return None
spec=json.load(open(sys.argv[1],encoding="utf-8"))
core=os.path.join(ROOT,"core.html");s=open(core,encoding="utf-8").read()
def span(name):
  i=s.find(f"const {name}=")+len(name)+7;obj,end=json.JSONDecoder().raw_decode(s[i:]);return obj,i,i+end
REG,_,_=span("REG");RES,_,_=span("RES")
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
  if res:RES[k]=res[:5]
  print(f"{sp['c']} | {k}: hotels {len(H)} sights {len(see)} climate {'own' if r.get('t') else ('city '+str(r.get('city')))} img {'yes' if img else 'no'}",flush=True)
# إعادة الكتابة
for name,obj in(("REG",REG),("RES",RES)):
  i=s.find(f"const {name}=")+len(name)+7;_,end=json.JSONDecoder().raw_decode(s[i:])
  s=s[:i]+json.dumps(obj,ensure_ascii=False)+s[i+end:]
open(core,"w",encoding="utf-8").write(s);print("core.html updated")
