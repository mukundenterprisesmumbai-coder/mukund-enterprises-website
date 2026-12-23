"""Add a rotating photo slideshow to every page header that doesn't have one yet.

Turns <section class="hero small lp-hero"><div class="wrap">...</div></section>
into the same split layout used on Products/About/FAQ (text left, photos right).
Safe to re-run: it rewrites every listed page's slideshow from SETS (pages not listed are left alone).
Run it after tools/gen-party-pages.py or tools/gen-mumbai-hubs.py (both call it).
Edit SETS / PAGE_SET to change which photos a page shows. Photos must already be on the site.
"""
import re, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

A = {  # plain real-life photos in assets/header/ (960x640, made by tools/make-header-photos.py)
 "terrace": "Patio umbrellas on a cafe terrace",
 "rain": "Woman with a rainbow umbrella in the rain",
 "beach": "Beach parasols by the sea",
 "striped": "Striped beach umbrellas over sun loungers",
 "rainbow-beach": "Rainbow umbrella on the beach",
 "aerial-beach": "Rows of beach umbrellas seen from above",
 "hawker": "Street vendor under a red stall umbrella",
 "canopy-tents": "Canopy tents at an outdoor event, seen from above",
 "yellow-beach": "Yellow beach umbrellas with deck chairs",
 "rain-walk": "People walking with umbrellas",
 "umbrella-street": "Colourful umbrellas hanging over a street",
 "umbrella-sky": "Colourful umbrella against the sky",
 "lawn": "Garden umbrellas on a hotel lawn",
 "sunset": "Red umbrellas at sunset",
 "sea-terrace": "Large umbrellas on a seaside lounge deck",
 "factory-assembly": "Umbrella assembly line at our Bhiwandi factory",
 "factory-stitching": "Stitching umbrellas on our production floor",
 "factory-aisle": "Our factory team at work",
 "factory-packing": "Finishing and packing umbrellas",
 "factory-stock": "Shadow umbrella stock room",
 "fedbank-open": "Open blue umbrella with the Fedbank logo",
 "gmmco-open": "Yellow and grey garden umbrella with the Gmmco CAT logo",
 "rayos-open": "Navy and white umbrella with the rayOs logo",
 "arvind-open": "Navy and white umbrella with the Arvind logo and a wooden handle",
 "garden-plain": "Garden umbrella with stand",
 "gazebo-plain": "Printed gazebo tent",
 "canopy-plain": "Printed promotional canopy tent",
}

SETS = {
 "products":  ["rainbow-beach", "garden-plain", "terrace", "canopy-tents", "fedbank-open", "rain", "hawker", "lawn"],
 "about":     ["factory-assembly", "factory-stitching", "fedbank-open", "factory-aisle", "factory-packing", "gmmco-open", "factory-stock"],
 "faq":       ["umbrella-sky", "gazebo-plain", "beach", "gmmco-open", "rain-walk", "sea-terrace"],
 "contact":   ["factory-stock", "terrace", "hawker", "rayos-open", "rain", "factory-assembly"],
 "promo":     ["fedbank-open", "gmmco-open", "rayos-open", "arvind-open", "rain-walk", "factory-assembly"],
 "gift":      ["gmmco-open", "rain-walk", "fedbank-open", "umbrella-street", "arvind-open", "factory-packing"],
 "garden":    ["garden-plain", "terrace", "lawn", "sea-terrace", "beach", "sunset"],
 "canopy":    ["canopy-tents", "canopy-plain", "gazebo-plain", "lawn", "terrace", "aerial-beach"],
 "stall":     ["hawker", "rayos-open", "canopy-plain", "umbrella-street", "yellow-beach", "fedbank-open"],
 "election":  ["canopy-tents", "fedbank-open", "hawker", "canopy-plain", "rayos-open", "umbrella-street"],
 "delivery":  ["canopy-tents", "factory-assembly", "canopy-plain", "fedbank-open", "factory-stock", "hawker"],
 "banks":     ["fedbank-open", "gmmco-open", "rain", "rain-walk", "arvind-open", "umbrella-street"],
 "hotels":    ["terrace", "sea-terrace", "lawn", "beach", "sunset", "garden-plain"],
 "fmcg":      ["hawker", "rayos-open", "canopy-tents", "canopy-plain", "yellow-beach", "umbrella-street"],
 "realty":    ["lawn", "terrace", "gazebo-plain", "fedbank-open", "sea-terrace", "canopy-tents"],
 "agri":      ["hawker", "arvind-open", "canopy-tents", "canopy-plain", "factory-assembly", "umbrella-sky"],
 "events":    ["canopy-tents", "canopy-plain", "gazebo-plain", "lawn", "aerial-beach", "terrace"],
 "bulk":      ["factory-assembly", "factory-stock", "factory-stitching", "fedbank-open", "gmmco-open", "factory-packing"],
 "monsoon":   ["rain", "rain-walk", "umbrella-street", "umbrella-sky", "factory-stitching", "factory-stock"],
 "branding":  ["fedbank-open", "gmmco-open", "rayos-open", "arvind-open", "factory-assembly", "umbrella-street"],
 "wholesale": ["factory-stock", "rain-walk", "factory-assembly", "umbrella-street", "rain", "factory-packing"],
 "mix":       ["rainbow-beach", "terrace", "canopy-tents", "rain", "fedbank-open", "lawn"],
}

