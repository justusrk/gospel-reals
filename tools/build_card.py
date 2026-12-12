"""Build a printable card (front + back) for one reel.

Usage:  python3 tools/build_card.py reels/a001-you-will-rise

Reads site.json (baseUrl) and the reel's reel.json, then writes into cards/<code>-<slug>/:
  card.html       two pages at business-card size with 3 mm bleed (for a print shop)
  sheet-a4.html   10 cards per A4 sheet, fronts page + backs page, with cut marks (home printing)
  qr.svg          the QR code on its own
Change baseUrl in site.json and re-run to regenerate the QR for your real domain.
"""
import html
import json
import sys
from pathlib import Path

import qrcode
import qrcode.image.svg

ROOT = Path(__file__).resolve().parent.parent

# Trim size 3.5 x 2 in (88.9 x 50.8 mm), the common visiting-card size in India and the US.
TRIM_W, TRIM_H, BLEED = 88.9, 50.8, 3.0


def reel_url(site, reel):
    return site["baseUrl"].rstrip("/") + site["reelPath"].replace("{code}", reel["code"]).replace("{slug}", reel["slug"])


def qr_svg(url):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=0)
    qr.add_data(url)
    img = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage)
    svg = img.to_string(encoding="unicode")
    return svg


CSS = """
:root{--bg:#08090a;--ink:#f7f8f8;--dim:#8a8f98;--line:rgba(255,255,255,.09);--accent:#ff4d4f;--accent2:#ff8a5c;
--sans:"Inter","Inter Display",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:var(--sans);font-feature-settings:"cv11","ss01"}
.card{position:relative;width:var(--w);height:var(--h);overflow:hidden;color:var(--ink);background:var(--bg)}
.safe{position:absolute;inset:calc(var(--bleed) + 3.5mm);z-index:1}
.front{background:
  radial-gradient(70% 60% at 50% -10%,rgba(255,77,79,.42),transparent 70%),
  radial-gradient(50% 50% at 100% 110%,rgba(255,138,92,.22),transparent 70%),var(--bg)}
.front .safe{display:flex;flex-direction:column;justify-content:center}
.pill{align-self:flex-start;display:inline-flex;align-items:center;gap:1.2mm;padding:.7mm 2.2mm;border-radius:99mm;
  border:.15mm solid rgba(255,255,255,.14);background:rgba(255,255,255,.04);font-size:5.4pt;font-weight:500;color:#d0d3d9;margin-bottom:2.6mm}
.pill::before{content:"";width:1.2mm;height:1.2mm;border-radius:50%;background:var(--accent)}
.front h1{font-weight:700;font-size:15pt;line-height:1.08;letter-spacing:-.028em;max-width:81mm;color:#fff}
.front h1 em{font-style:normal;color:#ff5a47}
.front .turn{position:absolute;right:0;bottom:0;font-size:5.4pt;font-weight:500;color:var(--dim)}
.back{background:radial-gradient(60% 80% at 18% 50%,rgba(255,77,79,.28),transparent 70%),var(--bg)}
.back .safe{display:grid;grid-template-columns:36mm 1fr;gap:3.5mm;align-items:center}
.phone{position:relative;width:36mm;height:43.8mm;border-radius:4.6mm;padding:3.6mm 1.6mm 0;
  background:linear-gradient(180deg,#16171b,#0d0e10);border:.2mm solid rgba(255,255,255,.14)}
.phone::before{content:"";position:absolute;top:1.3mm;left:50%;width:7mm;height:1mm;border-radius:1mm;background:#25262b;transform:translateX(-50%)}
.phone .screen{position:relative;background:#fff;border-radius:1.6mm;padding:1.3mm}
.phone .qr svg{width:100%;height:auto;display:block}
.phone .qr path{fill:#08090a}
.phone .play{position:absolute;left:50%;top:50%;width:5.4mm;height:5.4mm;margin:-2.7mm 0 0 -2.7mm;border-radius:50%;
  background:#ff5a47;border:.7mm solid #fff;box-sizing:content-box;margin:-3.4mm 0 0 -3.4mm}
.phone .play::after{content:"";position:absolute;left:2.05mm;top:1.45mm;border-style:solid;border-width:1.25mm 0 1.25mm 2.0mm;
  border-color:transparent transparent transparent #fff}
.phone .cap{margin-top:1.3mm;text-align:center;font-size:5.8pt;font-weight:600;color:var(--ink)}
.phone .cap small{display:block;margin:.5mm auto 0;max-width:none;font-size:4.5pt;font-weight:400;line-height:1.3;color:#a3a8b0}
.back h2{font-weight:600;font-size:8.8pt;line-height:1.14;letter-spacing:-.02em;margin-bottom:1.6mm;color:var(--ink)}
.back p{font-size:6.2pt;line-height:1.4;color:var(--dim)}
.back .scan{display:flex;align-items:center;gap:1.4mm;margin-top:2mm;font-size:6pt;font-weight:500;color:var(--ink)}
.back .scan::before{content:"←";font-size:8pt;color:var(--accent)}
.back .refs{display:flex;flex-wrap:wrap;gap:.9mm;margin-top:2.2mm}
.back .refs span{font-size:4.9pt;font-weight:500;color:#c4c7ce;padding:.4mm 1.4mm;border-radius:1mm;border:.15mm solid rgba(255,255,255,.12);background:rgba(255,255,255,.03)}
.back p.choose{margin-bottom:2.2mm;font-size:7pt;font-weight:600;letter-spacing:-.01em;color:var(--ink)}
.back p.choose em{font-style:normal;color:#ff6a4d}
.back p.foot{margin-top:2mm;color:#a3a8b0}
.back .url{position:absolute;left:0;right:0;bottom:-1.6mm;font-size:4.8pt;color:#5d626b;text-align:right}
"""


