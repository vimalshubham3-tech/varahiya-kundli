import re,json,sys,os,pathlib
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);os.chdir(HERE)
from playwright.sync_api import sync_playwright
src=open(ROOT+'/index.html',encoding='utf-8').read()
LOGO=re.search(r"LOGO='(data:image/png;base64,[^']+)'",src).group(1)
d=json.load(open('data.json',encoding='utf-8'))
sr,ss=d['sr'],d['ss'];wd=d['wd'];dt='%02d/%02d/%d'%(int(d['dd']),int(d['mm']),int(d['yy']))
a=int(sr[:2])*60+int(sr[3:]);b=int(ss[:2])*60+int(ss[3:]);dm=b-a
H=lambda m:'%02d:%02d'%(m//60%24,m%60)
rows=[('🌅','श्रावक भोजन आरंभ',H(a+48),'सूर्योदय के 2 घड़ी (48 मि) बाद'),
('🙏','मुनि आहार काल आरंभ',H(a+72),'सूर्योदय के 3 घड़ी (72 मि) बाद'),
('☀','मध्याह्न',H(a+dm//2),'आधा दिन · दोपहर की सामायिक वेला'),
('🕉','मुनि आहार काल अंत',H(b-72),'सूर्यास्त के 3 घड़ी (72 मि) पहले तक'),
('🌇','श्रावक भोजन अंतिम समय',H(b-48),'सूर्यास्त के 2 घड़ी (48 मि) पहले · फिर रात्रि-भोजन त्याग')]
R=''.join('<div class="r"><div class="ic">%s</div><div class="tx"><b>%s</b><span>%s</span></div><div class="tm">%s</div></div>'%x for x in [(r[0],r[1],r[3],r[2]) for r in rows])
HTML="""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;font-family:'Noto Sans Devanagari','Mukta',sans-serif;background:#fff6dc}
.page{width:1080px;height:1230px;position:relative;background:linear-gradient(#fff9ea,#ffeec0);border:14px solid #7a1228;outline:4px solid #c99a3a;outline-offset:-26px}
.hd{background:linear-gradient(#7d1228,#4f0816);color:#ffe08a;text-align:center;padding:26px 20px 22px;border-bottom:6px solid #c99a3a;display:flex;align-items:center;gap:26px;justify-content:center}
.hd img{width:128px;height:128px;border-radius:26px;background:#fff6dd;border:4px solid #e6bb55}
.hd h1{font-size:60px;font-weight:800;line-height:1.1}.hd p{font-size:28px;color:#fff;margin-top:6px;font-weight:600}
.dt{margin:22px auto 0;width:760px;text-align:center;background:linear-gradient(#8a1630,#5a0b1b);color:#ffe08a;border-radius:16px;padding:10px;font-size:38px;font-weight:800}
.sub{text-align:center;font-size:27px;font-weight:700;color:#7a1a2c;margin-top:10px}
.sun{display:flex;gap:16px;margin:18px 40px 0}.sun div{flex:1;text-align:center;background:#fffaf0;border:3px solid #c99a3a;border-radius:14px;padding:8px;font-size:23px;font-weight:700;color:#7a5a3a}.sun b{display:block;font-size:40px;color:#8a1630}
.r{display:flex;align-items:center;gap:18px;margin:16px 40px 0;background:#fffaf0;border:3px solid #c99a3a;border-radius:18px;padding:14px 22px}
.ic{font-size:50px;width:70px;text-align:center}.tx{flex:1}.tx b{display:block;font-size:35px;color:#7a1228;font-weight:800}.tx span{display:block;font-size:24px;color:#5a4420;font-weight:600;margin-top:2px;line-height:1.25}
.tm{font-size:58px;font-weight:800;color:#1d5a1a;min-width:190px;text-align:right}
.nt{margin:18px 40px 0;text-align:center;background:#fff3cf;border-radius:14px;padding:10px 16px;font-size:23px;font-weight:700;color:#7a1a2c;line-height:1.35}
.ft{position:absolute;left:0;right:0;bottom:0;height:110px;background:linear-gradient(#6a0f22,#4a0914);border-top:5px solid #b8862b;display:flex;align-items:center;justify-content:space-between;padding:0 34px;color:#ffe08a;font-weight:800;font-size:30px;line-height:1.35}
.ft small{display:block;font-size:23px;color:#fff;font-weight:600}.ft .b{text-align:right}
</style></head><body><div class="page">
<div class="hd"><img src="%LOGO%"><div><h1>आहार संबंधी समय</h1><p>दिगंबर जैन परंपरा अनुसार</p></div></div>
<div class="dt">%DT%, %WD%</div><div class="sub">🙏 जय जिनेन्द्र · ग्वालियर</div>
<div class="sun"><div>सूर्योदय<b>%SR%</b></div><div>सूर्यास्त<b>%SS%</b></div><div>दिनमान<b>%DM%</b></div></div>
%R%
<div class="nt">1 घड़ी = 24 मिनट · रात्रि में भोजन-जल का त्याग करें · जल छानकर ही प्रयोग करें</div>
<div class="ft"><div>वरहिया हेल्प डेस्क<small>हर पल आपके साथ</small></div><div class="b">वरहिया जैन पंचांग<small>कुंडली · मिलान · मुहूर्त</small></div></div>
</div></body></html>"""
for k,v in {'%LOGO%':LOGO,'%DT%':dt,'%WD%':wd,'%SR%':sr,'%SS%':ss,'%DM%':'%d घं %d मि'%(dm//60,dm%60),'%R%':R}.items(): HTML=HTML.replace(k,v)
open(HERE+'/aahar.html','w',encoding='utf-8').write(HTML)
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1230});pg.goto(pathlib.Path(HERE+'/aahar.html').as_uri());pg.wait_for_timeout(800)
    pg.screenshot(path=HERE+'/aahar.png',clip={'x':0,'y':0,'width':1080,'height':1230});br.close()
print('ok aahar')
