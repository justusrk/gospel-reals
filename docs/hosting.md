# Hosting the Reels on GitHub Pages

Live URL shape: `https://reals.goupperroom.com/reals/<slug>/` (first reel: `/reals/you-will-rise/`).

## How it works

- One **private** repo, `justusrk/gospel-reals`, holds everything (reels, cards, tools, manager).
- GitHub Pro lets Pages serve a public site from a private repo. Only what is in `dist/` is public:
  the reels, a home page and a 404 page. Cards, tools and drafts are never published.
- On every push to `main` that touches `reels/` or `site.json`, `.github/workflows/publish-reels.yml`
  runs `tools/build_site.py` and deploys `dist/` to Pages.
- Reels with `"status": "draft"` in `reel.json` are not published. Set `"status": "published"` to go live.
- Build locally to check: `python3 tools/build_site.py` then `python3 -m http.server -d dist 8000`
  and open http://localhost:8000/reals/you-will-rise/

## One-time setup

### 1. Repo
Create `gospel-reals` (Private, empty) at https://github.com/new and push this folder to `main`.

### 2. Pages source
Repo → Settings → Pages → Build and deployment → Source: **GitHub Actions**.
Then Actions → "Publish reels" → Run workflow (or just push).

### 3. Verify the domain (prevents someone else claiming your subdomain)
GitHub profile Settings → Pages → Add a domain → `goupperroom.com`. GitHub shows a **TXT** record
(name like `_github-pages-challenge-justusrk`). Add it at your DNS provider, then click Verify.

### 4. Turn on Pages with the custom domain
`gospel-reals` → Settings → Pages → Custom domain: `reals.goupperroom.com` → Save.
(With Actions deploys the setting itself is what counts; the `CNAME` file in `dist/` is harmless.)

### 5. Add the DNS record (after step 4, not before)
At the DNS provider for goupperroom.com:

| Type  | Name / Host | Value / Target     | TTL  |
|-------|-------------|--------------------|------|
| CNAME | `reals`     | `justusrk.github.io` | Auto/3600 |

- Value is `justusrk.github.io` only, no repo name, no `https://`.
- If DNS is on Cloudflare, set the record to **DNS only** (grey cloud), or HTTPS setup fails.
- Do not add a wildcard `*` record.
Check: `dig reals.goupperroom.com +short` should show `justusrk.github.io.` then GitHub IPs.

### 6. HTTPS
Back in Settings → Pages: when the DNS check shows green, tick **Enforce HTTPS**.
The certificate can take from a few minutes up to 24 hours. Then test the QR on a phone.
