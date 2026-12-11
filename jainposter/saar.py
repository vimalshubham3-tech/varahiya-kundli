import re,json,os,pathlib
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);os.chdir(HERE)
from playwright.sync_api import sync_playwright
src=open(ROOT+'/index.html',encoding='utf-8').read()
LOGO=re.search(r"LOGO='(data:image/png;base64,[^']+)'",src).group(1)
s=json.load(open('saar.json',encoding='utf-8'))
def row(k,v,c=''):return '<div class="r %s"><b>%s</b><span>%s</span></div>'%(c,k,v)
good=''.join('<i>%s<small>%s–%s</small></i>'%(n,a,b) for n,a,b in s['good'])
body=row('तिथि',re.sub(r' \(\d+\)$','',s['tith'])+'<small>%s</small>'%s['tith_s'])+row('नक्षत्र',s['nak'])+row('योग',s['yog'])+row('करण',s['kar'])+row('राहुकाल','%s – %s<small>इस समय शुभ कार्य न करें</small>'%tuple(s['rk']),'bad')+'<div class="r g"><b>शुभ चौघड़िया</b><div class="ch">%s</div></div>'%good
H='''<!doctype html><html lang="hi"><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;700;800&family=Noto+Serif+Devanagari:wght@700;800&display=swap');
*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1350px;font-family:'Noto Sans Devanagari',sans-serif;color:#4a1020;background:radial-gradient(circle at 50% 30%,#fff8e0,#f8e6b6);position:relative;overflow:hidden}
.h{height:200px;display:flex;background:#6a0f22;border-bottom:5px solid #b8862b;align-items:center;padding:0 30px;gap:26px}
.h img{width:150px;height:150px;border-radius:30px;background:#fff6dd;border:4px solid #e6bb55;padding:10px;object-fit:contain}
.h div{flex:1;text-align:center;color:#ffe08a}.h .n{font-family:'Noto Serif Devanagari',serif;font-size:40px;font-weight:800;line-height:1.2}.h .d{font-size:42px;color:#fff;font-weight:700;margin-top:6px}
.sub{text-align:center;font-size:32px;font-weight:700;padding:12px;background:#f3d98b;border-bottom:3px solid #b8862b}
.w{padding:18px 30px;display:flex;flex-direction:column;gap:12px}
.r{background:#fffaf0;border:3px solid #c9972b;border-radius:20px;padding:14px 24px;display:flex;align-items:center;gap:22px;min-height:100px}
.r b{font-size:40px;color:#8a1630;width:190px;flex-shrink:0;font-weight:800}.r span{font-size:42px;font-weight:700;line-height:1.3}
small{display:block;font-size:27px;font-weight:600;color:#7a4a2a}
.bad{background:#ffe3e0;border-color:#c0392b}.bad b,.bad span{color:#a01818}
.g{background:#e8f6e6;border-color:#3a8f3a;flex-direction:column;align-items:flex-start}.g b{color:#1f6b1f;width:auto}
.ch{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;width:100%}.ch i{font-style:normal;font-size:36px;font-weight:800;color:#1f6b1f;background:#fff;border:2px solid #3a8f3a;border-radius:14px;padding:4px 2px;text-align:center}.ch small{font-size:21px;color:#4a1020}
.ft{position:absolute;left:0;right:0;bottom:0;height:100px;background:linear-gradient(#6a0f22,#4a0914);border-top:5px solid #b8862b;display:flex;align-items:center;justify-content:space-between;padding:0 34px;color:#ffe08a;font-weight:800;font-size:30px;line-height:1.3}.ft small{font-size:23px;color:#fff}.ft div:last-child{text-align:right}
</style></head><body>
<div class="h"><img src="%LOGO%"><div><div class="n">वरहिया जैन पंचांग एवं ज्योतिष वास्तु दर्शन</div><div class="d">%DS%</div></div></div>
<div class="sub">☀ सूर्योदय %SR% &nbsp;·&nbsp; सूर्यास्त %SS% &nbsp;·&nbsp; ग्वालियर</div>
<div class="w">%BODY%</div>
<div class="ft"><div>वरहिया हेल्प डेस्क<small>जय जिनेन्द्र</small></div><div>संपर्क : 9977004518<small>पूरा पंचांग : varahiyahelpdesk.in</small></div></div>
</body></html>'''
for k,v in {'%LOGO%':LOGO,'%DS%':s['ds'],'%SR%':s['sr'],'%SS%':s['ss'],'%BODY%':body}.items():H=H.replace(k,v)
open(HERE+'/saar.html','w',encoding='utf-8').write(H)
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':1080,'height':1350});pg.goto(pathlib.Path(HERE+'/saar.html').as_uri());pg.wait_for_timeout(800)
    pg.screenshot(path=HERE+'/saar.png',clip={'x':0,'y':0,'width':1080,'height':1350});br.close()
print('ok saar')
