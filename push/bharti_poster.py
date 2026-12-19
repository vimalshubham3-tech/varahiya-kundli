#!/usr/bin/env python3
"""सरकारी भर्ती पोस्टर (रोज़ अपने-आप) -> daily/common/sarkari_bharti.png + sarkari_bharti.txt (शेयर-संदेश)
jobs.json की वे भर्तियाँ लेता है जिनकी अंतिम तिथि आज या आगे की है (सबसे नज़दीकी पहले, अधिकतम 5)।
चलाने का तरीका:  python3 push/bharti_poster.py   (pip install segno playwright)"""
import base64, datetime, html, io, json, os, re
import segno
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'daily', 'common')
LINK = 'https://varahiyahelpdesk.in/?jb=1'
E = lambda s: html.escape(str(s))
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
M = {'जनवरी': 1, 'फ़रवरी': 2, 'फरवरी': 2, 'मार्च': 3, 'अप्रैल': 4, 'मई': 5, 'जून': 6, 'जुलाई': 7, 'अगस्त': 8,
     'सितंबर': 9, 'अक्टूबर': 10, 'नवंबर': 11, 'दिसंबर': 12}
RX = re.compile(r'(\d{1,2})\s+(%s)\s+(\d{4})' % '|'.join(M))

def parse(s):
    m = RX.search(s or '')
    return datetime.date(int(m.group(3)), M[m.group(2)], int(m.group(1))) if m else None

def label(x):
    post = x.get('post', '').split(' — ')[0].split('; ')[0]
    post = re.split(r' \((?:लेवल|वेतन|कुल)', post)[0].strip()
    org = x.get('org', '').split(' (')[0].strip()
    t = post if (not org or len(org) > 28 or org in post or post in org) else org + ' — ' + post
    return t if len(t) <= 52 else t[:51] + '…'

def main():
    today = datetime.datetime.now(IST).date()
    d = json.load(open(os.path.join(ROOT, 'jobs.json'), encoding='utf-8'))
    rows = []
    for x in d.get('items', []):
        dt = parse(x.get('last'))
        if dt and dt >= today:
            rows.append((dt, label(x)))
    rows.sort(key=lambda r: r[0])
    rows = rows[:5]
    names = ['', 'जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर']
    pad = 26 if len(rows) <= 4 else 18
    body = ''.join('<div style="display:flex;justify-content:space-between;align-items:center;background:#fff;border-radius:16px;'
                   'padding:%dpx 24px;margin-top:16px;border-left:12px solid #15803d;font-size:40px;text-align:left"><span>%s</span>'
                   '<b style="color:#b91c1c;white-space:nowrap;margin-left:14px;font-size:34px">अंतिम: %d %s</b></div>'
                   % (pad, E(n), dt.day, names[dt.month]) for dt, n in rows)
    if not rows:
        body = '<div style="background:#fff;border-radius:16px;padding:40px 24px;margin-top:20px;font-size:40px">सूची अपडेट हो रही है। नई भर्ती के लिए नीचे दिया लिंक देखें।</div>'
    try:
        u = datetime.date.fromisoformat(d.get('updated', ''))
        upd = '%d %s %d' % (u.day, names[u.month], u.year)
    except Exception:
        upd = d.get('updated', '')
    qb = io.BytesIO(); segno.make(LINK, error='h').save(qb, kind='png', scale=10, border=0, dark='#0b3d2e')
    qr = base64.b64encode(qb.getvalue()).decode()
    page = '''<html><meta charset=utf-8><body style="margin:0;width:1080px;height:1350px;font-family:'Noto Serif Devanagari','Noto Sans Devanagari',serif;color:#12372a;text-align:center;background:linear-gradient(#e8f6ee,#c6e8d3)">
<div style="margin:22px;height:1306px;border:8px solid #166534;border-radius:26px;box-sizing:border-box;padding:26px 36px">
<div style="font-size:36px;color:#166534">निःशुल्क जानकारी · वरहिया हेल्प डेस्क</div>
<div style="font-size:84px;font-weight:700;line-height:1.2;color:#0b3d2e;margin-top:6px">सरकारी भर्ती</div>
<div style="font-size:42px;margin-top:2px">खुली भर्तियाँ · अंतिम तिथि के साथ</div>
%s
<div style="display:flex;align-items:center;justify-content:center;gap:30px;margin-top:30px;background:#fff;border-radius:20px;padding:22px 24px"><img src="data:image/png;base64,%s" style="width:270px;height:270px;image-rendering:pixelated"><div style="text-align:left"><div style="font-size:40px">पूरी सूची और आधिकारिक लिंक</div><div style="font-size:40px;font-weight:700;color:#166534;margin-top:8px">varahiyahelpdesk.in/?jb=1</div><div style="font-size:32px;color:#4b5563;margin-top:10px">QR स्कैन करें या ऐप में<br>"सरकारी भर्ती" खोलें</div></div></div>
<div style="font-size:30px;color:#7f1d1d;margin-top:26px;line-height:1.4">सूची %s तक की है। आवेदन से पहले आधिकारिक विज्ञापन में<br>योग्यता, आयु-सीमा और तिथि अवश्य पढ़ें, वही मान्य है।</div>
</div></body></html>''' % (body, qr, E(upd))
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
        pg.set_content(page); pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, 'sarkari_bharti.png')); b.close()
    txt = ('🙏 जय जिनेन्द्र\n📢 *सरकारी भर्ती: खुली भर्तियाँ, अंतिम तिथि के साथ*\n\nपूरी सूची और आधिकारिक लिंक यहाँ देखें 👇\n%s\n\n'
           'आवेदन से पहले आधिकारिक विज्ञापन ज़रूर पढ़ें। निःशुल्क जानकारी: *वरहिया हेल्प डेस्क*\nअपने परिवार और जानने वालों में साझा करें 🙏\n') % LINK
    open(os.path.join(OUT, 'sarkari_bharti.txt'), 'w', encoding='utf-8').write(txt)
    print('ok bharti poster', len(rows), 'rows')

if __name__ == '__main__':
    main()
