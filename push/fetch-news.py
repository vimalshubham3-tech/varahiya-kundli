#!/usr/bin/env python3
# ज़िला-वार स्थानीय सुर्ख़ियाँ -> news.json (केवल शीर्षक + मूल साइट का लिंक; केवल समाज/धर्म/शिक्षा/रोज़गार/कार्यक्रम विषय)
import json, re, sys, time, urllib.parse, urllib.request, email.utils, datetime
import xml.etree.ElementTree as ET

DIST = ["मुरैना","ग्वालियर","भिंड","श्योपुर","दतिया","शिवपुरी","गुना","अशोकनगर","भोपाल","इंदौर","जबलपुर","उज्जैन","सागर","छतरपुर","टीकमगढ़","रीवा","सतना","कटनी","देवास","रतलाम"]
POS = ["जैन","मुनि","आचार्य","मंदिर","महोत्सव","पंचकल्याणक","विधान","प्रवचन","धार्मिक","कथा","यात्रा","मेला","समाज","सम्मान","शिक्षा","स्कूल","कॉलेज","विश्वविद्यालय","परीक्षा","रिज़ल्ट","रिजल्ट","छात्र","भर्ती","रोजगार","रोज़गार","नौकरी","शिविर","कार्यक्रम","सेवा","स्वास्थ्य","योजना","आयोजन","जयंती","पर्व","उत्सव","भजन","पूजा","प्रशिक्षण","अभियान","जागरूकता","विकास","रोज़गार","मेला","टूर्नामेंट","खेल","प्रतियोगिता","सम्मेलन","समारोह","दीक्षा","अनुष्ठान","साधु","संत","गुरु"]
NEG = ["हत्या","मर्डर","रेप","दुष्कर्म","बलात्कार","लूट","चोरी","गिरफ्तार","आरोपी","पुलिस","मौत","शव","हादसा","दुर्घटना","आत्महत्या","फायरिंग","गोली","अपहरण","छेड़छाड़","भाजपा","कांग्रेस","बीजेपी","विधायक","सांसद","मंत्री","चुनाव","नेता","विवाद","हिंसा","दंगा","तनाव","धमकी","ठगी","अवैध","नशा","कुख्यात","बदमाश","FIR","एफआईआर","जुआ","सट्टा","सीएम","मुख्यमंत्री","प्रधानमंत्री","आंदोलन","प्रदर्शन","धरना","बवाल","आरोप","घोटाला","भ्रष्टाचार","मस्जिद","चर्च","मजार","धर्मांतरण","जिहाद","हिंदू","मुस्लिम","ब्राह्मण","दलित","चिकन","मांस","निलंबित","कांग्रेस","जीतू","भाजपा","Minister","मोदी","अमित शाह","राजनीति"]
UA = {"User-Agent": "Mozilla/5.0 (varahiyahelpdesk news fetch)"}

def get(q):
    u = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q, "hl": "hi", "gl": "IN", "ceid": "IN:hi"})
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
        except Exception as e:
            print("retry", q, e, file=sys.stderr); time.sleep(3)
    return b""

def items(d):
    out, seen = [], set()
    q = d + " (जैन OR समाज OR शिक्षा OR रोजगार OR कार्यक्रम OR धार्मिक OR महोत्सव OR शिविर) when:2d"
    raw = get(q)
    if not raw: return out
    try: root = ET.fromstring(raw)
    except Exception: return out
    for it in root.iter("item"):
        t = (it.findtext("title") or "").strip()
        src = (it.findtext("source") or "").strip()
        if src and t.endswith(" - " + src): t = t[: -len(src) - 3].strip()
        link = (it.findtext("link") or "").strip()
        if not t or not link or not link.startswith("https://"): continue
        if d not in t: continue
        if any(n in t for n in NEG): continue
        if not any(p in t for p in POS): continue
        k = re.sub(r"\W+", "", t)[:40]
        if k in seen: continue
        seen.add(k)
        try: ts = email.utils.parsedate_to_datetime(it.findtext("pubDate")).timestamp()
        except Exception: ts = 0
        out.append({"t": t[:140], "s": src[:40], "u": link, "p": int(ts)})
    out.sort(key=lambda x: -x["p"])
    return out[:8]

NEAR = {"मुरैना":["ग्वालियर","भिंड","श्योपुर"],"ग्वालियर":["मुरैना","भिंड","दतिया","शिवपुरी"],"भिंड":["मुरैना","ग्वालियर","दतिया"],"श्योपुर":["मुरैना","शिवपुरी","ग्वालियर"],"दतिया":["ग्वालियर","भिंड","शिवपुरी"],"शिवपुरी":["ग्वालियर","गुना","दतिया","अशोकनगर"],"गुना":["अशोकनगर","शिवपुरी","भोपाल"],"अशोकनगर":["गुना","शिवपुरी","भोपाल"],"भोपाल":["इंदौर","सागर","देवास"],"इंदौर":["उज्जैन","देवास","भोपाल"],"जबलपुर":["कटनी","सागर","रीवा"],"उज्जैन":["इंदौर","देवास","रतलाम"],"सागर":["छतरपुर","भोपाल","कटनी"],"छतरपुर":["सागर","टीकमगढ़","सतना"],"टीकमगढ़":["छतरपुर","सागर"],"रीवा":["सतना","कटनी"],"सतना":["रीवा","कटनी","छतरपुर"],"कटनी":["जबलपुर","सतना","सागर"],"देवास":["इंदौर","उज्जैन","भोपाल"],"रतलाम":["उज्जैन","इंदौर","देवास"]}
own = {}
for d in DIST:
    own[d] = items(d); print(d, len(own[d]))
    time.sleep(3)
res = {}
for d in DIST:
    L = list(own[d])
    if len(L) < 5:
        seen = {re.sub(r"\W+", "", x["t"])[:40] for x in L}
        for nb in NEAR.get(d, []):
            for x in own.get(nb, []):
                k = re.sub(r"\W+", "", x["t"])[:40]
                if k in seen or len(L) >= 6: continue
                seen.add(k); y = dict(x); y["n"] = nb; L.append(y)
    res[d] = L
if sum(len(v) for v in res.values()) == 0:
    print("कुछ नहीं मिला; फ़ाइल नहीं बदली"); sys.exit(0)
ist = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
json.dump({"updated": ist.strftime("%Y-%m-%d %H:%M"), "d": res}, open("news.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
