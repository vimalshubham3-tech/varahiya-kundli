/* ऐप फ़ोन में रखने का प्रस्ताव — लैंडिंग पन्नों के लिए (index.html जैसा ही) */
(function(){try{
var D=document,W=window;
if((W.matchMedia&&W.matchMedia('(display-mode: standalone)').matches)||navigator.standalone)return;
if(!D.querySelector('link[rel="manifest"]')){var l=D.createElement('link');l.rel='manifest';l.href='manifest.webmanifest';D.head.appendChild(l);}
try{if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});}catch(e){}
var ua=navigator.userAgent||'',ios=/iphone|ipad|ipod/i.test(ua),dp=null,asked=false,AK='vj_auto_inst';
function skipped(){try{return +localStorage.getItem(AK)>Date.now();}catch(e){return false;}}
function snooze(d){try{localStorage.setItem(AK,String(Date.now()+d*864e5));}catch(e){}}
function box(id,html,ok){
  if(D.getElementById(id)||!D.body)return;
  var d=D.createElement('div');d.id=id;
  d.style.cssText='position:fixed;left:10px;right:10px;bottom:10px;z-index:99999;background:#fff4d6;border:3px solid #6b1d2a;border-radius:18px;padding:14px 14px 10px;box-shadow:0 8px 28px rgba(0,0,0,.4);font-size:17px;line-height:1.5;color:#3b1d0a;text-align:center;font-family:inherit';
  d.innerHTML=html+'<div style="margin-top:8px"><button type="button" class="vjx" style="border:0;background:#6b1d2a;color:#fff;border-radius:10px;padding:8px 18px;font:inherit">ठीक है</button></div>';
  D.body.appendChild(d);d.querySelector('.vjx').onclick=function(){snooze(0.04);d.remove();};
}
function bar(){
  if(!dp||skipped()||D.getElementById('vj_ib')||!D.body)return;
  var b=D.createElement('div');b.id='vj_ib';
  b.style.cssText='position:fixed;left:10px;right:10px;bottom:10px;z-index:99999;background:#1b6b2f;color:#fff;border-radius:16px;padding:12px 14px;box-shadow:0 6px 22px rgba(0,0,0,.4);display:flex;gap:10px;align-items:center;font-size:17px;font-family:inherit';
  b.innerHTML='<span style="flex:1;line-height:1.35"><b>📲 ऐप फ़ोन में रखें</b><br><small style="opacity:.9">एक बार दबाएँ — आइकन होम स्क्रीन पर</small></span><button type="button" id="vj_ib_go" style="border:0;background:#fff;color:#1b6b2f;border-radius:10px;padding:10px 16px;font:inherit;font-weight:800">इंस्टॉल</button><button type="button" id="vj_ib_x" aria-label="बंद" style="border:0;background:transparent;color:#fff;font-size:22px;padding:4px 6px">✕</button>';
  D.body.appendChild(b);
  b.querySelector('#vj_ib_go').onclick=function(){b.remove();if(asked||!dp)return;asked=true;try{dp.prompt();dp.userChoice.then(function(r){snooze(r&&r.outcome==='accepted'?3650:0.04);dp=null;});}catch(e){}};
  b.querySelector('#vj_ib_x').onclick=function(){snooze(0.04);b.remove();};
}
W.addEventListener('beforeinstallprompt',function(e){e.preventDefault();dp=e;setTimeout(bar,1200);});
W.addEventListener('appinstalled',function(){dp=null;snooze(3650);['vj_ib','vj_ios','vj_andfb'].forEach(function(i){var x=D.getElementById(i);if(x)x.remove();});});
function auto(){if(asked||!dp||skipped())return;asked=true;try{dp.prompt();dp.userChoice.then(function(r){snooze(r&&r.outcome==='accepted'?3650:0.04);dp=null;});}catch(e){}}
['pointerup','touchend','click'].forEach(function(t){D.addEventListener(t,function(){setTimeout(auto,60);},{capture:true,passive:true});});
if(ios&&/safari/i.test(ua)&&!/crios|fxios/i.test(ua)){
  setTimeout(function(){if(skipped())return;box('vj_ios','<b style="font-size:19px;color:#6b1d2a">📲 ऐप को फ़ोन में रखें</b><br>नीचे बीच में <b>Share ⬆️</b> दबाएँ,<br>फिर <b>"Add to Home Screen"</b> चुनें, फिर <b>Add</b>।');},2500);
}
if(!ios&&/android|mobile/i.test(ua)){
  setTimeout(function(){if(dp||asked||skipped()||D.getElementById('vj_ib'))return;box('vj_andfb','<b style="font-size:19px;color:#6b1d2a">📲 ऐप को फ़ोन में रखें</b><br>ब्राउज़र का <b>मेनू (⋮)</b> दबाएँ, फिर <b>"Install app"</b> / <b>"Add to Home screen"</b> चुनें।');},7000);
}
}catch(e){}})();
