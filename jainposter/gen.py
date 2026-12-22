import re,json,sys,datetime,os,pathlib
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);os.chdir(HERE)
_ist=datetime.datetime.utcnow()+datetime.timedelta(hours=5,minutes=30)
from playwright.sync_api import sync_playwright
src=open(ROOT+'/index.html',encoding='utf-8').read()
LOGO=re.search(r"LOGO='(data:image/png;base64,[^']+)'",src).group(1)
Y,M,D=(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (_ist.year,_ist.month,_ist.day)
def data(pg):
    return pg.evaluate("""([y,m,d])=>{const gi=CITIES.findIndex(c=>c[1]==='Gwalior');const pl=document.getElementById('pn_place'),dt=document.getElementById('pn_date');pl.value=String(gi);dt.value=y+'-'+String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0');pl.dispatchEvent(new Event('change',{bubbles:true}));dt.dispatchEvent(new Event('change',{bubbles:true}));document.getElementById('pn_go').click();
      return new Promise(res=>setTimeout(()=>res(window.vjPoster.getData()),2055))}""",[Y,M,D])
def h24(t):  # '12:12 AM (+1)' no; data already 24h 'HH:MM'
    return t
def hm(s):
    s=s.strip();m=re.match(r'(\d+):(\d+)\s*(AM|PM)?',s)
    h,mi=int(m[1]),int(m[2])
    if m[3]:
        h=h%12+(12 if m[3]=='PM' else 0)
    return '%02d:%02d'%(h,mi)
def to24(sub):
    # '00:12 (+1) तक' -> '24:12'
    m=re.match(r'(\d+):(\d+)(\s*\(\+1\))?',sub)
    h=int(m[1]);mi=int(m[2])
    if m[3]:h+=24
    return '%02d:%02d'%(h,mi)
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':844},locale='hi-IN',service_workers='block')
    ctx.add_init_script("localStorage.setItem('vj_reg_v1',JSON.stringify({name:'x',mobile:'9977004518',done:1}));")
    pg=ctx.new_page();pg.goto(pathlib.Path(ROOT+'/index.html').as_uri(),wait_until='load');pg.wait_for_timeout(3500)
    d=data(pg)
    d['rs']=pg.evaluate("([y,m,dd])=>{const c=CITIES[CITIES.findIndex(c=>c[1]==='Gwalior')];const pd=panchangDay(y,m,dd,c[2],c[3],5.5);return [pd.sun.rise,pd.sun.set]}",[Y,M,D])
    d['mrs']=pg.evaluate("([y,m,dd])=>{const c=CITIES[CITIES.findIndex(c=>c[1]==='Gwalior')];const r=window.__moonRS(y,m,dd,c[2],c[3]);return [r.rise,r.set]}",[Y,M,D])
    d['lm']=pg.evaluate("([y,m,dd])=>{const jd=toJD(y,m,dd,12,0,5.5);const l=lunarMonthOf(jd),p=panchangAt(jd);return [l.m,p.t<=15?1:0]}",[Y,M,D])
    d['ex2']=pg.evaluate("""([y,m,dd])=>{const c=CITIES[CITIES.findIndex(c=>c[1]==='Gwalior')],pd=panchangDay(y,m,dd,c[2],c[3],5.5),wd=pd.wd,r=pd.sun.rise;
      const seg=f=>SEGS(pd,f).filter(x=>x.v).map(x=>[x.a<=r+0.01?-1:x.a,Math.min(x.b,r+24)]);
      const GM=[0,8,9,17,18,26],PK=set=>seg(q=>([0,2,6].indexOf(wd)>=0&&[2,7,12].indexOf(((q.t-1)%15)+1)>=0&&set.indexOf(q.nak)>=0)?1:0);
      const j0=toJD(y,m,dd,0,0,5.5),f=h=>rashiOf(allPlanets(j0+h/24)[1].lon),a0=f(r),b0=f(r+24);let cm=null;
      if(a0!==b0){let lo=r,hi=r+24;for(let k=0;k<22;k++){const mid=(lo+hi)/2;if(f(mid)===a0)lo=mid;else hi=mid;}let hh=Math.floor(hi),mm=Math.round((hi-hh)*60);if(mm===60){hh++;mm=0;}cm=[('0'+(hh%24)).slice(-2)+':'+('0'+mm).slice(-2),b0];}
      return {cm:cm,jn:window.vjJanma(y,m,dd),gm:seg(q=>GM.indexOf(q.nak)>=0?1:0),dp:PK([4,13,22]),tp:PK([2,6,11,15,20,24])}}""",[Y,M,D])
    json.dump(d,open('data.json','w'),ensure_ascii=False)
    # आने वाले 200 दिनों के पर्व/व्रत/कल्याणक (एडमिन-पेज के कार्ड के लिए)
    try:
        up=pg.evaluate("""([y,m,dd])=>{const c=CITIES[CITIES.findIndex(c=>c[1]==='Gwalior')];const out=[];
          for(let i=0;i<200;i++){const t=new Date(Date.UTC(y,m-1,dd+i));const Y=t.getUTCFullYear(),M=t.getUTCMonth()+1,D=t.getUTCDate();
            const r=vjDayInfo(Y,M,D,c[2],c[3]);out.push({d:Y+'-'+String(M).padStart(2,'0')+'-'+String(D).padStart(2,'0'),t:r.tithi,m:r.mas,v:r.vrat?1:0,k:r.kal,p:r.parv});}
          return out}""",[Y,M,D])
        json.dump({'gen':'%04d-%02d-%02d'%(Y,M,D),'days':up},open(ROOT+'/jainposter/upcoming.json','w'),ensure_ascii=False)
    except Exception as e:
        print('upcoming failed',e)
    # pk/ayan etc
five={k:v for k,v in d['five']}
tithi=five['तिथि'];nak=five['नक्षत्र'];yog=five['योग'];kar=five['करण']
rows=dict(d['info']['rows'])
if '→' in rows.get('अग्निवास',''): rows['अग्निवास']=rows['अग्निवास'].split(' ')[0]+' पर'  # समय-बदलाव नीचे की पंक्ति ख़ुद जोड़ती है
g=dict(d['grah']);shubh=dict(d['shubh']);ash=dict(d['ashubh'])
dch=d['dch']
good=[x for x in dch if x['t'] in('g','n') and x['n'] in('अमृत','शुभ','चर','लाभ')]
print(len(good),[ (x['n'],x['a'],x['b']) for x in good])

T15=['प्रतिपदा','द्वितीया','तृतीया','चतुर्थी','पंचमी','षष्ठी','सप्तमी','अष्टमी','नवमी','दशमी','एकादशी','द्वादशी','त्रयोदशी','चतुर्दशी']
YG=['विष्कुंभ','प्रीति','आयुष्मान','सौभाग्य','शोभन','अतिगंड','सुकर्मा','धृति','शूल','गंड','वृद्धि','ध्रुव','व्याघात','हर्षण','वज्र','सिद्धि','व्यतीपात','वरीयान','परिघ','शिव','सिद्ध','साध्य','शुभ','शुक्ल','ब्रह्म','इंद्र','वैधृति']
NK=['अश्विनी','भरणी','कृत्तिका','रोहिणी','मृगशिरा','आर्द्रा','पुनर्वसु','पुष्य','आश्लेषा','मघा','पूर्वाफाल्गुनी','उत्तराफाल्गुनी','हस्त','चित्रा','स्वाति','विशाखा','अनुराधा','ज्येष्ठा','मूल','पूर्वाषाढ़ा','उत्तराषाढ़ा','श्रवण','धनिष्ठा','शतभिषा','पूर्वाभाद्रपद','उत्तराभाद्रपद','रेवती']
KR=['बव','बालव','कौलव','तैतिल','गर','वणिज','विष्टि']
def nxt(lst,name):
    return lst[(lst.index(name)+1)%len(lst)] if name in lst else ''
tn=tithi['v'].split()[-1]
t_next=nxt(T15,tn) or ''
if tn=='चतुर्दशी': t_next='अमावस्या' if 'कृष्ण' in tithi['v'] else 'पूर्णिमा'
n_next=nxt(NK,nak['v']);y_next=nxt(YG,yog['v']);_kf={'शकुनि':'चतुष्पद','चतुष्पद':'नाग','नाग':'किंस्तुघ्न','किंस्तुघ्न':'बव'}
k_next=_kf.get(kar['v']) or ('शकुनि' if (kar['v']=='विष्टि' and tn=='चतुर्दशी' and 'कृष्ण' in tithi['v']) else nxt(KR,kar['v']))
def line(name,s,nx):
    t=to24(s['s']) if '(+1)' in s['s'] or True else ''
    return name,s['v'],t,nx
def tm(s):
    m=re.match(r'(\d+):(\d+)(\s*\(\+1\))?',s['s']);h=int(m[1])+(24 if m[3] else 0);return '%02d:%02d'%(h,int(m[2]))
mo={'आश्लेषा':'सिंह'}
moon_line='%s में %s बजे तक'%(g['चंद्र'],tm(nak))+((', फिर '+mo[nak['v']]+' में') if nak['v'] in mo else '')
_early=(M<=4 and d['lm'][0]>=8);_after=(M>=10 and d['lm'][0]>=7)
VS=Y+56 if _early else Y+57;SH=Y-79 if _early else Y-78;VN=Y+527 if _after else Y+526;VJ=d.get('ex2',{}).get('jn',VN+72)
bh=rows['भद्रा']
mt=re.findall(r'(\d+:\d+)\s*(AM|PM)',bh)
bh_end=hm(' '.join(mt[1])) if len(mt)>1 else ''
bh_txt=('आज %s बजे समाप्त।'%bh_end) if bh_end else bh
fx=lambda a,b:'%s बजे से<br>%s बजे तक'%(a,b)
def rg(x): return x.replace('–',' से ').replace('-',' से ')
def trange(s):
    a,b=re.split('[–-]',s);return a.strip(),b.strip()
ab=trange(shubh['अभिजित']) if 'अभिजित' in shubh else ('','');rk=trange(ash['राहुकाल'])
_UP={'रविवार':'दलिया/घी खाकर','सोमवार':'दर्पण में मुँह देखकर','मंगलवार':'गुड़ खाकर','बुधवार':'तिल या धनिया खाकर','गुरुवार':'जीरा या दही खाकर','शुक्रवार':'जौ खाकर','शनिवार':'अदरक खाकर'}
def _dsu(w): return ' · उपाय: '+_UP.get(w,'')+' निकलें, णमोकार स्मरण करें' if w in _UP else ''
wd=d['wd'];ds='%02d/%02d/%d, %s'%(D,M,Y,wd)
def tr(k,dd):
    a,b=trange(dd[k]);return '%s – %s'%(a,b)
sr,ss=d['sr'],d['ss']
dm=(int(ss[:2])*60+int(ss[3:])-int(sr[:2])*60-int(sr[3:]))
dinmaan='%d घं %d मि'%(dm//60,dm%60)
nm=1440-dm;ratri='%d घं %d मि'%(nm//60,nm%60)
_srm=int(sr[:2])*60+int(sr[3:]);_ssm=int(ss[:2])*60+int(ss[3:])
_H=lambda m:'%02d:%02d'%(m//60%24,m%60)
_rh,_sh=d['rs'];_dmh=_sh-_rh;_mid=(_rh+_sh)/2
def _T(h):
    h=h%24;Hh=int(h);Mm=round((h-Hh)*60)
    if Mm==60:Hh=(Hh+1)%24;Mm=0
    return '%02d:%02d'%(Hh,Mm)
_RG=lambda a,b:_T(a)+'–'+_T(b)
_bh=[('भोजन-काल',_RG(_rh+0.8,_sh-0.8),'सूर्योदय के 48 मि बाद से सूर्यास्त के 48 मि पहले तक'),('मुनि आहार काल',_RG(_rh+1.2,_sh-1.2),'सूर्योदय व सूर्यास्त के 3-3 घड़ी छोड़कर'),('प्रातः सामायिक',_RG(_rh-_dmh/8,_rh+0.4),'सूर्योदय के आसपास'),('मध्याह्न सामायिक',_RG(_mid-0.4,_mid+0.4),'दोपहर'),('सायं सामायिक',_RG(_sh-0.4,_sh+_dmh/8),'सूर्यास्त के आसपास')]
_rbt=_T(_sh-0.8)
bhj_html='<div class="r2"><div class="bx gdh" style="flex:1"><h3>🍽 आहार संबंधी समय (दिगंबर जैन परंपरा · 1 घड़ी = 24 मि)</h3><div class="strip">'+''.join('<div class="sc4"><b>%s</b><span>%s</span><small style="display:block;font-size:15px;font-weight:600;color:#7a5a3a;line-height:1.25;padding:0 4px">%s</small></div>'%(k,t,n) for k,t,n in _bh)+'</div><div class="nt" style="font-size:19px;padding:6px 10px;background:#fff3cf;color:#7a1a2c;font-weight:700;text-align:center">रात्रि-भोजन त्याग: सूर्यास्त के 48 मि पहले (%s) से अगले दिन भोजन-काल तक · अन्न-जल का नियम</div></div></div>'%_rbt

sh_html=''.join('<div class="sc4"><b>%s</b><span>%s</span></div>'%(k,tr(k,shubh).replace(' – ','–')) for k in ['ब्रह्म मुहूर्त','अभिजित','विजय','गोधूलि'] if k in shubh)
as_html=''.join('<div class="sc4"><b>%s</b><span>%s</span></div>'%(k,tr(k,ash).replace(' – ','–')) for k in ['राहुकाल','गुलिक','यमगंड','दुर्मुहूर्त','भद्रा'] if k in ash)
ncls={'g':'gd','b':'bd','n':'nt'}
nch=''.join('<div class="nc %s"><b>%s</b><span>%s<br>%s</span></div>'%(ncls[x['t']],x['n'],x['a'],x['b']) for x in d['nch'])
dch_all=''.join('<div class="nc %s"><b>%s</b><span>%s<br>%s</span></div>'%(ncls[x['t']],x['n'],x['a'],x['b']) for x in d['dch'])
import swisseph as _swe,datetime as _dtm
def _moon(Y,M,D,lon=78.1828,lat=26.2183):
    j=_swe.julday(Y,M,D,0.0)-5.5/24
    def ist(jd):
        y,m,d,h=_swe.revjul(jd);t=_dtm.datetime(y,m,d)+_dtm.timedelta(hours=h+5.5);return t
    out=[]
    for f in(_swe.CALC_RISE,_swe.CALC_SET):
        t=ist(_swe.rise_trans(j,1,f,(lon,lat,213),1013.25,15)[1][0])+_dtm.timedelta(seconds=30)
        out.append((t.hour,t.minute,t.day!=D))
    return out
(_mr,_ms)=_moon(Y,M,D)
def _app(h,fb):  # ड्रिक से मिलता ऐप का ही चंद्रोदय/अस्त (मिनट तक पूर्णांक)
    if h is None: return fb
    m=int(round(h*60));return (m//60%24,m%60,m>=1440)
if d.get('mrs'):
    _mr=_app(d['mrs'][0],_mr);_ms=_app(d['mrs'][1],_ms)
def _ft(x):
    h,m,nx=x;ap='रात' if h<5 or h>=20 else ('सुबह' if h<12 else ('दोपहर' if h<16 else 'शाम'))
    return '%02d:%02d'%(h,m),ap+(' (अगली)' if nx else '')
_a,_b=_ft(_mr);_c2,_d2=_ft(_ms)
sun_html='<div class="sunrow"><div><small>सूर्योदय</small><b>%s</b></div><div><small>सूर्यास्त</small><b>%s</b></div><div><small>दिनमान</small><b>%s</b></div><div><small>रात्रिमान</small><b>%s</b></div></div><div class="sunrow mo2"><div><small>चंद्रोदय · %s</small><b>%s</b></div><div><small>चंद्रास्त · %s</small><b>%s</b></div></div>'%(sr,ss,dinmaan,ratri,_b,_a,_d2,_c2)
_sunmini='<div class="smg">'+''.join('<div><span>%s</span><b>%s</b></div>'%(l,v) for l,v in [('🌅 सूर्योदय',sr),('🌇 सूर्यास्त',ss),('दिनमान',dinmaan.replace(' घं ','घं ').replace(' मि','मि')),('रात्रिमान',ratri.replace(' घं ','घं ').replace(' मि','मि')),('🌙 चंद्रोदय',_a),('चंद्रास्त',_c2)])+'</div>'
EX=json.load(open('extra.json',encoding='utf-8'))
H=lambda m:'%02d:%02d'%(m//60%24,m%60)
snap=[]
for k in (tithi,nak,yog,kar):
    mm=re.match(r'(\d+):(\d+)(\s*\(\+1\))?',k['s']);snap.append((int(mm[1])+(24 if mm[3] else 0))*60+int(mm[2]))
def sn(m):
    for x in snap:
        if abs(x-m)<=6: return x
    return m
_ash=[(a,b,k) for k,v in ash.items() if k in('राहुकाल','गुलिक','यमगंड') for a,b in [trange(v)]]
def mins(t):return int(t[:2])*60+int(t[3:])
MU_SHOW=[('विवाह','विवाह'),('सगाई / वाग्दान','सगाई / वाग्दान'),('गृह-प्रवेश','गृह-प्रवेश'),('सोना-चाँदी / आभूषण ख़रीद','सोना-चाँदी / आभूषण ख़रीद'),('वाहन ख़रीद','वाहन ख़रीद'),('दुकान / कार्यालय उद्घाटन','दुकान / कार्यालय उद्घाटन'),('नामकरण','नामकरण'),('अन्नप्राशन','अन्नप्राशन'),('मुंडन (चूड़ाकर्म)','मुंडन (चूड़ाकर्म)'),('कर्णवेध','कर्णवेध'),('उपनयन (जनेऊ)','उपनयन (जनेऊ)'),('भूमि-पूजन / शिलान्यास','भूमि-पूजन / शिलान्यास'),('देव-प्रतिष्ठा / मूर्ति स्थापना','देव-प्रतिष्ठा / मूर्ति स्थापना'),('भूमि / संपत्ति ख़रीद-रजिस्ट्री','संपत्ति ख़रीद-रजिस्ट्री')]
mu_rows='';nol=[]
for key,label in MU_SHOW:
    e=EX['mu'][key];ws=[(sn(a),sn(b)) for a,b in e['w'] if b-a>=15]
    if ws:
        txt='';nt=''
        for a,b in ws:
            txt+='<b>%s – %s बजे</b> '%(H(a),H(b))
            for x0,x1,kn in _ash:
                A,B=mins(x0),mins(x1)
                if A<b and B>a and A>a: nt+='%s से %s काल'%(H(A),kn)
                elif A<=a and B>a and B<b: nt+='%s तक %s'%(H(B),kn)
        mu_rows+='<tr><td class="l">✔ %s</td><td>%s</td><td class="gm">%s</td></tr>'%(label,txt,nt or '—')
    else: nol.append(label.split(' /')[0].split(' (')[0])
MU_OTHER=', '.join(nol)
# जन्म: चंद्र नक्षत्र-चरण तालिका
NAKH=EX['NAKH'];RAS=EX['RASHI']
SYL={8:['डी','डू','डे','डो'],9:['मा','मी','मू','मे']}
SYL.update({0:['चू','चे','चो','ला'],1:['ली','लू','ले','लो'],2:['अ','ई','उ','ए'],3:['ओ','वा','वी','वू'],4:['वे','वो','का','की'],5:['कू','घ','ङ','छ'],6:['के','को','हा','ही'],7:['हू','हे','हो','डा'],10:['मो','टा','टी','टू'],11:['टे','टो','पा','पी'],12:['पू','ष','ण','ठ'],13:['पे','पो','रा','री'],14:['रू','रे','रो','ता'],15:['ती','तू','ते','तो'],16:['ना','नी','नू','ने'],17:['नो','या','यी','यू'],18:['ये','यो','भा','भी'],19:['भू','धा','फा','ढा'],20:['भे','भो','जा','जी'],21:['खी','खू','खे','खो'],22:['गा','गी','गू','गे'],23:['गो','सा','सी','सू'],24:['से','सो','दा','दी'],25:['दू','थ','झ','ञ'],26:['दे','दो','चा','ची']})
GN=lambda n:'गण %s · नाड़ी %s · योनि %s'%(EX['GANA'][n],EX['NADI'][n],EX['YONI'][n])
brow='';_pb=0
for x in EX['ms']:
    n,pd=x['n'],x['pd'];a,b=x['a'],x['b']
    a=_pb
    b=sn(b) if b<1435 else 1440
    _pb=b
    mo_=EX['MOOL'].get(str(n))
    if mo_: tx=mo_[pd] if isinstance(mo_[pd],str) and mo_[pd] else ''
    else: tx=''
    gm=('गंडमूल — '+tx) if mo_ and tx else ('गंडमूल (इस चरण में विशेष दोष नहीं माना)' if mo_ else 'गंडमूल नहीं')
    syl=SYL.get(n,[''])[pd-1] if n in SYL else ''
    brow+='<tr><td>%s–%s</td><td>%s · <b>%s %d</b></td><td class="sy">%s</td><td class="gm%s">%s</td></tr>'%(H(a),H(b) if b<1440 else '24:00',RAS[x['r']],NAKH[n],pd,syl,'' if mo_ else ' n',gm.replace('गंडमूल — ','').replace('(इस चरण में विशेष दोष नहीं माना)','दोष नहीं').replace('धन-हानि/अधिक खर्च','धन-हानि').replace('माता को कष्ट-संकेत','माता को कष्ट').replace('पिता को कष्ट-संकेत','पिता को कष्ट'))
def paya(h):
    for L,nm in (([1,6,11],'स्वर्ण'),([2,5,9],'रजत'),([3,7,10],'ताम्र'),([4,8,12],'लौह')):
        if h in L:return nm
PCOL={'स्वर्ण':'#c58a00','रजत':'#6b7a89','ताम्र':'#b4561f','लौह':'#3b3b44'}
rows_l=[]
for x in EX['ls']:
    a,b=x['a'],x['b'];pn=paya(x['h'])
    rows_l.append('<tr><td>%s–%s</td><td class="l2">%s</td><td><u style="background:%s">%s</u></td></tr>'%(H(a),H(b) if b<1440 else '24:00',RAS[x['l']],PCOL[pn],pn))
half=(len(rows_l)+1)//2
hdr='<tr><th>समय</th><th>लग्न</th><th>पाया</th></tr>'
lrow='<table class="bt">%s%s</table>'%(hdr,''.join(rows_l))
bst='';bst2='';_pb2=0
for x in EX['ms']:
    n,pd=x['n'],x['pd'];a_=_pb2;b_=sn(x['b']) if x['b']<1435 else 1440;_pb2=b_
    mo_=EX['MOOL'].get(str(n));tx=(mo_[pd] if mo_ and isinstance(mo_[pd],str) else '')
    tx=tx.replace('धन-हानि/अधिक खर्च','धन-हानि').replace('माता को कष्ट-संकेत','माता को कष्ट').replace('पिता को कष्ट-संकेत','पिता को कष्ट')
    fl=('गंडमूल: '+tx) if tx else ('गंडमूल · दोष नहीं' if mo_ else '')
    syl=SYL.get(n,[''])[pd-1]
    bst+='<div class="sc2"><small>%s–%s</small><b>%s · %s %d</b><i>%s</i></div>'%(H(a_),H(b_) if b_<1440 else '24:00',RAS[x['r']],NAKH[n],pd,syl)
    bst2+='<div class="br"><small>%s–%s</small><b>%s · %s %d</b><i>%s</i></div>'%(H(a_),H(b_) if b_<1440 else '24:00',RAS[x['r']],NAKH[n],pd,syl)
_sy=[SYL.get(x['n'],[''])[x['pd']-1] for x in EX['ms']]
_seen=[];_gl=[]
for x in EX['ms']:
    if x['n'] in _seen:continue
    _seen.append(x['n']);_gl.append('%s : गण %s · नाड़ी %s · योनि %s'%(NAKH[x['n']],EX['GANA'][x['n']],EX['NADI'][x['n']],EX['YONI'][x['n']]))
_rsn=[]
for x in EX['ms']:
    if RAS[x['r']] not in _rsn:_rsn.append(RAS[x['r']])
bst2+='<div class="br" style="display:block;background:#fff3cf;font-size:19px;font-weight:800;color:#8a1630;text-align:center;line-height:1.35">✍ आज के नामाक्षर : '+' · '.join(_sy)+'</div>'
bst2+='<div class="br" style="display:block;font-size:17px;font-weight:700;color:#3a1520;line-height:1.35">'+'<br>'.join(_gl)+'</div>'
pst='';pst2=''
for x in EX['ls']:
    pn=paya(x['h']);pst+='<div class="sc3"><small>%s</small><b>%s</b><u style="background:%s">%s</u></div>'%(H(x['a']),RAS[x['l']],PCOL[pn],pn)
    pst2+='<div class="pc"><small>%s</small><b>%s</b><u style="background:%s">%s</u></div>'%(H(x['a']),RAS[x['l']],PCOL[pn],pn)
GR=[('☉','सूर्य',g['सूर्य']),('☽','चंद्र',moon_line),('♂','मंगल',g['मंगल']),('☿','बुध',g['बुध']),('♃','गुरु',g['गुरु']),('♀','शुक्र',g['शुक्र']),('♄','शनि',g['शनि']),('☊','राहु',g['राहु']),('☋','केतु',g['केतु']),('♇','प्लूटो',g['प्लूटो']),('♆','नेपच्यून',g['नेपच्यून']),('⛢','हर्षल',g['हर्षल'])]
RA=['मेष','वृष','मिथुन','कर्क','सिंह','कन्या','तुला','वृश्चिक','धनु','मकर','कुंभ','मीन']
import math
cx=cy=100;wheel=''
for i,r in enumerate(RA):
    a0=math.radians(i*30-90);a1=math.radians((i+1)*30-90);R=96;r0=52
    pts=[(cx+R*math.cos(a0),cy+R*math.sin(a0)),(cx+R*math.cos(a1),cy+R*math.sin(a1)),(cx+r0*math.cos(a1),cy+r0*math.sin(a1)),(cx+r0*math.cos(a0),cy+r0*math.sin(a0))]
    col='#fff3cf' if i%2==0 else '#f6d98a'
    wheel+='<path d="M%.1f %.1f A%d %d 0 0 1 %.1f %.1f L%.1f %.1f A%d %d 0 0 0 %.1f %.1f Z" fill="%s" stroke="#8a1c2f" stroke-width="1.2"/>'%(pts[0][0],pts[0][1],R,R,pts[1][0],pts[1][1],pts[2][0],pts[2][1],r0,r0,pts[3][0],pts[3][1],col)
    am=math.radians(i*30+15-90);tx=cx+74*math.cos(am);ty=cy+74*math.sin(am)
    wheel+='<text x="%.1f" y="%.1f" font-size="11" font-weight="700" fill="#7a1a2c" text-anchor="middle" dominant-baseline="middle">%s</text>'%(tx,ty,r)
wheel+='<circle cx="100" cy="100" r="50" fill="#ffd978" stroke="#8a1c2f" stroke-width="2"/><circle cx="100" cy="100" r="30" fill="#e8892b"/><text x="100" y="101" font-size="34" fill="#fff6d8" text-anchor="middle" dominant-baseline="middle">☉</text>'
svgw='<svg viewBox="0 0 200 200" width="250" height="250">%s</svg>'%wheel
PHAL={'चर':'यात्रा व चल कार्य','लाभ':'धन-लाभ, व्यापार','अमृत':'सर्वकार्य सिद्ध','शुभ':'मांगलिक कार्य'}
cho=''.join('<div class="cc"><b>%s</b><span>%s से<br>%s तक</span><em>%s</em></div>'%(x['n'],x['a'],x['b'],PHAL.get(x['n'],'')) for x in good)
yoglist=''.join('<div class="yg"><b>%s</b><span>%s</span></div>'%(a,b.replace('सूर्योदय से ','सूर्योदय से ').replace('(अगले दिन)','(अगले दिन)')) for a,b in d['yg'])
def row(ic,k,v): return '<div class="r"><i>%s</i><b>%s</b><span>%s</span></div>'%(ic,k,v)
inf=''.join([row('⬠','पंचक',rows['पंचक'].replace('आज नहीं है','आज पंचक नहीं है।')),row('✋','भद्रा',bh_txt),row('🔥','अग्निवास',('आज '+rows['अग्निवास'].replace('पर','में')+' रहेगा।' if 'आकाश' in rows['अग्निवास'] else rows['अग्निवास'])+' ('+tm(tithi)+' बजे तक)'),row('➤','दिशाशूल',rows['दिशाशूल'].replace('आज ','आज ')+' है।'+_dsu(wd)),row('🪔','कल्याणक',rows['कल्याणक'])])
yogs_gm=[a for a,b in d['yg']]
ganda=row('◎','गंडमूल','दिन-रात है।') if len(d['yg'])>=2 else ''
LORD={'सोमवार':'चंद्र','मंगलवार':'मंगल','बुधवार':'बुध','गुरुवार':'गुरु','शुक्रवार':'शुक्र','शनिवार':'शनि','रविवार':'सूर्य'}
_av=[];_wn=''
_blk=[]
for _k,_v in ash.items():
    if _k in('राहुकाल','गुलिक','यमगंड','दुर्मुहूर्त'):
        try:
            _a,_b=trange(_v);_blk.append((mins(_a),mins(_b)))
        except Exception: pass
def _free(w0,w1):
    cur=[(max(w0,mins(sr)),min(w1,mins(ss)))]
    for b0,b1 in _blk:
        nx=[]
        for z0,z1 in cur:
            if b1<=z0 or b0>=z1: nx.append((z0,z1))
            else:
                if b0>z0: nx.append((z0,b0))
                if b1<z1: nx.append((b1,z1))
        cur=nx
    return [z for z in cur if z[1]-z[0]>=15]
_wins=[]
for key,label in MU_SHOW:
    e=EX['mu'][key];fr=[]
    for a0,b0 in e['w']:
        fr+=_free(sn(a0),sn(b0))
    if fr:
        _av.append(label.split(' /')[0]);_wins.append(fr)
if _wins:
    _wn=', '.join(H(x0)+'–'+H(x1) for x0,x1 in _wins[0][:3])
MUH=(' व '.join(_av)+' '+_wn+''+'; अन्य नहीं।') if _av else 'आज कोई मुहूर्त नहीं।'
import subprocess as _sp,json as _j
_tdp=_sp.run([sys.executable,HERE+'/td.py',str(Y),str(M),str(D)],capture_output=True,text=True).stdout
_td=_j.loads(_tdp)
import re as _r
_c=_td['cells'];_h=_td['html2']
_mn=_r.search(r'font-weight:700">([^<]+)</span>',_h).group(1)
_ts=_r.findall(r'<b>([^<]+)</b> — ([^<]+)',_h)
_jt=_mn+' · '+_ts[0][0].split()[-1]+' '+_ts[0][1].replace('सूर्योदय से ','').replace(' तक','')+' तक'
_pp=(_c[3].split('🌿')[1].split('🌸')[0].replace(_td.get('parv',''),'').strip() if '🌿' in _c[3] else '')
parv=_td.get('parv','') or ''
PARVT_=parv
HIND=''
try:
    HIND=(dict(d['info']['rows']).get('हिंदू व्रत','') or '').replace('; ',' · ')
except Exception: HIND=''
_w=_mn.split();_t0=_ts[0][0];_nxt=_ts[1][0] if len(_ts)>1 else ''
_ends=_ts[0][1].replace('सूर्योदय से ','').strip()
_kal=[x.strip() for x in _td.get('kal','').split(';') if x.strip()]
_ptxt=_td.get('parv','')
_tn=_t0.split()[-1]
if _pp:
    _nm='संयम, हरी सब्ज़ी का त्याग, सामायिक व स्वाध्याय'
    if ('अष्टमी' in _pp or 'चतुर्दशी' in _pp): _nm='प्रोषधोपवास/एकासना यथाशक्ति · '+_nm
else: _nm='देव-दर्शन, पूजन व स्वाध्याय'
if _kal: _nm='जिनेन्द्र पूजन-अभिषेक, यथाशक्ति व्रत/दान · '+_nm
_why=''
if _kal:
    _why='<div class="jk"><b>🌸 आज कल्याणक :</b> '+' &nbsp;|&nbsp; '.join(_kal)+'<br><span>क्यों : परंपरा में यह कल्याणक '+_w[0]+' '+_t0+' को माना जाता है (दिगंबर परंपरा, उदया तिथि)</span></div>'
else:
    if (PARVT_ and PARVT_!='आज कोई नहीं है।') or HIND:
        _why='<div class="jk jk0"><b>🌸 कल्याणक :</b> आज किसी तीर्थंकर का कल्याणक नहीं है</div>'
    else:
        _why='<div class="jk jk0"><b>🌸 कल्याणक व पर्व :</b> आज कोई कल्याणक या पर्व/त्यौहार नहीं है</div>'
BAN='<div class="jwrap"><div class="jb"><div class="jl">🪔<br>जैन तिथि<br>दर्पण</div><div class="jm"><b>%s %s (%s)</b><span>सूर्योदय से %s%s</span></div><div class="jr">%s%s</div></div>%s<div class="jn"><b>📿 आज का नियम :</b> %s</div></div>'%(_w[0],_t0,_w[2] if len(_w)>2 else '',_ends,(' · फिर '+_nxt) if _nxt else '','<em>🌿 पंच-पर्व तिथि · हरी तिथि</em>' if _pp else '',('<em class="pq">🪔 '+PARVT_+'</em>' if PARVT_ and PARVT_!='आज कोई नहीं है।' else '')+('<em class="pq">🔱 हिंदू पर्व : '+HIND+'</em>' if HIND else ''),_why,_nm)
PARVT=PARVT_
RASA={'रविवार':'नमक (खारे पदार्थ)','सोमवार':'हरे फल व सब्ज़ियाँ','मंगलवार':'मीठा','बुधवार':'घी','गुरुवार':'दूध व उससे बने पदार्थ','शुक्रवार':'दही (खट्टे पदार्थ)','शनिवार':'तेल (तेल में बने पदार्थ)'}
JAAP={'रविवार':'ॐ ह्रीं णमो सिद्धाणं ॐ ह्रीं श्रीं अर्हम श्री पद्मप्रभवे नमः मम सूर्य ग्रह शांति कुरु कुरु स्वाहा।','सोमवार':'ॐ ह्रीं णमो अरहंताणं ॐ ह्रीं श्रीं अर्हम श्री चन्द्रप्रभवे नमः मम चन्द्र ग्रह शांति कुरु कुरु स्वाहा।','मंगलवार':'ॐ ह्रीं णमो सिद्धाणं ॐ ह्रीं श्रीं अर्हम श्री वासुपूज्य स्वामिने नमः मम मंगल ग्रह शांति कुरु कुरु स्वाहा।','बुधवार':'ॐ ह्रीं णमो उवज्झायाणं ॐ ह्रीं श्रीं अर्हम श्री शांतिनाथाय नमः मम बुध ग्रह शांति कुरु कुरु स्वाहा।','गुरुवार':'ॐ ह्रीं णमो आयरियाणं ॐ ह्रीं श्रीं अर्हम श्री ऋषभनाथाय नमः मम गुरु ग्रह शांति कुरु कुरु स्वाहा।','शुक्रवार':'ॐ ह्रीं णमो अरहंताणं ॐ ह्रीं श्रीं अर्हम श्री सुविधिनाथाय नमः मम शुक्र ग्रह शांति कुरु कुरु स्वाहा।','शनिवार':'ॐ ह्रीं णमो लोए सव्व साहुणं ॐ ह्रीं श्रीं अर्हम श्री मुनिसुव्रत स्वामिने नमः मम शनि ग्रह शांति कुरु कुरु स्वाहा।'}
_wk=wd.split()[0] if wd else ''
if _wk in RASA: BAN=BAN[:-6]+'<div class="jn"><b>🍃 आज का रस-त्याग :</b> %s</div><div class="jn" style="font-size:20px"><b>📿 वार का मंत्र-जाप (21 बार) :</b> %s</div></div>'%(RASA[_wk],JAAP[_wk])
def _fh(x):
    h=int(x);mi=int(round((x-h)*60))
    if mi==60:h+=1;mi=0
    return '%02d:%02d'%(h%24,mi)+(' (अगले दिन)' if h>=24 else '')
def _fs(L):
    return ', '.join(('सूर्योदय से ' if a<0 else _fh(a)+' से ')+_fh(b)+' तक' for a,b in L)
EX2=d.get('ex2',{'gm':[],'dp':[],'tp':[],'cm':None})
_gm=row('◎','गंडमूल','है — '+_fs(EX2['gm']) if EX2['gm'] else 'आज नहीं है।')
_pk=rows['पंचक'];_pk=('आज पंचक नहीं है।' if 'नहीं' in _pk else _pk)
_bhr=rows['भद्रा']
if 'नहीं' in _bhr: _bh='आज भद्रा नहीं है।'
elif 'अगले दिन' in _bhr and len(mt)>1: _bh='आज दिन में भद्रा नहीं · %s से अगले दिन %s तक'%(hm(' '.join(mt[0])),hm(' '.join(mt[1])))
else: _bh=bh_txt
import swisseph as _swe
def _elong(j): return (_swe.calc_ut(j,1)[0][0]-_swe.calc_ut(j,0)[0][0])%360
def _tend(deg,jd0):
    a=jd0;b=jd0+3
    for _ in range(50):
        m=(a+b)/2
        if ((_elong(m)-deg+180)%360-180)<0:a=m
        else:b=m
    return (m-jd0)*24
_jd0=_swe.julday(Y,M,D,0)-5.5/24
_h=int(sr[:2])+int(sr[3:])/60 if False else 6.9
_e1=(int(_elong(_jd0+_h/24)//6)+1)*6
def _hh(h): return '%02d:%02d'%(int(h*60)//60,int(h*60)%60)
_kar2_end=_hh(_tend(_e1+6,_jd0))
_t1=(int(_elong(_jd0+_h/24)//12)+1)*12
_t2_end=_tend(_t1+12,_jd0)
_tn_next=int(_t1//12)+1   # next tithi number (1..30)
_wdn={'रविवार':1,'सोमवार':2,'मंगलवार':3,'बुधवार':4,'गुरुवार':5,'शुक्रवार':6,'शनिवार':7}.get(wd,1)
_av_next=['पृथ्वी','आकाश','पाताल','पृथ्वी'][(_tn_next+_wdn+1)%4] if False else {0:'पृथ्वी',3:'पृथ्वी',1:'आकाश',2:'पाताल'}[(_tn_next+_wdn+1)%4]
_SJ={'रविवार':'स्थिर','सोमवार':'चर','मंगलवार':'उग्र','बुधवार':'सम','गुरुवार':'लघु','शुक्रवार':'मृदु','शनिवार':'तीक्ष्ण'}
_SJK={'बुधवार':' · वाणिज्य हेतु प्रशस्त','गुरुवार':' · विद्यारंभ हेतु प्रशस्त','शनिवार':' · शल्यक्रिया हेतु उत्तम'}
_fm=lambda m:'%02d:%02d'%(m//60%24,m%60)
_mid=(_ssm+(_srm+1440))//2
_KAL=row('🕰','दिन के काल','उषा '+_fm(_srm-96)+'–'+_fm(_srm)+' · प्रातः '+_fm(_srm)+'–'+_fm(_srm+72)+' · सायं '+_fm(_ssm-72)+'–'+_fm(_ssm)+' · प्रदोष '+_fm(_ssm)+'–'+_fm(_ssm+144)+' · निशीथ '+_fm(_mid-24)+'–'+_fm(_mid+24))
_TNM={'प्रतिपदा':1,'द्वितीया':2,'तृतीया':3,'चतुर्थी':4,'पंचमी':5,'षष्ठी':6,'सप्तमी':7,'अष्टमी':8,'नवमी':9,'दशमी':10,'एकादशी':11,'द्वादशी':12,'त्रयोदशी':13,'चतुर्दशी':14,'पूर्णिमा':15,'अमावस्या':15}
_MYT={'रविवार':[1,6,11],'सोमवार':[2,7,12],'मंगलवार':[1,6,11],'बुधवार':[3,8,13],'गुरुवार':[4,9,14],'शुक्रवार':[2,7,12],'शनिवार':[5,10,15]}
_mrt=''
if wd in _MYT:
    _e0=mins(tm(tithi));_win=[]
    _n0=_TNM.get(tithi['v'].split()[-1]);_n1=_TNM.get(_nxt) if _nxt else None
    if _n0 in _MYT[wd]:_win.append((_srm,_e0,tithi['v'].split()[-1]))
    if _n1 and _n1 in _MYT[wd]:_win.append((_e0,1440+_srm,_nxt))
    _fx=lambda m:('कल ' if m>=1440 else '')+_fm(m)
    _tx=' · '.join(('%s–%s'%(_fx(a_),_fx(b_) if b_<1440+_srm else 'कल सूर्योदय तक'))+' ('+wd[:-3]+' × '+n_+')' for a_,b_,n_ in _win) if _win else 'आज नहीं है।'
    _mrt=row('☠','मृत्यु योग',_tx)
inf=''.join([row('📅','वार',wd+' (स्वामी: '+LORD.get(wd,'')+')'),row('🔖','वार संज्ञा',_SJ.get(wd,'')+' संज्ञक'+_SJK.get(wd,'')),row('⬠','पंचक',_pk),row('✋','भद्रा',_bh),_gm,_mrt,row('🔥','अग्निवास',rows['अग्निवास'].replace(' पर',' में')+' · '+tm(tithi)+' बजे तक'+((', फिर '+_av_next+' में '+_hh(_t2_end)+' बजे तक') if _tend(_t1,_jd0)<24 else '')),row('➤','दिशाशूल',rows['दिशाशूल'].replace('आज ','').replace(' दिशा में','').replace(' में है','')+_dsu(wd).replace('णमोकार स्मरण करें','णमोकार स्मरण')),row('💍','मुहूर्त',MUH)])
def fv(name,v,s,nx):
    return '<div class="f"><b>%s :</b><span>%s %s बजे तक%s</span></div>'%(name,v,tm({'s':s}) if False else s,(', फिर '+nx) if nx else '')

five_html=''.join([
])
yk_html=''.join(['<div class="f"><b>योग :</b><span>%s %s बजे तक, फिर %s</span></div>'%(yog['v'],tm(yog),y_next),
 '<div class="f"><b>करण :</b><span>%s %s बजे तक, फिर %s</span></div>'%(kar['v'],tm(kar),k_next+(' '+_kar2_end+' बजे तक' if _tend(_e1,_jd0)<24 else ''))])
import re as _re
_mt=_re.search(r'(\d\d:\d\d)',moon_line);_mr=[x for x in RAS if x in moon_line]
grah_html=''.join('<div class="gc"><small>%s %s</small><b>%s</b>%s</div>'%(ic,n,('/'.join(_mr[:1]) if n=='चंद्र' else v),('<em>%s से %s</em>'%(EX2['cm'][0],RAS[EX2['cm'][1]]) if n=='चंद्र' and EX2.get('cm') else '')) for ic,n,v in GR)
HTML='''<!doctype html><html lang="hi"><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;700;800&family=Noto+Serif+Devanagari:wght@700;800&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;font-family:'Noto Sans Devanagari',sans-serif;color:#4a1020;background:#fbf0d4}
.page{width:1080px;height:%PH%px;position:relative;overflow:hidden;background:radial-gradient(circle at 50% 30%,#fff8e0,#f8e6b6)}
.hdr{height:215px;position:relative;display:flex;border-bottom:5px solid #b8862b;background:#6a0f22}
.lg{width:210px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#7d1228,#4f0816)}
.lg img{width:176px;height:176px;border-radius:34px;background:radial-gradient(circle at 50% 35%,#fffefa 0%,#fff6dd 70%,#f7e2a8 100%);border:4px solid #e6bb55;box-shadow:0 0 0 4px #7d1228,0 0 0 7px #c9972b,0 6px 14px #00000055;padding:12px;object-fit:contain;box-sizing:border-box}
.tt{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;background:linear-gradient(135deg,#8a1630,#5a0b1b);border-left:4px solid #e6bb55;border-right:4px solid #e6bb55;text-align:center;padding:0 10px}
.tt .n{font-family:'Noto Serif Devanagari',serif;font-size:48px;font-weight:800;color:#ffe08a;line-height:1.15;text-shadow:0 3px 0 #3a0610}
.tt .s{font-size:27px;color:#fff;font-weight:600;margin-top:6px}
.tt .s2{margin-top:6px;font-size:24px;color:#ffd978;font-weight:700;border:2px solid #e6bb55;border-radius:30px;padding:2px 26px;background:#4a0914}
.sc{width:300px;position:relative;background:linear-gradient(#ffd37a 0%,#ff9b52 45%,#d9507a 75%,#5b2a6e 100%);overflow:hidden}
.sun{position:absolute;left:100px;top:96px;width:100px;height:100px;border-radius:50%;background:radial-gradient(circle,#fffbe6 30%,#ffe27a 60%,rgba(255,226,122,0) 72%)}
.hill{position:absolute;left:0;right:0;bottom:50px;height:48px;background:#3b1a4d;clip-path:polygon(0 100%,0 55%,18% 30%,34% 55%,52% 20%,70% 52%,86% 28%,100% 50%,100% 100%)}
.wat{position:absolute;left:0;right:0;bottom:0;height:56px;background:repeating-linear-gradient(#e9718f 0 6px,#c24b78 6px 12px)}
.bird{position:absolute;color:#4a1020;font-size:22px}
.row1{display:flex;gap:14px;padding:16px 22px 0;align-items:stretch}
.sam{width:275px;flex-shrink:0;border:3px solid #c99a3a;border-radius:20px;background:#fff7e0;text-align:center;padding:10px 4px;font-size:20px;white-space:nowrap;font-weight:800;color:#7a1a2c;line-height:1.4;display:flex;flex-direction:column;justify-content:center}
.mid{flex:1;text-align:center}
.date{white-space:nowrap;background:linear-gradient(#8a1630,#5a0b1b);color:#ffe08a;font-size:30px;font-weight:800;border-radius:16px;border:3px solid #e6bb55;padding:6px 10px}
.wish{white-space:nowrap;margin-top:14px;font-size:31px;font-weight:800;color:#b3261e}
.ar{display:flex;gap:8px;align-items:flex-start}.ar+.ar{margin-top:8px;padding-top:8px;border-top:2px dotted #c99a3a}.ar span:first-child{white-space:nowrap}.ayn{width:312px;flex-shrink:0;display:flex;flex-direction:column;justify-content:center;border:3px solid #c99a3a;border-radius:20px;background:#fff7e0;padding:10px 12px;font-size:24px;font-weight:700;color:#4a1020;line-height:1.5}
.ayn .sr1{display:flex;justify-content:space-between;gap:8px}.ayn .sr1 .ar{margin:0!important;padding:0!important;border:0!important;font-size:17px!important;white-space:nowrap}
.ayn .ar{font-size:20px;line-height:1.35}.ayn .ar+.ar{margin-top:4px;padding-top:4px}.smg{display:grid;grid-template-columns:1fr 1fr;column-gap:10px;row-gap:2px;margin-top:6px;padding-top:6px;border-top:2px dotted #c99a3a;font-size:16px;font-weight:700;line-height:1.35}.smg div{display:flex;justify-content:space-between;gap:4px}.smg b{white-space:nowrap}
.cols{display:flex;gap:14px;padding:16px 22px 0}
.box{border:3px solid #c99a3a;border-radius:18px;background:#fffaf0;overflow:hidden}
.box h2{background:linear-gradient(#8a1630,#5a0b1b);color:#ffe08a;font-size:29px;font-weight:800;text-align:center;padding:5px 6px}
.c1{width:372px}.c2{width:330px}.c3{flex:1}
.f{padding:8px 12px;border-bottom:1.5px dotted #d9b968;font-size:24px;line-height:1.3;display:flex;gap:8px}
.f b{color:#8a1630;font-weight:800;white-space:nowrap}
.f span{font-weight:700;color:#3a1520}
.yg{padding:7px 12px;border-bottom:1.5px dotted #d9b968;font-size:24px;line-height:1.3}
.yg b{display:block;color:#8a1630;font-weight:800;font-size:27px}
.yg span{font-weight:700;color:#3a1520;font-size:23px}
.r{display:flex;gap:8px;align-items:baseline;padding:4px 10px;border-bottom:1.5px dotted #d9b968;font-size:21px;line-height:1.3}
.r i{font-style:normal;width:30px;text-align:center;flex:none}
.r b{color:#8a1630;font-weight:800;white-space:nowrap}.r span{font-weight:700;color:#3a1520}
.row3{display:flex;gap:12px;padding:14px 22px 0}
.mini{border:3px solid #c99a3a;border-radius:18px;background:#fffaf0;text-align:center;overflow:hidden}
.mini h3{background:linear-gradient(#8a1630,#5a0b1b);color:#ffe08a;font-size:27px;font-weight:800;padding:4px}
.mini p{font-size:28px;font-weight:800;color:#3a1520;padding:8px 6px;line-height:1.3}
.ch{flex:1;border:3px solid #c99a3a;border-radius:18px;background:#fffaf0;overflow:hidden}
.ch h3{background:linear-gradient(#8a1630,#5a0b1b);color:#ffe08a;font-size:27px;font-weight:800;text-align:center;padding:4px}
.ccs{display:flex}.cc{flex:1;text-align:center;border-left:2px solid #d9b968}.cc:first-child{border:0}
.cc b{display:block;background:#fbe7ae;color:#7a1a2c;font-size:26px;font-weight:800;padding:3px}
.cc span{display:block;font-size:19px;font-weight:700;padding:6px 2px;line-height:1.25;color:#3a1520}
.gr{display:flex;gap:16px;padding:14px 22px 0}
.gt{flex:1;border:3px solid #c99a3a;border-radius:18px;background:#fffaf0;overflow:hidden}
.gt h2{background:linear-gradient(#8a1630,#5a0b1b);color:#ffe08a;font-size:29px;font-weight:800;text-align:center;padding:5px}
.gg{display:grid;grid-template-columns:1fr 1fr 1fr;column-gap:12px;padding:6px 14px}
.g{display:flex;align-items:baseline;gap:8px;font-size:22px;padding:4px 0;border-bottom:1.5px dotted #e2c985;line-height:1.25}
.g i{font-style:normal;width:30px;text-align:center;color:#c0611b;flex:none}.g b{color:#8a1630;font-weight:800;min-width:70px}.g span{font-weight:700;color:#3a1520}
.wh{width:270px;display:flex;align-items:center;justify-content:center}
.r2{display:flex;gap:14px;padding:14px 22px 0}
.bx{flex:1;border:3px solid #c99a3a;border-radius:18px;background:#fffaf0;overflow:hidden}
.bx h3{font-size:28px;font-weight:800;text-align:center;padding:5px;color:#ffe08a}
.bx.gdh h3{background:linear-gradient(#2f6b2a,#1d4a1a)}.bx.bdh h3{background:linear-gradient(#a3202f,#6a0f22)}
.tr{display:flex;justify-content:space-between;gap:8px;padding:9px 14px;border-bottom:1.5px dotted #d9b968;font-size:24px}
.tr b{font-weight:800;color:#8a1630}.tr span{font-weight:800;color:#3a1520}
.sunrow{display:flex;border-bottom:2px solid #d9b968;background:#fff3cf}
.sunrow div{flex:1;text-align:center;padding:8px 2px;border-left:2px solid #e2c985}.sunrow div:first-child{border:0}
.sunrow small{display:block;font-size:18px;font-weight:700;color:#a0651b}.sunrow b{white-space:nowrap;font-size:21px;font-weight:800;color:#7a1a2c}
.chn{margin:14px 22px 0;border:3px solid #c99a3a;border-radius:18px;background:#fffaf0;overflow:hidden}
.chn h3{background:linear-gradient(#8a1630,#5a0b1b);color:#ffe08a;font-size:27px;font-weight:800;text-align:center;padding:4px}
.ncs{display:flex}.nc{flex:1;text-align:center;border-left:2px solid #fffaf0;padding:6px 1px}.nc:first-child{border:0}
.nc b{display:block;font-size:24px;font-weight:800}.nc span{display:block;font-size:18px;font-weight:700;line-height:1.25}
.nc.gd{background:#f6e29a;color:#5a3a00}.nc.bd{background:#7a1a2c;color:#fff}.nc.nt{background:#e9d5a1;color:#3a1520}
.leg{font-size:20px;text-align:center;padding:4px;color:#7a1a2c;font-weight:700}
.ft{position:absolute;left:0;right:0;bottom:0;height:128px;background:linear-gradient(#6a0f22,#4a0914);border-top:5px solid #b8862b;display:flex;align-items:center;justify-content:space-between;padding:0 34px;color:#fff}
.ft .a{font-size:30px;font-weight:800;color:#ffe08a;line-height:1.35}.ft .a small{display:block;font-size:24px;color:#fff;font-weight:600}
.ft .b{text-align:right;font-size:30px;font-weight:800;line-height:1.4;color:#ffe08a}.ft .b small{display:block;font-size:24px;color:#fff;font-weight:600}

.sec{margin:14px 22px 0;border:3px solid #c99a3a;border-radius:18px;background:#fffaf0;overflow:hidden}
.sec h3{background:linear-gradient(#8a1630,#5a0b1b);color:#ffe08a;font-size:27px;font-weight:800;text-align:center;padding:5px}
.sec .nt{font-size:20px;font-weight:700;color:#7a1a2c;text-align:center;padding:6px 10px;background:#fff3cf}
.mg{display:grid;grid-template-columns:1fr 1fr;gap:0 14px;padding:6px 14px}
.mu{display:flex;justify-content:space-between;align-items:baseline;gap:8px;padding:8px 2px;border-bottom:1.5px dotted #e2c985;font-size:23px}
.mu span{font-weight:800;color:#3a1520}.mu em{font-style:normal;font-weight:800;font-size:22px;text-align:right}.mu small{font-size:18px;font-weight:700;color:#a3202f;display:block}
.mu.ok span{color:#1d5a1a}.mu.ok em{color:#1d5a1a}.mu.no span,.mu.no em{color:#8c7a6b;font-weight:700}
.bt{width:100%;border-collapse:collapse;font-size:21px}.bt th{background:#fbe7ae;color:#7a1a2c;font-weight:800;padding:6px 4px;border:1.5px solid #e2c985}
.bt td{padding:6px 6px;border:1.5px solid #e2c985;font-weight:700;color:#3a1520;vertical-align:middle;text-align:center}
.bt td small{display:block;font-size:16px;font-weight:600;color:#7a5a3a}.bt .sy{font-size:30px;font-weight:800;color:#8a1630}
.bt .gm{color:#a3202f;font-size:19px}.bt td.l{text-align:left;color:#1d5a1a;font-weight:800;white-space:nowrap}.bt .gm.n{color:#1d5a1a}
.lg2{display:grid;grid-template-columns:1fr 1fr;gap:0 14px;padding:6px 14px 8px}
.lt{display:flex;gap:0}.lt table{flex:1}.bt .l2{color:#8a1630;font-weight:800}.bt u{text-decoration:none;color:#fff;font-weight:800;font-size:18px;border-radius:12px;padding:1px 12px;white-space:nowrap}
.lp{display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1.5px dotted #e2c985;font-size:21px}
.lp span{font-weight:700;color:#3a1520;width:150px}.lp b{font-weight:800;color:#8a1630;width:78px}
.lp u{text-decoration:none;color:#fff;font-weight:800;font-size:18px;border-radius:12px;padding:1px 10px}
.two{display:flex;gap:0;align-items:stretch;margin:14px 22px 0}.two .sec{margin:0;flex:1}.two .sec:first-child{flex:1.35;margin-right:14px}.two .bt{font-size:20px}.two .bt td{padding:5px 4px}.two .bt .gm{font-size:17px}.two .sy{font-size:28px}.two .nt{font-size:18px}.two .sec h3{font-size:24px}
.two .sec{display:flex;flex-direction:column}.two .sec .bt{flex:1 1 auto}.two .sec .nt:last-child{margin-top:auto}.two .bt td{padding:3px 3px;font-size:19px}.two .bt th{padding:4px 3px;font-size:19px}.two .bt u{font-size:16px;padding:0 10px}.two .bt .gm{font-size:17px;white-space:nowrap}.two .sec h3{font-size:23px;padding:3px}.two .sy{font-size:24px}.two .nt{font-size:17px;padding:4px 6px}.two .sec .bt{flex:0 0 auto}.two .sec .nt:last-child{margin-top:0}
.two .sec:first-child .bt{flex:1 1 auto}.two .sec:first-child .bt td{font-size:21px}.two .sec:first-child .bt .gm{font-size:18px}.two .sec:first-child .bt .sy{font-size:30px}
.two .sec:first-child{margin-right:0}.two .sec:first-child .bt td{font-size:23px;padding:7px 6px}.two .sec:first-child .bt th{font-size:21px}.two .sec:first-child .bt .gm{font-size:21px}.two .sec:first-child .bt .sy{font-size:34px}.two .sec h3{font-size:26px}.two .nt{font-size:20px}
.strip{display:flex}.sc2{flex:1;text-align:center;border-left:2px solid #e2c985;padding:6px 3px}.sc2:first-child{border:0}.sc2 small{display:block;font-size:19px;font-weight:700;color:#7a5a3a}.sc2 b{display:block;font-size:20px;font-weight:800;color:#3a1520;line-height:1.25}.sc2 i{display:block;font-style:normal;font-size:30px;font-weight:800;color:#8a1630}.sc2 em{display:block;font-style:normal;font-size:17px;font-weight:700;color:#a3202f;line-height:1.2}\n.sc3{flex:1;text-align:center;border-left:2px solid #e2c985;padding:5px 0;min-width:0}.sc3:first-child{border:0}.sc3 small{display:block;font-size:19px;font-weight:700;color:#7a5a3a}.sc3 b{display:block;font-size:19px;font-weight:800;color:#8a1630;padding:2px 0}.sc3 u{text-decoration:none;display:inline-block;color:#fff;font-size:17px;font-weight:800;border-radius:10px;padding:1px 5px}\n.sc4{flex:1;text-align:center;border-left:2px solid #e2c985;padding:8px 2px}.sc4:first-child{border:0}.sc4 b{display:block;font-size:21px;font-weight:800;color:#8a1630}.sc4 span{display:block;font-size:19px;font-weight:800;color:#2a1a1a;margin-top:2px}
.r2 .bx{flex:1}
.dn{display:flex;gap:12px;padding:14px 22px 0}.dn .ch{flex:5}.dn .chn{flex:8;margin:0}.dn h3{font-size:24px!important}.dn .cc b{font-size:22px}.dn .cc span{font-size:17px;padding:5px 1px}.dn .nc b{font-size:21px}.dn .nc span{font-size:17.5px}.dn .leg{font-size:18px}
.gc{flex:1;text-align:center;border-left:2px solid #e2c985;padding:6px 0;min-width:0}.gc:first-child{border:0}.gc small{display:block;font-size:17px;font-weight:700;color:#7a5a3a}.gc b{display:block;font-size:21px;font-weight:800;color:#8a1630;margin-top:2px}.gc em{display:block;font-style:normal;font-size:15px;font-weight:700;color:#3a1520}
.ms{white-space:nowrap;margin-top:6px;font-size:19px;font-weight:800;color:#7a1a2c;line-height:1.35}.wish{margin-top:10px!important}
.pv{flex:1;display:flex;align-items:stretch}.pv h3{width:300px;display:flex;align-items:center;justify-content:center;font-size:26px}.pv p{flex:1;font-size:27px;color:#b3261e;display:flex;align-items:center;justify-content:center;padding:8px}
.mo2{border-top:1.5px solid #e2c985!important}.mo2 small{font-size:15px}.dn .cc em{display:block;font-style:normal;font-size:14px;font-weight:800;color:#8a1630;line-height:1.2;padding:4px 3px 6px;background:#fff6dc;border-top:1px dashed #d9b968}
.dn .chn{display:flex;flex-direction:column}.dn .ncs{flex:1;display:flex;align-items:stretch}.dn .nc{display:flex;flex-direction:column;justify-content:center}
.r2{gap:12px}.r2 .sc4 b{font-size:19px}.r2 .sc4 span{font-size:17px}
.jwrap{margin:14px 22px 0;border:3px solid #c9972b;border-radius:16px;background:linear-gradient(90deg,#fff3cf,#ffe39a);overflow:hidden}.jb{display:flex;align-items:center}.jk,.jn{padding:7px 20px;font-size:22px;font-weight:700;color:#3a1a10;border-top:2px solid #e2c985;line-height:1.4}.jk b{color:#1a4f8a}.jk span{font-size:19px;font-weight:700;color:#5a3a20}.jk0{font-size:20px;color:#6a5030}.jk0 b{color:#6a5030}.jn b{color:#7a0f24}.jn small{font-size:17px;color:#7a5a3a;font-weight:700}.jl{background:linear-gradient(180deg,#8a1630,#5e0e20);color:#ffe9a8;font-weight:800;font-size:23px;line-height:1.3;text-align:center;padding:12px 20px;align-self:stretch;display:flex;flex-direction:column;justify-content:center}.jm{flex:1;padding:8px 22px}.jm b{display:block;font-size:35px;color:#7a0f24;line-height:1.25}.jm span{display:block;font-size:23px;font-weight:700;color:#4a2a10;margin-top:2px}.jr{padding:8px 18px;text-align:right}.jr em{display:block;font-style:normal;font-size:21px;font-weight:800;color:#1f5e1f;line-height:1.5}.jr em.pq{color:#a3202f}
.t2{display:flex;gap:12px;margin:14px 22px 0}.t2 .sec{margin:0}.t2 .sL{flex:0 0 440px;display:flex;flex-direction:column}.t2 .sR{flex:1}.t2 h3{font-size:24px}.bw{flex:1;display:flex;flex-direction:column}.br{flex:1;display:flex;align-items:center;gap:8px;padding:4px 10px;border-top:1.5px dotted #d9b968}.br:first-child{border:0}.br small{width:132px;font-size:17px;font-weight:700;color:#7a5a3a;line-height:1.2}.br b{flex:1;font-size:19px;font-weight:800;color:#3a1520;line-height:1.2}.br i{font-style:normal;font-size:34px;font-weight:800;color:#8a1630;width:48px;text-align:center}.pg{display:grid;grid-template-columns:repeat(5,1fr)}.pc{text-align:center;padding:6px 0;border-left:2px solid #e2c985;border-top:2px solid #e2c985;min-width:0}.pc:nth-child(5n+1){border-left:0}.pc:nth-child(-n+5){border-top:0}.pc small{display:block;font-size:18px;font-weight:700;color:#7a5a3a}.pc b{display:block;font-size:20px;font-weight:800;color:#8a1630;padding:1px 0 3px}.pc u{text-decoration:none;display:inline-block;color:#fff;font-size:16px;font-weight:800;border-radius:10px;padding:1px 8px}
.t2{margin-top:10px}.t2 .br{flex:1 1 auto;padding:3px 10px;gap:6px}.t2 .br small{font-size:16px}.t2 .br b{font-size:18px}.t2 .br i{font-size:30px}.t2 .sR{display:flex;flex-direction:column}.t2 .pg{flex:1;grid-auto-rows:1fr}.t2 .pc{padding:2px 0;display:flex;flex-direction:column;justify-content:center;align-items:center}.t2 .pc small{font-size:16px}.t2 .pc b{font-size:18px;padding:0 0 2px}.t2 .pc u{font-size:15px;padding:0 7px}.t2 .sL{flex:0 0 420px}.t2 h3{font-size:22px;padding:3px}
.pn{border-left:2px solid #e2c985;border-top:2px solid #e2c985;background:#fff3cf;padding:6px 8px;font-size:16px;font-weight:700;color:#7a1a2c;line-height:1.4;display:flex;align-items:center;justify-content:center;text-align:center}
.jwrap{border:4px solid #b8860b!important;background:linear-gradient(90deg,#fff6d6,#ffd873)!important;box-shadow:0 0 0 3px #fff3c4,0 6px 18px rgba(138,22,48,.35)}.jl{font-size:27px!important;padding:14px 26px!important;box-shadow:inset -4px 0 8px rgba(0,0,0,.25)}.jm b{font-size:43px!important}.jm span{font-size:26px!important;color:#3a1a10!important}.jr em{font-size:23px!important;background:#e6f4dc;border:2px solid #4a9a3a;border-radius:20px;padding:2px 14px;display:inline-block!important;margin:2px 0}.jk,.jn{font-size:24px!important;background:rgba(255,255,255,.45)}</style></head><body><div class="page">
<div class="hdr"><div class="lg"><img src="%LOGO%"></div>
<div class="tt"><div class="n">वरहिया जैन पंचांग</div><div class="s" style="font-size:27px;font-weight:800;color:#ffe08a;margin-top:0;line-height:1.2">एवं ज्योतिष वास्तु दर्शन</div><div class="s" style="font-size:22px;margin-top:2px;line-height:1.2">संपूर्ण तिथि, पर्व, मुहूर्त</div><div class="s2">दैनिक पंचांग · %CITY%</div></div>
<div class="sc"><svg viewBox="0 0 300 215" width="300" height="215" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a1a3a"/><stop offset=".38" stop-color="#d9534f"/><stop offset=".68" stop-color="#ff9e4a"/><stop offset="1" stop-color="#ffe08a"/></linearGradient><radialGradient id="sn" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fffdf0"/><stop offset=".6" stop-color="#ffe9a0"/><stop offset="1" stop-color="#ffc94d"/></radialGradient><radialGradient id="gl" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff3b0" stop-opacity=".95"/><stop offset="1" stop-color="#ffd36a" stop-opacity="0"/></radialGradient><clipPath id="cp"><rect x="0" y="0" width="300" height="165"/></clipPath></defs><rect width="300" height="215" fill="url(#sk)"/><g clip-path="url(#cp)"><circle cx="150" cy="140" r="105" fill="url(#gl)"/><g stroke="#ffe9a0" stroke-opacity=".38" stroke-width="5"><line x1="150" y1="150" x2="406.1" y2="104.9"/><line x1="150" y1="150" x2="383.7" y2="36.0"/><line x1="150" y1="150" x2="343.2" y2="-24.0"/><line x1="150" y1="150" x2="287.8" y2="-70.5"/><line x1="150" y1="150" x2="221.7" y2="-99.9"/><line x1="150" y1="150" x2="150.0" y2="-110.0"/><line x1="150" y1="150" x2="78.3" y2="-99.9"/><line x1="150" y1="150" x2="12.2" y2="-70.5"/><line x1="150" y1="150" x2="-43.2" y2="-24.0"/><line x1="150" y1="150" x2="-83.7" y2="36.0"/><line x1="150" y1="150" x2="-106.1" y2="104.9"/></g><circle cx="150" cy="140" r="47" fill="url(#sn)"/></g><path d="M0 165 L0 150 Q40 128 78 150 Q108 134 140 152 Q176 126 214 150 Q250 132 300 150 L300 215 L0 215Z" fill="#5c1f45"/><path d="M0 182 Q50 162 100 180 Q160 160 220 182 Q265 168 300 178 L300 215 L0 215Z" fill="#3e1233"/><path d="M0 200 H300 V215 H0Z" fill="#2c0b24"/><g fill="none" stroke="#4a1020" stroke-width="2.4" stroke-linecap="round"><path d="M28 40 q6 -7 12 0 q6 -7 12 0"/><path d="M70 22 q5 -6 10 0 q5 -6 10 0"/><path d="M226 48 q6 -7 12 0 q6 -7 12 0"/></g></svg></div></div>
<div class="row1"><div class="sam">श्री महावीर जन्म संवत् - %VJ%<br>श्री वीरनिर्वाण संवत् - %VN%<br>श्री विक्रमसंवत् - %VS%<br>शाके - %SH%</div>
<div class="mid"><div class="date">दिनांक : %DS%</div><div class="wish">|| आप का दिन मंगलमय हो ||</div><div class="ms">🙏 णमो अरिहंताणं · णमो सिद्धाणं<br>णमो आयरियाणं · णमो उवज्झायाणं<br>णमो लोए सव्वसाहूणं</div></div>
<div class="ayn"><div class="sr1"><div class="ar"><span>☀ सूर्य :</span><span>%AY%</span></div><div class="ar"><span>❄ ऋतु :</span><span>%RT%</span></div></div>%SUNMINI%</div></div>
%BAN%
<div class="gr"><div class="gt"><h2>सूर्योदय समय ग्रह राशि विचार</h2><div class="strip gs">%GRAH%</div></div></div>
<div class="cols">
<div class="box c1"><h2 style="font-size:26px;white-space:nowrap">होरा व दिन के काल</h2>%FIVE%</div>
<div class="box c2" style="display:flex;flex-direction:column"><h2 style="font-size:26px;white-space:nowrap">आज के योग व करण</h2>%YOGS%</div>
<div class="box c3"><h2>अन्य महत्वपूर्ण जानकारी</h2>%INF%</div></div>

<div class="r2"><div class="bx gdh"><h3>✦ शुभ समय ✦</h3><div class="strip">%SHUBH%</div></div>
<div class="bx bdh"><h3>⚠ अशुभ समय ⚠</h3><div class="strip">%AS%</div></div></div>
%BHJ%
<div class="dn"><div class="ch"><h3>दिन के शुभ चौघड़िया</h3><div class="ccs">%CHO%</div></div><div class="chn"><h3>रात्रि के चौघड़िया (सूर्यास्त से सूर्योदय)</h3><div class="ncs">%NCH%</div></div></div>
<div class="t2"><div class="sec sL"><h3>👶 आज जन्मे बालक</h3><div class="bw">%BROWS%</div></div><div class="sec sR"><h3>🪙 लग्न व पाया (समय से शुरू)</h3><div class="pg">%PGRID%</div></div></div>
<div class="ft"><div class="a">वरहिया हेल्प डेस्क<small>हर पल आपके साथ</small><small>📞 संपर्क : 9977004518</small></div><div class="b">वरहिया जैन पंचांग<small>कुंडली · मिलान · मुहूर्त · वास्तु · जैन संस्कार</small><small>ऐप संस्करण : v%VER%</small></div></div>
</div></body></html>'''
parv=rows['कल्याणक'] if 'कोई' not in rows['कल्याणक'] else 'आज कोई नहीं है।'
import datetime as _d3
_TN={'प्रतिपदा':1,'द्वितीया':2,'तृतीया':3,'चतुर्थी':4,'पंचमी':5,'षष्ठी':6,'सप्तमी':7,'अष्टमी':8,'नवमी':9,'दशमी':10,'एकादशी':11,'द्वादशी':12,'त्रयोदशी':13,'चतुर्दशी':14,'पूर्णिमा':15,'अमावस्या':15}
_SID={1:(('शुक्रवार',),(1,6,11),'नंदा'),2:None}
_SIDW={'Tuesday':((3,8,13),'जया','मंगलवार'),'Wednesday':((2,7,12),'भद्रा','बुधवार'),'Thursday':((5,10,15),'पूर्णा','गुरुवार'),'Friday':((1,6,11),'नंदा','शुक्रवार'),'Saturday':((4,9,14),'रिक्ता','शनिवार')}
_wk=_d3.date(Y,M,D).strftime('%A')
_sid=''
if _wk in _SIDW:
    _nums,_cn,_hw=_SIDW[_wk]
    _w0=_TN.get(_t0.split()[-1]);_w1=_TN.get(_nxt.split()[-1]) if _nxt else None
    _txt=[]
    if _w0 in _nums: _txt.append('सूर्योदय से '+_ends+' · '+_hw+' + '+_cn+' तिथि ('+_t0.split()[-1]+')')
    if _w1 in _nums and len(_ts)>1: _txt.append(_ts[1][1].replace(' से ',' से ',1).strip()+' · '+_hw+' + '+_cn+' तिथि ('+_nxt.split()[-1]+')')
    if _txt: _sid='<div class="yg"><b>सिद्धि योग</b><span>'+'<br>'.join(_txt)+'</span></div>'
for _nm2,_k2 in (('द्विपुष्कर योग','dp'),('त्रिपुष्कर योग','tp')):
    if EX2[_k2]: _sid+='<div class="yg"><b>'+_nm2+'</b><span>'+_fs(EX2[_k2])+'</span></div>'
_kl=[('उषा काल',_srm-96,_srm),('प्रातः काल',_srm,_srm+72),('सायं काल',_ssm-72,_ssm),('प्रदोष काल',_ssm,_ssm+144),('निशीथ काल',_mid-24,_mid+24)]
_kal_html='<div class="f" style="display:block"><b>🕰 दिन के काल :</b>'+''.join('<div style="display:flex;justify-content:space-between;font-size:22px;padding:2px 0"><span>%s</span><span>%s–%s</span></div>'%(n,_fm(a),_fm(b)) for n,a,b in _kl)+'</div>'
# --- होरा (पृष्ठ 7), रवियोग (पृष्ठ ~ रवियोग), चन्द्र वास व यात्रा नक्षत्र (पृष्ठ 224)
_HO=['सूर्य','शुक्र','बुध','चंद्र','शनि','गुरु','मंगल']
_h0=_HO.index(LORD.get(wd,'सूर्य'))
_hdm=(_ssm-_srm)/12.0;_hnm=(1440-(_ssm-_srm))/12.0
def _hrow(i,s,e):
    return '<div style="display:flex;justify-content:space-between;font-size:18px;white-space:nowrap;padding:1px 4px;gap:4px;%s"><span>%s</span><span>%s</span></div>'%('background:rgba(255,200,0,.42)' if i<12 else 'background:rgba(60,40,120,.16)',_HO[(_h0+i)%7],_fm(int(round(s)))+'–'+_fm(int(round(e))))
_rd=[_hrow(i,_srm+_hdm*i,_srm+_hdm*(i+1)) for i in range(12)]
_rn=[_hrow(12+i,_ssm+_hnm*i,_ssm+_hnm*(i+1)) for i in range(12)]
_g2=lambda r:'<div style="display:grid;grid-template-columns:1fr 1fr;column-gap:10px"><div>'+''.join(r[:6])+'</div><div>'+''.join(r[6:])+'</div></div>'
_hora_html='<div class="f" style="display:block"><b>⏳ दिन की होरा (सूर्योदय से) :</b>'+_g2(_rd)+'<b style="display:block;margin-top:4px">🌙 रात की होरा (सूर्यास्त से) :</b>'+_g2(_rn)+'</div>'
_NKH=EX['NAKH'];_RA=EX['RASHI'];_sn=EX['sn']
_rv=[(x['a'],x['b']) for x in EX['ms'] if (x['n']-_sn+27)%27+1 in (4,6,9,10,13,20)]
_mg=[]
for a_,b_ in _rv:
    if _mg and a_<=_mg[-1][1]+1:_mg[-1]=(_mg[-1][0],b_)
    else:_mg.append((a_,b_))
_rvt=' व '.join(('सारा दिन' if (a_<=0 and b_>=1439) else _fm(a_)+'–'+_fm(min(b_,1440)) if b_<1440 else _fm(a_)+' से आगे') for a_,b_ in _mg) if _mg else 'आज नहीं है'
_DIRS=['पूर्व','दक्षिण','पश्चिम','उत्तर'];_FAL=['धनलाभ','सुख-संपत्ति','शोक-संताप','धननाश']
_rs=[];
for x in EX['ms']:
    if _rs and _rs[-1][0]==x['r']:_rs[-1][2]=x['b']
    else:_rs.append([x['r'],x['a'],x['b']])
_cv=' · '.join(_RA[r]+' ('+_DIRS[r%4]+')'+('' if len(_rs)==1 else ' '+(_fm(a_)+' से' if i else _fm(b_)+' तक')) for i,(r,a_,b_) in enumerate(_rs))
_m0=_rs[0][0]%4
_fal=' · '.join(_DIRS[t]+' '+_FAL[(_m0-t)%4] for t in range(4))
_UT={0,4,6,7,12,16,21,22,26};_MD={3,11,20,25,19,10,17,18,23,24}
_gr=lambda n:'उत्तम' if n in _UT else ('मध्यम' if n in _MD else 'निन्द्य')
_ns=[]
for x in EX['ms']:
    if _ns and _ns[-1][0]==x['n']:continue
    _ns.append([x['n'],x['a']])
_yn=' · '.join(_NKH[n]+' ('+_gr(n)+')'+('' if i==0 else ' '+_fm(a_)+' से') for i,(n,a_) in enumerate(_ns))
_yt_html0=('<div class="f" style="display:block;font-size:22px"><b>🌙 रवि योग :</b> '+_rvt+'</div>'
 '<div class="f" style="display:block;font-size:22px"><b>🧭 चन्द्र वास :</b> '+_cv+'<br><small style="font-size:19px">यात्रा में चंद्र फल (चल-दिशा): '+_fal+'</small></div>'
 '<div class="f" style="display:block;font-size:22px"><b>🚩 यात्रा नक्षत्र :</b> '+_yn+'</div>')
_yt_rv='<div class="f" style="display:block;font-size:22px"><b>🌙 रवि योग :</b> '+_rvt+'</div>'
_yt_yn='<div class="f" style="display:block;font-size:22px"><b>🚩 यात्रा नक्षत्र :</b> '+_yn+'</div>'
_yt_cv='<div class="f" style="display:block;font-size:22px"><b>🧭 चन्द्र वास :</b> '+_cv+'<br><small style="font-size:19px">यात्रा में चंद्र फल (चल-दिशा): '+_fal+'</small></div>'
_yt_html=_yt_cv
yoglist=_sid+yoglist+yk_html+_yt_rv+_yt_html+_yt_yn
five_html=five_html+_hora_html+_kal_html
PH=2055+(35 if _kal else 0)+(30 if len(_kal)>=3 else 0)
_n=len(EX['ls']);_em=(-_n)%5
pst2+='<div class="pn" style="grid-column:span %d">चंद्र भाव (लग्न से)<br>1/6/11 स्वर्ण · 2/5/9 रजत<br>3/7/10 ताम्र · 4/8/12 लौह</div>'%(_em if _em>=2 else 5)
# --- गोचर कुंडली (उत्तर भारतीय) सूर्योदय समय
_lg=[x for x in EX['ls'] if x['a']<=_srm<=x['b']][0]['l']
_HP=[[(75,75),(150,0),(225,75),(150,150)],[(0,0),(150,0),(75,75)],[(0,0),(0,150),(75,75)],[(0,150),(75,75),(150,150),(75,225)],[(0,150),(0,300),(75,225)],[(0,300),(150,300),(75,225)],[(75,225),(150,150),(225,225),(150,300)],[(150,300),(300,300),(225,225)],[(300,300),(300,150),(225,225)],[(300,150),(225,225),(150,150),(225,75)],[(300,150),(300,0),(225,75)],[(300,0),(150,0),(225,75)]]
_HC=[(150,70),(75,28),(28,75),(75,150),(28,225),(75,272),(150,230),(225,272),(272,225),(225,150),(272,75),(225,28)]
_AB={'सूर्य':'सू','चंद्र':'चं','मंगल':'मं','बुध':'बु','गुरु':'गु','शुक्र':'शु','शनि':'श','राहु':'रा','केतु':'के'}
_pl={h:[] for h in range(12)}
_tb=[]
for n_,r_ in d['grah']:
    if n_ in _AB:
        ri=_RA.index(r_.split()[0]);hh_=(ri-_lg)%12;_pl[hh_].append(_AB[n_]);_tb.append((n_,r_,hh_+1))
_sv='<svg viewBox="-4 -4 308 308" width="330" height="330" xmlns="http://www.w3.org/2000/svg"><rect x="0" y="0" width="300" height="300" fill="#fffdf5"/>'
for h_ in range(12):
    _sv+='<polygon points="%s" fill="%s" stroke="#7a1f2b" stroke-width="2.2"/>'%(' '.join('%d,%d'%p for p in _HP[h_]),'#fff1cf' if h_==0 else 'none')
    cx,cy=_HC[h_];rn=(_lg+h_)%12+1
    _sv+='<text x="%d" y="%d" font-size="13" fill="#9a6b1a" text-anchor="middle">%d</text>'%(cx,cy-(14 if _pl[h_] else -4),rn)
    items=_pl[h_];
    for i_,t_ in enumerate(items):
        _sv+='<text x="%d" y="%d" font-size="16" font-weight="700" fill="#7a1f2b" text-anchor="middle">%s</text>'%(cx+((i_%2)*30-15 if len(items)>1 else 0),cy+4+(i_//2)*18,t_)
_sv+='</svg>'
_sv=_sv.replace('width="330" height="330"','width="280" height="280"')
_pre='<div class="jwrap">'
assert BAN.startswith(_pre)
_inner=BAN[len(_pre):-6]
_nk='<span style="display:block;font-size:24px;font-weight:700;margin-top:2px">नक्षत्र : %s %s बजे तक, फिर %s</span>'%(nak['v'],tm(nak),n_next)
assert _inner.count('</span></div>')>=1
_inner=_inner.replace('</span></div>','</span>'+_nk+'</div>',1)
BAN='<style>.jwrap .jm b{font-size:40px!important}.jwrap .jm span{font-size:30px!important}.jwrap .jk,.jwrap .jn{font-size:27px!important}.jwrap .jk span{font-size:24px!important}.jwrap .jk0{font-size:25px!important}.jwrap .jn small{font-size:21px!important}.jwrap .jb{flex-wrap:wrap}.jwrap .jr{width:100%;padding:0 14px 8px}.jwrap .jl{font-size:23px!important;padding:12px 14px!important}.jwrap .jm{flex:1}</style><div class="jwrap" style="display:flex;align-items:stretch"><div style="flex:0 0 292px;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#fffaf0;border-right:2px solid #c99a3a;padding:6px 6px 4px"><div style="font-size:19px;font-weight:700;color:#7a1f2b;margin-bottom:2px">🔮 गोचर कुंडली · सूर्योदय</div>'+_sv+'<div style="font-size:17px;color:#7a1f2b;font-weight:700">लग्न : '+_RA[_lg]+'</div></div><div style="flex:1;min-width:0">'+_inner+'</div></div>'
rep={'%SUNMINI%':_sunmini,'%BHJ%':bhj_html,'%BROWS%':bst2,'%PGRID%':pst2,'%PH%':str(PH),'%BAN%':BAN,'%BSTRIP%':bst,'%PSTRIP%':pst,'%GN8%':'गण %s · नाड़ी %s · योनि %s'%(EX['GANA'][8],EX['NADI'][8],EX['YONI'][8]),'%GN9%':'गण %s · नाड़ी %s · योनि %s'%(EX['GANA'][9],EX['NADI'][9],EX['YONI'][9]),'%MU%':mu_rows,'%MUO%':MU_OTHER,'%BROW%':brow,'%LROW%':lrow,'%SUN%':sun_html,'%SHUBH%':sh_html,'%AS%':as_html,'%DALL%':dch_all,'%NCH%':nch,'%LOGO%':LOGO,'%CITY%':'ग्वालियर','%VS%':str(VS),'%SH%':str(SH),'%VN%':str(VN),'%VJ%':str(VJ),'%DS%':ds,'%AY%':rows['अयन'].split(' · ')[0],'%GL%':(rows['अयन'].split(' · ')+[''])[1],'%RT%':rows['ऋतु'],'%FIVE%':five_html,'%YOGS%':yoglist,'%INF%':inf,'%RK0%':rk[0],'%RK1%':rk[1],'%AB0%':ab[0],'%AB1%':ab[1],'%PARV%':PARVT,'%CHO%':cho,'%GRAH%':grah_html,'%WHEEL%':svgw}
# --- सार पोस्टर के लिए डेटा
def _k24(s): return re.sub(r'(?<![\d:.])(2[4-9]|3\d|4[0-7]):([0-5]\d)(?![\d:])',lambda m:'कल %02d:%02d'%(int(m[1])-24,int(m[2])),s)
_ym=re.search(r'योग :</b><span>(.*?)</span>',yk_html);_km=re.search(r'करण :</b><span>(.*?)</span>',yk_html)
json.dump({'ds':ds,'sr':sr,'ss':ss,'dm':dinmaan,'VS':VS,'VN':VN,'tith':'%s %s (%s)'%(_w[0],_t0,_w[2] if len(_w)>2 else ''),'tith_s':'सूर्योदय से %s%s'%(_ends,(' · फिर '+_nxt) if _nxt else ''),'nak':_k24('%s %s बजे तक, फिर %s'%(nak['v'],tm(nak),n_next)),'yog':_k24(_ym[1]) if _ym else '','kar':_k24(_km[1]) if _km else '','rk':list(rk),'ab':list(ab),'good':[[x['n'],x['a'],x['b']] for x in good],'kal':_kal if False else '','parv':(PARVT_ if PARVT_ and PARVT_!='आज कोई नहीं है।' else '')},open(HERE+'/saar.json','w',encoding='utf-8'),ensure_ascii=False)
for k,v in rep.items(): HTML=HTML.replace(k,v)
HTML=HTML.replace('%VER%',(re.search(r'name="vj-ver" content="(\d+)"',src) or [0,'502'])[1])
import colorsys,subprocess
THEMES_J=['','green','blue','white','pink','dark']
def _load_TH():
    a=src.index('var TH={');b=src.index('};\nvar ORDER',a)+1
    r=subprocess.run(['node','-e','var TH='+src[a+7:b].replace('var TH=','')+';console.log(JSON.stringify(TH))'],capture_output=True,text=True)
    return json.loads(r.stdout)
def theme_css(t):
    g=lambda c:'linear-gradient(%s,%s)'%(c[0],c[1])
    R=[]
    R.append("body{background:%s;color:%s}"%(t['bg'][1],t['cv']))
    R.append(".page{background:%s!important;box-shadow:inset 0 0 0 7px %s}"%(g(t['bg']),t['frame']))
    R.append(".hdr{background:%s;border-bottom-color:%s}.lg{background:%s}.tt{background:%s;border-color:%s}.tt .n{color:%s;text-shadow:none}.tt .s{color:%s}.tt .s2{color:%s;border-color:%s;background:%s}"%(t['bg'][0],t['frame'],g(t['bg']),g(t['bg']),t['frame'],t['fp'],t['fn'],t['fp'],t['frame'],t['bg'][1]))
    R.append(".ft{background:%s;border-top-color:%s}.ft .a,.ft .b{color:%s}.ft .a small,.ft .b small{color:%s}"%(g(t['bg']),t['frame'],t['fp'],t['fn']))
    R.append(".sam,.ayn{background:%s;border-color:%s;color:%s}"%(t['hb'][0],t['hbBd'],t['hbTx']))
    R.append(".date{background:%s;color:%s;border-color:%s}.wish,.ms{color:%s}"%(g(t['dt']),t['dtNum'],t['frame'],t['fp']))
    R.append(".box,.mini,.ch,.gt,.bx,.chn,.sec,.ar+.ar{background:%s;border-color:%s}.ar+.ar{background:none}"%(t['card'],t['cbd']))
    R.append(".box h2,.mini h3,.ch h3,.gt h2,.chn h3,.sec h3{background:%s;color:%s}"%(g(t['dt']),t['dtNum']))
    R.append(".f b,.yg b,.r b,.tr b,.g b,.sy,.l2,.sc3 b,.sc4 b,.sc2 i,.gc b,.br i,.pc b,.lp b,.cc em{color:%s}"%t['ttl'])
    R.append(".f span,.yg span,.r span,.tr span,.g span,.mini p,.cc span,.sc2 b,.gc em,.br b,.lp span,.bt td,.sc4 span,.mu span{color:%s}"%t['cv'])
    R.append(".sc2 small,.sc3 small,.gc small,.br small,.pc small,.bt td small,.leg{color:%s}"%t['cs'])
    R.append(".f,.yg,.r,.tr,.g,.mu,.lp,.br{border-bottom-color:%s}.br{border-top-color:%s}"%(t['cbd'],t['cbd']))
    R.append(".sc2,.sc3,.sc4,.gc,.pc,.pn,.cc,.sunrow,.sunrow div,.bt th,.bt td,.mo2{border-color:%s!important}"%t['cbd'])
    R.append(".sunrow,.sec .nt,.cc b,.bt th,.pn,.cc em{background:%s;color:%s}.sunrow small,.sunrow b{color:%s}"%(t['sv'][0],t['sv'][2],t['sv'][2]))
    R.append(".nc.gd{background:%s;color:%s}.nc.bd{background:%s;color:%s}.nc.nt{background:%s;color:%s}.nc{border-left-color:%s}"%(t['cg'][0],t['cg'][1],t['cb'][0],t['cb'][1],t['cn'][0],t['cn'][1],t['card']))
    R.append(".jl{background:%s!important;color:%s!important}.jm b,.jn b{color:%s!important}.jk b{color:%s}"%(g(t['dt']),t['dtNum'],t['ttl'],t['ttl']))
    return '\n'.join(R)
def recolor(h,th):
    if not th: return h
    return h.replace('</style>',theme_css(TH_ALL[th])+'\n</style>',1)
TH_ALL=_load_TH()
def _kal(m):
    h,mi=int(m[1]),int(m[2])
    return m[0] if (h==24 and mi==0) else 'कल %02d:%02d'%(h-24,mi)
HTML=re.sub(r'(?<![\d:.])(2[4-9]|3\d|4[0-7]):([0-5]\d)(?![\d:])',_kal,HTML)  # 24 घंटे से ऊपर (जैसे 32:46) → 'कल 08:46'
with sync_playwright() as p:
    b=p.chromium.launch()
    for th in THEMES_J:
        H2=recolor(HTML,th);fn='poster' if not th else 'poster_'+th
        open(HERE+'/'+fn+'.html','w',encoding='utf-8').write(H2)
        pg=b.new_page(viewport={'width':1080,'height':3200});pg.goto(pathlib.Path(HERE+'/'+fn+'.html').as_uri());pg.wait_for_timeout(2055)
        HH=pg.evaluate("()=>{const g=document.querySelector('.ft').previousElementSibling.getBoundingClientRect().bottom+window.scrollY;const H=Math.ceil(g+26+128);document.querySelector('.page').style.height=H+'px';return H}")
        pg.screenshot(path=HERE+'/'+fn+'.png',clip={'x':0,'y':0,'width':1080,'height':HH});pg.close()
print('ok')
