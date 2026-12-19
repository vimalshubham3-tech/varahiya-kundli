#!/usr/bin/env python3
"""भरा-पूरा 'आज का पंचांग' पोस्टर (WhatsApp/स्टेटस के लिए) -> daily/common/aaj_ka_panchang_rich.png
जैन-पोस्टर की रोज़ की jainposter/data.json से बनता है। कॉम्पैक्ट पोस्टर से बिल्कुल अलग; उसे नहीं छूता।
चलाने का तरीका:  python3 push/rich_poster.py
"""
import html, json, os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'daily', 'common')
E = lambda s: html.escape(str(s))

def card(t, body, c):
    return ('<div style="background:#fffaf0;border:3px solid %s;border-radius:18px;overflow:hidden">'
            '<div style="background:%s;color:#fff7ea;font-size:34px;font-weight:700;padding:6px 0;text-align:center">%s</div>'
            '<div style="padding:12px 16px;font-size:31px;line-height:1.55">%s</div></div>') % (c, c, E(t), body)

def main():
    d = json.load(open(os.path.join(ROOT, 'jainposter', 'data.json'), encoding='utf-8'))
    info = {r[0]: r[1] for r in d.get('info', {}).get('rows', []) if len(r) > 1}
    five = []
    for n, v in d.get('five', []):
        five.append('%s: %s%s' % (E(n), E(v.get('v', '')), (' (%s)' % E(v['s'])) if v.get('s') else ''))
    pk = info.get('पंचक', '')
    ext = ['पंचक: ' + E(pk)] if pk else []
    if d.get('yg'):
        ext.append('गंडमूल: ' + E(d['yg'][0][0].replace('गंडमूल · ', '')) + ' (' + E(d['yg'][0][1]) + ')')
    for k in ('भद्रा', 'दिशाशूल', 'अग्निवास'):
        if info.get(k):
            ext.append('%s: %s' % (k, E(info[k])))
    sh = ['%s %s' % (E(a), E(b)) for a, b in d.get('shubh', [])]
    ash = ['%s %s' % (E(a), E(b)) for a, b in d.get('ashubh', [])]
    ch = ['%s %s–%s' % (E(x['n']), E(x['a']), E(x['b'])) for x in d.get('dch', []) if x.get('t') == 'g']
    gr = ' · '.join('%s %s' % (E(a), E(b)) for a, b in d.get('grah', [])[:9])
    kal = info.get('कल्याणक', '')
    kalbox = ''
    if kal:
        kalbox = ('<div style="margin-top:16px;background:linear-gradient(90deg,#9a3412,#c2410c,#9a3412);color:#fff7ea;border-radius:22px;'
                  'padding:14px 16px;border:3px solid #fcd9a0"><div style="font-size:32px;color:#fcd9a0">🪔 पर्व / कल्याणक</div>'
                  '<div style="font-size:54px;font-weight:700;line-height:1.25">%s</div></div>') % E(kal)
    cards = ''.join([
        card('पंचांग', '<br>'.join(five), '#7c2d12'),
        card('पंचक · भद्रा · दिशा', '<br>'.join(ext), '#1d4ed8'),
        card('शुभ समय', '<br>'.join(sh), '#15803d'),
        card('अशुभ समय', '<br>'.join(ash), '#b91c1c'),
        card('दिन की शुभ चौघड़िया', '<br>'.join(ch), '#7e22ce'),
        card('ग्रह-स्थिति', gr, '#b45309')])
    page = '''<html><meta charset=utf-8><body style="margin:0;width:1080px;font-family:'Noto Serif Devanagari','Noto Sans Devanagari',serif;color:#4a1d0a;text-align:center;background:radial-gradient(circle at 50%% 0,#ffe9b8 0,#ffd58a 38%%,#f8b55a 100%%)">
<div id=m style="margin:22px;border:10px double #9a3412;border-radius:30px;box-sizing:border-box;padding:24px 34px 30px;background:rgba(255,248,232,.55)">
<div style="font-size:38px;color:#9a3412">❁ ॥ जय जिनेन्द्र ॥ ❁</div>
<div style="font-size:78px;font-weight:700;color:#7c2d12;line-height:1.2;margin-top:4px">आज का पंचांग</div>
<div style="font-size:30px;color:#6b4a35">वरहिया जैन पंचांग एवं ज्योतिष वास्तु दर्शन</div>
<div style="margin:14px auto 0;display:inline-block;background:#7c2d12;color:#fff3d6;border-radius:40px;padding:10px 44px;font-size:42px">%(wd)s · %(dd)s %(mon)s · %(rt)s</div>
<div style="display:flex;gap:14px;justify-content:center;margin-top:14px;font-size:30px"><span style="background:#fffaf0;border-radius:14px;padding:6px 18px">सूर्योदय %(sr)s</span><span style="background:#fffaf0;border-radius:14px;padding:6px 18px">सूर्यास्त %(ss)s</span><span style="background:#fffaf0;border-radius:14px;padding:6px 18px">%(pk)s</span></div>
%(kal)s
<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:16px;text-align:left">%(cards)s</div>
<div style="margin-top:16px;font-size:30px;color:#6b4a35">समय %(city)s के अनुसार · शुभ-अशुभ समय सामान्य परंपरा पर आधारित संकेत हैं</div>
<div style="margin-top:8px;font-size:44px;font-weight:700;color:#7c2d12">वरहिया हेल्प डेस्क · निःशुल्क ऐप</div>
<div style="font-size:46px;font-weight:700;color:#b45309;font-family:serif">varahiyahelpdesk.in</div>
</div></body></html>''' % dict(wd=E(d.get('wd', '')), dd=E(d.get('dd', '')), mon=E(d.get('mon', '')),
                                rt=E(info.get('ऋतु', '')), sr=E(d.get('sr', '')), ss=E(d.get('ss', '')), pk=E(d.get('pk', '')),
                                kal=kalbox, cards=cards, city=E(d.get('city', 'ग्वालियर')))
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1000})
        pg.set_content(page)
        pg.wait_for_timeout(500)
        h = pg.evaluate("document.getElementById('m').getBoundingClientRect().height") + 44
        pg.set_viewport_size({'width': 1080, 'height': int(h)})
        pg.screenshot(path=os.path.join(OUT, 'aaj_ka_panchang_rich.png'))
        b.close()
    print('ok rich poster')

if __name__ == '__main__':
    main()
