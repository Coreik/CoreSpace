// Cloudflare Pages Function: POST /api/book
// 1. Checks the booking.
// 2. Saves it as a row in the Google Sheet (through the Apps Script web app).
// 3. Sends a WhatsApp template message from the business number to each sales number.
//
// Settings (Cloudflare Pages > Settings > Variables and Secrets):
//   SHEET_WEBHOOK_URL   Apps Script web app URL (ends in /exec)
//   SHEET_SECRET        same value as SHEET_SECRET in the Apps Script's Script properties
//   WA_TOKEN            WhatsApp Cloud API permanent access token (secret)
//   WA_PHONE_NUMBER_ID  phone number ID of the business number sending the message
//   SALES_NUMBERS       comma-separated, country code first, no "+": 919800000001,919800000002
//   WA_TEMPLATE         approved template name (default site_visit_booked)
//   WA_TEMPLATE_LANG    template language code (default en)
//   WA_API_VERSION      Graph API version (default v23.0)

const PACKAGES = {
  essential: 'Core Essential',
  signature: 'Core Signature',
  luxe: 'Core Luxe',
  unsure: 'Not sure yet',
};
const SLOTS = ['10 am – 12 pm', '12 – 2 pm', '3 – 5 pm', '5 – 7 pm'];
const TZ = 'Asia/Kolkata';

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
  });

const text = (v, max) => (typeof v === 'string' ? v.trim().replace(/\s+/g, ' ').slice(0, max) : '');

// Today's date in India as YYYY-MM-DD.
function istToday(now = new Date()) {
  return new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' }).format(now);
}

function daysBetween(a, b) {
  return Math.round((Date.parse(b + 'T00:00:00Z') - Date.parse(a + 'T00:00:00Z')) / 86400000);
}

export function validate(b, now = new Date()) {
  if (!b || typeof b !== 'object') return { error: 'Something went wrong with the form.' };
  const v = {
    name: text(b.name, 80),
    phone: typeof b.phone === 'string' ? b.phone.replace(/\D/g, '') : '',
    address: text(b.address, 160),
    area: text(b.area, 80),
    pin: typeof b.pin === 'string' ? b.pin.trim() : '',
    access: text(b.access, 300),
    bathrooms: Number(b.bathrooms),
    package: PACKAGES[b.package] ? b.package : '',
    date: typeof b.date === 'string' ? b.date : '',
    slot: SLOTS.includes(b.slot) ? b.slot : '',
    whatsapp: b.whatsapp === true,
  };
  if (v.name.length < 2) return { error: 'Please add your name.' };
  if (!/^[6-9]\d{9}$/.test(v.phone)) return { error: 'Enter a 10-digit mobile number.' };
  if (v.address.length < 3) return { error: 'Please add your flat or house number and society.' };
  if (v.area.length < 2) return { error: 'Please add your neighbourhood.' };
  if (!/^56\d{4}$/.test(v.pin)) return { error: 'We serve Bengaluru only. Check the PIN code.' };
  if (!Number.isInteger(v.bathrooms) || v.bathrooms < 1 || v.bathrooms > 6) return { error: 'Choose 1 to 6 bathrooms.' };
  if (!v.package) return { error: 'Choose a package, or Not sure yet.' };
  if (!v.slot) return { error: 'Pick a time.' };
  if (!/^\d{4}-\d{2}-\d{2}$/.test(v.date) || isNaN(Date.parse(v.date + 'T00:00:00Z'))) return { error: 'Pick a day.' };
  const ahead = daysBetween(istToday(now), v.date);
  if (ahead < 0 || ahead > 14) return { error: 'Pick a day in the next two weeks.' };
  return { value: v };
}

export function makeRef(now = new Date()) {
  const d = istToday(now).replace(/-/g, '').slice(2);
  const abc = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  const bytes = crypto.getRandomValues(new Uint8Array(4));
  return 'SV-' + d + '-' + Array.from(bytes, (x) => abc[x % abc.length]).join('');
}

function dayLabel(date) {
  return new Date(date + 'T00:00:00Z').toLocaleDateString('en-IN', {
    weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC',
  });
}

