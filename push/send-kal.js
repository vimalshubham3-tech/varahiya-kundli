// शाम की सूचना: कल की जैन तिथि, कल्याणक व पर्व (push/daily.json) — सभी सूचना-चालू उपयोगकर्ताओं को
const webpush = require('web-push'), fs = require('fs'), path = require('path');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'daily.json'), 'utf8'));
const key = process.env.KAL_DATE || new Date(Date.now() + 5.5 * 3600e3 + 86400e3).toISOString().slice(0, 10);
const t = D[key];
if (!t) { console.log('daily.json में', key, 'नहीं है'); process.exit(0); }
const parts = ['तिथि: ' + t.tithi + ' (' + t.mas + ')' + (t.vrat ? ' — पर्व-तिथि' : '')];
if (t.kal.length) parts.push('कल्याणक: ' + t.kal.join('; '));
if (t.parv.length) parts.push('पर्व/व्रत: ' + t.parv.join('; '));
const title = '🌙 कल की जैन तिथि' + (t.kal.length ? ' · कल्याणक' : '');
const msg = { title, body: parts.join('\n'), tag: 'vj-kal', url: './?jt=1' };
console.log(msg);
if (process.env.DRY) process.exit(0);
const URL_ = process.env.CLOUD_URL, TOKEN = process.env.PUSH_TOKEN;
webpush.setVapidDetails('mailto:vimalshubham3@gmail.com', process.env.VAPID_PUBLIC, process.env.VAPID_PRIVATE);
(async () => {
  const subs = await (await fetch(URL_ + '?push=' + encodeURIComponent(TOKEN))).json();
  console.log('subscribers:', subs.length);
  let ok = 0, dead = 0;
  for (const x of subs) {
    try { await webpush.sendNotification(x, JSON.stringify(msg), { TTL: 86400, urgency: "high" }); ok++; }
    catch (e) {
      if (e.statusCode === 404 || e.statusCode === 410) { dead++; await fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify({ type: 'pushdel', token: TOKEN, endpoint: x.endpoint }) }).catch(() => {}); }
      else console.log('err', e.statusCode);
    }
  }
  console.log('sent', ok, 'removed', dead);
  if (subs.length > 0 && ok === 0) { console.log('FAIL: एक को भी सूचना नहीं गई'); process.exitCode = 1; }
})();
