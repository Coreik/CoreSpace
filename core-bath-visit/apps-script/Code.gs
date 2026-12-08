/**
 * CoreBath site visits: receives bookings from the Cloudflare site and adds a row
 * to the "Site Visits" tab of your Google Sheet. Creates the tab the first time.
 *
 * This is its own Apps Script project (script.google.com > New project), so it does
 * not touch the script behind your quote builder sheet.
 *
 * Script properties (Project Settings > Script properties):
 *   SHEET_ID      the long ID in your Google Sheet's link, between /d/ and /edit
 *   SHEET_SECRET  any long random text; put the same text in Cloudflare as SHEET_SECRET
 */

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
    const sheet = tab(SpreadsheetApp.openById(props.getProperty('SHEET_ID')));
    sheet.appendRow([
      r.received, r.ref, 'New', r.name, r.mobile, r.whatsapp ? 'Yes' : 'No',
      r.bathrooms, r.package, r.address, r.area, r.pin, r.access,
      r.date, r.slot, r.payment, '',
    ].map(safe));
  } finally {
    lock.releaseLock();
  }
  return reply({ ok: true });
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

/** Run once from the editor to check the sheet link works: adds a test row. */
function testRow() {
  const props = PropertiesService.getScriptProperties();
  const e = { postData: { contents: JSON.stringify({ secret: props.getProperty('SHEET_SECRET'), row: {
    received: new Date().toLocaleString('en-IN'), ref: 'SV-TEST', name: 'Test booking', mobile: '+91 9000000000',
    whatsapp: true, bathrooms: 1, package: 'Not sure yet', address: 'Test', area: 'Test', pin: '560001',
    access: '', date: 'Tomorrow', slot: '10 am – 12 pm', payment: 'At the visit, ₹999' } }) } };
  Logger.log(doPost(e).getContent());
}
