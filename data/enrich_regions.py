# إثراء مناطق قائمة من نتائج البحث المعمّق (الدفعة الأولى)
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p=os.path.join(ROOT,"core.html");s=open(p,encoding="utf-8").read()
i=s.find("const REG=")+10;REG,end=json.JSONDecoder().raw_decode(s[i:])
def reg(c,k):return next(r for r in REG[c] if r["k"]==k)
def addh(r,L):
  have={h["n"].lower() for h in r["h"]}
  r["h"]=[h for h in L if h["n"].lower() not in have]+r["h"]
  r["h"].sort(key=lambda h:h["tier"])
H=lambda n,t,p,su:{"n":n,"tier":t,"p":p,"u":"","su":su,"ll":None}

# سيشل: المنطقة القائمة تصبح ماهي (براسلين ولاديغ صارتا منطقتين)
r=reg("سيشل","seychelles")
r["n"]="سيشل — ماهي: بو فالون وجنوب الجزيرة"
r["f"]=["فيها المطار الدولي، ومناسبة للراحة بعد الرحلة الطويلة","مركز الحياة الإسلامية في سيشل: مساجد ومطعم حلال معتمد","بو فالون فيها أكثر المطاعم المستقلة عن الفنادق"]
r["v"]="جزيرة أكثر حيوية واكتظاظًا، وقريبة من فيكتوريا والجبال؛ بداية الرحلة أو ختامها. الخطة الشائعة: 4 ليالٍ ماهي ثم 4 براسلين ثم 3 لاديغ."
r["pro"]=["الأقرب إلى الحلال والمساجد","منتجعات فاخرة مدرجة صديقة للحلال","بداية الرحلة أو ختامها"]
r["con"]=["بو فالون مزدحمة","تحتاج سيارة أو تاكسي"]
r["src"]=["https://halalspy.com/halal-food-guide/africa/seychelles/","https://destinationlesstravel.com/where-to-stay-in-seychelles/","https://www.halaltrip.com/other/blog/halal-food-places-in-seychelles/"]
r["bm"]=[4,5,10,11]
r["hl"]="Halal N Tasty (فيكتوريا) هو المطعم الوحيد المعلن أنه حلال معتمد؛ Bravo Restaurant (جزيرة إيدن) لحومه من مصادر حلال؛ Mahek (بو فالون) هندي واسأل عن مصدر اللحم. كمبينسكي وفور سيزنز يجهّزان وجبات حلال عند الطلب قبل أسبوع. المساجد: مسجد النور (رو دو لا بودريير) وتقام فيه الجمعة، ومسجد الشيخ محمد بن خليفة في مون فلوري."
r["tr"]="المطار في ماهي نفسها. إلى براسلين عبّارة ≈ ساعة، وإلى لاديغ ≈ ساعة و15 دقيقة."
addh(r,[H("Kempinski Seychelles Resort",3,"","https://halalbooking.com/en/halal-friendly-holidays-seychelles/l/757"),
        H("Four Seasons Resort Seychelles",3,"","https://halalspy.com/halal-food-guide/africa/seychelles/"),
        H("Constance Ephélia",3,"","https://lesdeuxpiedsdehors.com/en/best-hotels-seychelles/")])

# العلا وأبها: أسعار حديثة
r=reg("السعودية","alula") if any(x["k"]=="alula" for x in REG["السعودية"]) else REG["السعودية"][0]
addh(r,[H("Golden SAYF AlUla",1,"USD 70+","https://thesaudiatlas.com/budget-hotels-in-alula/"),
        H("Queen Hotel AlUla",1,"USD 70+","https://thesaudiatlas.com/budget-hotels-in-alula/"),
        H("Cloud7 Residence AlUla",2,"USD 191+","https://us.trip.com/hotels/star5/city/sa/al-ula.html"),
        H("Banyan Tree AlUla",3,"4,200 ريال+","https://us.trip.com/hotels/star5/city/sa/al-ula.html"),
        H("Our Habitas AlUla",3,"USD 870+ · نوفمبر 2026","https://us.trip.com/hotels/star5/city/sa/al-ula.html")])
r=next(x for x in REG["السعودية"] if "أبها" in x["n"])
addh(r,[H("Abha Garden Millennium",1,"292 ريال لشخصين · نوفمبر 2026","https://rahhal.wego.com/blog/%D9%81%D9%86%D8%A7%D8%AF%D9%82-%D8%A3%D8%A8%D9%87%D8%A7-%D9%84%D8%B9%D8%B7%D9%84%D8%A9-%D9%85%D8%AB%D8%A7%D9%84%D9%8A%D8%A9-%D9%81%D9%8A-%D8%A7%D9%84%D9%85%D9%85%D9%84%D9%83%D8%A9/"),
        H("Golden Tulip Abha",2,"364 ريال (متوسط)","https://rahhal.wego.com/blog/%D9%81%D9%86%D8%A7%D8%AF%D9%82-%D8%A3%D8%A8%D9%87%D8%A7-%D9%84%D8%B9%D8%B7%D9%84%D8%A9-%D9%85%D8%AB%D8%A7%D9%84%D9%8A%D8%A9-%D9%81%D9%8A-%D8%A7%D9%84%D9%85%D9%85%D9%84%D9%83%D8%A9/"),
        H("Midtown Majestic Garden Resort",2,"520 ريال+","https://sa.trip.com/hotels/abha-hotel-detail-129157207/midtown-majestic-garden-resort/")])
s=s[:i]+json.dumps(REG,ensure_ascii=False)+s[i+end:]
open(p,"w",encoding="utf-8").write(s);print("enriched")
