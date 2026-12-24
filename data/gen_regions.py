"""يولّد مناطق جديدة لدولة آليًا من Wikivoyage وWikidata وويكيبيديا، بلا مفتاح.
  python -X utf8 data/gen_regions.py find turkey Turkey   يرشّح ويحفظ data/candidates/turkey.json ويطبع جدولًا
  python -X utf8 data/gen_regions.py add turkey [Q1,Q2]   يضيف المرشّحين المختارين إلى data/regions/
  python -X utf8 data/gen_regions.py add turkey          بلا اختيار: يعيد توليد وصف وفنادق ومعالم المناطق المضافة آليًا سابقًا
  python -X utf8 data/gen_regions.py finish turkey        بعد fetch_osm وfetch_wikidata بخيار --missing: المميزات والتصنيفات من المعالم
لا يخترع رأيًا: الوصف من data/region_texts.json أو الجملة الأولى من ويكيبيديا العربية، والمميزات أسماء معالم، والمنطقة تحمل auto=1."""
import json,math,os,re,sys,time,urllib.parse
from wv import get,listings,fl,url_ok,wtier,climate,image,clean
import regions
CD=os.path.join(regions.ROOT,"data","candidates")
BAD=re.compile(r"sacred heart|decalogue|ghetto|polish reformation|boom boom|demofest|our lady queen|klaus kinski|organ museum|jesuits|tekke|teqe|khalwati|daniyar|prophet daniel|doniyor|doniyar|danial|mausoleum of daniel|chor-bakr|chashma|hovendi|hafs kabir|saif ed-din|pahlavon|qaffol|kulol|turki jandi|abdolbobo|xalfa|khoja gaukushan|rukhabad|uc avlija|modar-i-khan|dorus saodat|dorut tilavat|crypt of|shah-i-zinda|kwan im|kapllan|salltëku|iconographic|onufri|wax museum|glbt|lgbt|castro theatre|reliquary|abbot house|^minaret|gate of faith|early christian|ispita|semin[áa]rio|masjid|^candi\b|kovil|đình |miếu|\bđền\b|chùa|-ji$|kasuga taisha|tōshōgū|taiyuin|minamidera|nikkokan|martyr|hermitage|the poten|gibeon|^nakasu$|^oh lala|arjuna|mosqu[ée]e|hassan tower|nevsk|\bdeir\b|mar elias|cross mount|smuggler|sidi ben|(mausoleum|tomb|shrine) of (s[iy]di|sheikh|imam)|religious|church|igles[ií]a|igreja|bas[ií]li|battistero|baptist|certosa|catacomb|pieve|catedral|monesti|mosteiro|clocher|notre.dame|^saint-(?!.*mus)|^s(?:an|ant|anta|anto|[ãa]o) (?!.*mus)|^st\.? [\w']+$|stift\b|necropolis|cap+ella|diocesan|hebrew|couvent|domaine|sackville|\bgay\b|capela|ossuary|trinity column|anna column|irm[ãa] l|holy spirit|bishop|^saint |christ the|genocide|massacre|prison|graveyard|pagoda|\bwat |vihara|stupa|buddh|hindu|\bpura\b|kuil|klenteng|shinto|jinja|marae|crematori|\bdom\b|oratori|camposanto|monreale|jueus|jewish|juden|jud[ií]|sacr[oa]\b|\btempio|burial|\bvin\b|vinho|\bporto? (wine|cellar)|bodega|heuriger|whisk|\bgin\b|\btoros|taurino|bullfight|priory|minster|friary|agios|agia|panagia|parish|cathedral|chapel|basilica|monaster|convent|abbey|synagogue|mosque|\bbar\b|\bpub\b|\bclub\b|wine|brewer|beer|vineyard|casino|nightclub|distiller|temple|shrine|cemiter|cemetery|camii|cath[eé]dral|kathedrale|kirche|m[uü]nster|minster|[eé]glise|chiesa|santuario|madonna|duomo|cattedral|friedhof|\bbier\b|langstrasse|festival|red light|nightlife|beyaz[ıi]t ii|collegiat|cloister|kloster|stiftskirche|kilise|bah[aá]|\bsema\b|dervish|mevl[aâ]n|sufi|\bsaint[- ]\w+ church|baptist",re.I)
NOBED=re.compile(r"hostel|camping|campsite|universit|student|formule 1|jugendherberge|backpack",re.I)
# جمل لا تفيد المسافر: سكان وإدارة ولغة واقتصاد وسياسة وتسمية ودين
DULL=re.compile(r"سكان|نسمة|إحصاء|شخص|وزير|وزراء|رئيس|اللغة|لغة|الناطق|مصرف|صناع|اقتصاد|حرب|معاهد|غزو|بلدية|مساحت|رمز|كاثوليك|بروتستانت|مسيحي|كنيس|أسقف|قديس|يعود اسم|تسمية|سمي|كان اسمها|ولد في|مسقط رأس|حزب|جيش|قتل|زلزال|خمر|نبيذ|كازينو|كيلومتر مربع|كم²|كم مربع")
def km(a,b):
  r=math.radians;return 12742*math.asin(math.sqrt(math.sin(r(b[0]-a[0])/2)**2+math.cos(r(a[0]))*math.cos(r(b[0]))*math.sin(r(b[1]-a[1])/2)**2))
