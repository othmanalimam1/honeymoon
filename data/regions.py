"""مصدر المناطق: ملف لكل دولة في data/regions/<slug>.json، والترتيب والأسماء في _index.json.
كل السكربتات تقرأ المناطق وتكتبها من هنا. دولة جديدة: أضف [slug, الاسم] إلى _index.json أولًا."""
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR=os.path.join(ROOT,"data","regions")
def index():
  with open(os.path.join(DIR,"_index.json"),encoding="utf-8") as f:return json.load(f)
def load():
  out={}
  for slug,c in index():
    p=os.path.join(DIR,slug+".json")
    if os.path.exists(p):
      with open(p,encoding="utf-8") as f:out[c]=json.load(f)
  return out
def save(REG):
  slugs={c:s for s,c in index()}
  missing=[c for c in REG if c not in slugs]
  if missing:raise SystemExit("أضف الدولة إلى data/regions/_index.json أولًا: "+"، ".join(missing))
  for c,L in REG.items():
    with open(os.path.join(DIR,slugs[c]+".json"),"w",encoding="utf-8",newline="\n") as f:
      json.dump(L,f,ensure_ascii=False,indent=1);f.write("\n")
