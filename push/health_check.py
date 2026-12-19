#!/usr/bin/env python3
"""रोज़ की स्वास्थ्य-जाँच: साइट व आज के पोस्टर ठीक हैं या नहीं। गड़बड़ी हो तो कारण छापकर exit 1।
चलाने का तरीका:  python3 push/health_check.py"""
import datetime, email.utils, json, re, sys, urllib.request

SITE = 'https://varahiyahelpdesk.in/'
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
today = datetime.datetime.now(IST).date()
bad = []

def get(path, head=False):
    req = urllib.request.Request(SITE + path + ('?c=%d' % datetime.datetime.now().timestamp()), method='HEAD' if head else 'GET',
                                 headers={'Cache-Control': 'no-cache', 'User-Agent': 'vj-health'})
    return urllib.request.urlopen(req, timeout=30)

def ist_date(lm):
    return email.utils.parsedate_to_datetime(lm).astimezone(IST).date()

def check(name, fn):
    try:
        fn()
    except Exception as e:
        bad.append('%s: %s' % (name, str(e)[:120]))

def c_index():
    t = get('index.html').read(60000).decode('utf-8', 'ignore')
    if not re.search(r'name="vj-ver"\s+content="\d+"', t):
        raise Exception('vj-ver नहीं मिला')

def c_today():
    d = json.loads(get('daily/today.json').read().decode('utf-8'))
    if d.get('date') != str(today):
        raise Exception('today.json की तारीख़ %s, आज %s' % (d.get('date'), today))

def c_img(path):
    def f():
        r = get(path, head=True)
        if r.status != 200:
            raise Exception('status %s' % r.status)
        lm = r.headers.get('Last-Modified')
        if lm and ist_date(lm) != today:
            raise Exception('पुरानी फ़ाइल (%s)' % ist_date(lm))
    return f

def c_jobs():
    json.loads(get('jobs.json').read().decode('utf-8'))

check('index.html', c_index)
check('today.json', c_today)
check('compact पोस्टर', c_img('daily/common/compact_panchang_%s.png' % today))
check('ग्वालियर पंचांग पोस्टर', c_img('daily/gwalior/panchang.png'))
check('भरा-पूरा पोस्टर', c_img('daily/common/aaj_ka_panchang_rich.png'))
check('jobs.json', c_jobs)
if bad:
    print('GADBAD:\n' + '\n'.join(bad))
    sys.exit(1)
print('OK सब ठीक', today)
