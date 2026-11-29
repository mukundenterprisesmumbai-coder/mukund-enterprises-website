"""Add a rotating photo slideshow to every page header that doesn't have one yet.

Turns <section class="hero small lp-hero"><div class="wrap">...</div></section>
into the same split layout used on Products/About/FAQ (text left, photos right).
Safe to re-run: pages that already have a slideshow are skipped.
Run it after tools/gen-party-pages.py or tools/gen-mumbai-hubs.py (both call it).
Edit SETS / PAGE_SET to change which photos a page shows. Photos must already be on the site.
"""
import re, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

P = {  # photo: (path, alt, width, height)
 "promo":      ("assets/products/promotional-umbrella.jpg", "Promotional umbrella printed with a bank logo", 800, 800),
 "logo":       ("assets/products/logo-printed-umbrella.jpg", "Logo printed umbrella", 800, 800),
 "fedbank":    ("assets/branding/fedbank-promotional-umbrella.jpg", "Fedbank promotional umbrella printed by us", 800, 800),
 "gmmco":      ("assets/branding/gmmco-cat-promotional-umbrella.jpg", "GMMCO CAT promotional umbrella printed by us", 800, 800),
 "rayos":      ("assets/branding/rayos-promotional-umbrella.jpg", "Rayos promotional umbrella printed by us", 800, 800),
 "arvind":     ("assets/branding/arvind-maurizio-promotional-umbrella.jpg", "Arvind Maurizio promotional umbrella printed by us", 800, 800),
 "canopy":     ("assets/products/promotional-canopy-tent.jpg", "Promotional canopy tent with printed branding", 800, 800),
 "display":    ("assets/products/display-tent-printed-canopy.jpg", "Display tent with printed canopy", 800, 800),
 "walls":      ("assets/products/canopy-tent-with-side-walls.jpg", "Canopy tent with side walls", 800, 800),
 "popup":      ("assets/products/pop-up-canopy-10x10.jpg", "10x10 ft pop-up canopy", 800, 800),
 "gazebo":     ("assets/products/gazebo-tent.jpg", "Gazebo tent", 800, 800),
 "table":      ("assets/products/promotional-advertising-table.jpg", "Promotional advertising table", 800, 800),
 "stand":      ("assets/products/promotional-umbrella-with-stand.jpg", "Promotional umbrella with stand", 800, 800),
 "vendor":     ("assets/products/vendor-umbrella.jpg", "Vendor / hawker umbrella", 800, 800),
 "garden":     ("assets/products/garden-umbrella-with-stand.jpg", "Garden umbrella with stand", 800, 800),
 "sidepole":   ("assets/products/side-pole-cantilever-umbrella.jpg", "Side pole cantilever umbrella", 800, 800),
 "beach":      ("assets/products/large-beach-umbrella.jpg", "Large beach umbrella", 800, 800),
 "golf":       ("assets/products/golf-umbrella.jpg", "Golf umbrella", 800, 800),
 "gift":       ("assets/products/corporate-gift-umbrella.jpg", "Corporate gift umbrella", 800, 800),
 "satin":      ("assets/products/27-inch-3-fold-satin-umbrella.jpg", "3 fold satin print umbrellas in many colours", 800, 800),
 "auto2":      ("assets/products/2-fold-auto-open-umbrella-21.jpg", "2 fold auto open umbrella", 800, 800),
 "windproof":  ("assets/products/windproof-umbrella.jpg", "Windproof umbrella", 800, 800),
 "long":       ("assets/products/long-straight-umbrella.jpg", "Long straight J-handle umbrella", 800, 800),
 "transparent":("assets/products/transparent-umbrella.jpg", "Transparent umbrella", 800, 800),
 "kids":       ("assets/products/kids-umbrella.jpg", "Kids umbrella", 800, 800),
 "assembly":   ("assets/factory/assembly-line-colourful-umbrellas-v2.jpg", "Umbrella assembly line at the Bhiwandi factory", 1394, 768),
 "stitching":  ("assets/factory/production-floor-stitching-v2.jpg", "Production floor: stitching umbrellas", 1376, 768),
 "stockroom":  ("assets/factory/shadow-umbrella-stock-room-v2.jpg", "Shadow umbrella stock room", 1160, 768),
 "packing":    ("assets/factory/finishing-and-packing.jpg", "Finishing and packing umbrellas", 1200, 648),
}

