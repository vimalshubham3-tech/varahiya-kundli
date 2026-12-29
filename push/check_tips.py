#!/usr/bin/env python3
"""legal_tips.json auto-check: structure, duplicates, size, risky patterns. Exit 1 on any problem."""
import json,re,sys
p=sys.argv[1] if len(sys.argv)>1 else 'legal_tips.json'
a=json.load(open(p,encoding='utf-8'))
bad=[];seen=set()
for i,x in enumerate(a):
    if not isinstance(x,dict) or set(x)-{'t','b','m','l'} or not x.get('t') or not x.get('b'):bad.append((i,'structure'));continue
    t=x['t'].strip()
    if t in seen:bad.append((i,'duplicate title:'+t))
    seen.add(t)
    full=x['b']+x.get('m','')
    if x.get('l') and not re.fullmatch(r'https://([\w-]+\.)+(gov\.in|nic\.in|rbi\.org\.in)(/[\w./\-]*)?',x['l']):bad.append((i,'link not official:'+t))
    if len(x['b'])>420 or len(full)>1100:bad.append((i,'too long:'+t))
    if len(x['b'])<60:bad.append((i,'too short:'+t))
    if re.search(r"https?://(?!(www\.)?(cybercrime|cms\.rbi|rtionline|services\.ecourts|varahiyahelpdesk|e-daakhil|consumerhelpline|nalsa|indiacode)[\w.\-]*)",full):bad.append((i,'unknown link:'+t))
    if re.search(r"[A-Za-z]{4,}\s*\d{10}|\b\d{10}\b",full):bad.append((i,'phone-like number:'+t))
    if '\u0000' in full or "'" in full and False:bad.append((i,'bad char:'+t))
    if not re.search(r'[\u0900-\u097F]',x['b']):bad.append((i,'not hindi:'+t))
print(len(a),'tips;',len(bad),'problems')
for b in bad:print(b)
sys.exit(1 if bad else 0)
