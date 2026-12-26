#!/usr/bin/env python3
"""Builds whats-new.html from tools/whats-new-posts.json.

The daily Google Business Profile post is also added to the website: add the
post to the TOP of the "posts" list in whats-new-posts.json and re-run
    python3 tools/gen-whats-new.py
Don't edit whats-new.html by hand. Head, header and footer are copied from
buying-guides.html so they stay in sync with the rest of the site.

Each post: date (YYYY-MM-DD, India date), title (short heading), text (the
post text; blank lines start new paragraphs), page (site page the "Learn more"
button opens, e.g. "gazebo-tents.html") and photo (file name stem in
assets/products, e.g. "gazebo-tent").
"""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://shadowumbrellas.in/"
TPL = (ROOT / "buying-guides.html").read_text(encoding="utf-8")
HEAD_LINKS = re.search(r'(<link rel="icon".*?<link rel="stylesheet" href="style.css[^"]*">)', TPL, re.S).group(1)
HEADER = re.search(r"(<header>.*?</header>)", TPL, re.S).group(1)
FOOTER = re.search(r"(<footer>.*?</html>)", TPL, re.S).group(1)
FOOTER = FOOTER.replace('data-wa="Hi, I have an enquiry."', 'data-wa="Hi, I saw your latest update on the website."')

posts = json.loads((ROOT / "tools/whats-new-posts.json").read_text(encoding="utf-8"))["posts"]
posts.sort(key=lambda p: p["date"], reverse=True)
# a photo name that isn't in assets/products would show a broken picture (renamed photos get a -v2 name: see README-file-names.txt)
missing = sorted({p["photo"] for p in posts if not (ROOT / "assets/products" / f"{p['photo']}.jpg").exists()})
if missing:
    raise SystemExit("photo not found in assets/products: " + ", ".join(missing) + " (pick a name from assets/products/README-file-names.txt)")

TITLE = "What's New: Umbrella and Tent Updates from Our Factory"
DESC = ("Latest from Mukund Enterprises: promotional and garden umbrellas, gazebo and canopy "
        "tents from our Bhiwandi factory. Logo printing, all-India delivery.")
URL = SITE + "whats-new"
E = html.escape


def nice_date(d):
    dt = datetime.date.fromisoformat(d)
    return f"{dt.day} {dt.strftime('%B %Y')}"


def article(p, first):
    paras = "".join(f"<p>{E(x.strip())}</p>" for x in p["text"].split("\n\n") if x.strip())
    ph = p["photo"]
    load = 'fetchpriority="high"' if first else 'loading="lazy"'
    wa = E(f"Hi, I saw your update \"{p['title']}\" on the website. Please share a quote.")
    return f"""<article class="post" id="post-{p['date']}">
  <a class="post-img" href="{E(p['page'])}"><picture><source type="image/avif" srcset="assets/products/{ph}-480.avif 480w, assets/products/{ph}.avif 800w" sizes="(max-width: 760px) 100vw, 280px"><img src="assets/products/{ph}.jpg" alt="{E(p['title'])}" width="800" height="800" {load}></picture></a>
  <div class="post-body">
    <p class="post-date"><time datetime="{p['date']}">{nice_date(p['date'])}</time></p>
    <h2><a href="#post-{p['date']}">{E(p['title'])}</a></h2>
    {paras}
    <div class="btns"><a class="btn" href="{E(p['page'])}">Learn more</a><a class="btn ghost" data-wa="{wa}">WhatsApp us</a></div>
  </div>
</article>"""


crumbs = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
    {"@type": "ListItem", "position": 2, "name": "What's new", "item": URL}]})

body = "\n".join(article(p, i == 0) for i, p in enumerate(posts))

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
<meta property="og:image" content="{SITE}assets/products/{posts[0]['photo']}.jpg">
<meta property="og:url" content="{URL}">
{HEAD_LINKS}
<style>
.posts {{ max-width: 920px; margin: 0 auto; }}
.post {{ display: grid; grid-template-columns: 240px 1fr; gap: 32px; padding: 36px 0; border-bottom: 1px solid #e6e6e6; }}
.post:first-child {{ padding-top: 0; }}
.post-img img {{ width: 100%; height: auto; aspect-ratio: 1; object-fit: cover; border-radius: 6px; display: block; }}
.post-date {{ font-size: .75rem; letter-spacing: .2em; text-transform: uppercase; color: #888; margin-bottom: 6px; }}
.post h2 {{ font-size: 1.35rem; margin-bottom: 12px; }}
.post h2 a {{ color: inherit; }}
.post-body p {{ margin-bottom: 12px; }}
.post .btns {{ margin-top: 16px; }}
@media (max-width: 760px) {{ .post {{ grid-template-columns: 1fr; gap: 18px; }} .post-img img {{ max-width: 200px; }} }}
</style>
<script type="application/ld+json">{crumbs}</script>
</head>
<body>
{HEADER}

<section class="hero small lp-hero">
  <div class="wrap">
    <p class="crumbs"><a href="index.html">Home</a> / What's new</p>
    <p class="eyebrow">What's new</p>
    <h1>Updates from <em>our factory</em></h1>
    <p class="lead">Ideas, sizes and uses for promotional umbrellas, garden umbrellas, gazebo and canopy tents, made in our own Bhiwandi factory. A new update is added every day.</p>
  </div>
</section>
<section>
  <div class="wrap posts">
{body}
  </div>
</section>

{FOOTER}
"""
(ROOT / "whats-new.html").write_text(page, encoding="utf-8")

# keep the sitemap date current
sm = ROOT / "sitemap.xml"
s = sm.read_text(encoding="utf-8")
entry = f"  <url><loc>{URL}</loc><lastmod>{posts[0]['date']}</lastmod></url>"
if "<loc>" + URL + "</loc>" in s:
    s = re.sub(r"  <url><loc>" + re.escape(URL) + r"</loc><lastmod>[^<]*</lastmod></url>", entry, s)
else:
    s = s.replace("</urlset>", entry + "\n</urlset>")
sm.write_text(s, encoding="utf-8")
print(f"whats-new.html: {len(posts)} posts, latest {posts[0]['date']}")
