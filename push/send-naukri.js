// रोज़ सुबह सरकारी भर्ती की ताज़ा सूचनाएँ: सिर्फ़ शीर्षक व लिंक (फ़ीड: freejobalert.com), पूरी ख़बर की नक़ल नहीं।
const webpush = require('web-push');
const URL_ = process.env.CLOUD_URL, TOKEN = process.env.PUSH_TOKEN, DRY = !!process.env.DRY;
const FEEDS = ['https://www.freejobalert.com/feed/', 'https://www.sarkariresult.com/feed/', 'https://www.sarkariexam.com/feed', 'https://rojgarresult.com/feed/'];
// नए फ़ीड में योजनाएँ आदि भी आती हैं: केवल भर्ती/परिणाम/प्रवेश-पत्र जैसे शीर्षक रखें
const JOBW = /recruitment|vacanc|bharti|\bjobs?\b|online form|apply|notification|admit card|result|\bposts?\b|\bexam\b|walk.?in|answer key|syllabus/i;
const PRI = /madhya pradesh|\bmp\b|mppsc|mpesb|vyapam|\bm\.p\.\b|upsc|\bssc\b|railway|\brrb\b|\bibps\b|\bsbi\b|\brbi\b|nabard|\bkvs\b|\bnvs\b|\bdrdo\b|\bisro\b|agniveer|\bnda\b|\bcds\b|army|navy|air force|\bbsf\b|\bcrpf\b|\bcisf\b|\bitbp\b|\bnta\b|\bctet\b/i;
function tag(s, t) { const m = s.match(new RegExp('<' + t + '[^>]*>([\\s\\S]*?)</' + t + '>')); return m ? m[1].replace(/<!\[CDATA\[|\]\]>/g, '').trim() : ''; }
// VAPID संपर्क: साइट का पता (https) चलता है; चाहें तो secret VAPID_SUBJECT से बदला जा सकता है
const subj = process.env.VAPID_SUBJECT || 'https://varahiyahelpdesk.in';
(async () => {
  const now = Date.now();
  let items = [];
  for (const f of FEEDS) {
    try {
      const xml = await (await fetch(f, { headers: { 'User-Agent': 'Mozilla/5.0' } })).text();
      let part = xml.split('<item>').slice(1).map(x => ({ t: tag(x, 'title'), l: tag(x, 'link'), d: Date.parse(tag(x, 'pubDate')) }));
      if (/sarkariexam\.com|rojgarresult\.com/.test(f)) part = part.filter(i => JOBW.test(i.t) && !/yojana/i.test(i.t));
      items = items.concat(part);
    } catch (e) { console.log('फ़ीड नहीं मिली', f); }
  }
  const seen = new Set();
  items = items.filter(i => i.t && /^https:\/\//.test(i.l) && now - i.d < 36 * 3600e3 && !seen.has(i.t.toLowerCase().slice(0, 30)) && seen.add(i.t.toLowerCase().slice(0, 30)))
    .sort((a, b) => b.d - a.d);
  if (!items.length) { console.log('कोई नई भर्ती सूचना नहीं'); return; }
  const ranked = items.filter(i => PRI.test(i.t)).concat(items.filter(i => !PRI.test(i.t)));
  if (process.env.WRITE) {
    const fs = require('fs'), file = __dirname + '/../naukri.json';
    const clean2 = t => t.replace(/&amp;/g, '&').replace(/\s+/g, ' ');
    const fresh = ranked.map(i => ({ t: clean2(i.t), l: i.l, p: PRI.test(i.t) ? 1 : 0, d: new Date(i.d).toISOString() }));
    let old = [];
    try { old = JSON.parse(fs.readFileSync(file, 'utf8')).items || []; } catch (e) {}
    const byL = new Map();
    old.concat(fresh).forEach(i => byL.set(i.l, i));   // नई प्रविष्टि पुरानी की जगह लेती है
    const all = [...byL.values()].filter(i => now - Date.parse(i.d) < 14 * 86400e3).sort((a, b) => Date.parse(b.d) - Date.parse(a.d)).slice(0, 250);
    fs.writeFileSync(file, JSON.stringify({ updated: new Date().toISOString(), items: all }));
    console.log('naukri.json लिखी:', all.length);
    return;
  }
  const top = items.filter(i => PRI.test(i.t)).concat(items.filter(i => !PRI.test(i.t))).slice(0, 5);
  const clean = t => t.replace(/&amp;/g, '&').replace(/\s*[–-]\s*Apply.*$/i, '').replace(/\s+/g, ' ').slice(0, 90);
  const body = top.map(i => '• ' + clean(i.t)).join('\n') + '\n(आवेदन से पहले आधिकारिक साइट अवश्य देखें)';
  const msg = JSON.stringify({ title: '💼 आज की सरकारी नौकरी सूचनाएँ', body, tag: 'vj-naukri', url: './' });
  console.log(body);
  if (DRY) return;
  webpush.setVapidDetails(subj, process.env.VAPID_PUBLIC, process.env.VAPID_PRIVATE);
  let subs = await (await fetch(URL_ + '?push=' + encodeURIComponent(TOKEN))).json();
  if (process.env.TO !== 'all') {
    subs = subs.filter(s => s && s.admin === true);
    console.log('केवल एडमिन फ़ोन:', subs.length);
    if (!subs.length) { console.log('कोई एडमिन फ़ोन दर्ज नहीं (एडमिन पेज पर "इस फ़ोन को एडमिन बनाएँ" दबाएँ)'); return; }
  }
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