def front(reel):
    hook = html.escape(reel["hook"])
    # Highlight the turn of the phrase in gold.
    hook = hook.replace("rise from the dead", "<em>rise from the dead</em>").replace(". ", ".<br>", 1)
    return f"""<div class="card front"><div class="safe">
  <div class="pill">{html.escape(reel.get("cardFrontLabel", "The Bible says"))}</div>
  <h1>{hook}</h1>
  <div class="turn">Turn over &rarr;</div>
</div></div>"""


def back(reel, url, svg):
    refs = "".join(f"<span>{html.escape(r)}</span>" for r in reel.get("cardRefs", reel["references"][:4]))
    short = html.escape(url.split("://", 1)[-1].rstrip("/"))
    return f"""<div class="card back"><div class="safe">
  <div class="phone">
    <div class="screen"><div class="qr">{svg}</div><div class="play"></div></div>
    <div class="cap">Scan for the truth<small>Point your phone camera at this QR code</small></div>
  </div>
  <div>
    <h2>{html.escape(reel.get("cardBackTitle", "Everyone will rise. To what?"))}</h2>
    <p class="choose">{html.escape(reel["cardBackLine"]).replace("today", "<em>today</em>")}</p>
    <div class="refs">{refs}</div>
    <p class="foot">{html.escape(reel.get("cardBackFooter", ""))}</p>
  </div>
  <div class="url">{short}</div>
</div></div>"""


def page(title, size_css, page_size, body):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>@page{{size:{page_size};margin:0}}{CSS}{size_css}</style></head><body>{body}</body></html>"""


def main(reel_dir):
    reel_dir = (ROOT / reel_dir).resolve()
    site = json.loads((ROOT / "site.json").read_text())
    reel = json.loads((reel_dir / "reel.json").read_text())
    url = reel_url(site, reel)
    svg = qr_svg(url)
    out = ROOT / "cards" / f'{reel["code"]}-{reel["slug"]}'
    out.mkdir(parents=True, exist_ok=True)
    (out / "qr.svg").write_text(svg)

    # 1) Print-shop file: one card per page, with bleed.
    w, h = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED
    vars_ = f":root{{--w:{w}mm;--h:{h}mm;--bleed:{BLEED}mm}} .card{{page-break-after:always}}"
    (out / "card.html").write_text(page(f'{reel["code"]} card', vars_, f"{w}mm {h}mm",
                                        front(reel) + back(reel, url, svg)))

    # 2) Home-print sheet: 2 x 5 cards on A4, identical cards so the grid is symmetric for double-sided printing (flip on long edge).
    vars_ = f""":root{{--w:{TRIM_W}mm;--h:{TRIM_H}mm;--bleed:0mm}}
.sheet{{width:210mm;height:297mm;display:grid;grid-template-columns:repeat(2,{TRIM_W}mm);grid-auto-rows:{TRIM_H}mm;
justify-content:center;align-content:center;page-break-after:always;position:relative}}
.sheet .card{{outline:.1mm dashed rgba(128,128,128,.6)}}
.note{{position:absolute;bottom:6mm;left:0;right:0;text-align:center;font-size:7pt;color:#888}}"""
    fronts = "".join(front(reel) for _ in range(10))
    backs = "".join(back(reel, url, svg) for _ in range(10))
    body = (f'<div class="sheet">{fronts}<div class="note">Fronts · print double-sided, flip on long edge · cut on dashed lines</div></div>'
            f'<div class="sheet">{backs}<div class="note">Backs</div></div>')
    (out / "sheet-a4.html").write_text(page(f'{reel["code"]} A4 sheet', vars_, "A4", body))

    print(f"QR -> {url}\nWrote {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "reels/a001-you-will-rise")
