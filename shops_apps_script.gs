/* Varahiya Help Desk - local shops auto-listing.
   Add this code to your existing Apps Script project (new file), then add the
   two small hooks shown below inside your existing doPost / doGet. */

var SHOP_SHEET = 'Shops';
var SHOP_HEAD = ['ts','name','owner','sector','place','mobile','desc','status'];

function shopSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHOP_SHEET);
  if (!sh) { sh = ss.insertSheet(SHOP_SHEET); sh.appendRow(SHOP_HEAD); }
  return sh;
}
function clean_(v, n) {
  v = String(v || '').replace(/[<>]/g, '').replace(/\s+/g, ' ').trim();
  return v.slice(0, n);
}
/* called from doPost when d.type === 'shopadd' (check your app key first, as for other types) */
function shopAdd_(d) {
  if (d.hp) return;                                   // honeypot
  if (!d.consent) return;
  var name = clean_(d.name, 60), place = clean_(d.place, 40);
  var mob = String(d.mobile || '').replace(/\D/g, '').slice(-10);
  if (!name || !place || !/^[6-9]\d{9}$/.test(mob)) return;
  var desc = clean_(d.desc, 160);
  if (/https?:|www\.|\.com|\.in\b/i.test(name + desc)) return;   // no links
  var lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    var sh = shopSheet_(), last = sh.getLastRow();
    if (last > 1) {
      var rows = sh.getRange(Math.max(2, last - 200), 1, Math.min(200, last - 1), 8).getValues();
      var now = Date.now(), cnt = 0;
      for (var i = 0; i < rows.length; i++) {
        if (String(rows[i][5]) === mob && String(rows[i][1]).toLowerCase() === name.toLowerCase()) return;  // duplicate
        if (now - new Date(rows[i][0]).getTime() < 3600000) cnt++;
      }
      if (cnt > 30) return;                            // flood guard: 30 per hour
    }
    sh.appendRow([new Date(), name, clean_(d.owner, 40), clean_(d.sector, 30), place, mob, desc, 'ok']);
  } finally { lock.releaseLock(); }
}
/* called from doGet when e.parameter.a === 'shops' : returns only rows whose status is 'ok' */
function shopsJson_() {
  var sh = shopSheet_(), last = sh.getLastRow(), items = [];
  if (last > 1) {
    var rows = sh.getRange(2, 1, last - 1, 8).getValues();
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      if (String(r[7]).toLowerCase() !== 'ok') continue;   // write 'hide' in the status column to remove a shop
      items.push({ n: r[1], o: r[2], s: r[3], p: r[4], t: String(r[5]), d: r[6] });
    }
  }
  return ContentService.createTextOutput(JSON.stringify({ v: 2, items: items }))
    .setMimeType(ContentService.MimeType.JSON);
}

/* ---------- Local jobs / staff wanted ---------- */
var JOB_SHEET = 'LocalJobs';
var JOB_HEAD = ['ts','title','name','place','wage','mobile','desc','expiry','status'];
function jobSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(JOB_SHEET);
  if (!sh) { sh = ss.insertSheet(JOB_SHEET); sh.appendRow(JOB_HEAD); }
  return sh;
}
/* called from doPost when d.type === 'jobadd' */
function jobAdd_(d) {
  if (d.hp || !d.consent) return;
  var title = clean_(d.title, 60), name = clean_(d.name, 60), place = clean_(d.place, 40);
  var mob = String(d.mobile || '').replace(/\D/g, '').slice(-10);
  if (!title || !name || !place || !/^[6-9]\d{9}$/.test(mob)) return;
  var wage = clean_(d.wage, 40), desc = clean_(d.desc, 200);
  var exp = /^\d{4}-\d{2}-\d{2}$/.test(String(d.expiry || '')) ? d.expiry : '';
  if (/https?:|www\.|\.com|\.in\b/i.test(title + name + desc)) return;
  if (/fee|deposit|registration|advance|paise|processing|security money|शुल्क|जमा|एडवांस/i.test(title + desc + wage)) return;   // no pay-first job scams
  var lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    var sh = jobSheet_(), last = sh.getLastRow();
    if (last > 1) {
      var rows = sh.getRange(Math.max(2, last - 200), 1, Math.min(200, last - 1), 9).getValues();
      var now = Date.now(), cnt = 0;
      for (var i = 0; i < rows.length; i++) {
        if (String(rows[i][5]) === mob && String(rows[i][1]).toLowerCase() === title.toLowerCase() && String(rows[i][2]).toLowerCase() === name.toLowerCase()) return;
        if (now - new Date(rows[i][0]).getTime() < 3600000) cnt++;
      }
      if (cnt > 30) return;
    }
    sh.appendRow([new Date(), title, name, place, wage, mob, desc, exp, 'ok']);
  } finally { lock.releaseLock(); }
}
/* called from doGet when e.parameter.a === 'ljobs' */
function ljobsJson_() {
  var sh = jobSheet_(), last = sh.getLastRow(), items = [];
  if (last > 1) {
    var rows = sh.getRange(2, 1, last - 1, 9).getValues();
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      if (String(r[8]).toLowerCase() !== 'ok') continue;   // write 'hide' in the status column to remove
      var e = r[7] instanceof Date ? Utilities.formatDate(r[7], 'Asia/Kolkata', 'yyyy-MM-dd') : String(r[7] || '');
      items.push({ t: r[1], n: r[2], p: r[3], w: r[4], m: String(r[5]), d: r[6], e: e });
    }
  }
  return ContentService.createTextOutput(JSON.stringify({ v: 2, items: items }))
    .setMimeType(ContentService.MimeType.JSON);
}


