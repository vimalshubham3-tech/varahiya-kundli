// रोज़ सुबह सरकारी भर्ती की ताज़ा सूचनाएँ: सिर्फ़ शीर्षक व लिंक (फ़ीड: freejobalert.com), पूरी ख़बर की नक़ल नहीं।
const webpush = require('web-push');
const URL_ = process.env.CLOUD_URL, TOKEN = process.env.PUSH_TOKEN, DRY = !!process.env.DRY;
const FEED = 'https://www.freejobalert.com/feed/';
const PRI = /madhya pradesh|\bmp\b|mppsc|mpesb|vyapam|upsc|\bssc\b|railway|rrb|ibps|\bsbi\b|bank|police|army|agniveer|teacher/i;
function tag(s, t) { const m = s.match(new RegExp('<' + t + '[^>]*>([\\s\\S]*?)</' + t + '>')); return m ? m[1].replace(/<!\[CDATA\[|\]\]>/g, '').trim() : ''; }
// VAPID संपर्क GitHub secret VAPID_SUBJECT (मान 'mailto:...' रूप में) से आता है
const subj = process.env.VAPID_SUBJECT;
(async () => {
  const xml = await (await fetch(FEED, { headers: { 'User-Agent': 'Mozilla/5.0' } })).text();
  const now = Date.now();
  const items = xml.split('<item>').slice(1).map(x => ({ t: tag(x, 'title'), l: tag(x, 'link'), d: Date.parse(tag(x, 'pubDate')) }))
    .filter(i => i.t && /^https:\/\/www\.freejobalert\.com\//.test(i.l) && now - i.d < 36 * 3600e3);
  if (!items.length) { console.log('कोई नई भर्ती सूचना नहीं'); return; }
  const top = items.filter(i => PRI.test(i.t)).concat(items.filter(i => !PRI.test(i.t))).slice(0, 4);
  const clean = t => t.replace(/\s*[–-]\s*Apply.*$/i, '').replace(/\s+/g, ' ').slice(0, 90);
  const body = top.map(i => '• ' + clean(i.t)).join('\n') + '\n(आवेदन से पहले आधिकारिक साइट अवश्य देखें)';
  const msg = JSON.stringify({ title: '💼 आज की सरकारी नौकरी सूचनाएँ', body, tag: 'vj-naukri', url: top[0].l });
  console.log(body);
  if (DRY) return;
  if (!subj) { console.log('VAPID_SUBJECT secret नहीं मिला'); process.exit(1); }
  webpush.setVapidDetails(subj, process.env.VAPID_PUBLIC, process.env.VAPID_PRIVATE);
  const subs = await (await fetch(URL_ + '?push=' + encodeURIComponent(TOKEN))).json();
  let ok = 0, dead = 0;
  for (const s of subs) {
    try { await webpush.sendNotification(s, msg, { TTL: 43200, urgency: 'high' }); ok++; }
    catch (e) {
      if (e.statusCode === 404 || e.statusCode === 410) {
        dead++;
        await fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify({ type: 'pushdel', token: TOKEN, endpoint: s.endpoint }) }).catch(() => {});
      } else console.log('err', e.statusCode);
    }
  }
  console.log('sent', ok, 'removed', dead);
})();
