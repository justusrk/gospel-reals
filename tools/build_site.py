"""Build the public Reels site into dist/ (only reels are published; cards and tools stay private).

Usage:  python3 tools/build_site.py [--include-drafts]

Output:
  dist/reals/<slug>/...   each reel folder copied (minus reel.json), served at /reals/<slug>/
  dist/CNAME              custom domain from site.json baseUrl (GitHub Pages reads it)
  dist/.nojekyll          serve files as-is
  dist/index.html, dist/404.html
Reels with "status": "draft" are skipped unless --include-drafts is given.
Reel pages with a [data-contact] element get the "Talk to someone" popup (shared/contact.js,
published as /assets/contact.js). Messages go to site.json "contact.endpoint" (docs/contact-form.md).
Fails if two reels share a slug, because a printed slug must never change or collide.
"""
import html
import json
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SKIP_FILES = {"reel.json", ".DS_Store"}


def contact_tag(site, slug):
    endpoint = ((site.get("contact") or {}).get("endpoint") or "").strip()
    if endpoint and not endpoint.startswith("https://"):
        sys.exit("site.json contact.endpoint must start with https://")
    config = {"endpoint": endpoint, "church": site.get("church", ""), "reel": slug}
    blob = json.dumps(config).replace("</", "<\\/")
    return f'<script>window.REEL_CONTACT = {blob};</script>\n<script src="/assets/contact.js" defer></script>\n'


def add_contact(html_file, tag):
    text = html_file.read_text()
    if "data-contact" not in text:
        return False
    if "</head>" not in text:
        sys.exit(f"{html_file} has no </head> to add the contact form to")
    html_file.write_text(text.replace("</head>", tag + "</head>", 1))
    return True


def main():
    include_drafts = "--include-drafts" in sys.argv
    site = json.loads((ROOT / "site.json").read_text())
    domain = urlparse(site["baseUrl"]).hostname
    if not domain or "example" in domain:
        sys.exit("site.json baseUrl is not a real domain yet")

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()

    published, seen = [], {}
    for folder in sorted(p for p in (ROOT / "reels").iterdir() if p.is_dir()):
        meta_path = folder / "reel.json"
        if not meta_path.exists() or not (folder / "index.html").exists():
            print(f"skip {folder.name}: needs reel.json and index.html")
            continue
        reel = json.loads(meta_path.read_text())
        slug = reel["slug"]
        if slug in seen:
            sys.exit(f"duplicate slug '{slug}' in {seen[slug]} and {folder.name}")
        seen[slug] = folder.name
        if reel.get("status") == "draft" and not include_drafts:
            print(f"skip {folder.name}: draft")
            continue
        path = site["reelPath"].replace("{slug}", slug).replace("{code}", reel["code"]).strip("/")
        shutil.copytree(folder, DIST / path, ignore=lambda d, names: [n for n in names if n in SKIP_FILES])
        for page_file in (DIST / path).rglob("*.html"):
            add_contact(page_file, contact_tag(site, slug))
        published.append((path, reel))
        print(f"publish {folder.name} -> /{path}/")

    (DIST / "assets").mkdir()
    shutil.copy(ROOT / "shared" / "contact.js", DIST / "assets" / "contact.js")
    if not ((site.get("contact") or {}).get("endpoint") or "").strip():
        print("warning: site.json contact.endpoint is empty, so the Talk to someone form can't send yet")

    (DIST / "CNAME").write_text(domain + "\n")
    (DIST / ".nojekyll").write_text("")
    page = lambda title, body: f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#08090a;color:#f7f8f8;
font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;text-align:center;padding:24px}}
p{{color:#8a8f98}}a{{color:#ff8a5c}}</style></head><body><main>{body}</main></body></html>
"""
    church = html.escape(site.get("church", ""))
    (DIST / "index.html").write_text(page(church or "Reels", f"<h1>{church}</h1><p>Scan a card to watch its Reel.</p>"))
    (DIST / "404.html").write_text(page("Not found", "<h1>This Reel isn't here</h1><p>Check the QR code on your card and try again.</p>"))
    print(f"built {len(published)} reel(s) into dist/ for {domain}")


if __name__ == "__main__":
    main()
