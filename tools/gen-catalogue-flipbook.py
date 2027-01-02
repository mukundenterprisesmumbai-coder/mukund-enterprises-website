#!/usr/bin/env python3
"""Builds catalogue.html: the catalogue PDF as a page-turning flipbook.

When mukund-enterprises-catalogue.pdf changes, update PAGE_TITLES if the page
order changed and re-run (needs PyMuPDF and Pillow):
    python3 tools/gen-catalogue-flipbook.py
It renders every PDF page to assets/catalogue/page-NN.webp (1600 px) and
page-NN-800.webp (phones), and writes catalogue.html with the same head,
header and footer as buying-guides.html. The page turn uses StPageFlip
(MIT, self-hosted in assets/js/page-flip-2.0.7.js). Don't edit catalogue.html
by hand. Photos are cached for 30 days, so bump VERSION when pages change.
"""
import html, io, json, pathlib, re
import pymupdf
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://shadowumbrellas.in/"
URL = SITE + "catalogue"
PDF = ROOT / "mukund-enterprises-catalogue.pdf"
OUT = ROOT / "assets/catalogue"
VERSION = "2026"  # part of the image file names' query string; change when the PDF changes
E = html.escape

# Pages whose picture changed get a new file name (photos are cached for 30 days).
IMAGE_NAMES = {16: "16-v2"}

PAGE_TITLES = [
    "Cover", "About us", "Why promotional umbrellas", "Hand-held logo umbrellas",
    "Outdoor & large-format", "Folding umbrellas", "Rain & sun bestsellers",
    "Complete promotional range", "Outdoor range", "Tents & canopies",
    "Recent branding work", "Your logo, your colours", "For events",
    "Seasonal planner", "How to order", "Contact us",
]

TPL = (ROOT / "buying-guides.html").read_text(encoding="utf-8")
HEAD_LINKS = re.search(r'(<link rel="icon".*?<link rel="stylesheet" href="style.css[^"]*">)', TPL, re.S).group(1)
HEADER = re.search(r"(<header>.*?</header>)", TPL, re.S).group(1)
FOOTER = re.search(r"(<footer>.*?</html>)", TPL, re.S).group(1)
FOOTER = FOOTER.replace('data-wa="Hi, I have an enquiry."', 'data-wa="Hi, I was looking at your catalogue on the website."')

TITLE = "Umbrella & Canopy Catalogue 2026-27 | Mukund Enterprises"
DESC = ("Flip through our 2026-27 catalogue: promotional, folding and garden umbrellas, "
        "canopy tents and gazebos, with sizes and logo printing options.")


def unspace(line):
    # "P R O M O T I O N A L  R A N G E" -> "PROMOTIONAL RANGE"
    if re.fullmatch(r"(\S )+\S", line.strip()) or re.search(r"\b(\w ){4,}\w\b", line):
        return re.sub(r"\s{2,}", "  ", line.strip()).replace("  ", "\0").replace(" ", "").replace("\0", " ")
    return line.strip()


doc = pymupdf.open(PDF)
assert len(doc) == len(PAGE_TITLES), f"PDF has {len(doc)} pages, PAGE_TITLES has {len(PAGE_TITLES)}"
OUT.mkdir(exist_ok=True)
texts = []
for i, p in enumerate(doc):
    n = IMAGE_NAMES.get(i + 1, f"{i + 1:02d}")
    pix = p.get_pixmap(matrix=pymupdf.Matrix(1600 / p.rect.width, 1600 / p.rect.width))
    im = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB").resize((1600, 900), Image.LANCZOS)
    im.save(OUT / f"page-{n}.webp", "WEBP", quality=80, method=6)
    im.resize((800, 450), Image.LANCZOS).save(OUT / f"page-{n}-800.webp", "WEBP", quality=78, method=6)
    lines = [unspace(l) for l in p.get_text().split("\n") if l.strip()]
    lines = [l for l in lines if "shadowumbrellas.in" not in l and l.replace(" ", "") != "MUKUNDENTERPRISES"]
    texts.append(lines)


def page_div(i):
    n = IMAGE_NAMES.get(i + 1, f"{i + 1:02d}")
    src = f'assets/catalogue/page-{n}.webp'
    alt = E(f"Catalogue page {i + 1}: {PAGE_TITLES[i]}")
    attrs = f'src="{src}"' if i < 3 else f'data-src="{src}" src="data:image/gif;base64,R0lGODlhAQABAAAAACw="'
    srcset = f'assets/catalogue/page-{n}-800.webp 800w, {src} 1600w'
    sattr = f'srcset="{srcset}"' if i < 3 else f'data-srcset="{srcset}"'
    hard = ' data-density="hard"' if i in (0, len(PAGE_TITLES) - 1) else ""
    return (f'<div class="pf-page"{hard}><img {attrs} {sattr} sizes="(max-width: 1100px) 100vw, 1040px" '
            f'alt="{alt}" width="1600" height="900"{" fetchpriority=\"high\"" if i == 0 else ""}></div>')


