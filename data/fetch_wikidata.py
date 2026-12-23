# أشهر المعالم حول كل منطقة من ويكيبيديا وWikidata (مفتوح، بلا مفتاح)
# 1) مقالات ويكيبيديا الإنجليزية ذات الإحداثيات في دائرة 10 كم حول مركز المنطقة
# 2) Wikidata: الاسم العربي، الوصف، وعدد لغات ويكيبيديا (مقياس الشهرة)، ورابط ويكيبيديا العربية
# 3) نُبقي المعالم السياحية (متاحف، قلاع، شواطئ، حدائق، جبال...) ونستبعد المساجد والمدن والمحطات والمدارس والكنائس...
# يكتب data/wikidata.json — التشغيل من جذر المستودع: python data/fetch_wikidata.py [--missing] [--only=k1,k2]
try:
  import truststore;truststore.inject_into_ssl()
except ImportError:pass
import json,os,sys,time,urllib.request,urllib.parse,re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA={"User-Agent":"rahhal-honeymoon-app/1.0 (https://github.com/othmanalimam1/honeymoon)"}
OUT=os.path.join(ROOT,"data","wikidata.json")
import regions;REG=regions.load()
OSM=json.load(open(os.path.join(ROOT,"data","osm.json"),encoding="utf-8"))
old=json.load(open(OUT,encoding="utf-8")) if os.path.exists(OUT) else {}
ONLY_MISSING="--missing" in sys.argv
import zlib;PART="--part" in sys.argv;WEEK=int(time.time()//604800)  # --part: ربع المناطق كل أسبوع حتى لا يتجاوز وقت التشغيل
ONLY=[a.split("=",1)[1].split(",") for a in sys.argv if a.startswith("--only=")];ONLY=ONLY[0] if ONLY else None
KEEP=re.compile(r"\b(?:museum|castle|palace|fort|citadel|park|garden|beach|bay|lagoon|waterfall|falls|mountain|peak|hill|volcano|crater|island|atoll|reef|lake|river|gorge|canyon|valley|cave|desert|dune|national|reserve|sanctuary|nature|zoo|aquarium|tower|bridge|square|plaza|market|bazaar|souk|mosque|mausoleum|tomb|monument|memorial|landmark|archaeolog|ancient|ruin|historic|heritage|old town|quarter|promenade|corniche|pier|harbou?r|marina|lighthouse|spring|spa|thermal|bath|hammam|gallery|theatre|opera|observatory|amusement|cable car|viewpoint|temple|shrine|pagoda|statue|fountain|gate|waterfront)",re.I)
DROP=re.compile(r"mosque|hagia sophia|masjid|minaret|\bcamii?\b|church|cathedral|chapel|basilica|synagogue|abbey|monastery|convent|parish|diocese|station|airport|school|university|college|hospital|company|stadium|arena|hotel|cemetery|embassy|consulate|ministry|municipality|commune|village|district|neighbou?rhood|suburb|borough|\bward\b|human settlement|town in|city in|capital of|province|county|constituency|electoral|street in|road in|highway|motorway|railway|metro|tram|football|club|team|album|film|novel|politician|footballer|\bship\b|battle|company|brand|restaurant|shopping (centre|center|mall)|office|bank|prison|military|barracks|factory|power station|\bdam\b|skyscraper|apartment|residential|flight|attack|bombing|olymp|games|siege|kingdom|empire|dynasty|caliphate|riot|massacre|war\b|confederation|federation|organi[sz]ation|corporation|conglomerate|institute|academy|library|parliament|assembly|legislat|agency|authority|statistic|exchange|association|union|championship|tournament|season|journal|newspaper|television|radio|software|game\b|ancient city|historical (state|region|country)|polity|sculpture|painting|artwork|tablet|palette|stele|manuscript|governing|\bstate\b(?! park)|ancient [a-z ]*city|tower block|baseball|ballpark|venue|seaport|thoroughfare",re.I)
def api(host,params):
  params.update({"format":"json"})
  u=f"https://{host}/w/api.php?"+urllib.parse.urlencode(params)
  for t in range(4):
    try:return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
    except Exception as e:print("  retry",t+1,str(e)[:60],flush=True);time.sleep(5*(t+1))
  return None
def center(r):
  o=OSM.get(r["k"]) or {}
  return o.get("c") or r.get("ll")
def landmarks(ll):
  g=api("en.wikipedia.org",{"action":"query","list":"geosearch","gscoord":f"{ll[0]}|{ll[1]}","gsradius":10000,"gslimit":500})
  if g is None:return None
  pages=g["query"]["geosearch"]
  if not pages:return []
  title_ll={p["title"]:[round(p["lat"],5),round(p["lon"],5)] for p in pages}
  info={}
  for j in range(0,len(pages),50):
    d=api("en.wikipedia.org",{"action":"query","pageids":"|".join(str(p["pageid"]) for p in pages[j:j+50]),"prop":"pageprops|pageimages","ppprop":"wikibase_item","piprop":"thumbnail","pithumbsize":480,"pilicense":"free"})
    if not d:continue
    for p in d["query"]["pages"].values():
      q=(p.get("pageprops") or {}).get("wikibase_item")
      if q:info[q]={"en":p["title"],"img":(p.get("thumbnail") or {}).get("source","")}
  ids=list(info);res=[]
  for j in range(0,len(ids),50):
    d=api("www.wikidata.org",{"action":"wbgetentities","ids":"|".join(ids[j:j+50]),"props":"sitelinks|labels|descriptions","languages":"ar|en"})
    if not d:continue
    for q,e in d.get("entities",{}).items():
      desc=((e.get("descriptions") or {}).get("en") or {}).get("value","")
      en=info[q]["en"]
      if not desc or DROP.search(desc) or DROP.search(en) or not KEEP.search(desc):continue
      sl=e.get("sitelinks") or {}
      res.append({"id":q,"ar":((e.get("labels") or {}).get("ar") or {}).get("value",""),"en":en,"d":desc[:80],
        "ll":title_ll.get(en),"w":len([k for k in sl if k.endswith("wiki") and k not in("commonswiki","specieswiki","metawiki")]),
        "img":info[q]["img"],"arw":(sl.get("arwiki") or {}).get("title","")})
  res=[x for x in res if x["ll"] and x["w"]>=3]
  return sorted(res,key=lambda x:-x["w"])[:12]
out=dict(old);n=0
for c,L in REG.items():
  for r in L:
    k=r["k"]
    if ONLY_MISSING and k in old:continue
    if PART and k in old and zlib.crc32(k.encode())%4!=WEEK%4:continue
    if ONLY and k not in ONLY:continue
    ll=center(r)
    if not ll:print("no center",k);continue
    top=landmarks(ll)
    if top is None:print("FAIL keep old",k,flush=True);continue
    was={x["id"] for x in old.get(k,[])}  # المعابد: لا نضيف جديدًا مكان ما استُبعد
    top=[x for x in top if x["id"] in was or not re.search(r"temple|shrine",x["d"]+x["en"],re.I)]
    out[k]=top;n+=1
    print(f"{c} | {k}: {len(top)} — "+"، ".join((x['ar'] or x['en']) for x in top[:5]),flush=True)
    if n%10==0:json.dump(out,open(OUT,"w",encoding="utf-8"),ensure_ascii=False)
out["_date"]=time.strftime("%Y-%m-%d")
json.dump(out,open(OUT,"w",encoding="utf-8"),ensure_ascii=False)
print("done",n,"regions")
