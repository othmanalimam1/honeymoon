import os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
# يبني index.html من core.html (البيانات والمنطق) + طبقات الواجهة
s=open("core.html",encoding="utf-8").read()
add="".join(open(f,encoding="utf-8").read() for f in ["ui_addon.html","gestures_addon.html","country_data.html","country_addon.html","date_addon.html","plan_addon.html","share_addon.html","flights_addon.html","icons_addon.html","polish_addon.html"])
open("index.html","w",encoding="utf-8").write(s.replace("</body>",add+"\n</body>",1))
print("index.html built")
