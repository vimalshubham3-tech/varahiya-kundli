import os,pathlib
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(HERE)
from playwright.sync_api import sync_playwright
from reportlab.pdfgen import canvas
from PIL import Image
URL='https://varahiyahelpdesk.in/?bl=1&blt=sv'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':1400});pg.goto(pathlib.Path(HERE+'/poster.html').as_uri());pg.wait_for_timeout(800)
    r=pg.evaluate("(()=>{var e=document.querySelector('.t2');var q=e.getBoundingClientRect();var pr=document.querySelector('.page').getBoundingClientRect();return [q.left-pr.left,q.top-pr.top,q.width,q.height]})()")
    b.close()
w,h=Image.open(HERE+'/poster.png').size
c=canvas.Canvas(HERE+'/poster.pdf',pagesize=(w,h));c.drawImage(HERE+'/poster.png',0,0,w,h)
x,y,rw,rh=r;c.linkURL(URL,(x,h-y-rh,x+rw,h-y),relative=0,thickness=0)
c.save();print('ok pdf',r)
