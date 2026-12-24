"""أقرب مطار (رمز IATA) لكل منطقة ومدينة، من قائمة OurAirports المفتوحة (ملكية عامة).
الاستخدام: python -X utf8 data/airports.py path/to/airports.csv   كل المناطق
           python -X utf8 data/airports.py --missing             الجديدة فقط، والقائمة تُقرأ من الموقع مباشرة"""
try:
  import truststore;truststore.inject_into_ssl()
except ImportError:pass
import csv,io,json,math,re,sys,urllib.request
MISSING="--missing" in sys.argv
CSV=io.StringIO(urllib.request.urlopen("https://davidmegginson.github.io/ourairports-data/airports.csv",timeout=50).read().decode("utf-8")) if MISSING else open(sys.argv[1],encoding="utf-8")
A=[r for r in csv.DictReader(CSV) if r["iata_code"] and r["scheduled_service"]=="yes" and r["type"] in("large_airport","medium_airport") and r["iso_country"]!="IL"]
for r in A:r["la"],r["lo"]=float(r["latitude_deg"]),float(r["longitude_deg"])
def km(a,b,c,d):
  p=math.pi/180;h=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2;return 6371*2*math.asin(math.sqrt(h))
def near(ll,sa=False):
  d=sorted(((km(ll[0],ll[1],r["la"],r["lo"]),r) for r in A if sa or r["iso_country"]!="SA"),key=lambda x:x[0])
  big=[x for x in d if x[1]["type"]=="large_airport" and x[0]<=300]
  intl=[x for x in d if "nternational" in x[1]["name"] and x[0]<=300]
  pick=big[:2] or intl[:2] or d[:1]
  pick=[x for i,x in enumerate(pick) if i==0 or x[0]<=150]
  return [[r["iata_code"],r["name"],round(k)] for k,r in pick]
S=open("core.html",encoding="utf-8").read()
LL=json.loads(re.search(r"const LL=(\{.*?\});",S,re.S).group(1))
i=S.find("const NEW=")+10;NEW=json.JSONDecoder().raw_decode(S[i:])[0]
for d in NEW:LL.setdefault(d["n"],d.get("ll"))
import regions;R=regions.load()
# إحداثيات تقريبية لمناطق بلا ll، وتصحيحات يدوية لمطارات أنسب للمسافر الدولي
LLX={"cappadocia":[38.64,34.83],"kazbegi":[42.66,44.64],"cameron":[4.47,101.38],"nice":[43.70,7.27],"edinburgh":[55.95,-3.19],"lucerne":[47.05,8.31],
 "florence":[43.77,11.25],"venice":[45.44,12.33],"malaga":[36.72,-4.42],"granada":[37.18,-3.60],"abudhabi":[24.45,54.38],"aqaba":[29.53,35.0],"fes":[34.03,-5.0],
 "krabi":[8.03,98.83],"chiangmai":[18.79,98.98],"osaka":[34.69,135.5],"miami":[25.76,-80.19],"goldcoast":[-28.0,153.43],"salzburg":[47.8,13.04],"porto":[41.15,-8.61],
 "mostar":[43.34,17.81],"hanoi":[21.03,105.85]}
