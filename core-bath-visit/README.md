# CoreBath site visit booking

A booking page you send to clients. When a client books:

1. The booking is saved as a new row in the **Site Visits** tab of your Google Sheet.
2. A WhatsApp message goes from your business number to everyone on your sales team.
3. The client sees a booking number. They pay the ₹999 visit fee to your engineer at the visit (UPI or cash). There is no online payment.

It runs on Cloudflare Pages, which is free for this.

```
core-bath-visit/
  public/index.html        the booking page clients see
  functions/api/book.js    runs on Cloudflare: checks the booking, saves it, sends WhatsApp
  apps-script/Code.gs      runs in Google: writes the row into your sheet
  wrangler.toml            Cloudflare settings
```

Set it up in this order: Google Sheet, then WhatsApp, then Cloudflare.

---

## 1. Google Sheet (about 10 minutes)

This is a separate script from the one behind your quote builder, so it doesn't touch that one.

1. Go to <https://script.google.com> and click **New project**. Name it `CoreBath site visits`.
2. Delete what's in `Code.gs` and paste in everything from `apps-script/Code.gs`. Save.
3. Click **Project Settings** (the gear) → **Script properties** → **Add script property**, and add two:
   - `SHEET_ID`: the long code in your Google Sheet's link, between `/d/` and `/edit`.
   - `SHEET_SECRET`: a long random password you make up, at least 30 characters. You'll paste the same text into Cloudflare.
4. Back in the editor, choose `testRow` in the function list and click **Run**. Allow access when Google asks.
   A **Site Visits** tab with headings and one `SV-TEST` row should appear in your sheet. Delete the test row.
5. Click **Deploy** → **New deployment** → gear → **Web app**:
   - Execute as: **Me**
   - Who has access: **Anyone**
   Click **Deploy** and copy the **Web app URL** (ends in `/exec`). That's your `SHEET_WEBHOOK_URL`.

"Anyone" lets Cloudflare reach the script, but the script refuses anything without your `SHEET_SECRET`.

If you edit the script later, use **Deploy → Manage deployments → Edit → New version**, so the URL stays the same.

The tab gets these columns: Received (IST), Booking ref, Status, Name, Mobile, WhatsApp updates, Bathrooms, Package, Address, Neighbourhood, PIN, Access notes, Preferred date, Preferred time, Payment, Sales notes. **Status** starts as `New` and has a drop-down (Called, Visit confirmed, Visited, Quote sent, Won, Lost) for your team to update.

---

## 2. WhatsApp from your number (about 30 minutes, plus Meta's approval)

Automatic WhatsApp messages need the **WhatsApp Business Platform (Cloud API)** from Meta. The normal WhatsApp or WhatsApp Business app can't be triggered by a website.

1. **Meta Business account and app.** At <https://business.facebook.com>, make sure CoreBath has a business account. At <https://developers.facebook.com>, create an app of type **Business** and add **WhatsApp** to it.
2. **Add your number.** In the app, open **WhatsApp → API Setup** and add your business phone number.
   - If that number is already on the WhatsApp Business app on your phone, Meta may let you connect it and keep using the app. Check what Meta's sign-up screen offers before you start.
   - Otherwise, the number moves to the API and stops working in the phone app. Many businesses use a second number just for these alerts.
   - Copy the **Phone number ID** shown there. That's `WA_PHONE_NUMBER_ID`. It is not the phone number itself.
3. **Permanent token.** In Business Settings → **System users**, add a system user (Admin). Give it your WhatsApp app and WhatsApp account, then **Generate token** with the `whatsapp_business_messaging` permission and no expiry. That's `WA_TOKEN`. Keep it secret.
4. **Message template.** WhatsApp only lets a business start a conversation with an approved template. In **WhatsApp Manager → Message templates → Create template**:
   - Category: **Utility**
   - Name: `site_visit_booked`
   - Language: **English** (`en`)
   - Body:

     ```
     New site visit booking {{1}}
     Customer: {{2}}, {{3}}
     Address: {{4}}
     Preferred: {{5}}
     Job: {{6}}
     Payment: ₹999 at the visit. Please call the customer to confirm.
     ```

   - Sample values for Meta's review: `SV-261208-AB12`, `Priya Raman`, `+91 9876543210`, `Flat 402, Palm Meadows, Whitefield, 560066`, `Thu, 10 Dec 2026, 3 – 5 pm`, `2 bathrooms, Core Signature`.

   Approval usually takes minutes to a day. Meta charges a small fee per message, billed to the card on your Meta account.
5. **Sales numbers.** List your sales team's WhatsApp numbers with the country code and no `+` or spaces, separated by commas, for example `919800000001,919800000002`. That's `SALES_NUMBERS`.

A booking is still saved to the sheet if WhatsApp isn't set up yet or a message fails. The reason shows in Cloudflare's logs.

---

## 3. Cloudflare Pages (about 10 minutes)

1. Sign in at <https://dash.cloudflare.com> → **Workers & Pages** → **Create** → **Pages** → **Connect to Git**, and pick the `coreik/corespace` repository.
2. Build settings:
   - Production branch: the branch holding this folder (merge it into `main` first if you'd like `main` to be live).
   - Framework preset: **None**
   - Build command: leave empty
   - Build output directory: `public`
   - Root directory (advanced): `core-bath-visit`
3. Click **Save and Deploy**. You get a link like `https://corebath-visit.pages.dev`.
4. Open the project → **Settings → Variables and Secrets**, and add these for **Production**. Choose **Secret** for the two marked secret.

   | Name | Value |
   |---|---|
   | `SHEET_WEBHOOK_URL` | Web app URL from step 1 |
   | `SHEET_SECRET` (secret) | the same text as in the Google script |
   | `WA_TOKEN` (secret) | permanent token from step 2 |
   | `WA_PHONE_NUMBER_ID` | phone number ID from step 2 |
   | `SALES_NUMBERS` | `919800000001,919800000002` |
   | `WA_TEMPLATE` | `site_visit_booked` (optional, this is the default) |
   | `WA_TEMPLATE_LANG` | `en` (optional, this is the default) |

5. Go to **Deployments** and **Retry deployment** on the latest one, so the new settings take effect.
6. **Your own address (optional):** **Custom domains → Set up a domain**, for example `visit.corebath.in`. If corebath.in's DNS isn't on Cloudflare, Cloudflare shows you a CNAME record to add wherever your DNS is managed.

Until the sheet settings are added, the page says "Booking is not open yet" rather than losing bookings.

---

## 4. Test it

1. Open your link on your phone and book a visit with your own details.
2. Check for a new row in **Site Visits** and a WhatsApp message on each sales phone.
3. If something didn't arrive, open the Cloudflare project → **Functions** (or **Logs**) and book again. The log names what failed:
   - `Sheet said …`: check `SHEET_WEBHOOK_URL`, and that both `SHEET_SECRET` values match.
   - `WhatsApp to …1234 failed: 401/403`: the token is wrong or missing permissions.
   - `… 132001` or a template error: the template name or language doesn't match, or it isn't approved yet.

Then send clients the link, for example in your Instagram bio, WhatsApp replies and ads.

## What the page checks

The page and the Cloudflare function both check bookings:
- Name, a 10-digit Indian mobile number, address and neighbourhood are required.
- The PIN code must be in Bengaluru (starts with 56).
- 1 to 6 bathrooms.
- A day in the next two weeks and one of the four time slots.

A hidden field catches most spam bots, which get a fake success and nothing is saved. Text that looks like a spreadsheet formula is stored as plain text.
