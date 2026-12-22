// रोज़गार समाचार (employmentnews.gov.in) की आधिकारिक फ़ीड से ताज़ा भर्तियाँ -> en_jobs.json (सिर्फ़ शीर्षक/संस्था/तिथि व आधिकारिक लिंक)
const fs = require('fs');
const API = 'https://employmentnews.gov.in/backend/api/home-api?lang=en';
(async () => {
  const r = await fetch(API, { headers: { 'User-Agent': 'Mozilla/5.0' } });
  if (!r.ok) throw new Error('HTTP ' + r.status);
  const d = await r.json();
  const hi = (d.jobHighlight || []).map(j => ({ o: j.organisation, n: j.post, m: j.method_of_appointment, e: j.last_date, l: j.job_link || '' }));
  const seen = new Set();
  const ads = (d.advertisement || []).filter(a => a.title && /^https:\/\/employmentnews\.gov\.in\//.test(a.pdf || '')).map(a => ({ t: a.title, p: a.pdf }))
    .filter(a => !seen.has(a.p) && seen.add(a.p))
    .filter(a => {   // शीर्षक में "( Issue no N, 31 October 2026 )" हो तो अंक की अंतिम तारीख 45 दिन से पुरानी न हो; बिना अंक वाले (ताज़ा) रखें
      const m = a.t.match(/Issue no[^,)]*,\s*([^)]*)\)/i); if (!m) return true;
      const ds = m[1].match(/(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})\s*$/); if (!ds) return false;
      const t = Date.parse(ds[1] + ' ' + ds[2] + ' ' + ds[3] + ' UTC'); return !isNaN(t) && Date.now() - t < 45 * 86400e3;
    }).slice(0, 40);
  if (!hi.length && !ads.length) { console.log('कुछ नहीं मिला; फ़ाइल नहीं बदली'); return; }
  fs.writeFileSync(__dirname + '/../en_jobs.json', JSON.stringify({ updated: new Date().toISOString(), hi, ads }));
  console.log('en_jobs.json:', hi.length, 'highlights,', ads.length, 'ads');
})().catch(e => { console.log('त्रुटि:', e.message); process.exit(0); });
