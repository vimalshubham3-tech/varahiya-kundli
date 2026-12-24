/* वरहिया पहेली पोल — अलग नया Apps Script प्रोजेक्ट (पुराने रजिस्ट्रेशन वाले कोड को न छुएँ)।
   script.google.com -> New project -> यह पूरा कोड चिपकाएँ -> Deploy -> New deployment ->
   Web app, Execute as: Me, Who has access: Anyone -> जो /exec लिंक मिले वह gyan.html में लगेगा। */
function doGet(e) {
  var p = (e && e.parameter) || {}, q = String(p.q || '');
  if (!/^[a-z0-9_]{2,30}$/.test(q)) return out_({ error: 'bad' });
  var store = PropertiesService.getScriptProperties(), lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var c = JSON.parse(store.getProperty(q) || '[0,0,0]');
    if (/^[012]$/.test(String(p.v))) { c[Number(p.v)]++; store.setProperty(q, JSON.stringify(c)); }
    return out_({ c: c });
  } finally { lock.releaseLock(); }
}
function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