export function buildRow(v, ref, now = new Date()) {
  return {
    received: new Intl.DateTimeFormat('en-IN', { timeZone: TZ, dateStyle: 'medium', timeStyle: 'short' }).format(now),
    ref,
    name: v.name,
    mobile: '+91 ' + v.phone,
    whatsapp: v.whatsapp,
    bathrooms: v.bathrooms,
    package: PACKAGES[v.package],
    address: v.address,
    area: v.area,
    pin: v.pin,
    access: v.access,
    date: dayLabel(v.date),
    slot: v.slot,
    payment: 'At the visit, ₹999',
  };
}

async function saveToSheet(env, row) {
  const res = await fetch(env.SHEET_WEBHOOK_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ secret: env.SHEET_SECRET, row }),
    redirect: 'follow',
  });
  const out = await res.json().catch(() => null);
  if (!res.ok || !out || out.ok !== true) {
    throw new Error('Sheet said ' + res.status + ' ' + (out && out.error ? out.error : 'no JSON reply'));
  }
}

// WhatsApp template values may not hold new lines, tabs or more than four spaces in a row.
const waText = (s) => String(s).replace(/[\n\r\t]+/g, ' ').replace(/ {4,}/g, '   ').slice(0, 200) || '-';

export function waMessages(env, row) {
  const to = String(env.SALES_NUMBERS || '')
    .split(',')
    .map((n) => n.replace(/\D/g, ''))
    .filter((n) => n.length >= 10);
  const params = [
    row.ref,
    row.name,
    row.mobile,
    `${row.address}, ${row.area}, ${row.pin}` + (row.access ? ` (${row.access})` : ''),
    `${row.date}, ${row.slot}`,
    `${row.bathrooms} bathroom${row.bathrooms > 1 ? 's' : ''}, ${row.package}`,
  ].map((t) => ({ type: 'text', text: waText(t) }));
  return to.map((n) => ({
    messaging_product: 'whatsapp',
    to: n,
    type: 'template',
    template: {
      name: env.WA_TEMPLATE || 'site_visit_booked',
      language: { code: env.WA_TEMPLATE_LANG || 'en' },
      components: [{ type: 'body', parameters: params }],
    },
  }));
}

async function notifySales(env, row) {
  if (!env.WA_TOKEN || !env.WA_PHONE_NUMBER_ID) {
    console.log('WhatsApp not set up: WA_TOKEN or WA_PHONE_NUMBER_ID missing');
    return;
  }
  const url = `https://graph.facebook.com/${env.WA_API_VERSION || 'v23.0'}/${env.WA_PHONE_NUMBER_ID}/messages`;
  const results = await Promise.allSettled(
    waMessages(env, row).map(async (msg) => {
      const res = await fetch(url, {
        method: 'POST',
        headers: { Authorization: 'Bearer ' + env.WA_TOKEN, 'Content-Type': 'application/json' },
        body: JSON.stringify(msg),
      });
      if (!res.ok) throw new Error(`WhatsApp to ${msg.to.slice(-4)} failed: ${res.status} ${await res.text()}`);
    }),
  );
  for (const r of results) if (r.status === 'rejected') console.log(r.reason.message);
}

export async function onRequestPost({ request, env, waitUntil }) {
  if (!env.SHEET_WEBHOOK_URL || !env.SHEET_SECRET) {
    console.log('Sheet not set up: SHEET_WEBHOOK_URL or SHEET_SECRET missing');
    return json({ ok: false, error: 'Booking is not open yet.' }, 503);
  }
  const type = request.headers.get('Content-Type') || '';
  if (!type.includes('application/json')) return json({ ok: false, error: 'Something went wrong with the form.' }, 415);

  let body;
  try {
    body = await request.json();
  } catch {
    return json({ ok: false, error: 'Something went wrong with the form.' }, 400);
  }

  // Hidden "company" field: people never fill it, form-filling bots do. Pretend it worked.
  if (body && typeof body.company === 'string' && body.company.trim()) return json({ ok: true, ref: makeRef() });

  const { value, error } = validate(body);
  if (error) return json({ ok: false, error }, 400);

  const row = buildRow(value, makeRef());
  try {
    await saveToSheet(env, row);
  } catch (e) {
    console.log(e.message);
    return json({ ok: false, error: 'Your booking did not go through.' }, 502);
  }

  // The booking is saved; the WhatsApp alert carries on after the reply is sent.
  const alert = notifySales(env, row).catch((e) => console.log('WhatsApp error: ' + e.message));
  if (typeof waitUntil === 'function') waitUntil(alert);
  else await alert;

  return json({ ok: true, ref: row.ref });
}