pages = "\n      ".join(page_div(i) for i in range(len(PAGE_TITLES)))
toc = "".join(f'<li><button type="button" data-go="{i}"><span>{i + 1:02d}</span>{E(t)}</button></li>'
              for i, t in enumerate(PAGE_TITLES))
text_html = "".join(
    f'<h3>Page {i + 1}: {E(PAGE_TITLES[i])}</h3><p>{"<br>".join(E(l) for l in ls)}</p>' for i, ls in enumerate(texts))

crumbs = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
    {"@type": "ListItem", "position": 2, "name": "Catalogue", "item": URL}]})

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(TITLE)}</title>
<meta name="description" content="{E(DESC)}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(TITLE)}">
<meta property="og:description" content="{E(DESC)}">
<meta property="og:image" content="{SITE}assets/catalogue/page-01-800.webp">
<meta property="og:url" content="{URL}">
{HEAD_LINKS}
<link rel="preload" as="image" href="assets/catalogue/page-01.webp" imagesrcset="assets/catalogue/page-01-800.webp 800w, assets/catalogue/page-01.webp 1600w" imagesizes="(max-width: 1100px) 100vw, 1040px">
<style>
.cat-stage {{ background: radial-gradient(ellipse at 50% 30%, #2a3d66 0%, #1b2a4a 60%, #131e36 100%); padding: 34px 0 40px; }}
.cat-wrap {{ max-width: 1100px; margin: 0 auto; padding: 0 20px; }}
.cat-book {{ position: relative; max-width: 1040px; margin: 0 auto; aspect-ratio: 16 / 9; }}
.cat-book .stf__parent {{ min-width: 0 !important; }}
.pf-page {{ background: #fff; overflow: hidden; }}
.pf-page img {{ width: 100%; height: 100%; object-fit: cover; display: block; pointer-events: none; user-select: none; }}
.cat-book.fallback {{ aspect-ratio: auto; display: grid; gap: 14px; }}
.cat-book.fallback .pf-page {{ aspect-ratio: 16 / 9; border-radius: 4px; }}
.cat-hint {{ position: absolute; right: 14px; bottom: 14px; z-index: 5; background: rgba(27,42,74,.85); color: #fff; font-size: .8rem; letter-spacing: .06em; padding: 8px 12px; border-radius: 20px; pointer-events: none; animation: hintpulse 2s ease-in-out infinite; transition: opacity .4s; }}
@keyframes hintpulse {{ 50% {{ transform: translateX(-6px); }} }}
.cat-bar {{ display: flex; align-items: center; justify-content: center; gap: 10px; flex-wrap: wrap; margin-top: 22px; color: #fff; }}
.cat-bar button, .cat-bar a {{ font: inherit; color: #fff; background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.25); border-radius: 30px; padding: 9px 18px; cursor: pointer; text-decoration: none; font-size: .9rem; letter-spacing: .04em; }}
.cat-bar button:hover, .cat-bar a:hover {{ background: rgba(255,255,255,.2); }}
.cat-bar .cat-count {{ min-width: 120px; text-align: center; font-size: .95rem; letter-spacing: .08em; }}
.cat-bar .cat-wa {{ background: var(--saffron, #f39c3c); border-color: transparent; color: #1b2a4a; font-weight: 600; }}
.cat-toc {{ list-style: none; display: flex; gap: 8px; overflow-x: auto; padding: 18px 2px 4px; margin: 0; scrollbar-width: thin; }}
.cat-toc button {{ white-space: nowrap; font: inherit; font-size: .82rem; color: #d9e0ef; background: transparent; border: 1px solid rgba(255,255,255,.18); border-radius: 4px; padding: 7px 12px; cursor: pointer; }}
.cat-toc button span {{ color: var(--saffron, #f39c3c); margin-right: 8px; font-weight: 600; }}
.cat-toc button.on {{ background: #fff; color: #1b2a4a; }}
.cat-text h3 {{ font-size: 1.05rem; margin: 22px 0 6px; }}
.cat-text p {{ color: #555; font-size: .95rem; }}
@media (max-width: 700px) {{ .cat-hint {{ font-size: .68rem; padding: 5px 9px; right: 8px; bottom: 8px; }} .cat-stage {{ padding: 18px 0 26px; }} .cat-bar {{ gap: 8px; }} .cat-bar button, .cat-bar a {{ padding: 8px 13px; font-size: .82rem; }} }}
@media (prefers-reduced-motion: reduce) {{ .cat-hint {{ animation: none; }} }}
</style>
<script type="application/ld+json">{crumbs}</script>
</head>
<body>
{HEADER}

<section class="hero small lp-hero">
  <div class="wrap">
    <p class="crumbs"><a href="index.html">Home</a> / Catalogue</p>
    <p class="eyebrow">Catalogue 2026-27</p>
    <h1>Flip through <em>our catalogue</em></h1>
    <p class="lead">Every umbrella, canopy and gazebo we make, with sizes and logo printing options. Drag or tap the page corner to turn, or jump to a section below.</p>
  </div>
</section>
<section class="cat-stage">
  <div class="cat-wrap">
    <div class="cat-book" id="book">
      {pages}
      <div class="cat-hint" id="hint">Drag the corner to turn &rarr;</div>
    </div>
    <div class="cat-bar">
      <button type="button" id="prev" aria-label="Previous page">&larr; Prev</button>
      <span class="cat-count" id="count" aria-live="polite">Page 1 of {len(PAGE_TITLES)}</span>
      <button type="button" id="next" aria-label="Next page">Next &rarr;</button>
      <button type="button" id="full">Full screen</button>
      <a href="mukund-enterprises-catalogue.pdf" data-catalogue>Download PDF (3 MB)</a>
      <a class="cat-wa" data-wa="Hi, I saw your catalogue on the website. Please share prices for:">WhatsApp for prices</a>
    </div>
    <ul class="cat-toc" id="toc" aria-label="Catalogue sections">{toc}</ul>
  </div>
</section>
<section>
  <div class="wrap">
    <details class="cat-text"><summary><b>Read the catalogue as text</b></summary>{text_html}</details>
  </div>
</section>

{FOOTER}
<script src="assets/js/page-flip-2.0.7.js" defer></script>
<script>
window.addEventListener('DOMContentLoaded', () => {{
  const book = document.getElementById('book'), count = document.getElementById('count');
  const pagesEl = [...book.querySelectorAll('.pf-page')], toc = [...document.querySelectorAll('#toc button')];
  const total = pagesEl.length, hint = document.getElementById('hint');
  // load a page's picture shortly before it can be seen
  const load = i => {{ const img = pagesEl[i] && pagesEl[i].querySelector('img[data-src]');
    if (img) {{ img.srcset = img.dataset.srcset; img.src = img.dataset.src; img.removeAttribute('data-src'); }} }};
  const around = i => {{ for (let k = i - 1; k <= i + 3; k++) load(k); }};
  const mark = i => {{ count.textContent = 'Page ' + (i + 1) + ' of ' + total;
    toc.forEach((b, k) => b.classList.toggle('on', k === i));
    const on = toc[i]; if (on) on.parentElement.parentElement.scrollTo({{ left: on.offsetLeft - 40, behavior: 'smooth' }}); }};
  if (!window.St) {{ book.classList.add('fallback'); pagesEl.forEach((_, i) => load(i)); hint.remove(); return; }}
  const pf = new St.PageFlip(book, {{ width: 1600, height: 900, size: 'stretch', minWidth: 4000, maxWidth: 1600,
    minHeight: 100, maxHeight: 900, usePortrait: true, showCover: false, drawShadow: true, maxShadowOpacity: 0.45,
    flippingTime: 800, mobileScrollSupport: true, swipeDistance: 20, showPageCorners: true, autoSize: true }});
  pf.loadFromHTML(pagesEl);
  book.style.minWidth = '0';
  pf.on('flip', e => {{ around(e.data); mark(e.data); hint.style.opacity = 0; if (window.gtag) gtag('event', 'catalogue_flip', {{ page: e.data + 1 }}); }});
  document.getElementById('prev').onclick = () => pf.flipPrev();
  document.getElementById('next').onclick = () => pf.flipNext();
  toc.forEach(b => b.onclick = () => {{ const i = +b.dataset.go; around(i); pf.flip(i); }});
  document.addEventListener('keydown', e => {{ if (e.key === 'ArrowRight') pf.flipNext(); if (e.key === 'ArrowLeft') pf.flipPrev(); }});
  document.getElementById('full').onclick = () => {{ const s = document.querySelector('.cat-stage');
    if (document.fullscreenElement) document.exitFullscreen(); else if (s.requestFullscreen) s.requestFullscreen(); }};
  window.addEventListener('load', () => around(0));
  setTimeout(() => {{ hint.style.opacity = 0; }}, 7000);
  mark(0);
}});
</script>
"""
# footer string ends with </html>; put the scripts before </body>
page = page.replace("</body>\n</html>\n<script", "<script")
if "</body>" not in page.split("<script src=\"assets/js/page-flip")[1]:
    page = page.rstrip() + "\n</body>\n</html>\n"
(ROOT / "catalogue.html").write_text(page, encoding="utf-8")

sm = ROOT / "sitemap.xml"
s = sm.read_text(encoding="utf-8")
if "<loc>" + URL + "</loc>" not in s:
    import datetime
    s = s.replace("</urlset>", f"  <url><loc>{URL}</loc><lastmod>{datetime.date.today()}</lastmod></url>\n</urlset>")
    sm.write_text(s, encoding="utf-8")
print(f"catalogue.html: {len(PAGE_TITLES)} pages")
