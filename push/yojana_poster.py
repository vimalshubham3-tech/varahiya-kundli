#!/usr/bin/env python3
"""आज की सरकारी योजना पोस्टर (रोज़ अपने-आप, हर दिन अलग योजना) -> daily/common/sarkari_yojana.png + .txt
yojana.json की सूची से वर्ष-के-दिन के हिसाब से घूमकर एक योजना चुनता है।
चलाने का तरीका:  python3 push/yojana_poster.py   (pip install segno playwright)"""
import base64, datetime, html, io, json, os
import segno
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'daily', 'common')
E = lambda s: html.escape(str(s))
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

def main():
    today = datetime.datetime.now(IST).date()
    d = json.load(open(os.path.join(ROOT, 'yojana.json'), encoding='utf-8'))
    items = d['items']
    s = items[today.timetuple().tm_yday % len(items)]
    host = s['portal'].split('//')[1].rstrip('/')
    qb = io.BytesIO(); segno.make(s['portal'], error='h').save(qb, kind='png', scale=10, border=0, dark='#1e3a8a')
    qr = base64.b64encode(qb.getvalue()).decode()
    lines = ''.join('<div style="background:#fff;border-radius:16px;padding:20px 24px;margin-top:16px;border-left:12px solid #2563eb;font-size:38px;text-align:left;line-height:1.4">%s</div>' % E(x) for x in s['lines'])
    page = '''<html><meta charset=utf-8><body style="margin:0;width:1080px;height:1350px;font-family:'Noto Serif Devanagari','Noto Sans Devanagari',serif;color:#14274e;text-align:center;background:linear-gradient(#eaf1ff,#cfdcf7)">
<div style="margin:22px;height:1306px;border:8px solid #1e40af;border-radius:26px;box-sizing:border-box;padding:26px 36px">
<div style="font-size:36px;color:#1e40af">निःशुल्क जानकारी · वरहिया हेल्प डेस्क</div>
<div style="font-size:70px;font-weight:700;line-height:1.2;color:#1e3a8a;margin-top:6px">आज की सरकारी योजना</div>
<div style="margin-top:14px;background:#1e3a8a;color:#fff;border-radius:22px;padding:22px 20px;font-size:50px;font-weight:700;line-height:1.3">%s</div>
%s
<div style="display:flex;align-items:center;justify-content:center;gap:30px;margin-top:26px;background:#fff;border-radius:20px;padding:20px 24px"><img src="data:image/png;base64,%s" style="width:250px;height:250px;image-rendering:pixelated"><div style="text-align:left"><div style="font-size:38px">आधिकारिक पोर्टल</div><div style="font-size:38px;font-weight:700;color:#1e40af;margin-top:8px;word-break:break-all">%s</div><div style="font-size:30px;color:#4b5563;margin-top:10px">QR स्कैन करके सीधे<br>आधिकारिक पोर्टल खोलें</div></div></div>
<div style="font-size:29px;color:#7f1d1d;margin-top:22px;line-height:1.4">पात्रता, लाभ और तिथियाँ आधिकारिक पोर्टल पर ही मान्य हैं।<br>किसी को आवेदन के लिए पैसे न दें।</div>
<div style="font-size:30px;color:#1e40af;margin-top:10px">varahiyahelpdesk.in</div>
</div></body></html>''' % (E(s['name']), lines, qr, E(host))
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
        pg.set_content(page); pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, 'sarkari_yojana.png')); b.close()
    txt = ('🙏 जय जिनेन्द्र\n📢 *आज की सरकारी योजना: %s*\n\n%s\n\nआधिकारिक पोर्टल 👇\n%s\n\n'
           'पात्रता, लाभ और तिथियाँ आधिकारिक पोर्टल पर ही मान्य हैं। निःशुल्क जानकारी: *वरहिया हेल्प डेस्क*\nvarahiyahelpdesk.in\n') % (s['name'], '\n'.join('• ' + x for x in s['lines']), s['portal'])
    open(os.path.join(OUT, 'sarkari_yojana.txt'), 'w', encoding='utf-8').write(txt)
    print('ok yojana poster:', s['name'])

if __name__ == '__main__':
    main()
