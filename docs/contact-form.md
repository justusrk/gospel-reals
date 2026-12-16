# "Talk to someone" contact form

The last scene of a reel has a **Talk to someone** button. It opens a popup asking for a phone
(or WhatsApp) number and a message. Each message is saved as a row in a Google Sheet you own.

- Popup: `shared/contact.js` (published as `/assets/contact.js`). Any element with `data-contact`
  opens it, so new reels only need `<button class="btn" type="button" data-contact>Talk to someone</button>`.
  `tools/build_site.py` adds the script to those pages.
- Storage: `backend/google-sheet.gs`, a Google Apps Script web app bound to the Sheet.
- Each row: time received, phone, message, which reel, page URL, browser language, and a Status
  column (starts as `New`) for your team to update.
- Spam guard: a hidden field bots fill in, plus length and phone checks on both sides.

## One-time setup (about 5 minutes)

1. Create a Google Sheet, e.g. **Reels – Talk to someone**.
2. In the Sheet: **Extensions → Apps Script**. Delete what's there, paste all of
   `backend/google-sheet.gs`. Optional: set `NOTIFY_EMAIL` to get an email for every message (several addresses: separate with commas). Save.
3. **Deploy → New deployment →** gear icon **→ Web app**.
   - Execute as: **Me**
   - Who has access: **Anyone**
   Click **Deploy**, allow the permissions it asks for (Google warns "unverified app"; it is
   your own script: Advanced → Go to project).
4. Copy the **Web app URL** (ends in `/exec`) into `site.json`:
   ```json
   "contact": { "endpoint": "https://script.google.com/macros/s/XXXX/exec" }
   ```
5. Push to `main`. The site rebuilds and the form goes live. Test it once from your phone;
   a `Messages` tab appears in the Sheet with the first row.

If you later edit the script, use **Deploy → Manage deployments → Edit → New version** so the
URL stays the same.

Until `contact.endpoint` is set, the popup still opens but tells people messages aren't switched on yet.

## Privacy

Phone numbers are personal data. Share the Sheet only with the people who follow up, and
delete rows you no longer need.