def api(host,**p):
  p.update(format="json",formatversion=2);t=get(f"https://{host}/w/api.php?"+urllib.parse.urlencode(p));time.sleep(.3)
  return json.loads(t) if t else {}
def pages(titles):
  """نص الصفحة وإحداثياتها ورقم Wikidata، 40 صفحة في الطلب"""
  out={};T=list(dict.fromkeys(titles))
  for i in range(0,len(T),40):
    d=api("en.wikivoyage.org",action="query",redirects=1,titles="|".join(T[i:i+40]),prop="revisions|coordinates|pageprops",rvprop="content",rvslots="main",colimit="max").get("query",{})
    for p in d.get("pages",[]):
      if p.get("missing") or "revisions" not in p:continue
      c=(p.get("coordinates") or [{}])[0]
      out[p["title"]]={"txt":p["revisions"][0]["slots"]["main"]["content"],"ll":[c["lat"],c["lon"]] if "lat" in c else None,"q":(p.get("pageprops") or {}).get("wikibase_item")}
  return out
def section(t,names):
  m=re.search(r"^==\s*(?:"+names+r")\s*==\s*$(.*?)(?=^==[^=]|\Z)",t,re.M|re.S|re.I);return m.group(1) if m else ""
def links(s):
  return [x.strip() for x in re.findall(r"(?:name\s*=\s*|region\d+name\s*=\s*|^\*+\s*'*)'*\[\[([^\]|#:]+)",s,re.M)]
def entities(Q):
  out={}
  for i in range(0,len(Q),50):
    out.update(api("www.wikidata.org",action="wbgetentities",ids="|".join(Q[i:i+50]),props="labels|sitelinks|descriptions|claims",languages="ar|en").get("entities",{}))
  return out
def intro(title):
  d=api("ar.wikipedia.org",action="query",redirects=1,titles=title,prop="extracts",exintro=1,explaintext=1).get("query",{}).get("pages",[{}])[0].get("extract","")
  while True:  # أقواس متداخلة
    n=re.sub(r"\s*[\(\[][^()\[\]]*[\)\]]","",d)
    if n==d:break
    d=n
  d=re.sub(r"[\u064B-\u0652\u0670]","",d);d=re.sub(r"\s+"," ",d).replace(" ،","،").replace(" .",".").strip()
  s=re.split(r"(?<=[.؟!])\s+(?=[^\d\s])",d)[0]  # الجملة الأولى كاملة أو لا شيء: قص الأجزاء يكسر المعنى
  return s if 25<len(s)<=300 and not DULL.search(s) else ""
