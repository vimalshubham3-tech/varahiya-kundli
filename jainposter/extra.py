from playwright.sync_api import sync_playwright
import json,sys,os,pathlib,datetime
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);os.chdir(HERE)
_ist=datetime.datetime.utcnow()+datetime.timedelta(hours=5,minutes=30)
YY,MM,DD=(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (_ist.year,_ist.month,_ist.day)
JS="""()=>{
const Y=@Y@,Mo=@M@,Dd=@D@,gi=CITIES.findIndex(c=>c[1]==='Gwalior'),c=CITIES[gi],lat=c[2],lon=c[3];
const hh=m=>String(Math.floor(m/60)%24).padStart(2,'0')+':'+String(m%60).padStart(2,'0');
const wd=new Date(Date.UTC(Y,Mo-1,Dd)).getUTCDay();
// --- moon segments (nak,pada)
const NK=360/27,PD=NK/4;const ms=[];let cur=null;
for(let m=0;m<=1440;m+=1){const jd=toJD(Y,Mo,Dd,Math.floor(m/60)%24,m%60,5.5)+(m>=1440?1:0);const P=allPlanets(jd);const L=P[1].lon;const n=Math.floor(L/NK),pd=Math.floor((L%NK)/PD)+1,r=Math.floor(L/30);
 const k=n+'|'+pd;if(cur&&cur.k===k){cur.b=m;}else{cur={k:k,n:n,pd:pd,r:r,a:m,b:m};ms.push(cur);}}
// --- lagna+moon rashi segments
const ls=[];cur=null;
for(let m=0;m<1440;m+=1){const jd=toJD(Y,Mo,Dd,Math.floor(m/60),m%60,5.5);const asc=rashiOf(nrm(ascTropical(jd,lat,lon)-ayanamsa(jd)));const mr=rashiOf(allPlanets(jd)[1].lon);const k=asc+'|'+mr;
 if(cur&&cur.k===k){cur.b=m+5;}else{cur={k:k,l:asc,mr:mr,a:m,b:m+5};ls.push(cur);}}
ls.forEach(x=>{x.h=((x.mr-x.l+12)%12)+1;});
// --- muhurat windows
const pcn=panchangAt(toJD(Y,Mo,Dd,12,0,5.5));const P12=pcn.P;const el=(a,b)=>{let x=Math.abs(P12[a].lon-P12[b].lon);return x>180?360-x:x;};
const lm2=lunarMonthOf(toJD(Y,Mo,Dd,12,0,5.5));
const out={};
for(const name of Object.keys(MUX)){const R=MUX[name],F=R.f||[];
  let dayBad=[];
  if(!(R.wd||WD_G).includes(wd))dayBad.push('वार');
  if(F.includes('khar')&&(pcn.sunR===8||pcn.sunR===11))dayBad.push('खरमास');
  if(F.includes('ast')){if(el(4,0)<11)dayBad.push('गुरु अस्त');if(el(5,0)<10)dayBad.push('शुक्र अस्त');}
  if(F.includes('adhik')&&lm2.adhik)dayBad.push('अधिक मास');
  const sh=pcn.t<=15;
  if(F.includes('chat')&&((lm2.m===3&&(!sh||pcn.t>=11&&sh))||[4,5,6].includes(lm2.m)||(lm2.m===7&&sh&&pcn.t<11)))dayBad.push('चातुर्मास');
  if(F.includes('pit')&&lm2.m===5&&!sh)dayBad.push('पितृ पक्ष');
  if(R.mo&&!R.mo.includes(lm2.m))dayBad.push('मास');
  const ok=[];
  if(!dayBad.length){for(let m=0;m<1440;m+=1){const pc=panchangAt(toJD(Y,Mo,Dd,Math.floor(m/60),m%60,5.5));let bad=false;
    if(!R.tb.includes(pc.t%15)||pc.t===30)bad=true;if(R.sk&&pc.t>15)bad=true;if(!R.nak.includes(pc.nak))bad=true;
    if(pc.kn.includes('विष्टि'))bad=true;if(BADYG.includes(YOGA_N.indexOf(pc.yg)))bad=true;
    if(YAMG[wd]===pc.nak||MRTY[wd]===pc.nak)bad=true;if(R.pan&&(pc.moonR===10||pc.moonR===11))bad=true;
    ok.push(bad?0:1);}}
  const w=[];let s=-1;ok.forEach((v,i)=>{if(v&&s<0)s=i;if((!v||i===ok.length-1)&&s>=0){w.push([s,(v?i+1:i)]);s=-1;}});
  out[name]={bad:dayBad,w:w};}
return {sn:Math.floor(P12[0].lon/NK),ms:ms,ls:ls,mu:out,wd:wd,RASHI:RASHI_H,NAKH:NAK_H,MOOL:vjNKD.MOOL,GANA:vjNKD.GANA,NADI:vjNKD.NADI,YONI:vjNKD.YONI,LORD:vjNKD.LORD}}"""
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':844},locale='hi-IN',service_workers='block')
    ctx.add_init_script("localStorage.setItem('vj_reg_v1',JSON.stringify({name:'x',mobile:'9977004518',done:1}));")
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(pathlib.Path(ROOT+'/index.html').as_uri(),wait_until='load');pg.wait_for_timeout(3500)
    r=pg.evaluate(JS.replace('@Y@',str(YY)).replace('@M@',str(MM)).replace('@D@',str(DD)));print(errs)
    json.dump(r,open('extra.json','w'),ensure_ascii=False)
    hh=lambda m:'%02d:%02d'%(m//60%24,m%60)
    print([(x['n'],x['pd'],hh(x['a']),hh(x['b'])) for x in r['ms']])
    print([(r['RASHI'][x['l']],r['RASHI'][x['mr']],x['h'],hh(x['a']),hh(x['b'])) for x in r['ls']])
    for k,v in r['mu'].items(): print(k,v['bad'],[(hh(a),hh(b)) for a,b in v['w']])