/* ---------- Matrimonial (needs YOUR approval: new rows are 'pending') ---------- */
var MAT_SHEET = 'Matri';
var MAT_HEAD = ['ts','name','gender','age','edu','work','gotra','place','mobile','desc','status','dob','btime','bplace','height','family','manglik'];
function matSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(MAT_SHEET);
  if (!sh) { sh = ss.insertSheet(MAT_SHEET); sh.appendRow(MAT_HEAD); }
  return sh;
}
/* called from doPost when d.type === 'matriadd' */
function matriAdd_(d) {
  if (d.hp || !d.consent) return;
  var name = clean_(d.name, 60), place = clean_(d.place, 40), gender = (d.gender === 'वर' || d.gender === 'वधू') ? d.gender : '';
  var age = parseInt(d.age, 10), mob = String(d.mobile || '').replace(/\D/g, '').slice(-10);
  if (!name || !place || !gender || !/^[6-9]\d{9}$/.test(mob)) return;
  if (!(age >= (gender === 'वर' ? 21 : 18) && age <= 70)) return;            // adults only
  var edu = clean_(d.edu, 60), work = clean_(d.work, 60), gotra = clean_(d.gotra, 30), desc = clean_(d.desc, 200);
  if (/https?:|www\.|\.com|\.in\b/i.test(name + edu + work + desc)) return;
  var lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    var sh = matSheet_(), last = sh.getLastRow();
    if (last > 1) {
      var rows = sh.getRange(Math.max(2, last - 200), 1, Math.min(200, last - 1), 11).getValues();
      var now = Date.now(), cnt = 0;
      for (var i = 0; i < rows.length; i++) {
        if (String(rows[i][8]) === mob && String(rows[i][1]).toLowerCase() === name.toLowerCase()) return;
        if (now - new Date(rows[i][0]).getTime() < 3600000) cnt++;
      }
      if (cnt > 20) return;
    }
    var dob = /^\d{4}-\d{2}-\d{2}$/.test(String(d.dob || '')) ? d.dob : '', bt = /^\d{2}:\d{2}$/.test(String(d.btime || '')) ? d.btime : '';
    sh.appendRow([new Date(), name, gender, age, edu, work, gotra, place, mob, desc, 'pending', dob, bt, clean_(d.bplace, 40), clean_(d.height, 20), clean_(d.family, 120), clean_(d.manglik, 12)]);   // you change 'pending' to 'ok' to publish
  } finally { lock.releaseLock(); }
}
/* called from doGet when e.parameter.a === 'matri' : only rows you set to 'ok' */
function matriJson_() {
  var sh = matSheet_(), last = sh.getLastRow(), items = [];
  if (last > 1) {
    var rows = sh.getRange(2, 1, last - 1, 17).getValues();
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      if (String(r[10]).toLowerCase() !== 'ok') continue;
      var dob = r[11] instanceof Date ? Utilities.formatDate(r[11], 'Asia/Kolkata', 'yyyy-MM-dd') : String(r[11] || '');
      var bt = r[12] instanceof Date ? Utilities.formatDate(r[12], 'Asia/Kolkata', 'HH:mm') : String(r[12] || '');
      items.push({ n: r[1], g: r[2], a: r[3], u: r[4], w: r[5], o: r[6], p: r[7], m: String(r[8]), d: r[9], b: dob, bt: bt, bp: r[13], h: r[14], f: r[15], mg: r[16] });
    }
  }
  return ContentService.createTextOutput(JSON.stringify({ v: 2, items: items }))
    .setMimeType(ContentService.MimeType.JSON);
}

/* HOOKS (add to your existing functions):
   in doPost(e), after you parse the body into d and verify the key:
       if (d.type === 'shopadd')  { shopAdd_(d);  return ContentService.createTextOutput('ok'); }
       if (d.type === 'jobadd')   { jobAdd_(d);   return ContentService.createTextOutput('ok'); }
       if (d.type === 'matriadd') { matriAdd_(d); return ContentService.createTextOutput('ok'); }
   at the top of doGet(e):
       if (e.parameter && e.parameter.a === 'shops') return shopsJson_();
       if (e.parameter && e.parameter.a === 'ljobs') return ljobsJson_();
       if (e.parameter && e.parameter.a === 'matri') return matriJson_();
   Then: Deploy > Manage deployments > edit > New version > Deploy.
   If you already created the 'Matri' sheet with the older header, delete that sheet (or add the 6 new columns after 'status': dob, btime, bplace, height, family, manglik) so it is rebuilt.
   Matrimonial: open sheet 'Matri', read the new 'pending' row, and change it to 'ok' to publish (or 'hide' to reject). */
