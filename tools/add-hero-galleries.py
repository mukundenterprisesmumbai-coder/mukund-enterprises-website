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
 # owner's Mukund-100 photos (26 Dec 2026): illustrations, so describe the scene, never "our order" / "our shop"
 "stall-tea": "Blue and white stall umbrella with a printed logo over a tea cart",
 "stall-flower-cart": "Yellow stall umbrella over a flower cart on a street",
 "stall-craft": "Yellow and charcoal stall umbrella over a basket stall",
 "stall-ice-cream": "Red and ivory umbrella over an ice cream cart on the beach",
 "stall-books": "Burgundy umbrella shading a bookstall",
 "stall-ceramics": "Terracotta market umbrella over a pottery stall",
 "gazebo-white-navy": "White and navy printed gazebo tent on a lawn",
 "gazebo-blue-walls": "Blue gazebo tent with white side walls and a table",
 "gazebo-red-water": "Red gazebo with a printed table cover at a water station",
 "gazebo-white-resort": "Large white gazebo over lounge seating at sunset",
 "gazebo-poolside": "Cream gazebos with curtains by a pool at night",
 "gazebo-red-walls": "Red gazebo with side walls and a printed front panel",
 "canopy-umbrella-display": "Blue printed canopy tent with an umbrella display and a printed table cover",
 "canopy-green-walls": "Green canopy tent with a printed back wall at a market",
 "canopy-festival": "Yellow printed canopy tents at a festival ground",
 "canopy-navy-table": "Navy and white printed canopy with a matching table cover",
 "canopy-yellow-market": "Yellow printed canopy with a scalloped edge over a pottery market",
 "canopy-frame-closeup": "Close-up of a printed canopy and its folding frame",
 "garden-multicolour": "Multicolour promotional garden umbrella with a cross stand",
 "garden-blue-cafe": "Blue garden umbrella with a printed logo over a cafe table",
 "garden-cream-stand": "Cream garden umbrella on a cross stand",
 "garden-sage-courtyard": "Sage green garden umbrellas in a hotel courtyard",
 "garden-ochre-cafe": "Ochre garden umbrella over a cafe table and cane chairs",
 "garden-rooftop-night": "Cream garden umbrella on a rooftop terrace at night",
 "promo-red-white": "Red and white promotional umbrella with a printed logo",
 "promo-navy-ivory": "Two navy and ivory promotional umbrellas with a printed logo",
 "promo-printing": "Umbrella fabric with a logo on a screen-printing bench",
 "promo-yellow-seafront": "Yellow logo umbrella on a rainy Mumbai seafront",
 "promo-teal-display": "Teal and white promotional umbrellas on a wall display",
 "promo-golf-green": "Green and white golf umbrella with a printed logo",
}

SETS = {
 "products":  ["rainbow-beach", "garden-plain", "terrace", "canopy-festival", "fedbank-open", "rain", "stall-tea", "lawn"],
 "about":     ["factory-assembly", "factory-stitching", "fedbank-open", "factory-aisle", "factory-packing", "gmmco-open", "factory-stock"],
 "faq":       ["umbrella-sky", "gazebo-plain", "beach", "gmmco-open", "rain-walk", "sea-terrace"],
 "contact":   ["factory-stock", "terrace", "stall-tea", "rayos-open", "rain", "factory-assembly"],
 # promo / garden / canopy / gazebo / stall: owner's Mukund-100 photos (26 Dec 2026); the client designs stay in each page's Recent orders gallery
 "promo":     ["promo-red-white", "promo-navy-ivory", "promo-printing", "promo-yellow-seafront", "promo-teal-display", "promo-golf-green"],
 "gift":      ["gmmco-open", "rain-walk", "fedbank-open", "umbrella-street", "arvind-open", "factory-packing"],
 "garden":    ["garden-multicolour", "garden-blue-cafe", "garden-cream-stand", "garden-sage-courtyard", "garden-ochre-cafe", "garden-rooftop-night"],
 "canopy":    ["canopy-umbrella-display", "canopy-green-walls", "canopy-festival", "canopy-navy-table", "canopy-yellow-market", "canopy-frame-closeup"],
 "gazebo":    ["gazebo-white-navy", "gazebo-blue-walls", "gazebo-red-water", "gazebo-white-resort", "gazebo-poolside", "gazebo-red-walls"],
 "stall":     ["stall-tea", "stall-flower-cart", "stall-craft", "stall-ice-cream", "stall-books", "stall-ceramics"],
 "election":  ["canopy-festival", "fedbank-open", "stall-tea", "canopy-plain", "rayos-open", "umbrella-street"],
 "delivery":  ["canopy-festival", "factory-assembly", "canopy-plain", "fedbank-open", "factory-stock", "stall-tea"],
 "banks":     ["fedbank-open", "gmmco-open", "rain", "rain-walk", "arvind-open", "umbrella-street"],
 "hotels":    ["terrace", "sea-terrace", "lawn", "beach", "sunset", "garden-plain"],
 "fmcg":      ["stall-tea", "rayos-open", "canopy-festival", "canopy-plain", "yellow-beach", "umbrella-street"],
 "realty":    ["lawn", "terrace", "gazebo-plain", "fedbank-open", "sea-terrace", "canopy-festival"],
 "agri":      ["stall-tea", "arvind-open", "canopy-festival", "canopy-plain", "factory-assembly", "umbrella-sky"],
 "events":    ["canopy-festival", "canopy-plain", "gazebo-plain", "lawn", "aerial-beach", "terrace"],
 "bulk":      ["factory-assembly", "factory-stock", "factory-stitching", "fedbank-open", "gmmco-open", "factory-packing"],
 "monsoon":   ["rain", "rain-walk", "umbrella-street", "umbrella-sky", "factory-stitching", "factory-stock"],
 "branding":  ["fedbank-open", "gmmco-open", "rayos-open", "arvind-open", "factory-assembly", "umbrella-street"],
 "wholesale": ["factory-stock", "rain-walk", "factory-assembly", "umbrella-street", "rain", "factory-packing"],
 "mix":       ["rainbow-beach", "terrace", "canopy-festival", "rain", "fedbank-open", "lawn"],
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
        "gazebo-tents.html": "gazebo",
        "gazebo-tent-colours.html": "gazebo",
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

# the photo a page starts on (it loads first); other pages start on a different photo
# of their set so neighbouring pages don't look the same
FIRST = {
    "big-umbrella-for-stall.html": "stall-tea",
    "gazebo-tents.html": "gazebo-white-navy",
    "gazebo-tent-colours.html": "gazebo-blue-walls",
    "canopy-tent-printing.html": "canopy-umbrella-display",
    "promotional-garden-umbrellas.html": "garden-multicolour",
    "promotional-umbrellas.html": "promo-red-white",
    "guides/canopy-tent-vs-gazebo.html": "canopy-navy-table",
    "guides/garden-umbrella-buying-guide.html": "garden-cream-stand",
}

def gallery(rel, keys):
    up = "../" * rel.count("/")
    k = keys.index(FIRST[rel]) if rel in FIRST else zlib.crc32(rel.encode()) % len(keys)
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
