# en_jobs.json के हर विज्ञापन-PDF को पढ़कर (OCR) अंतिम तिथि व MP-संकेत निकालता है; बीती तिथि वाले हटाता है; MP वाले ऊपर रखता है।
# केवल शीर्षक, तिथि और MP का निशान रखा जाता है; विज्ञापन का पाठ नहीं।
import json, re, subprocess, sys, os, tempfile, datetime as dt
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'en_jobs.json')
d = json.load(open(F, encoding='utf-8'))
TODAY = dt.date.today()
MON = {m: i + 1 for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
KEY = re.compile(r'last\s*date|closing|on or before|up\s*to|upto|not later than|within|extended|deadline|received', re.I)
MPRE = re.compile(r'madhya\s*pradesh|bhopal|indore|gwalior|jabalpur|ujjain|\bsagar\b|\brewa\b|bhind|morena|\bmp\b|\bm\.p\b|\b4[5-8]\d{4}\b', re.I)

def dates(t):
    out = []
    for m in re.finditer(r'\b(\d{1,2})[./-](\d{1,2})[./-](20\d{2})\b', t):
        try: out.append(dt.date(int(m[3]), int(m[2]), int(m[1])))
        except ValueError: pass
    for m in re.finditer(r'\b(\d{1,2})(?:st|nd|rd|th)?[ ,-]+([A-Za-z]{3,9})[ ,.-]+(20\d{2})\b', t):
        k = MON.get(m[2][:3].lower())
        if k:
            try: out.append(dt.date(int(m[3]), k, int(m[1])))
            except ValueError: pass
    for m in re.finditer(r'\b([A-Za-z]{3,9})\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(20\d{2})\b', t):
        k = MON.get(m[1][:3].lower())
        if k:
            try: out.append(dt.date(int(m[3]), k, int(m[2])))
            except ValueError: pass
    return out

def ocr(url):
    with tempfile.TemporaryDirectory() as td:
        pdf = td + '/a.pdf'
        if subprocess.run(['curl', '-sfL', '-m', '60', '-A', 'Mozilla/5.0', url, '-o', pdf]).returncode: return ''
        if subprocess.run(['pdftoppm', '-r', '130', '-l', '3', '-png', pdf, td + '/p'], capture_output=True).returncode: return ''
        txt = ''
        for f in sorted(os.listdir(td)):
            if f.endswith('.png'):
                txt += subprocess.run(['tesseract', td + '/' + f, 'stdout', '-l', 'eng'], capture_output=True, text=True).stdout + '\n'
        return txt

res = []
for a in d.get('ads', []):
    try: txt = ocr(a['p'])
    except Exception: txt = ''
    ds = []
    for line in txt.split('\n'):
        if KEY.search(line): ds += dates(line)
    if not ds: ds = [x for x in dates(txt) if x >= TODAY - dt.timedelta(days=1)]   # शब्द-संकेत नहीं मिला तो भविष्य की कोई भी तिथि
    dl = max(ds) if ds else None
    mp = bool(MPRE.search(a['t'] + ' ' + txt))
    if dl: keep = dl >= TODAY
    elif a.get('iss'): keep = (TODAY - dt.date.fromisoformat(a['iss'])).days <= 45
    else: keep = True
    print(('KEEP' if keep else 'DROP'), 'MP' if mp else '--', dl, a['t'][:55])
    if keep:
        o = {'t': a['t'], 'p': a['p'], 'mp': 1 if mp else 0}
        if dl: o['dl'] = dl.isoformat()
        res.append(o)
res.sort(key=lambda x: -x['mp'])
d['ads'] = res
json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False)
print('ads kept:', len(res))