def page_set(rel):
    if rel.startswith(("elections/", "parties/")) or rel in ("political-party-umbrellas.html", "industries/election-campaigns.html"):
        return "election"
    if rel.startswith("locations/") or rel in ("2-day-delivery.html", "areas-we-serve.html"):
        return "delivery"
    return {
        "products.html": "products",
        "about.html": "about",
        "faq.html": "faq",
        "contact.html": "contact",
        "promotional-umbrellas.html": "promo",
        "corporate-gift-umbrellas.html": "gift",
        "promotional-garden-umbrellas.html": "garden",
        "canopy-tent-printing.html": "canopy",
        "gazebo-tents.html": "canopy",
        "gazebo-tent-colours.html": "canopy",
        "big-umbrella-for-stall.html": "stall",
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
        "umbrella-manufacturers-mumbai.html": "wholesale",
    }.get(rel)

def gallery(rel, keys):
    up = "../" * rel.count("/")
    # start each page on a different photo so neighbouring pages don't look the same
    k = zlib.crc32(rel.encode()) % len(keys)
    keys = keys[k:] + keys[:k]
    rows = []
    for i, key in enumerate(keys):
        load = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        cls = "gslide on" if i == 0 else "gslide"
        rows.append(f'      <picture class="{cls}"><source type="image/avif" srcset="{up}assets/header/{key}.avif">'
                    f'<img src="{up}assets/header/{key}.jpg" alt="{A[key]}" width="960" height="640" {load}></picture>')
    return '    <div class="hero-gallery wide" aria-label="Photo slideshow">\n' + "\n".join(rows) + "\n    </div>\n"

HERO = re.compile(r'<section class="hero small lp-hero">\n  <div class="wrap">\n(.*?)\n  </div>\n</section>', re.S)

GAL = re.compile(r'    <div class="hero-gallery[^"]*" aria-label="Photo slideshow">\n.*?\n    </div>\n', re.S)

def run():
    done = 0
    for f in sorted(ROOT.rglob("*.html")):
        rel = f.relative_to(ROOT).as_posix()
        name = page_set(rel)
        if not name:
            continue
        html = f.read_text(encoding="utf-8")
        g = gallery(rel, SETS[name])
        if "has-gallery" in html:
            new, n = GAL.subn(lambda m: g, html, count=1)
            if not n:
                print("no slideshow found:", rel); continue
        else:
            m = HERO.search(html)
            if not m:
                print("no header found:", rel); continue
            new = (html[:m.start()] + '<section class="hero small lp-hero has-gallery">\n  <div class="wrap hero-split">\n    <div class="hero-text">\n'
                   + m.group(1) + "\n    </div>\n" + g + "  </div>\n</section>" + html[m.end():])
        if new != html:
            f.write_text(new, encoding="utf-8"); done += 1
    print("page header slideshows written:", done)

if __name__ == "__main__":
    run()
