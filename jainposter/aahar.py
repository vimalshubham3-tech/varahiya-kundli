import re,json,sys,os,pathlib
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);os.chdir(HERE)
from playwright.sync_api import sync_playwright
src=open(ROOT+'/index.html',encoding='utf-8').read()
LOGO=re.search(r"LOGO='(data:image/png;base64,[^']+)'",src).group(1)
d=json.load(open('data.json',encoding='utf-8'))
sr,ss=d['sr'],d['ss'];wd=d['wd'];dt='%02d/%02d/%d'%(int(d['dd']),int(d['mm']),int(d['yy']))
rh,sh=d['rs'];dmh=sh-rh;mid=(rh+sh)/2;dm=int(round(dmh*60))
def T(h):
    h=h%24;Hh=int(h);Mm=round((h-Hh)*60)
    if Mm==60:Hh=(Hh+1)%24;Mm=0
    return '%02d:%02d'%(Hh,Mm)
RG=lambda a,b:T(a)+' – '+T(b)
_lm,_sh=d['lm'];_s=(_lm,_sh)
if _s in ((7,0),(8,1),(8,0),(9,1),(9,0),(10,1),(10,0),(11,1)): RT=('शीत ऋतु (कार्तिक पूर्णिमा से फाल्गुन पूर्णिमा)','7 दिन')
elif _s in ((11,0),(0,1),(0,0),(1,1),(1,0),(2,1),(2,0),(3,1)): RT=('ग्रीष्म ऋतु (फाल्गुन पूर्णिमा से आषाढ़ पूर्णिमा)','5 दिन')
else: RT=('वर्षा ऋतु (आषाढ़ पूर्णिमा से कार्तिक पूर्णिमा)','3 दिन')
rows=[('🍽','श्रावक भोजन-काल',RG(rh+0.8,sh-0.8),'सूर्योदय के 48 मि बाद से सूर्यास्त के 48 मि पहले तक'),
('🙏','मुनि आहार काल',RG(rh+1.2,sh-1.2),'सूर्योदय व सूर्यास्त के 3-3 घड़ी छोड़कर (72 मि)'),
('🌙','रात्रि-भोजन त्याग',T(sh-0.8)+' से',' सूर्यास्त के 48 मि पहले से अगले दिन भोजन-काल तक · अन्न-जल का नियम'),
('🌾','आटे आदि की मर्यादा',RT[1],RT[0]),
('🌅','प्रातः सामायिक',RG(rh-dmh/8,rh+0.4),'सूर्योदय के आसपास'),
('☀','मध्याह्न सामायिक',RG(mid-0.4,mid+0.4),'दोपहर'),
('🌇','सायं सामायिक',RG(sh-0.4,sh+dmh/8),'सूर्यास्त के आसपास')]
R=''.join('<div class="r"><div class="ic">%s</div><div class="tx"><b>%s</b><span>%s</span></div><div class="tm">%s</div></div>'%x for x in [(r[0],r[1],r[3],r[2]) for r in rows])
HTML="""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;font-family:'Noto Sans Devanagari','Mukta',sans-serif;background:#fff6dc}
.page{width:1080px;height:1430px;position:relative;background:linear-gradient(#fff9ea,#ffeec0);border:14px solid #7a1228;outline:4px solid #c99a3a;outline-offset:-26px}
.hd{background:linear-gradient(#7d1228,#4f0816);color:#ffe08a;text-align:center;padding:26px 20px 22px;border-bottom:6px solid #c99a3a;display:flex;align-items:center;gap:26px;justify-content:center}
.hd img{width:128px;height:128px;border-radius:26px;background:#fff6dd;border:4px solid #e6bb55}
.hd .pr{font-size:24px;color:#fff;font-weight:600}.hd h1{font-size:44px;font-weight:800;line-height:1.1}.hd p{font-size:28px;color:#fff;margin-top:6px;font-weight:600}
.dt{margin:22px auto 0;width:760px;text-align:center;background:linear-gradient(#8a1630,#5a0b1b);color:#ffe08a;border-radius:16px;padding:10px;font-size:38px;font-weight:800}
.sub{text-align:center;font-size:27px;font-weight:700;color:#7a1a2c;margin-top:10px}
.sun{display:flex;gap:16px;margin:18px 40px 0}.sun div{flex:1;text-align:center;background:#fffaf0;border:3px solid #c99a3a;border-radius:14px;padding:8px;font-size:23px;font-weight:700;color:#7a5a3a}.sun b{display:block;font-size:40px;color:#8a1630}
.r{display:flex;align-items:center;gap:18px;margin:9px 40px 0;background:#fffaf0;border:3px solid #c99a3a;border-radius:18px;padding:8px 22px}
.ic{font-size:50px;width:70px;text-align:center}.tx{flex:1}.tx b{display:block;font-size:35px;color:#7a1228;font-weight:800}.tx span{display:block;font-size:24px;color:#5a4420;font-weight:600;margin-top:2px;line-height:1.25}
.tm{font-size:44px;white-space:nowrap;font-weight:800;color:#1d5a1a;min-width:300px;text-align:right}
.nt{margin:18px 40px 0;text-align:center;background:#fff3cf;border-radius:14px;padding:10px 16px;font-size:23px;font-weight:700;color:#7a1a2c;line-height:1.35}
.ft{position:absolute;left:0;right:0;bottom:0;height:110px;background:linear-gradient(#6a0f22,#4a0914);border-top:5px solid #b8862b;display:flex;align-items:center;justify-content:space-between;padding:0 34px;color:#ffe08a;font-weight:800;font-size:30px;line-height:1.35}
.ft small{display:block;font-size:23px;color:#fff;font-weight:600}.ft .b{text-align:right}
</style></head><body><div class="page">
<div class="hd"><img src="%LOGO%"><div><div class="pr">वरहिया हेल्प डेस्क की प्रस्तुति</div><h1>वरहिया जैन पंचांग एवं वास्तु दर्शन</h1><p>आहार संबंधी समय · दिगंबर जैन परंपरा अनुसार</p></div></div>
<div class="dt">%DT%, %WD%</div><div class="sub">🙏 जय जिनेन्द्र · ग्वालियर</div>
<div class="sun"><div>सूर्योदय<b>%SR%</b></div><div>सूर्यास्त<b>%SS%</b></div><div>दिनमान<b>%DM%</b></div></div>
%R%
<div class="nt">1 घड़ी = 24 मिनट · समय सूर्योदय-सूर्यास्त से गणित द्वारा; अपने गुरु/संघ की विधि के अनुसार मिलाएँ</div>
<div class="ft"><div>वरहिया हेल्प डेस्क<small>हर पल आपके साथ</small></div><div class="b">वरहिया जैन पंचांग<small>कुंडली · मिलान · मुहूर्त</small></div></div>
</div></body></html>"""
for k,v in {'%LOGO%':LOGO,'%DT%':dt,'%WD%':wd,'%SR%':sr,'%SS%':ss,'%DM%':'%d घं %d मि'%(dm//60,dm%60),'%R%':R}.items(): HTML=HTML.replace(k,v)
open(HERE+'/aahar.html','w',encoding='utf-8').write(HTML)
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1430});pg.goto(pathlib.Path(HERE+'/aahar.html').as_uri());pg.wait_for_timeout(800)
    pg.screenshot(path=HERE+'/aahar.png',clip={'x':0,'y':0,'width':1080,'height':1430});br.close()
print('ok aahar')
