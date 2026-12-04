// सामायिक-स्मरण: जैन पोस्टर के डेटा (ग्वालियर के सूर्योदय/सूर्यास्त) से समय निकालकर सभी सूचना-चालू उपयोगकर्ताओं को भेजता है
const webpush = require('web-push'), fs = require('fs');
const URL_ = process.env.CLOUD_URL, TOKEN = process.env.PUSH_TOKEN, KIND = (process.env.SM_KIND || 'sayam').trim();
const d = JSON.parse(fs.readFileSync('../jainposter/data.json', 'utf8'));
const [r, s] = d.rs, dm = s - r;
const t = h => { const m = Math.round(h * 60), H = Math.floor(m / 60) % 24, M = m % 60; return (H % 12 || 12) + ':' + (M < 10 ? '0' : '') + M + (H >= 12 ? ' PM' : ' AM'); };
let title, body;
if (KIND === 'prat') { title = '🧘 प्रातः सामायिक का समय'; body = t(r - dm / 8) + ' – ' + t(r + 0.4) + ' · रात्रिक प्रतिक्रमण ' + t(r - 1.2) + ' – ' + t(r); }
else { title = '🧘 सायं सामायिक का समय'; body = t(s - 0.4) + ' – ' + t(s + dm / 8) + ' · दैवसिक प्रतिक्रमण ' + t(s - 0.4) + ' – ' + t(s + 0.8); }
webpush.setVapidDetails('mailto:vimalshubham3@gmail.com', process.env.VAPID_PUBLIC, process.env.VAPID_PRIVATE);
(async () => {
  const subs = await (await fetch(URL_ + '?push=' + encodeURIComponent(TOKEN))).json();
  console.log('subscribers:', subs.length, title, body);
  const msg = JSON.stringify({ title, body: body + ' (ग्वालियर)', tag: 'vj-samayik', url: './' });
  let ok = 0, dead = 0;
  for (const x of subs) {
    try { await webpush.sendNotification(x, msg, { TTL: 7200 }); ok++; }
    catch (e) {
      if (e.statusCode === 404 || e.statusCode === 410) { dead++; await fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify({ type: 'pushdel', token: TOKEN, endpoint: x.endpoint }) }).catch(() => {}); }
      else console.log('err', e.statusCode);
    }
  }
  console.log('sent', ok, 'removed', dead);
})();
