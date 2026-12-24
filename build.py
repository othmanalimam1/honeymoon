import os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
# يبني index.html من core.html (المنطق) + الفهرس الخفيف country_data.html + طبقات الواجهة. بيانات كل دولة في d/ (data/make_country_data.py)
rd=lambda f:open(f,encoding="utf-8").read()
s=rd("core.html");assert s.count("<!--DATA-->")==1
s=s.replace("<!--DATA-->",rd("country_data.html"),1)
add="".join(rd(f) for f in ["ui_addon.html","gestures_addon.html","country_addon.html","date_addon.html","plan_addon.html","share_addon.html","flights_addon.html","load_addon.html","extra_addon.html","map_addon.html","days_addon.html","icons_addon.html","polish_addon.html","prints_addon.html","simple_addon.html"])
open("index.html","w",encoding="utf-8").write(s.replace("</body>",add+"\n</body>",1))
print("index.html built")