FIX={
 "bosnia_ilidza":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_jahorina":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_bjelasnica":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_travnik":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_fojnica":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_visegrad":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_sutjeska":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_blagaj":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_kravice":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_blidinje":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_neum":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_jajce":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_konjic":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_trebinje":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_bihac":[["SJJ","Sarajevo International Airport",None]],
 "bosnia_tuzla":[["SJJ","Sarajevo International Airport",None],["TZL","Tuzla International Airport",None]],
 "bosnia_banjaluka":[["SJJ","Sarajevo International Airport",None],["BNX","Banja Luka International Airport",None]],
 "poland_wieliczka":[["KRK","Kraków John Paul II International Airport",None]],
 "poland_zakopane":[["KRK","Kraków John Paul II International Airport",None]],
 "poland_bukowina":[["KRK","Kraków John Paul II International Airport",None]],
 "poland_szczawnica":[["KRK","Kraków John Paul II International Airport",None]],
 "poland_krynica":[["KRK","Kraków John Paul II International Airport",None]],
 "poland_ojcow":[["KRK","Kraków John Paul II International Airport",None]],
 "poland_zator":[["KRK","Kraków John Paul II International Airport",None]],
 "poland_krakow":[["KRK","Kraków John Paul II International Airport",None]],
 "poland_katowice":[["KRK","Kraków John Paul II International Airport",None],["KTW","Katowice Wojciech Korfanty International Airport",None]],
 "poland_szczyrk":[["KRK","Kraków John Paul II International Airport",None],["KTW","Katowice Wojciech Korfanty International Airport",None]],
 "poland_wroclaw":[["WRO","Copernicus Wrocław Airport",None],["WAW","Warsaw Chopin Airport",None]],
 "poland_karpacz":[["WRO","Copernicus Wrocław Airport",None],["WAW","Warsaw Chopin Airport",None]],
 "poland_klodzko":[["WRO","Copernicus Wrocław Airport",None],["WAW","Warsaw Chopin Airport",None]],
 "poland_walbrzych":[["WRO","Copernicus Wrocław Airport",None],["WAW","Warsaw Chopin Airport",None]],
 "poland_warsaw":[["WAW","Warsaw Chopin Airport",None]],
 "poland_lodz":[["WAW","Warsaw Chopin Airport",None]],
 "poland_torun":[["WAW","Warsaw Chopin Airport",None]],
 "poland_poznan":[["POZ","Poznań-Ławica Airport",None],["WAW","Warsaw Chopin Airport",None]],
 "poland_gdansk":[["GDN","Gdańsk Lech Wałęsa Airport",None]],
 "poland_sopot":[["GDN","Gdańsk Lech Wałęsa Airport",None]],
 "poland_hel":[["GDN","Gdańsk Lech Wałęsa Airport",None]],
 "poland_leba":[["GDN","Gdańsk Lech Wałęsa Airport",None]],
 "poland_malbork":[["GDN","Gdańsk Lech Wałęsa Airport",None]],
 "poland_kolobrzeg":[["SZZ","Solidarity Szczecin–Goleniów Airport",None],["GDN","Gdańsk Lech Wałęsa Airport",None]],
 "poland_swinoujscie":[["SZZ","Solidarity Szczecin–Goleniów Airport",None],["WAW","Warsaw Chopin Airport",None]],
 "poland_masuria":[["WAW","Warsaw Chopin Airport",None],["GDN","Gdańsk Lech Wałęsa Airport",None]],
 "poland_augustow":[["WAW","Warsaw Chopin Airport",None]],
 "poland_bialowieza":[["WAW","Warsaw Chopin Airport",None]],
 "poland_lublin":[["WAW","Warsaw Chopin Airport",None]],
 "poland_zamosc":[["WAW","Warsaw Chopin Airport",None]],
 "poland_bieszczady":[["KRK","Kraków John Paul II International Airport",None],["RZE","Rzeszów-Jasionka Airport",None]],
 "indonesia_rajaampat":[["SOQ","Domine Eduard Osok Airport",None]],
 "indonesia_belitung":[["TJQ","H.A.S. Hanandjoeddin International Airport",None]],
 "indonesia_sumba":[["TMC","Tambolaka Airport",None],["WGP","Waingapu Airport",None]],
 "indonesia_banyuwangi":[["BWX","Banyuwangi International Airport",None],["DPS","I Gusti Ngurah Rai International Airport",None]],
 "indonesia_gili":[["LOP","Lombok International Airport",None],["DPS","I Gusti Ngurah Rai International Airport",None]],
 "georgia_mestia":[["KUT","David the Builder Kutaisi International Airport",None],["TBS","Tbilisi International Airport",None]],
 "georgia_racha":[["KUT","David the Builder Kutaisi International Airport",None],["TBS","Tbilisi International Airport",None]],
 "georgia_martvili":[["KUT","David the Builder Kutaisi International Airport",None],["BUS","Batumi International Airport",None]],
 "georgia_gudauri":[["TBS","Tbilisi International Airport",None]],
 "georgia_tusheti":[["TBS","Tbilisi International Airport",None]],
 "georgia_akhaltsikhe":[["TBS","Tbilisi International Airport",None]],
 "georgia_abastumani":[["TBS","Tbilisi International Airport",None],["KUT","David the Builder Kutaisi International Airport",None]],
 "southafrica_johannesburg":[["JNB","O.R. Tambo International Airport",None]],
 "southafrica_hermanus":[["CPT","Cape Town International Airport",None]],
 "southafrica_paternoster":[["CPT","Cape Town International Airport",None]],
 "southafrica_oudtshoorn":[["GRJ","George Airport",None],["CPT","Cape Town International Airport",None]],
 "southafrica_tsitsikamma":[["PLZ","Chief Dawid Stuurman International Airport",None],["GRJ","George Airport",None]],
 "southafrica_addo":[["PLZ","Chief Dawid Stuurman International Airport",None]],
 "southafrica_drakensberg":[["JNB","O.R. Tambo International Airport",None],["DUR","King Shaka International Airport",None]],
 "southafrica_stlucia":[["DUR","King Shaka International Airport",None]],
 "tanzania_arusha":[["JRO","Kilimanjaro International Airport",None],["ARK","Arusha Airport",None]],
 "southafrica_pretoria":[["JNB","O.R. Tambo International Airport",None]],
 "southafrica_pilanesbergnationalpark":[["JNB","O.R. Tambo International Airport",None]],
 "southafrica_blyderivercanyon":[["JNB","O.R. Tambo International Airport",None],["MQP","Kruger Mpumalanga International Airport",None]],
 "southafrica_mosselbay":[["GRJ","George Airport",None],["CPT","Cape Town International Airport",None]],
 "czechia_brno":[["PRG","Václav Havel Airport Prague",None],["BRQ","Brno-Tuřany Airport",None]],
 "czechia_olomouc":[["PRG","Václav Havel Airport Prague",None]],
 "czechia_giantmountainsnationalpark":[["PRG","Václav Havel Airport Prague",None]],
 "czechia_marianskelazne":[["PRG","Václav Havel Airport Prague",None]],
 "czechia_lednicevalticeculturallandscape":[["PRG","Václav Havel Airport Prague",None],["BRQ","Brno-Tuřany Airport",None]],
 "hungary_miskolc":[["BUD","Budapest Liszt Ferenc International Airport",None]],
 "hungary_debrecen":[["BUD","Budapest Liszt Ferenc International Airport",None],["DEB","Debrecen International Airport",None]],
 "hungary_pecs":[["BUD","Budapest Liszt Ferenc International Airport",None]],
 "australia_sunshinecoast":[["BNE","Brisbane International Airport",None],["MCY","Sunshine Coast Airport",None]],
 "australia_yulara":[["AYQ","Ayers Rock Connellan Airport",None],["SYD","Sydney Kingsford Smith International Airport",None]],
 "brazil_saopaulo":[["GRU","São Paulo/Guarulhos–Governor André Franco Montoro International Airport",None]],
 "brazil_gramado":[["POA","Porto Alegre-Salgado Filho International Airport",None]],
 "usa_yellowstonenationalpark":[["BZN","Bozeman Yellowstone International Airport",None],["JAC","Jackson Hole Airport",None]],
 "usa_yosemitenationalpark":[["SFO","San Francisco International Airport",None],["FAT","Fresno Yosemite International Airport",None]],
 "usa_grandcanyon":[["LAS","Harry Reid International Airport",None],["PHX","Phoenix Sky Harbor International Airport",None]],
 "usa_sanfrancisco":[["SFO","San Francisco International Airport",None]],
 "usa_seattle":[["SEA","Seattle–Tacoma International Airport",None]],
 "usa_chicago":[["ORD","Chicago O'Hare International Airport",None]],
 "usa_zionnationalpark":[["LAS","Harry Reid International Airport",None]],
 "usa_washingtondc":[["IAD","Washington Dulles International Airport",None],["DCA","Ronald Reagan Washington National Airport",None]],
 "usa_niagarafallsnewyork":[["BUF","Buffalo Niagara International Airport",None]],
 "usa_losangeles":[["LAX","Los Angeles International Airport",None]],
 "usa_laketahoe":[["RNO","Reno Tahoe International Airport",None]],
 "malaysia_johorbahru":[["JHB","Senai International Airport",None],["KUL","Kuala Lumpur International Airport",None]],
 "malaysia_malacca":[["KUL","Kuala Lumpur International Airport",None]],
 "malaysia_ipoh":[["KUL","Kuala Lumpur International Airport",None],["IPH","Sultan Azlan Shah Airport",None]],
 "malaysia_tamannegara":[["KUL","Kuala Lumpur International Airport",None]],
 "malaysia_perhentianislands":[["KBR","Sultan Ismail Petra Airport",None],["KUL","Kuala Lumpur International Airport",None]],
 "malaysia_redang":[["TGG","Sultan Mahmud Airport",None],["KUL","Kuala Lumpur International Airport",None]],
 "malaysia_pangkor":[["KUL","Kuala Lumpur International Airport",None],["IPH","Sultan Azlan Shah Airport",None]],
 "indonesia_yogyakarta":[["YIA","Yogyakarta International Airport",None]],
 "indonesia_jakarta":[["CGK","Soekarno–Hatta International Airport",None]],
 "indonesia_bogor":[["CGK","Soekarno–Hatta International Airport",None]],
 "indonesia_malang":[["SUB","Juanda International Airport",None],["MLG","Abdul Rachman Saleh Airport",None]],
 "indonesia_bromotenggersemerunationalpark":[["SUB","Juanda International Airport",None],["MLG","Abdul Rachman Saleh Airport",None]],
 "indonesia_laketoba":[["KNO","Kualanamu International Airport",None]],
 "indonesia_labuanbajo":[["LBJ","Komodo Airport",None],["DPS","I Gusti Ngurah Rai International Airport",None]],
 "thailand_kosamet":[["BKK","Suvarnabhumi Airport",None]],
 "thailand_kolipe":[["HKT","Phuket International Airport",None]],
 "thailand_kophiphi":[["HKT","Phuket International Airport",None],["KBV","Krabi International Airport",None]],
 "thailand_maehongson":[["CNX","Chiang Mai International Airport",None],["HGN","Mae Hong Son Airport",None]],
 "vietnam_dalat":[["DLI","Lien Khuong Airport",None],["SGN","Tan Son Nhat International Airport",None]],
 "vietnam_vungtau":[["SGN","Tan Son Nhat International Airport",None]],
 "vietnam_cantho":[["SGN","Tan Son Nhat International Airport",None],["VCA","Can Tho International Airport",None]],
 "vietnam_halongbay":[["HAN","Noi Bai International Airport",None],["HPH","Cat Bi International Airport",None]],
 "albania_sarande":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_tirana":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_durres":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_vlore":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_berat":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_shkoder":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_gjirokaster":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_korce":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_kruje":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_pogradec":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_permet":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_himare":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_theth":[["TIA","Tirana International Airport Mother Teresa",None]],
 "albania_valbona":[["TIA","Tirana International Airport Mother Teresa",None]],
 "singapore_singapore":[["SIN","Singapore Changi Airport",None]],
 "singapore_sentosa":[["SIN","Singapore Changi Airport",None]],
 "singapore_marinabay":[["SIN","Singapore Changi Airport",None]],
 "uzbekistan_samarkand":[["SKD","Samarkand Airport",None],["TAS","Tashkent International Airport",None]],
 "uzbekistan_bukhara":[["BHK","Bukhara International Airport",None],["TAS","Tashkent International Airport",None]],
 "uzbekistan_khiva":[["UGC","Urgench Airport",None],["TAS","Tashkent International Airport",None]],
 "uzbekistan_shakhrisabz":[["SKD","Samarkand Airport",None],["TAS","Tashkent International Airport",None]],
 "uzbekistan_kokand":[["TAS","Tashkent International Airport",None],["NMA","Namangan Airport",None]],
 "uzbekistan_ferghana":[["FEG","Fergana International Airport",None],["NMA","Namangan Airport",None],["TAS","Tashkent International Airport",None]],
 "kazakhstan_charyncanyon":[["ALA","Almaty International Airport",None]],
 "kazakhstan_burabay":[["NQZ","Nursultan Nazarbayev International Airport",None]],
 "china_shanghai":[["PVG","Shanghai Pudong International Airport",None]],
 "china_suzhou":[["PVG","Shanghai Pudong International Airport",None]],
 "china_beijing":[["PEK","Beijing Capital International Airport",None],["PKX","Beijing Daxing International Airport",None]],
 "china_chengdu":[["TFU","Chengdu Tianfu International Airport",None]],
 "china_guilin":[["KWL","Guilin Liangjiang International Airport",None]],
 "china_yangshuo":[["KWL","Guilin Liangjiang International Airport",None]],
 "china_jiuzhaigounaturereserve":[["JZH","Jiuzhai Huanglong Airport",None],["TFU","Chengdu Tianfu International Airport",None]],
 "china_zhuhai":[["ZUH","Zhuhai Jinwan Airport",None],["CAN","Guangzhou Baiyun International Airport",None]],
 "china_shenzhen":[["SZX","Shenzhen Bao'an International Airport",None],["CAN","Guangzhou Baiyun International Airport",None]],
 "china_guangzhou":[["CAN","Guangzhou Baiyun International Airport",None]],
 "china_dali":[["DLU","Dali Airport",None],["KMG","Kunming Changshui International Airport",None]],
 "china_zhangjiajie":[["DYG","Zhangjiajie Hehua International Airport",None]],
 "china_huangshan":[["TXN","Huangshan Tunxi International Airport",None],["HGH","Hangzhou Xiaoshan International Airport",None]],
 "srilanka_trincomalee":[["CMB","Bandaranaike International Airport",None],["TRR","China Bay Airport",None]],
 "japan_hiroshima":[["HIJ","Hiroshima Airport",None],["KIX","Kansai International Airport",None]],
 "japan_nagoya":[["NGO","Chubu Centrair International Airport",None]],
 "japan_nagasaki":[["NGS","Nagasaki Airport",None],["FUK","Fukuoka Airport",None]],
 "japan_beppu":[["OIT","Oita Airport",None],["FUK","Fukuoka Airport",None]],
 "japan_naoshima":[["TAK","Takamatsu Airport",None],["KIX","Kansai International Airport",None]],
 "japan_mountfuji":[["HND","Tokyo Haneda International Airport",None],["NRT","Narita International Airport",None]],
 "japan_kumamoto":[["KMJ","Kumamoto Airport",None],["FUK","Fukuoka Airport",None]],
 "japan_nikko":[["NRT","Narita International Airport",None],["HND","Tokyo Haneda International Airport",None]],
 "japan_takayama":[["NGO","Chubu Centrair International Airport",None]],
 "japan_matsumoto":[["HND","Tokyo Haneda International Airport",None],["NGO","Chubu Centrair International Airport",None]],
 "japan_odawara":[["HND","Tokyo Haneda International Airport",None],["NRT","Narita International Airport",None]],
 "southkorea_gyeongju":[["PUS","Gimhae International Airport",None]],
 "southkorea_chuncheon":[["ICN","Incheon International Airport",None]],
 "southkorea_pyeongchang":[["ICN","Incheon International Airport",None]],
 "southkorea_gangneung":[["ICN","Incheon International Airport",None]],
 "southkorea_jeonju":[["ICN","Incheon International Airport",None]],
 "southkorea_yeosu":[["ICN","Incheon International Airport",None],["RSU","Yeosu Airport",None]],
 "southkorea_tongyeong":[["PUS","Gimhae International Airport",None]],
 "southkorea_sokcho":[["ICN","Incheon International Airport",None]],
 "uae_sharjah":[["SHJ","Sharjah International Airport",None],["DXB","Dubai International Airport",12]],"uae_fujairah":[["DXB","Dubai International Airport",None],["FJR","Fujairah International Airport",18]],
 "uae_hatta":[["DXB","Dubai International Airport",None]],"uae_alain":[["DXB","Dubai International Airport",None],["AAN","Al Ain International Airport",15]],
 "georgia_borjomi":[["TBS","Tbilisi International Airport",None],["KUT","David the Builder Kutaisi International Airport",83]],"azerbaijan_ganja":[["GYD","Heydar Aliyev International Airport",None],["GNJ","Ganja International Airport",7]],
 "oman_khasab":[["MCT","Muscat International Airport",None],["KHS","Khasab Airport",2]],"egypt_elalamein":[["HBE","Alexandria International Airport",None],["DBB","El Alamein International Airport",48]],
 "morocco_merzouga":[["FEZ","Fes Saïss International Airport",None],["ERH","Moulay Ali Cherif Airport",None]],"morocco_tetouan":[["TNG","Tangier Ibn Battuta Airport",None],["TTU","Sania Ramel Airport",5]],
 "bosnia_bihac":[["SJJ","Sarajevo International Airport",None],["BNX","Banja Luka International Airport",114]],"bosnia_jajce":[["SJJ","Sarajevo International Airport",None],["BNX","Banja Luka International Airport",67]],
 "bosnia_trebinje":[["SJJ","Sarajevo International Airport",None],["OMO","Mostar International Airport",76]],
 "tz_serengeti":[["JRO","Kilimanjaro International Airport",None],["ARK","Arusha Airport",None]],
 "tz_ngorongoro":[["JRO","Kilimanjaro International Airport",None],["ARK","Arusha Airport",None]],
 "eg_luxoraswan":[["LXR","Luxor International Airport",None],["ASW","Aswan International Airport",None]],
 "cz_bohemian":[["PRG","Václav Havel Airport Prague",None]],"cz_krumlov":[["PRG","Václav Havel Airport Prague",None]],
 "hu_heviz":[["BUD","Budapest Liszt Ferenc International Airport",None]],"trabzon":[["TZX","Trabzon Airport",None]],
 "id_bandung":[["CGK","Soekarno–Hatta International Airport",None]],"cameron":[["KUL","Kuala Lumpur International Airport",None],["IPH","Sultan Azlan Shah Airport",None]],
 "portugal_sintra":[["LIS","Lisbon Humberto Delgado Airport",22]],"austria_bregenz":[["ZRH","Zürich Airport",None]],"uk_lakedistrictnationalpark":[["MAN","Manchester Airport",None]],
 "uk_oxford":[["LHR","London Heathrow Airport",None]],"uk_cambridge":[["STN","London Stansted Airport",36],["LHR","London Heathrow Airport",None]],"greece_agiosnikolaos":[["HER","Heraklion International Nikos Kazantzakis Airport",52]],
 "uk_skye":[["INV","Inverness Airport",None]],
 "spain_girona":[["GRO","Girona–Costa Brava Airport",None],["BCN","Barcelona–El Prat Airport",None]],"italy_taormina":[["CTA","Catania-Fontanarossa Airport",47]],
 "italy_amalficoast":[["NAP","Naples International Airport",38]],"italy_milan":[["MXP","Milan Malpensa International Airport",None],["LIN","Milano Linate Airport",7]],"france_honfleur":[["CDG","Charles de Gaulle International Airport",None]],
 "france_saintmalo":[["RNS","Rennes–Saint-Jacques Airport",None],["CDG","Charles de Gaulle International Airport",None]],"france_annecy":[["GVA","Geneva International Airport",None],["LYS","Lyon Saint-Exupéry Airport",84]],
 "france_chamonix":[["GVA","Geneva International Airport",None],["LYS","Lyon Saint-Exupéry Airport",139]],
 "switzerland_basel":[["BSL","EuroAirport Basel–Mulhouse–Freiburg",7]],"switzerland_lugano":[["MXP","Milan Malpensa International Airport",45],["ZRH","Zürich Airport",None]],
 "switzerland_locarno":[["MXP","Milan Malpensa International Airport",60],["ZRH","Zürich Airport",None]],
 "istanbul":[["IST","İstanbul Airport",None],["SAW","Istanbul Sabiha Gökçen International Airport",None]],
 "tr_bursa":[["IST","İstanbul Airport",None],["SAW","Istanbul Sabiha Gökçen International Airport",None]],
 "cappadocia":[["NAV","Nevşehir Kapadokya Airport",None],["ASR","Kayseri Erkilet Airport",None]]}
