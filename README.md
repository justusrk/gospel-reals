# Gospel Reel Cards

- `site.json` holds `baseUrl` (`https://reals.goupperroom.com`).
- `reels/<code>-<slug>/` holds one Reel: `reel.json` (hook, refs) + `index.html` (the animated page). Published at `/reals/<slug>/` (slug only; the code stays as an internal id). A printed slug must never change..
- `cards/<code>-<slug>/` holds the generated card: `card.pdf` (print shop, 3.5x2 in + 3 mm bleed), `sheet-a4.pdf` (10-up home print), `qr.svg`.

Rebuild a card after changing the domain:

    pip install qrcode
    python3 tools/build_card.py reels/a001-you-will-rise
    # then print card.html / sheet-a4.html to PDF from Chrome (margins: none, background graphics: on)

## Publishing

`python3 tools/build_site.py` builds only the reels into `dist/`. Pushing to `main` publishes them via GitHub Actions to GitHub Pages. Setup steps: `docs/hosting.md`.

## Talk to someone form

The reel's last scene opens a popup for a phone number + message, saved to a Google Sheet. Setup: `docs/contact-form.md`.
