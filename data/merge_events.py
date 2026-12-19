"""يدمج فعاليات البحث (data/events_research.json) في core.html: للمدن في D وللمناطق في REG.
الاستخدام: python -X utf8 data/merge_events.py"""
import json,re,sys
S=open("core.html",encoding="utf-8").read()
E=json.load(open("data/events_research.json",encoding="utf-8"))
# الفعاليات الهجرية: نضعها في شهر موعدها القادم (تقريبي) ونوضح أنه يتغير
HIJ=[("رمضان",2,"رمضان 1448 ≈ فبراير–مارس 2027"),("الفطر",3,"عيد الفطر 1448 ≈ 9–10 مارس 2027"),
     ("الأضحى",5,"عيد الأضحى 1448 ≈ 16 مايو 2027"),("عيد",3,"عيد الفطر 1448 ≈ 9–10 مارس 2027"),("الولفة",2,"موسم الولفة ≈ فبراير–مارس 2027"),("المولد",8,"المولد 1449 ≈ منتصف أغسطس 2027"),("مولد",8,"المولد 1449 ≈ منتصف أغسطس 2027")]
def fix(e):
  m,n,d,u=e[0],e[1],e[2],(e[3] if len(e)>3 else "")
  if not u:return None
  if not m:
    for kw,mm,note in HIJ:
      if kw in n+d:return [mm,n,d if "يتغير" in d else (d+" — "+note+" (تقريبي، يتغير مع التقويم الهجري)")[:200],u]
    return None
  return [int(m),n,d,u]
i=S.find("const REG=")+10;R,j=json.JSONDecoder().raw_decode(S[i:])
ni=S.find("const NEW=")+10;NEW,nj=json.JSONDecoder().raw_decode(S[ni:])
cities=set(re.findall(r'\{n:"([^"]+)",c:"',S));newc={d["n"]:d for d in NEW}
regk={r["k"]:r for L in R.values() for r in L}
first_city={}
for n,c in re.findall(r'\{n:"([^"]+)",c:"([^"]+)"',S)+[(d["n"],d["c"]) for d in NEW]:first_city.setdefault(c,n)
city_add={};miss=[];cnt=0
for k,evs in E.items():
  if k.startswith("_"):continue
  evs=[x for x in map(fix,evs) if x]
  if k.startswith("@"):
    c=k[1:];k=first_city.get(c)
    if not k:miss.append(c);continue
  if k in regk:
    r=regk[k];old={x[1] for x in r.get("ev",[])}
    r.setdefault("ev",[]).extend(x for x in evs if x[1] not in old);cnt+=len(evs)
  elif k in newc:
    d=newc[k];old={x[1] for x in d["ev"]};d["ev"].extend(x for x in evs if x[1] not in old);cnt+=len(evs)
  elif k in cities:city_add.setdefault(k,[]).extend(evs);cnt+=len(evs)
  else:miss.append(k)
S=S[:ni]+"[\n"+",\n".join(json.dumps(d,ensure_ascii=False) for d in NEW)+"\n]"+S[ni+nj:]
i=S.find("const REG=")+10;j=json.JSONDecoder().raw_decode(S[i:])[1]
S=S[:i]+json.dumps(R,ensure_ascii=False)+S[i+j:]
js=lambda s:json.dumps(s,ensure_ascii=False)
for n,evs in city_add.items():
  a=S.find('{n:"%s",c:"'%n);b=S.find("ev:[",a)+4
  body=S[b:S.find("act:",b)]
  new=[x for x in evs if js(x[1]) not in body]
  if not new:continue
  ins="".join("[%d,%s,%s,%s],"%(x[0],js(x[1]),js(x[2]),js(x[3])) for x in new)
  S=S[:b]+ins+S[b:]
open("core.html","w",encoding="utf-8").write(S)
print("events merged:",cnt,"| cities:",len(city_add),"| missing keys:",miss)
