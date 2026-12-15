#!/usr/bin/env python3
"""कॉम्पैक्ट पंचांग पोस्टर (ग्वालियर) -> daily/common/compact_panchang.png और compact_panchang_YYYY-MM-DD.png
ऐप की अपनी इंजन (window.vjCompact) से बनता है; रोज़ की ऑटो-सूचना में यही फ़ोटो जाती है।
चलाने का तरीका:  python3 push/compact_poster.py
"""
import base64, io, datetime, functools, glob, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'daily', 'common')
APP = None  # main() में लोकल http-सर्वर का पता (बैकग्राउंड-चित्र canvas को 'tainted' न करे इसलिए file:// नहीं)
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
today = datetime.datetime.now(IST).date()
CITY = 'ग्वालियर'
THEME = 'saffron'

def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = functools.partial(Q, directory=ROOT)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    global APP
    srv = serve()
    APP = 'http://127.0.0.1:%d/index.html' % srv.server_address[1]
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 800}, device_scale_factor=1, service_workers='block',
                            timezone_id='Asia/Kolkata', locale='hi-IN')
        ctx.add_init_script("localStorage.setItem('vj_reg_v1',JSON.stringify({name:'वरहिया हेल्प डेस्क',mobile:'9977004518',done:1}));"
                            "localStorage.setItem('vj_prof_v1',JSON.stringify({show:0,photo:0}));")
        pg = ctx.new_page()
        pg.goto(APP)
        pg.wait_for_timeout(2500)
        cfg = {}
        try:
            cfg = json.load(open(os.path.join(ROOT, 'jainpanchang_config.json'), encoding='utf-8'))
        except Exception:
            pass
        pg.evaluate("(c)=>{if(window.vjJPCfg)Object.assign(window.vjJPCfg,c);}", cfg)
        pg.evaluate("""([n,v])=>{const s=document.getElementById('pn_place');const o=[...s.options].find(o=>o.textContent.trim()===n);
          s.value=o.value;const e=document.getElementById('pn_date');e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));
          document.getElementById('pn_go').click();}""", [CITY, today.isoformat()])
        pg.wait_for_timeout(1500)
        pg.evaluate('document.fonts.ready')
        theme = cfg.get('theme') or THEME
        d = pg.evaluate("""(t)=>new Promise(res=>{const X=window.vjCompact.get();
          window.vjCompact.render(window.vjPoster.TH[t],X,cv=>res(cv.toDataURL('image/png')));})""", theme)
        raw = base64.b64decode(d.split(',')[1])
        b.close()
    if len(raw) < 20000:
        print('बहुत छोटी फ़ाइल — पोस्टर नहीं बना'); sys.exit(1)
    for name in ('compact_panchang.png', 'compact_panchang_%s.png' % today.isoformat()):
        open(os.path.join(OUT, name), 'wb').write(raw)
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(raw)).convert('RGB')
        for name in ('compact_panchang.pdf', 'compact_panchang_%s.pdf' % today.isoformat()):
            im.save(os.path.join(OUT, name), 'PDF', resolution=150)
    except Exception as e:
        print('PDF नहीं बनी', e)
    for ext in ('png', 'pdf'):
        for f in sorted(glob.glob(os.path.join(OUT, 'compact_panchang_20*.' + ext)))[:-7]:
            os.remove(f)
    print('ठीक', today.isoformat(), len(raw))

if __name__ == '__main__':
    main()