def home(ll,iso):
  """للمناطق الآلية: من مطارات الدولة نفسها فقط (لا عبور حدود): الأقرب خلال 60 كم ثم أقرب مطار كبير خلال 250 كم"""
  d=sorted(((km(ll[0],ll[1],r["la"],r["lo"]),r) for r in A if r["iso_country"]==iso),key=lambda x:x[0])
  pick=[x for x in d[:1] if x[0]<=60]+[x for x in d if x[1]["type"]=="large_airport" and x[0]<=250][:1];seen=set()
  return [[r["iata_code"],r["name"],round(k)] for k,r in pick if not(r["iata_code"] in seen or seen.add(r["iata_code"]))]
ISO={r["iata_code"]:r["iso_country"] for r in A}
out={}
for n,ll in LL.items():
  if ll:out[n]=near(ll)
if "إسطنبول" in out:out["إسطنبول"]=[["IST","İstanbul Airport",None],["SAW","Istanbul Sabiha Gökçen International Airport",None]]
for L in R.values():
  own=None
  for r in L:
    ll=r.get("ll") or (r.get("city") and LL.get(r["city"])) or LLX.get(r["k"])
    if r["k"] in FIX:out[r["k"]]=FIX[r["k"]]
    elif r.get("auto") and ll and own:out[r["k"]]=home(ll,own)
    elif ll:out[r["k"]]=near(ll,sa=r["k"].startswith("sa_") or r["k"] in("alula","abha"))
    if not own and out.get(r["k"]):own=ISO.get(out[r["k"]][0][0])
