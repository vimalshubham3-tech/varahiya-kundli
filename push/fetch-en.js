// रोज़गार समाचार (employmentnews.gov.in) की आधिकारिक फ़ीड से ताज़ा भर्तियाँ -> en_jobs.json (सिर्फ़ शीर्षक/संस्था/तिथि व आधिकारिक लिंक)
const fs = require('fs');
const API = 'https://employmentnews.gov.in/backend/api/home-api?lang=en';
(async () => {
  const r = await fetch(API, { headers: { 'User-Agent': 'Mozilla/5.0' } });
  if (!r.ok) throw new Error('HTTP ' + r.status);
  const d = await r.json();
  // जिन संस्थाओं का आधिकारिक भर्ती-पन्ना जाँचा हुआ है, उनका सीधा लिंक; बाक़ी के लिए ऐप खोज का लिंक बनाता है
  const OFF = [[/coast guard/i, 'https://www.indiancoastguard.gov.in/recruitment'], [/reserve bank of india/i, 'https://opportunities.rbi.org.in/Scripts/Vacancies.aspx'],
    [/balmer lawrie/i, 'https://www.balmerlawrie.com/careers/current-openings'], [/nhpc/i, 'https://www.nhpcindia.com/'], [/andaman lakshadweep harbour/i, 'https://www.ipa.org.in/']];
  const hi = (d.jobHighlight || []).map(j => ({ o: j.organisation, n: j.post, m: j.method_of_appointment, e: j.last_date,
    l: j.job_link || ((OFF.find(x => x[0].test(j.organisation)) || [])[1] || '') }));
  const seen = new Set();
  // सभी विज्ञापन रखें; पुराने/नए का फ़ैसला en_ocr.py करता है (अंतिम तिथि पढ़कर)। iss = शीर्षक में लिखे अंक की अंतिम तारीख (हो तो)
  const ads = (d.advertisement || []).filter(a => a.title && /^https:\/\/employmentnews\.gov\.in\//.test(a.pdf || '')).map(a => {
    const m = a.title.match(/Issue no[^,)]*,\s*([^)]*)\)/i), ds = m && m[1].match(/(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})\s*$/);
    const t = ds ? Date.parse(ds[1] + ' ' + ds[2] + ' ' + ds[3] + ' UTC') : NaN;
    return { t: a.title.replace(/\s*\(\s*Issue no.*$/i, '').trim(), p: a.pdf, iss: isNaN(t) ? '' : new Date(t).toISOString().slice(0, 10) };
  }).filter(a => !seen.has(a.p) && seen.add(a.p)).slice(0, 40);
  if (!hi.length && !ads.length) { console.log('कुछ नहीं मिला; फ़ाइल नहीं बदली'); return; }
  fs.writeFileSync(__dirname + '/../en_jobs.json', JSON.stringify({ updated: new Date().toISOString(), hi, ads }));
  console.log('en_jobs.json:', hi.length, 'highlights,', ads.length, 'ads');
})().catch(e => { console.log('त्रुटि:', e.message); process.exit(0); });