def find(slug,titles,cq=None):
  """عناوين يفصلها |، وcq رقم الدولة إذا كانت العناوين أقاليم (إنجلترا|اسكتلندا)"""
  C=dict(regions.index())[slug];have=regions.load()[C]
  osm=json.load(open(os.path.join(regions.ROOT,"data","osm.json"),encoding="utf-8"))
  HL=[(r["k"],osm[r["k"]]["c"]) for r in have if r["k"] in osm]
  RP=pages(titles.split("|"));S="Cities|Other destinations|Towns|Cities and towns"
  sec=lambda n:[x for p in RP.values() for x in links(section(p["txt"],n))]
  top=sec("Cities")+sec("Other destinations")
  L1=pages(sec("Regions"))
  more=[x for p in L1.values() for s in S.split("|") for x in links(section(p["txt"],s))]
  P=pages(top+more);P={k:v for k,v in P.items() if v["q"] and k not in L1}
  E=entities([v["q"] for v in P.values()]);cq=cq or next(iter(RP.values()))["q"];rows=[];why={}
  topset=set(top)
  for t,p in P.items():
    e=E.get(p["q"]) or {};cl=e.get("claims") or {}
    ctry=[c["mainsnak"].get("datavalue",{}).get("value",{}).get("id") for c in cl.get("P17",[])]
    ar=(e.get("labels",{}).get("ar") or {}).get("value","");sl=e.get("sitelinks") or {}
    ll=p["ll"]
    if not ll and cl.get("P625"):
      v=cl["P625"][0]["mainsnak"].get("datavalue",{}).get("value");ll=[v["latitude"],v["longitude"]] if v else None
    L=listings(p["txt"]);see=[x for x in L if x["sec"].lower() in("see","do") and x["name"] and not BAD.search(x["name"]+" "+x["sub"])]
    sl_n=len([k for k in sl if k.endswith("wiki")]);bed=[x for x in L if x["sec"].lower()=="sleep" and x["name"]]
    def no(r):why[t]=r
    if cq not in ctry:no("دولة أخرى");continue
    if not ar or "arwiki" not in sl:no("بلا مقالة عربية");continue
    if not ll:no("بلا إحداثيات");continue
    if re.search(r"\{\{\s*(outline|usable|guide|star)(city|park|region|airport)",p["txt"],re.I) is None and not see:no("صفحة فارغة");continue
    if len(see)<3 and len(bed)<5 and t not in topset:no("محتوى قليل");continue
    near=min(((round(km(ll,x)),k) for k,x in HL),default=(999,""))
    if near[0]<20:no(f"قريبة من {near[1]} ({near[0]} كم)");continue
    lvl=re.search(r"\{\{\s*(outline|usable|guide|star)",p["txt"],re.I);lvl=lvl.group(1).lower() if lvl else "outline"
    score=round(min(sl_n,120)/12+min(len(see),25)/2.5+min(len(bed),10)/3+{"outline":0,"usable":3,"guide":6,"star":8}[lvl]+(5 if t in topset else 0),1)
    rows.append({"q":p["q"],"wv":t,"ar":ar,"arw":sl["arwiki"]["title"],"enw":(sl.get("enwiki") or {}).get("title",""),"ll":[round(ll[0],4),round(ll[1],4)],"see":len(see),"bed":len(bed),"lang":sl_n,"lvl":lvl,"near":near,"score":score})
  rows.sort(key=lambda r:-r["score"]);keep=[]
  for r in rows:  # لا نأخذ وجهتين متلاصقتين: الأعلى درجة يبقى
    d=min(((round(km(r["ll"],x["ll"])),x["ar"]) for x in keep),default=(999,""))
    if d[0]<12:why[r["wv"]]=f"قريبة من {d[1]} ({d[0]} كم)"
    else:keep.append(r)
  os.makedirs(CD,exist_ok=True);json.dump(keep,open(os.path.join(CD,slug+".json"),"w",encoding="utf-8",newline="\n"),ensure_ascii=False,indent=1)
  print(C,"صفحات",len(P),"مرشّحون",len(keep))
  for r in keep[:30]:print(r["score"],r["q"],r["ar"],"|",r["wv"],"| معالم",r["see"],"سكن",r["bed"],"لغات",r["lang"],r["lvl"],"| أقرب",r["near"])
  from collections import Counter;print(Counter(re.sub(r" (من )?.*","",v) if v.startswith("قريبة") else v for v in why.values()))
# كلمات وصف Wikidata الإنجليزي ← تصنيف. الترتيب يحدد الأولوية
TAG=[("طبيعة",r"mountain|peak|volcano|waterfall|falls|canyon|gorge|valley|cave|forest|national park|nature|reserve|glacier|hot spring|thermal|travertine|\blake\b|river|hill|pass\b"),
 ("بحر",r"beach|\bbay\b|island|coast|marina|harbou?r|lagoon|\bsea\b|peninsula"),
 ("تاريخ",r"castle|palace|fort|citadel|ancient|archaeolog|ruin|historic|tomb|mausoleum|monument|bridge|gate|tower|heritage|old town|roman|ottoman|clock"),
 ("متاحف",r"museum|gallery"),("تسوق",r"market|bazaar|shopping|souk|arcade"),("ترفيه وحدائق",r"\bpark\b|garden|zoo|aquarium|amusement|theme park|cable car|funicular|promenade|square|theatre|opera")]
def tag(d):return next((n for n,rx in TAG if re.search(rx,d,re.I)),None)
with open(os.path.join(regions.ROOT,"data","region_texts.json"),encoding="utf-8") as f:TX=json.load(f)  # {المفتاح:{n الاسم الدارج، v وصف قصير، f مميزات}} له الأولوية على ويكيبيديا
def content(c,txt,k):
  """الوصف والفنادق والمعالم من مرشّح ونص صفحته"""
  X=listings(txt);co=lambda l:[fl(l["lat"]),fl(l["long"])] if fl(l["lat"]) is not None and fl(l["long"]) is not None else None
  ok=lambda l:co(l) and km(c["ll"],co(l))<40
  sl=[l for l in X if l["sec"].lower()=="sleep" and l["name"] and not NOBED.search(l["name"]+" "+l["sub"]+" "+l["content"][:80]) and (ok(l) or not co(l))];H=[]
  for n in(1,2,3):H+=[{"n":l["name"],"tier":n,"p":l["price"][:60],"u":url_ok(l["url"]),"su":"","ll":co(l)} for l in sorted([l for l in sl if wtier(l)==n],key=lambda l:not co(l))[:3]]
  S=[{"n":l["name"],"ll":co(l)} for l in X if l["sec"].lower() in("see","do") and l["name"] and ok(l) and not BAD.search(l["name"]+" "+l["sub"])][:6]
  tx=TX.get(k,{});return {"n":tx.get("n",c["ar"]),"v":tx.get("v") or intro(c["arw"]),"h":H,"s":S,"tx":1 if tx.get("v") else 0}
