import subprocess,sys,os,shutil,datetime
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
ist=datetime.datetime.utcnow()+datetime.timedelta(hours=5,minutes=30)
a=sys.argv[1:4] if len(sys.argv)>3 else [str(ist.year),str(ist.month),str(ist.day)]
for f in ('extra.py','gen.py','aahar.py','saar.py'):
    r=subprocess.run([sys.executable,HERE+'/'+f]+a,capture_output=True,text=True)
    if r.returncode: print(r.stdout[-800:],r.stderr[-1500:]);sys.exit(1)
out=ROOT+'/daily/common';os.makedirs(out,exist_ok=True)
r=subprocess.run([sys.executable,HERE+'/pdf.py'],capture_output=True,text=True)
if r.returncode==0 and os.path.exists(HERE+'/poster.pdf'): shutil.copy(HERE+'/poster.pdf',out+'/jain_panchang.pdf')
else: print('pdf skipped',r.stderr[-300:])
shutil.copy(HERE+'/poster.png',out+'/jain_panchang.png');shutil.copy(HERE+'/aahar.png',out+'/jain_aahar.png');shutil.copy(HERE+'/saar.png',out+'/jain_saar.png')
for th in ('green','blue','white','pink','dark'): shutil.copy(HERE+'/poster_%s.png'%th,out+'/jain_panchang_%s.png'%th)
d='%04d-%02d-%02d'%tuple(int(x) for x in a)
shutil.copy(HERE+'/poster.png',out+'/jain_panchang_'+d+'.png')
import glob
old=sorted(glob.glob(out+'/jain_panchang_20*.png'))[:-7]
for f in old: os.remove(f)
open(HERE+'/caption.txt','w',encoding='utf-8').write('🪔 वरहिया जैन पंचांग · %s/%s/%s · ग्वालियर\n\n👶 आज जन्मे बालक का भविष्यफल, पाया, गण-नाड़ी-योनि: https://varahiyahelpdesk.in/?bl=1&blt=sv\n\nकुंडली, मिलान, मुहूर्त: tinyurl.com/varahiya-jyotish-darshan'%(a[2].zfill(2),a[1].zfill(2),a[0]))
print('ok',a)
