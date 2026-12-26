import urllib.request, re, sys
from html.parser import HTMLParser
UA={"User-Agent":"Mozilla/5.0"}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.a=[]; s.h=None; s.t=""
    def handle_starttag(s,t,a):
        if t=="a": s.h=dict(a).get("href"); s.t=""
    def handle_data(s,d):
        if s.h is not None: s.t+=d
    def handle_endtag(s,t):
        if t=="a" and s.h is not None: s.a.append((" ".join(s.t.split()),s.h)); s.h=None
for u in ["https://district.mphc.gov.in/en/node/23","https://district.mphc.gov.in/en/staff","https://mphc.gov.in/hi/node/29"]:
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40); b=r.read().decode("utf8","replace")
        p=P(); p.feed(b); print("==",u,r.status,len(b),len(p.a))
        for t,h in p.a:
            if re.search(r"transfer|posting|circular|order|judicial|work|leave|staff|calendar|PDF|pdf|node",(t+" "+(h or "")),re.I): print(" ",t[:90],"|",h)
    except Exception as e: print("ERR",u,e)
