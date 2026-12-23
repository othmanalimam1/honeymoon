"""أدوات مشتركة لقراءة ويكي فوياج وويكيبيديا: القوائم والمناخ والصورة الحرة."""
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
  if title.startswith("File:"):  # ملف محدد من ويكيميديا كومنز
    q=urllib.parse.urlencode({"action":"query","format":"json","prop":"imageinfo","iiprop":"url","iiurlwidth":640,"titles":title})
    try:p=next(iter(json.loads(get("https://commons.wikimedia.org/w/api.php?"+q))["query"]["pages"].values()));return[p["imageinfo"][0]["thumburl"],"https://commons.wikimedia.org/wiki/File:"+urllib.parse.quote(title[5:].replace(" ","_"))]
    except Exception:return None
  q=urllib.parse.urlencode({"action":"query","format":"json","redirects":1,"prop":"pageimages","piprop":"thumbnail|name","pithumbsize":640,"pilicense":"free","titles":title})
  try:d=json.loads(get("https://en.wikipedia.org/w/api.php?"+q))
  except:return None
  for p in d["query"]["pages"].values():
    if "thumbnail" in p:return[p["thumbnail"]["source"],"https://commons.wikimedia.org/wiki/File:"+urllib.parse.quote(p["pageimage"])]
  return None
