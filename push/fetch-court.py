#!/usr/bin/env python3
# MP कोर्ट की कार्य-स्थिति सुर्ख़ियाँ -> court_news.json (केवल शीर्षक + मूल साइट का लिंक; केवल एडमिन पेज में दिखता है)
import json, re, sys, time, urllib.parse, urllib.request, email.utils, datetime
import xml.etree.ElementTree as ET

Q = [
 "मध्यप्रदेश हाईकोर्ट अवकाश OR बंद OR सर्कुलर OR अधिसूचना when:7d",
 "मध्यप्रदेश जिला न्यायालय अवकाश OR छुट्टी OR कार्य OR लोक अदालत when:7d",
 "ग्वालियर हाईकोर्ट खंडपीठ अधिवक्ता OR वकील OR अवकाश when:7d",
 "MP High Court holiday OR vacation OR circular OR notification when:7d",
 "मुरैना कोर्ट अधिवक्ता OR वकील OR लोक अदालत OR अवकाश when:7d",
 "मध्यप्रदेश कोर्ट ई-फाइलिंग OR ई-कोर्ट OR नई व्यवस्था when:7d",
]
COURT = re.compile(r"कोर्ट|न्यायालय|अदालत|High Court|अधिवक्ता|वकील|बार एसोसिएशन|बार काउंसिल", re.I)
MP = re.compile(r"मध्य ?प्रदेश|एमपी|\bMP\b|Madhya|जबलपुर|ग्वालियर|इंदौर|भोपाल|मुरैना|भिंड|दतिया|शिवपुरी|श्योपुर|Jabalpur|Gwalior|Indore", re.I)
POS = re.compile(r"अवकाश|छुट्टी|बंद|सर्कुलर|अधिसूचना|नोटिफिकेशन|लोक अदालत|ई-फाइलिंग|ई-कोर्ट|कैलेंडर|वेकेशन|हड़ताल|कार्य|समय|नई व्यवस्था|निर्देश|दिशा|नियम|holiday|vacation|circular|notification|e-filing|lok adalat|working|closed", re.I)
NEG = re.compile(r"सजा|उम्रकैद|फांसी|दुष्कर्म|रेप|बलात्कार|हत्या|मर्डर|गिरफ्तार|आरोपी|लूट|अपहरण|भाजपा|कांग्रेस|बीजेपी|विधायक|सांसद|मंत्री|मुख्यमंत्री|नेता|चुनाव|राजनीति|धर्मांतरण|जिहाद|मस्जिद|चर्च|आत्महत्या|मौत|TET|टीईटी|भर्ती परीक्षा|पात्रता परीक्षा")
UA = {"User-Agent": "Mozilla/5.0 (varahiyahelpdesk court fetch)"}

def get(q):
    u = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q, "hl": "hi", "gl": "IN", "ceid": "IN:hi"})
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
        except Exception as e:
            print("retry", q, e, file=sys.stderr); time.sleep(4)
    return b""

out, seen = [], set()
for q in Q:
    raw = get(q); time.sleep(3)
    if not raw: continue
    try: root = ET.fromstring(raw)
    except Exception: continue
    for it in root.iter("item"):
        t = (it.findtext("title") or "").strip()
        src = (it.findtext("source") or "").strip()
        if src and t.endswith(" - " + src): t = t[: -len(src) - 3].strip()
        link = (it.findtext("link") or "").strip()
        if not t or not link.startswith("https://"): continue
        if not (COURT.search(t) and MP.search(t) and POS.search(t)) or NEG.search(t): continue
        k = re.sub(r"\W+", "", t)[:40]
        if k in seen: continue
        seen.add(k)
        try: ts = int(email.utils.parsedate_to_datetime(it.findtext("pubDate")).timestamp())
        except Exception: ts = 0
        out.append({"t": t[:150], "s": src[:40], "u": link, "p": ts})
out.sort(key=lambda x: -x["p"])
print(len(out), "नई/ताज़ा ख़बरें")
for x in out: print(" -", x["t"], "|", x["s"])
if not out:
    print("कुछ नहीं मिला; फ़ाइल नहीं बदली"); sys.exit(0)
# पुरानी ख़बरें हटाई नहीं जातीं: नई ख़बरें पुरानी सूची में जोड़ी जाती हैं (नई ऊपर), अधिकतम 500
try:
    old_items = json.load(open("court_news.json", encoding="utf8")).get("items", [])
except Exception:
    old_items = []
keys = {re.sub(r"\W+", "", x["t"])[:40] for x in old_items}
added = [x for x in out if re.sub(r"\W+", "", x["t"])[:40] not in keys]
out = sorted(added + old_items, key=lambda x: -x.get("p", 0))[:500]
print("जोड़ी गई:", len(added), "| कुल:", len(out))
ist = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
json.dump({"updated": ist.strftime("%Y-%m-%d %H:%M"), "items": out}, open("court_news.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
