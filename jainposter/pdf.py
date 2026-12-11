import os,pathlib
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(HERE)
from playwright.sync_api import sync_playwright
from reportlab.pdfgen import canvas
from PIL import Image
URL='https://varahiyahelpdesk.in/?bl=1&blt=sv'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':3200});pg.goto(pathlib.Path(HERE+'/poster.html').as_uri());pg.wait_for_timeout(2055)
    HH=pg.evaluate("()=>{const g=document.querySelector('.ft').previousElementSibling.getBoundingClientRect().bottom+window.scrollY;const H=Math.ceil(g+26+128);document.querySelector('.page').style.height=H+'px';return H}")
    r=pg.evaluate("(()=>{var e=document.querySelector('.t2');var q=e.getBoundingClientRect();var pr=document.querySelector('.page').getBoundingClientRect();return [q.left-pr.left,q.top-pr.top,q.width,q.height]})()")
    pg.evaluate("""()=>{var e=document.querySelector('.t2'),pr=document.querySelector('.page');var d=document.createElement('div');d.textContent='👆 भविष्यफल व पाया देखने के लिए ऊपर के बॉक्स पर टैप करें';var q=e.getBoundingClientRect(),p=pr.getBoundingClientRect();d.style.cssText='position:absolute;left:50%;transform:translateX(-50%);top:'+(q.bottom-p.top+1)+'px;background:#1f6b1f;color:#fff;font-weight:800;font-size:21px;padding:2px 24px;border-radius:30px;border:3px solid #ffe08a;white-space:nowrap;z-index:50;box-shadow:0 3px 8px #0006';pr.appendChild(d)}""")
    pg.screenshot(path=HERE+'/poster_pdf.png',clip={'x':0,'y':0,'width':1080,'height':HH})
    b.close()
w,h=Image.open(HERE+'/poster_pdf.png').size
c=canvas.Canvas(HERE+'/poster.pdf',pagesize=(w,h));c.drawImage(HERE+'/poster_pdf.png',0,0,w,h)
x,y,rw,rh=r;c.linkURL(URL,(x,h-y-rh,x+rw,h-y),relative=0,thickness=0)
c.save();print('ok pdf',r)