# المطار الدولي الرئيسي بدل المطارات الداخلية الصغيرة، وحذف مطار ثانٍ في دولة أخرى
HUB={"SZB":["KUL","Kuala Lumpur International Airport"],"GMP":["ICN","Incheon International Airport"],"SDU":["GIG","Rio de Janeiro–Galeão International Airport"],
 "RML":["CMB","Bandaranaike International Airport"],"CIA":["FCO","Rome–Fiumicino Leonardo da Vinci International Airport"],"ITM":["KIX","Kansai International Airport"],
 "UKB":["KIX","Kansai International Airport"],"ADJ":["AMM","Queen Alia International Airport"],"DMK":["BKK","Suvarnabhumi Airport"],"LGA":["JFK","John F. Kennedy International Airport"],
 "ORY":["CDG","Charles de Gaulle International Airport"],"PED":None,"WSI":None,"AVV":None,"TSF":None,"GRO":None,"HMB":None}
CC={r["iata_code"]:r["iso_country"] for r in A};CC.update(LBJ="ID",JRO="TZ",ARK="TZ",LXR="EG",ASW="EG",NAV="TR",ASR="TR")
for k,v in out.items():
  w=[];seen=set()
  for a in v:
    if a[0] in HUB:
      if HUB[a[0]] is None:continue
      a=[HUB[a[0]][0],HUB[a[0]][1],None]
    if a[0] in seen or (w and CC.get(a[0])!=CC.get(w[0][0])):continue
    seen.add(a[0]);w.append(a)
  out[k]=w[:2]
if MISSING:
  old=json.load(open("data/airports.json",encoding="utf-8"));new={k:v for k,v in out.items() if k not in old};out={**old,**new}
  for k,v in new.items():print(k,v)
json.dump(out,open("data/airports.json","w",encoding="utf-8"),ensure_ascii=False,indent=0)
print(len(out),"targets")
for k in ["إسطنبول","cappadocia","jo_wadirum","mv_baa","sc_ladigue","jp_hokkaido","at_zellamsee","eg_luxoraswan","sa_redsea","om_jebelakhdar","tz_serengeti","it_como"]:print(k,out.get(k))
