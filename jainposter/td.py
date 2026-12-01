import sys,json,os,pathlib
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
Y_,M_,D_=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.add_init_script("localStorage.setItem('vj_reg_v1','{\"n\":\"t\",\"m\":\"9999999999\"}')")
    pg.goto(pathlib.Path(ROOT+'/index.html').as_uri());pg.wait_for_timeout(2500)
    r=pg.evaluate("""([y,m,d])=>{const c=CITIES.find(c=>c[1]==='Gwalior');const h=vjTdBuild(y,m,c);const t=document.createElement('div');t.innerHTML=h;const row=t.querySelector('.tw tbody').rows[d-1];const sp=row.cells[3].querySelector('span');const pb=row.cells[3].querySelector('b');return {cells:[...row.cells].map(x=>x.textContent.replace(/\\s+/g,' ').trim()),html2:row.cells[2].innerHTML,kal:sp?sp.textContent.replace('🌸','').replace(/\\s+/g,' ').trim():'',parv:pb?pb.textContent.trim():''}}""",[Y_,M_,D_])
    print(json.dumps(r,ensure_ascii=False));b.close()
