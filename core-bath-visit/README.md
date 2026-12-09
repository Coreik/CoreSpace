# CoreBath site visit booking

A booking link you send to clients. It's a dark, one-question-per-screen flow: bathrooms, package, address, day and time, name and mobile. Then the client reviews and slides to book. A "visit pass" card fills in as they answer and gets stamped *confirmed* at the end.

Each booking is saved as a new row in the **Site Visits** tab of your Google Sheet. Nothing else is sent anywhere. The client pays the ₹999 visit fee to your engineer at the visit (UPI or cash). There is no online payment.

It runs on Cloudflare Pages, which is free for this.

```
core-bath-visit/
  public/index.html        the booking page clients see
  functions/api/book.js    runs on Cloudflare: checks the booking and saves it to the sheet
  apps-script/Code.gs      runs in Google: writes the row into your sheet
  wrangler.toml            Cloudflare settings
```

Set it up in this order: Google Sheet, then Cloudflare.

---

## 1. Google Sheet (about 5 minutes)

The sheet is already made: [CoreBath Site Visits](https://docs.google.com/spreadsheets/d/1Rd8UziKuGheffbKFq585ABv1BmkQnnMkzLU_zLo0hGU/edit) in your Google Drive. It has a **Site Visits** tab with the headings, a frozen header row, India time, and a **Status** drop-down. What's left is the small script that lets the booking page write into it.

1. Open the sheet and click **Extensions → Apps Script**.
2. Delete what's in `Code.gs`, paste in everything from `apps-script/Code.gs`, and click **Save**.
3. In the function list at the top, choose **setup** and click **Run**. Google asks for access the first time: click **Review permissions**, pick your account, then **Advanced → Go to (project name) → Allow**. Google shows that warning for every script you write yourself.
4. The log at the bottom shows `SHEET_SECRET for Cloudflare: …`. Copy that long code. It's your `SHEET_SECRET`.
5. Click **Deploy → New deployment**, click the gear and choose **Web app**:
   - Execute as: **Me**
   - Who has access: **Anyone**
   Click **Deploy** and copy the **Web app URL** (ends in `/exec`). That's your `SHEET_WEBHOOK_URL`.
6. Optional: choose **testRow** and click **Run** to see an `SV-TEST` row appear in the sheet. Delete the row afterwards.

"Anyone" lets Cloudflare reach the script, but the script refuses anything without your `SHEET_SECRET`.

If you edit the script later, use **Deploy → Manage deployments → Edit → New version**, so the URL stays the same.

The columns are: Received (IST), Booking ref, Status, Name, Mobile, WhatsApp updates, Bathrooms, Package, Address, Neighbourhood, PIN, Access notes, Preferred date, Preferred time, Payment, Sales notes.
- **Status** starts as `New` on each booking. Your team changes it from the drop-down: Called, Visit confirmed, Visited, Quote sent, Won, Lost.
- **WhatsApp updates** only records whether the client ticked "Send me updates on WhatsApp". No message is sent.
- **Sales notes** is left empty for your team.

To use a different sheet later, add a script property `SHEET_ID` with that sheet's ID (the code between `/d/` and `/edit` in its link). The script makes the **Site Visits** tab there if it's missing.

---

## 2. Cloudflare Pages (about 10 minutes)

1. Sign in at <https://dash.cloudflare.com> → **Workers & Pages** → **Create** → **Pages** → **Connect to Git**, and pick the `coreik/corespace` repository.
2. Build settings:
   - Production branch: the branch holding this folder (merge it into `main` first if you'd like `main` to be live).
   - Framework preset: **None**
   - Build command: leave empty
   - Build output directory: `public`
   - Root directory (advanced): `core-bath-visit`
3. Click **Save and Deploy**. You get a link like `https://corebath-visit.pages.dev`.
4. Open the project → **Settings → Variables and Secrets**, and add these two for **Production**:

   | Name | Type | Value |
   |---|---|---|
   | `SHEET_WEBHOOK_URL` | Text | Web app URL from step 1 |
   | `SHEET_SECRET` | Secret | the code the `setup` log printed |

5. Go to **Deployments** and **Retry deployment** on the latest one, so the settings take effect.
6. **Your own address (optional):** **Custom domains → Set up a domain**, for example `visit.corebath.in`. If corebath.in's DNS isn't on Cloudflare, Cloudflare shows you a CNAME record to add wherever your DNS is managed.

Until both settings are added, the page tells clients "Booking is not open yet" rather than losing bookings.

---

## 3. Test it

1. Open your link on your phone, go through the steps and slide to book.
2. Check for a new row in **Site Visits**.
3. If the page says the booking didn't go through, open the Cloudflare project → **Functions** (or **Logs**) and try again. A line starting `Sheet said …` means `SHEET_WEBHOOK_URL` is wrong, or `SHEET_SECRET` doesn't match the code the `setup` log printed (run **setup** again to see it).

Then send clients the link, for example in your Instagram bio, WhatsApp replies and ads.

## What the page checks

The page and the Cloudflare function both check bookings:
- Name, a 10-digit Indian mobile number, address and neighbourhood are required.
- The PIN code must be in Bengaluru (starts with 56).
- 1 to 6 bathrooms.
- A day in the next two weeks and one of the four time slots.

A hidden field catches most spam bots, which get a fake success and nothing is saved. Text that looks like a spreadsheet formula is stored as plain text. Half-filled answers are kept on the client's own phone, so they can pick up where they left off. They're cleared once the booking goes through.
