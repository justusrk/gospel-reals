/**
 * "Talk to someone" messages -> Google Sheet.
 * Setup (once): docs/contact-form.md. Paste this into Extensions -> Apps Script of the Sheet,
 * set NOTIFY_EMAIL if you want an email for each message, then Deploy -> New deployment ->
 * Web app (Execute as: Me, Who has access: Anyone). Put the /exec URL in site.json contact.endpoint.
 */
const SHEET_NAME = 'Messages';
const NOTIFY_EMAIL = '';   // One or more addresses, comma-separated, e.g. 'a@example.org, b@example.org'. Empty = no emails.

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website) return ok_();                       // honeypot filled in: a bot
  const phone = clean_(p.phone, 25);
  const message = clean_(p.message, 1000);
  const digits = phone.replace(/\D/g, '');
  if (digits.length < 7 || digits.length > 15 || !message) return ok_();

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const sheet = sheet_();
    sheet.appendRow([new Date(), phone, message, clean_(p.reel, 80), clean_(p.page, 300), clean_(p.lang, 20), 'New']);
  } finally {
    lock.releaseLock();
  }

  if (NOTIFY_EMAIL) {
    MailApp.sendEmail(NOTIFY_EMAIL, 'New "Talk to someone" message',
      'Phone: ' + phone + '\nReel: ' + (p.reel || '') + '\n\n' + message);
  }
  return ok_();
}

function doGet() {
  return ContentService.createTextOutput('Talk to someone endpoint is running.');
}

function sheet_() {
  const book = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = book.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = book.insertSheet(SHEET_NAME);
    sheet.appendRow(['Received', 'Phone', 'Message', 'Reel', 'Page', 'Language', 'Status']);
    sheet.setFrozenRows(1);
    sheet.getRange('A:A').setNumberFormat('dd mmm yyyy, h:mm am/pm');
  }
  return sheet;
}

// Trim, cap the length, and stop text like "=HYPERLINK(...)" from running as a formula.
function clean_(v, max) {
  let s = String(v || '').trim().slice(0, max);
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return s;
}

function ok_() {
  return ContentService.createTextOutput('ok');
}