def add(slug,only=None):
  C=dict(regions.index())[slug];L=regions.load()[C];have={r["k"]:r for r in L}
  cand=[c for c in json.load(open(os.path.join(CD,slug+".json"),encoding="utf-8")) if not only or c["q"] in only];P=pages([c["wv"] for c in cand])
  for c in cand:
    k=c.get("k") or slug.replace("-","")+"_"+re.sub(r"[^a-z]","",__import__("unicodedata").normalize("NFD",c["wv"]).lower())
    if k in have and not(have[k].get("auto") and only is None):print("موجودة",k);continue
    if only is None and k not in have:continue  # بلا اختيار: تحديث المضاف آليًا فقط
    if c["wv"] not in P:print("تخطّي (بلا صفحة)",k);continue
    txt=P[c["wv"]]["txt"]
    if sum(l["sec"].lower()=="sleep" for l in listings(txt))<3 or not any(l["sec"].lower() in("see","do") for l in listings(txt)):  # المدن الكبيرة والجزر: الفنادق والمعالم في صفحات الأحياء والبلدات
      sub=[c["wv"]+"/"+m for m in dict.fromkeys(re.findall(r"\[\["+re.escape(c["wv"])+r"/([^\]|#]+)",txt))] or links(section(txt,"Cities|Towns|Cities and towns|Towns and villages"))
      txt+="\n".join([""]+[p["txt"] for p in pages(sub[:12]).values()])
    x=content(c,txt,k)
    if not x["v"]:print("تخطّي (بلا وصف مناسب)",k);continue
    if k in have:have[k].update(x);print("حُدّثت",k,"|",x["v"]);continue
    r={"k":k,"n":x["n"],"tx":x["tx"],"city":None,"ll":c["ll"],"f":[],"v":x["v"],"pro":[],"con":[],"src":[],"h":x["h"],"s":x["s"],"wv":["https://en.wikivoyage.org/wiki/"+c["wv"].replace(" ","_")],"auto":1,"q":c["q"],"arw":c["arw"]}
    cl=climate(c["enw"]) if c["enw"] else None
    if cl:r.update(cl)
    im=image(c["enw"]) if c["enw"] else None
    if im:r["img"]=im
    L.append(r);regions.save({C:L});print(k,c["ar"],"فنادق",len(x["h"]),"معالم",len(x["s"]),"مناخ","ويكي" if cl else "ناقص","صورة",bool(im),flush=True)
  for r in L:  # صورة بديلة من عنوان مقالة محدد
    if r.get("auto") and TX.get(r["k"],{}).get("img") not in(None,r.get("imgt")):
      im=image(TX[r["k"]]["img"]);print("صورة",r["k"],bool(im))
      if im:r["img"]=im;r["imgt"]=TX[r["k"]]["img"]
  regions.save({C:L})
def finish(slug):
  C=dict(regions.index())[slug];L=regions.load()[C];W=json.load(open(os.path.join(regions.ROOT,"data","wikidata.json"),encoding="utf-8"))
  for r in L:
    if not r.get("auto"):continue
    G={}
    for x in W.get(r["k"],[]):
      if not x["ar"] or BAD.search(x["d"]+" "+x["en"]) or "earthquake" in x["d"] or not (n:=tag(x["d"])):continue
      G.setdefault(n,[]).append(x["ar"])
    order=[n for n,_ in TAG if n in G];r["f"]=TX.get(r["k"],{}).get("f") or [f"{n}: "+"، ".join(G[n][:3]) for n in order][:4];
    for x in r["s"]:
      if (n:=tag(x["n"])) and n not in order:order.append(n)
    r["tg"]=[n for n,_ in TAG if n in order]
    print(r["k"],r["f"])
  regions.save({C:L})
if __name__=="__main__":
  cmd=sys.argv[1]
  if cmd=="find":find(*sys.argv[2:5])
  elif cmd=="add":add(sys.argv[2],sys.argv[3].split(",") if len(sys.argv)>3 else None)
  elif cmd=="finish":finish(sys.argv[2])
