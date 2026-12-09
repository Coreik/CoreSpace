/**
 * CoreBath site visits: receives bookings from the Cloudflare site and adds a row
 * to the "Site Visits" tab of the CoreBath Site Visits Google Sheet.
 *
 * Set up once:
 *   1. In the sheet, open Extensions > Apps Script, replace Code.gs with this file and save.
 *   2. Choose "setup" in the function list and click Run. Allow access when Google asks.
 *      The log shows the SHEET_SECRET to paste into Cloudflare.
 *   3. Deploy > New deployment > Web app, Execute as: Me, Who has access: Anyone.
 *      Copy the Web app URL into Cloudflare as SHEET_WEBHOOK_URL.
 *
 * Each booking is also emailed to you (see alert below). After changing this file, use
 * Deploy > Manage deployments > edit (pencil) > Version: New version > Deploy, so the
 * Web app URL stays the same.
 */

// The CoreBath Site Visits sheet. A SHEET_ID script property, if set, takes its place.
const DEFAULT_SHEET_ID = '1Rd8UziKuGheffbKFq585ABv1BmkQnnMkzLU_zLo0hGU';
const TAB = 'Site Visits';
const HEADERS = [
  'Received (IST)', 'Booking ref', 'Status', 'Name', 'Mobile', 'WhatsApp updates',
  'Bathrooms', 'Package', 'Address', 'Neighbourhood', 'PIN', 'Access notes',
  'Preferred date', 'Preferred time', 'Payment', 'Sales notes',
];

function doPost(e) {
  const props = PropertiesService.getScriptProperties();
  let body;
  try {
    body = JSON.parse(e.postData.contents);
  } catch (err) {
    return reply({ ok: false, error: 'bad request' });
  }
  const secret = props.getProperty('SHEET_SECRET');
  if (!secret || body.secret !== secret) return reply({ ok: false, error: 'not allowed' });

  const r = body.row || {};
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sheet = tab(book());
    sheet.appendRow([
      r.received, r.ref, 'New', r.name, r.mobile, r.whatsapp ? 'Yes' : 'No',
      r.bathrooms, r.package, r.address, r.area, r.pin, r.access,
      r.date, r.slot, r.payment, '',
    ].map(safe));
  } finally {
    lock.releaseLock();
  }
  alert(r);
  return reply({ ok: true });
}

// Emails each new booking to ALERT_EMAIL (a script property; several addresses can be
// separated by commas) or, if that isn't set, to the Google account that owns this script.
// A failed email never stops the booking from being saved.
function alert(r) {
  try {
    const to = PropertiesService.getScriptProperties().getProperty('ALERT_EMAIL') || Session.getEffectiveUser().getEmail();
    if (!to) return;
    const lines = [
      'New site visit booking: ' + r.ref,
      '',
      'Name: ' + r.name,
      'Mobile: ' + r.mobile + (r.whatsapp ? ' (WhatsApp updates: yes)' : ''),
      'Visit: ' + r.date + ', ' + r.slot,
      'Address: ' + r.address + ', ' + r.area + ' ' + r.pin,
      'Access notes: ' + (r.access || '-'),
      'Bathrooms: ' + r.bathrooms + ' | Package: ' + r.package,
      'Payment: ' + r.payment,
      '',
      'Sheet: ' + book().getUrl(),
    ];
    MailApp.sendEmail({
      to: to,
      subject: 'New site visit: ' + r.name + ', ' + r.date + ' ' + r.slot,
      body: lines.join('\n'),
    });
  } catch (err) {
    console.error('Alert email failed: ' + err);
  }
}

function book() {
  return SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('SHEET_ID') || DEFAULT_SHEET_ID);
}

function tab(ss) {
  let sheet = ss.getSheetByName(TAB);
  if (!sheet) {
    sheet = ss.insertSheet(TAB);
    sheet.appendRow(HEADERS);
    sheet.setFrozenRows(1);
    sheet.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold');
    sheet.getRange('C2:C').setDataValidation(
      SpreadsheetApp.newDataValidation()
        .requireValueInList(['New', 'Called', 'Visit confirmed', 'Visited', 'Quote sent', 'Won', 'Lost'], true)
        .build());
  }
  return sheet;
}

// Stops typed text from being read as a formula, and keeps +91 numbers and PINs as text.
function safe(v) {
  if (v === null || v === undefined) return '';
  if (typeof v === 'string' && (/^[=+\-@]/.test(v) || /^\d+$/.test(v))) return "'" + v;
  return v;
}

function reply(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

/**
 * Run once from the editor. Makes the shared password (SHEET_SECRET) if there isn't one,
 * checks the sheet can be opened, and prints what to paste into Cloudflare.
 */
function setup() {
  const props = PropertiesService.getScriptProperties();
  let secret = props.getProperty('SHEET_SECRET');
  if (!secret) {
    secret = (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, '');
    props.setProperty('SHEET_SECRET', secret);
  }
  const sheet = tab(book());
  Logger.log('Sheet OK: ' + sheet.getParent().getName() + ' > ' + sheet.getName());
  Logger.log('SHEET_SECRET for Cloudflare: ' + secret);
  Logger.log('Booking alerts go to: ' + (props.getProperty('ALERT_EMAIL') || Session.getEffectiveUser().getEmail()));
  Logger.log('Next: Deploy > New deployment > Web app (Execute as: Me, Who has access: Anyone), then copy the Web app URL.');
}

/** Optional: adds an SV-TEST row so you can see a booking arrive. Delete the row afterwards. */
function testRow() {
  const props = PropertiesService.getScriptProperties();
  const e = { postData: { contents: JSON.stringify({ secret: props.getProperty('SHEET_SECRET'), row: {
    received: new Date().toLocaleString('en-IN'), ref: 'SV-TEST', name: 'Test booking', mobile: '+91 9000000000',
    whatsapp: true, bathrooms: 1, package: 'Not sure yet', address: 'Test', area: 'Test', pin: '560001',
    access: '', date: 'Tomorrow', slot: '10 am – 12 pm', payment: 'At the visit, ₹999' } }) } };
  Logger.log(doPost(e).getContent());
}
