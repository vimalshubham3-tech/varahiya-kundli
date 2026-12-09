# ग्रह-गोचर घटनाएँ (वक्री/मार्गी/राशि-परिवर्तन) — आगे ~14 माह; Swiss Ephemeris (लाहिड़ी), भारतीय समय। आउटपुट: gochar.json
import swisseph as swe, json, datetime as dt, os
swe.set_sid_mode(swe.SIDM_LAHIRI)
IST=dt.timedelta(hours=5,minutes=30)
NK=['अश्विनी','भरणी','कृत्तिका','रोहिणी','मृगशिरा','आर्द्रा','पुनर्वसु','पुष्य','आश्लेषा','मघा','पूर्वा फाल्गुनी','उत्तरा फाल्गुनी','हस्त','चित्रा','स्वाति','विशाखा','अनुराधा','ज्येष्ठा','मूल','पूर्वाषाढ़ा','उत्तराषाढ़ा','श्रवण','धनिष्ठा','शतभिषा','पूर्वाभाद्रपदा','उत्तराभाद्रपदा','रेवती']
PL=[('बुध',2,True),('शुक्र',3,True),('मंगल',4,False),('गुरु',5,True),('शनि',6,True),('राहु-केतु',10,False)]
def lon(b,j): return swe.calc_ut(j,b,swe.FLG_SIDEREAL|swe.FLG_SPEED)[0]
def sign(b,j): return int(lon(b,j)[0]//30)
def retro(b,j): return lon(b,j)[3]<0
def bis(f,a,b):
    fa=f(a)
    for _ in range(40):
        m=(a+b)/2
        if f(m)==fa: a=m
        else: b=m
    return b
now=dt.datetime.utcnow()
j0=swe.julday(now.year,now.month,now.day,0)-0.3-5.5/24
days=430;ev=[]
for name,b,st in PL:
    step=0.25;j=j0;ps=sign(b,j);pr=retro(b,j)
    while j<j0+days:
        n=j+step;s=sign(b,n);r=retro(b,n)
        if s!=ps:
            t=bis(lambda x:sign(b,x),j,n);ev.append((t,name,'राशि-परिवर्तन',sign(b,t),lon(b,t)[0]))
        elif st and r!=pr:
            t=bis(lambda x:retro(b,x),j,n);ev.append((t,name,'वक्री' if r else 'मार्गी',sign(b,t),lon(b,t)[0]))
        ps,pr,j=s,r,n
ev.sort()
out=[]
for t,name,kind,r,l in ev:
    y,m,d,h=swe.revjul(t+5.5/24)
    mins=int(round(h*60));hh,mm=divmod(mins,60)
    if hh==24:hh=0;mm=mm
    out.append({'iso':'%04d-%02d-%02d'%(y,m,d),'d':'%02d/%02d/%04d'%(d,m,y),'t':'%02d:%02d'%(hh%24,mm),'p':name,'k':kind,'r':r,'nk':NK[int(l/(360/27))%27],'dg':round(l%30,1)})
json.dump({'gen':(now+IST).strftime('%Y-%m-%d %H:%M'),'ev':out},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','gochar.json'),'w'),ensure_ascii=False,indent=0)
print(len(out),'events')
