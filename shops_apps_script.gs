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
/* HOOKS (add to your existing functions):
   in doPost(e), after you parse the body into d and verify the key:
       if (d.type === 'shopadd') { shopAdd_(d); return ContentService.createTextOutput('ok'); }
   at the top of doGet(e):
       if (e.parameter && e.parameter.a === 'shops') return shopsJson_();
   Then: Deploy > Manage deployments > edit > New version > Deploy.  */
