// service worker: ऐप खुलते ही पहले सर्वर से ताज़ा संस्करण (धीमा नेट/ऑफ़लाइन हो तो सहेजा हुआ) + सूचना (push)।
var C='vj-shell-1';
self.addEventListener('install',function(e){self.skipWaiting();e.waitUntil(caches.open(C).then(function(c){return Promise.all(['icon-192.png','./'].map(function(u){return c.add(u).catch(function(){});}));}));});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(n){return n!==C;}).map(function(n){return caches.delete(n);}));}).then(function(){return self.clients.claim();}));});
function isPage(r){var u=new URL(r.url);return r.method==='GET'&&u.origin===self.location.origin&&(r.mode==='navigate')&&/\/(index\.html)?$/.test(u.pathname);}
self.addEventListener('fetch',function(e){
  var r=e.request;
  if(r.method==='GET'&&/\/img\/bhk\/\d+\.webp$/.test(new URL(r.url).pathname)){
    e.respondWith(caches.open(C).then(function(c){return c.match(r).then(function(h){return h||fetch(r).then(function(res){if(res&&res.ok){c.put(r,res.clone());}return res;});});}));return;}
  if(!isPage(r)){return;}
  var u=new URL(r.url),key=new Request(u.origin+u.pathname),fresh=u.searchParams.has('v');
  /* हर बार सर्वर से ताज़ा जाँच (ETag से — बदला न हो तो भारी डाउनलोड नहीं); 3 सेकंड में जवाब न मिले तो सहेजा हुआ पन्ना */
  var net=function(){return fetch(r.url,{cache:'no-cache'}).then(function(res){if(res&&res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(key,cp);});}return res;});};
  if(fresh){e.respondWith(net().catch(function(){return caches.match(key);}));return;}
  e.respondWith(caches.open(C).then(function(c){return c.match(key).then(function(hit){
    var p=net();
    if(!hit){return p.catch(function(){return Response.error();});}
    var quiet=p.catch(function(){return null;});e.waitUntil(quiet);
    return Promise.race([p,new Promise(function(ok){setTimeout(function(){ok(null);},3000);})]).then(function(res){return res||hit;}).catch(function(){return hit;});
  });}));
});
self.addEventListener('push',function(e){
  var d={};try{d=e.data?e.data.json():{};}catch(x){}
  e.waitUntil(self.registration.showNotification(d.title||'🔆 आज का राशिफल',{body:d.body||'आज की चंद्र-राशि व 12 राशियों का फल देखें',icon:new URL('icon-192.png',self.registration.scope).href,badge:new URL('icon-192.png',self.registration.scope).href,tag:d.tag||'vj-daily',image:d.image||undefined,data:{url:d.url||'./?rf=1'}}));
});
self.addEventListener('notificationclick',function(e){
  e.notification.close();var u=(e.notification.data&&e.notification.data.url)||'./';
  e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(function(l){
    for(var i=0;i<l.length;i++){if('focus' in l[i]){l[i].navigate(u);return l[i].focus();}}
    return self.clients.openWindow(u);}));
});
