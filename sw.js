// service worker: ऐप-पृष्ठ फ़ोन में सहेजकर तुरंत खोलता है (पीछे से नया संस्करण लाता है) + सूचना (push)।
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
  var net=function(){return fetch(r).then(function(res){if(res&&res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(key,cp);});}return res;});};
  if(fresh){e.respondWith(net().catch(function(){return caches.match(key);}));return;}
  e.respondWith(caches.open(C).then(function(c){return c.match(key).then(function(hit){
    var p=net().catch(function(){return null;});
    if(hit){e.waitUntil(p);return hit;}
    return p.then(function(res){return res||Response.error();});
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
