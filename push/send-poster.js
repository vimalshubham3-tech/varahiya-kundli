// आज का जैन पंचांग पोस्टर — सूचना में फ़ोटो सहित सभी सूचना-चालू उपयोगकर्ताओं को; टैप करने पर aaj.html खुलता है
const webpush = require('web-push');
const URL_ = process.env.CLOUD_URL, TOKEN = process.env.PUSH_TOKEN;
const BASE = 'https://vimalshubham3-tech.github.io/varahiya-kundli/';
const ist = new Date(Date.now() + 5.5 * 3600 * 1000), ymd = ist.toISOString().slice(0, 10);
webpush.setVapidDetails('mailto:vimalshubham3@gmail.com', process.env.VAPID_PUBLIC, process.env.VAPID_PRIVATE);
(async () => {
  const subs = await (await fetch(URL_ + '?push=' + encodeURIComponent(TOKEN))).json();
  console.log('subscribers:', subs.length);
  let img = BASE + 'daily/common/compact_panchang_' + ymd + '.png';
  try { const h = await fetch(img, { method: 'HEAD' }); if (!h.ok) img = BASE + 'daily/common/jain_panchang_' + ymd + '.png'; } catch (e) { img = BASE + 'daily/common/jain_panchang_' + ymd + '.png'; }
  const msg = JSON.stringify({ title: '🙏 आज का जैन पंचांग', body: 'आज का पोस्टर देखें और WhatsApp पर भेजें', tag: 'vj-poster', image: img, url: BASE + 'aaj.html' });
  let ok = 0, dead = 0;
  for (const x of subs) {
    try { await webpush.sendNotification(x, msg, { TTL: 86400, urgency: "high" }); ok++; }
    catch (e) {
      if (e.statusCode === 404 || e.statusCode === 410) { dead++; await fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify({ type: 'pushdel', token: TOKEN, endpoint: x.endpoint }) }).catch(() => {}); }
      else console.log('err', e.statusCode);
    }
  }
  console.log('sent', ok, 'removed', dead);
})();