SETS = {
 "election":  ["promo", "canopy", "logo", "display", "table", "vendor"],
 "delivery":  ["canopy", "fedbank", "gazebo", "display", "stand", "assembly"],
 "banks":     ["fedbank", "gmmco", "gift", "golf", "promo", "logo"],
 "hotels":    ["garden", "sidepole", "beach", "gazebo", "stand", "golf"],
 "fmcg":      ["stand", "rayos", "vendor", "canopy", "table", "promo"],
 "realty":    ["walls", "gazebo", "promo", "display", "garden", "fedbank"],
 "agri":      ["vendor", "arvind", "promo", "canopy", "table", "stand"],
 "events":    ["display", "walls", "popup", "gazebo", "table", "canopy"],
 "bulk":      ["assembly", "stockroom", "promo", "stitching", "canopy", "packing"],
 "monsoon":   ["satin", "auto2", "windproof", "long", "transparent", "kids"],
 "branding":  ["fedbank", "gmmco", "rayos", "arvind", "logo", "promo"],
 "garden":    ["garden", "sidepole", "beach", "gazebo", "stand", "vendor"],
 "canopy":    ["gazebo", "canopy", "walls", "popup", "display", "garden"],
 "mix":       ["promo", "garden", "gazebo", "canopy", "golf", "satin"],
}

def page_set(rel):
    if rel.startswith(("elections/", "parties/")) or rel in ("political-party-umbrellas.html", "industries/election-campaigns.html"):
        return "election"
    if rel.startswith("locations/") or rel in ("2-day-delivery.html", "areas-we-serve.html"):
        return "delivery"
    return {
        "industries/banks-nbfc-insurance.html": "banks",
        "industries/hotels-resorts-cafes.html": "hotels",
        "industries/fmcg-beverages-retail.html": "fmcg",
        "industries/real-estate-builders.html": "realty",
        "industries/agri-rural-marketing.html": "agri",
        "industries/event-exhibition-agencies.html": "events",
        "bulk-government-orders.html": "bulk",
        "monsoon-umbrella-booking.html": "monsoon",
        "guides/promotional-umbrella-price.html": "branding",
        "logo-preview.html": "branding",
        "guides/garden-umbrella-buying-guide.html": "garden",
        "guides/canopy-tent-vs-gazebo.html": "canopy",
        "buying-guides.html": "mix",
    }.get(rel)

def gallery(rel, keys):
    up = "../" * rel.count("/")
    # start each page on a different photo so neighbouring pages don't look the same
    k = zlib.crc32(rel.encode()) % len(keys)
    keys = keys[k:] + keys[:k]
    rows = []
    for i, key in enumerate(keys):
        src, alt, w, h = P[key]
        avif = src[:-4] + ".avif"
        source = f'<source type="image/avif" srcset="{up}{avif}">' if (ROOT / avif).exists() else ""
        load = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        cls = "gslide on" if i == 0 else "gslide"
        rows.append(f'      <picture class="{cls}">{source}<img src="{up}{src}" alt="{alt}" width="{w}" height="{h}" {load}></picture>')
    return '    <div class="hero-gallery" aria-label="Photo slideshow">\n' + "\n".join(rows) + "\n    </div>\n"

HERO = re.compile(r'<section class="hero small lp-hero">\n  <div class="wrap">\n(.*?)\n  </div>\n</section>', re.S)

def run():
    done = 0
    for f in sorted(ROOT.rglob("*.html")):
        rel = f.relative_to(ROOT).as_posix()
        name = page_set(rel)
        if not name:
            continue
        html = f.read_text(encoding="utf-8")
        if "has-gallery" in html:
            continue
        m = HERO.search(html)
        if not m:
            print("no header found:", rel); continue
        new = ('<section class="hero small lp-hero has-gallery">\n  <div class="wrap hero-split">\n    <div class="hero-text">\n'
               + m.group(1) + "\n    </div>\n" + gallery(rel, SETS[name]) + "  </div>\n</section>")
        f.write_text(html[:m.start()] + new + html[m.end():], encoding="utf-8")
        done += 1
    print("page headers given a slideshow:", done)

if __name__ == "__main__":
    run()
