import subprocess,sys,os,shutil,datetime
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
ist=datetime.datetime.utcnow()+datetime.timedelta(hours=5,minutes=30)
a=sys.argv[1:4] if len(sys.argv)>3 else [str(ist.year),str(ist.month),str(ist.day)]
for f in ('extra.py','gen.py'):
    r=subprocess.run([sys.executable,HERE+'/'+f]+a,capture_output=True,text=True)
    if r.returncode: print(r.stdout[-800:],r.stderr[-1500:]);sys.exit(1)
out=ROOT+'/daily/gwalior';os.makedirs(out,exist_ok=True)
shutil.copy(HERE+'/poster.png',out+'/jain_panchang.png')
print('ok',a)
