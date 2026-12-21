// ग्रह-गोचर की पूर्व-सूचना: कल जिस ग्रह-चाल की तारीख़ है (gochar.json), उसकी सूचना आज सभी सूचना-चालू उपयोगकर्ताओं को
const webpush = require('web-push'), fs = require('fs'), path = require('path');
const RN = ['मेष','वृषभ','मिथुन','कर्क','सिंह','कन्या','तुला','वृश्चिक','धनु','मकर','कुंभ','मीन'];
const NM = { 'शनि': 'शनिदेव', 'गुरु': 'देव गुरु बृहस्पति' };
const tm = t => { const [H, M] = t.split(':'); const h = +H, ap = h < 4 ? 'रात' : h < 12 ? 'सुबह' : h < 16 ? 'दोपहर' : h < 19 ? 'शाम' : 'रात'; return ap + ' ' + (h % 12 || 12) + ':' + M + ' बजे'; };
const ist = new Date(Date.now() + 5.5 * 3600e3 + 86400e3);
const tomorrow = process.env.GC_DATE || ist.toISOString().slice(0, 10);
const evs = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'gochar.json'), 'utf8')).ev.filter(e => e.iso === tomorrow);
console.log('कल की घटनाएँ:', evs.length, tomorrow);
if (!evs.length) process.exit(0);
const msgs = evs.map(e => {
  const n = NM[e.p] || e.p;
  const title = '🪐 कल ग्रह-गोचर: ' + e.p + ' ' + (e.k === 'राशि-परिवर्तन' ? RN[e.r] + ' में' : e.k);
  const body = e.k === 'राशि-परिवर्तन'
    ? (e.p === 'राहु-केतु' ? 'कल ' + tm(e.t) + ' राहु ' + RN[e.r] + ' व केतु ' + RN[(e.r + 6) % 12] + ' में प्रवेश करेंगे।' : n + ' कल ' + tm(e.t) + ' ' + RN[e.r] + ' राशि में प्रवेश करेंगे।')
    : n + ' कल ' + tm(e.t) + ' ' + RN[e.r] + ' राशि (' + e.nk + ') में ' + e.k + ' होंगे।';
  return { title, body: body + ' (समय पंचांगों में कुछ घंटे आगे-पीछे)', tag: 'vj-gochar-' + e.iso + '-' + e.p, url: './' };
});
if (process.env.DRY) { console.log(msgs); process.exit(0); }
const URL_ = process.env.CLOUD_URL, TOKEN = process.env.PUSH_TOKEN;
webpush.setVapidDetails('mailto:vimalshubham3@gmail.com', process.env.VAPID_PUBLIC, process.env.VAPID_PRIVATE);
(async () => {
  const subs = await (await fetch(URL_ + '?push=' + encodeURIComponent(TOKEN))).json();
  console.log('subscribers:', subs.length);
  let ok = 0, dead = 0;
  for (const x of subs) for (const m of msgs) {
    try { await webpush.sendNotification(x, JSON.stringify(m), { TTL: 86400, urgency: "high" }); ok++; }
    catch (e) {
      if (e.statusCode === 404 || e.statusCode === 410) { dead++; await fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify({ type: 'pushdel', token: TOKEN, endpoint: x.endpoint }) }).catch(() => {}); break; }
      else console.log('err', e.statusCode);
    }
  }
  console.log('sent', ok, 'removed', dead);
})();
