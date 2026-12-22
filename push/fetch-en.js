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
    .filter(a => !seen.has(a.p) && seen.add(a.p)).slice(0, 40);
  if (!hi.length && !ads.length) { console.log('कुछ नहीं मिला; फ़ाइल नहीं बदली'); return; }
  fs.writeFileSync(__dirname + '/../en_jobs.json', JSON.stringify({ updated: new Date().toISOString(), hi, ads }));
  console.log('en_jobs.json:', hi.length, 'highlights,', ads.length, 'ads');
})().catch(e => { console.log('त्रुटि:', e.message); process.exit(0); });
