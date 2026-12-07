# Run Sellbird for CoreSpace on your computer

Goal: find independent architects and small-to-mid interior design studios in Bangalore, and email them a premium "execution partner" pitch for CoreSpace. You approve every email before it goes out.

## 0. Before you start (one-time, about 30 minutes)
1. **A separate sending domain.** Buy a domain similar to your main one (for example `trycorespace.in` or `corespace-build.in`) and create a Google Workspace mailbox on it (about ₹160/month). Never cold-email from your main domain: if it gets marked as spam, your everyday email suffers.
2. **Warm it up for 14 days** before sending cold emails. Sellbird's recommended warmup service is TrulyInbox (`sellbird recommended` shows the link).
3. Have ready: your name, your business phone (WhatsApp), your office address and your main website.

## 1. Install (Mac, Windows or Linux, Python 3.11+)
```bash
git clone https://github.com/ethanplusai/sellbird
cd sellbird
python3 -m venv .venv && source .venv/bin/activate && pip install -e .
```

## 2. Drop in the CoreSpace files from this folder
```bash
cp /path/to/CoreSpace/sellbird-corespace/sellbird.local.yaml .
cp /path/to/CoreSpace/sellbird-corespace/email_rules.md skills/
```
Open `sellbird.local.yaml` and replace every `[BRACKETED]` value: your name, sending email, LinkedIn, main website, phone and office address.

## 3. Keys (`.env` file in the sellbird folder)
```
GMAIL_CLIENT_ID=...        # then run: sellbird gmail auth
GMAIL_CLIENT_SECRET=...
SERPER_API_KEY=...         # 2,500 free searches at serper.dev (best for finding studios)
REOON_API_KEY=...          # 600 free email checks a month; without one, nothing is sent
```
Optional: `TINYFISH_API_KEY` for free web search.

## 4. Confirm signals, then find studios
```bash
sellbird signals --confirm free
sellbird discover --provider serper --estimate      # shows cost (about $0.004)
sellbird discover --provider serper
```
To go deeper by neighbourhood (where premium studios cluster):
```bash
sellbird discover --provider serper --city "Indiranagar, Bengaluru;Koramangala, Bengaluru;HSR Layout, Bengaluru;Jayanagar, Bengaluru;JP Nagar, Bengaluru;Whitefield, Bengaluru;Sadashivanagar, Bengaluru;Frazer Town, Bengaluru;Hebbal, Bengaluru"
```
Note: OpenStreetMap (Sellbird's free default) has no architect or interior designer category, so use Serper or TinyFish.

## 5. Let it work, then review
```bash
sellbird run          # finds owners, checks emails, writes drafts every 15 minutes
sellbird dashboard    # open the private link it prints
```
In the dashboard, **Outbound → Waiting for you** shows each draft and why that studio was picked. Read and edit the first 20 or so carefully before approving.

Optional: `sellbird connect`, then ask Claude "What needs me?" to review from chat.

## 6. Keep it premium
- **Remove large firms.** Big firms and design-and-build companies (they have their own contractors) should be skipped or added to `compliance.do_not_contact`. So should studios you already work with.
- **Add your best projects.** Put 2–3 real project photos on your main website so a curious designer finds proof when they look you up.
- **Follow up on WhatsApp.** When a designer replies, move to WhatsApp or a site visit quickly. In Bangalore that's where deals close.
- **Volume:** 25 emails a day at most (already set), weekdays 10:00–18:00 IST. Replies are never held back.
