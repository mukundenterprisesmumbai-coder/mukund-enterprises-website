"""Build the plain real-life photos used in the page-header slideshows (assets/header/, 960x640).

One-off: the stock photos come from the project's cover-photo-options folder
(Adobe Stock free collection + one Pexels photo, already used for the home cover).
Square photos on a white background (printed canopies, plain products) are placed
on white so they fill the 3:2 frame without cropping.
The stall-*, gazebo-*, canopy-*, garden-* and promo-* photos named in M100_KEYS are the
owner's Mukund-100 photos (26 Dec 2026, AI images with the Mukund Enterprises logo),
made from the high-res copies in M100. A few have a thin strip from another picture
along one edge; TRIM cuts it off before the crop.
To add one photo without re-saving all the others:
  python3 -c "import runpy; m=runpy.run_path('tools/make-header-photos.py', run_name='lib'); m['save'](m['cover'](m['load']('KEY')), 'KEY')"
"""
import io
from PIL import Image, ImageFilter
STOCK = "/mnt/project-files/product-pages/cover-photo-options/full/"
M100 = "/mnt/project-files/product-pages/mukund-100-header/"
SRC = {
 "terrace": "assets/hero/terrace-v2.jpg",
 "rain": "assets/hero/rain-umbrella-v2.jpg",
 "beach": "assets/hero/beach-parasols-v2.jpg",
 "striped": "assets/hero/striped-umbrellas-v2.jpg",
 "rainbow-beach": STOCK + "adobestock-105406113.jpg",
 "aerial-beach": STOCK + "adobestock-191012278.jpg",
 "hawker": STOCK + "adobestock-272356829.jpg",
 "canopy-tents": STOCK + "adobestock-469102495.jpg",
 "yellow-beach": STOCK + "adobestock-525187919.jpg",
 "rain-walk": STOCK + "adobestock-788802940.jpg",
 "umbrella-street": STOCK + "option-a-adobestock-456167720.jpg",
 "umbrella-sky": STOCK + "option-b-adobestock-87891563.jpg",
 "lawn": STOCK + "pexels-18243117.jpg",
 "sunset": STOCK + "slide-2-adobestock-150862452.jpg",
 "sea-terrace": STOCK + "slide-3-adobestock-206819105.jpg",
 "factory-assembly": "assets/factory/assembly-line-colourful-umbrellas-v2.jpg",
 "factory-stitching": "assets/factory/production-floor-stitching-v2.jpg",
 "factory-aisle": "assets/factory/factory-aisle-team-at-work.jpg",
 "factory-packing": "assets/factory/finishing-and-packing.jpg",
 "factory-stock": "assets/factory/shadow-umbrella-stock-room-v2.jpg",
}
M100_KEYS = {  # owner's Mukund-100 photos (26 Dec 2026), used on the stall, gazebo, canopy printing, garden and promotional pages
 "stall-tea": "041-blue-and-white-parasol-above-a-tea-stall.jpg",
 "stall-flower-cart": "040-yellow-umbrella-over-a-flower-cart.jpg",
 "stall-craft": "048-charcoal-and-yellow-shade-at-a-craft-stall.jpg",
 "stall-ice-cream": "042-red-and-ivory-parasol-over-an-ice-cream.jpg",
 "stall-books": "039-burgundy-garden-umbrella-over-a-bookstall.jpg",
 "stall-ceramics": "007-terracotta-parasol-above-handmade-ceramics.jpg",
 "gazebo-white-navy": "053-white-and-navy-gazebo-on-a-lawn.jpg",
 "gazebo-blue-walls": "067-blue-gazebo-with-white-walls.jpg",
 "gazebo-red-water": "058-red-gazebo-at-a-water-station.jpg",
 "gazebo-white-resort": "057-rectangular-white-gazebo-at-a-resort.jpg",
 "gazebo-poolside": "069-illuminated-poolside-gazebos-at-dusk.jpg",
 "gazebo-red-walls": "065-crimson-gazebo-with-side-curtains.jpg",
 "canopy-umbrella-display": "100-gazebo-and-umbrella-display.jpg",
 "canopy-green-walls": "054-green-tent-with-sidewalls-at-a-market.jpg",
 "canopy-festival": "055-gold-and-white-gazebos-at-a-festival-site.jpg",
 "canopy-navy-table": "004-blue-and-white-gazebo-on-a-lawn.jpg",
 "canopy-yellow-market": "068-yellow-canopy-over-a-market-table.jpg",
 "canopy-frame-closeup": "059-folding-gazebo-frame-and-corner-joint.jpg",
 "garden-multicolour": "047-multicolour-garden-umbrella-with-stand.jpg",
 "garden-blue-cafe": "034-royal-blue-garden-shade-over-a-caf-table.jpg",
 "garden-cream-stand": "033-cream-garden-umbrella-with-a-cross-base.jpg",
 "garden-sage-courtyard": "043-sage-parasol-in-a-pink-courtyard.jpg",
 "garden-ochre-cafe": "052-ochre-parasol-and-cane-chairs.jpg",
 "garden-rooftop-night": "044-cream-shade-on-a-city-rooftop.jpg",
 "promo-red-white": "009-red-and-white-umbrella-on-a-wet-garden.jpg",
 "promo-navy-ivory": "075-coordinated-navy-and-ivory-promotional-umbrellas.jpg",
 "promo-printing": "079-umbrella-fabric-on-a-printing-bench.jpg",
 "promo-yellow-seafront": "001-yellow-rain-umbrella-on-a-seafront-bench.jpg",
 "promo-teal-display": "094-teal-promotional-umbrellas-on-display.jpg",
 "promo-golf-green": "029-green-and-white-golf-umbrella-beside-clubs.jpg",
}
SRC.update({k: M100 + f for k, f in M100_KEYS.items()})
TRIM = {  # pixels to cut off (left, top, right, bottom): a strip from another picture along that edge
 "stall-ceramics": (0, 0, 0, 16),
 "promo-navy-ivory": (0, 16, 0, 0),
 "gazebo-red-walls": (0, 24, 0, 0),
}
PAD = {
 # client designs shown on an open umbrella (owner's mockups, 23 Dec 2026; replaced the flat panel layouts)
 "fedbank-open": "assets/branding/fedbank-promotional-umbrella-open.jpg",
 "gmmco-open": "assets/branding/gmmco-cat-promotional-umbrella-open.jpg",
 "rayos-open": "assets/branding/rayos-promotional-umbrella-open.jpg",
 "arvind-open": "assets/branding/arvind-maurizio-promotional-umbrella-open.jpg",
 "garden-plain": "assets/google/garden-umbrella.jpg",
 "gazebo-plain": "assets/google/gazebo-tent.jpg",
 "canopy-plain": "assets/google/promotional-canopy-tent.jpg",
}
W, H = 960, 640

def load(k):
    im = Image.open(SRC[k]).convert("RGB")
    l, t, r, b = TRIM.get(k, (0, 0, 0, 0))
    return im.crop((l, t, im.width - r, im.height - b))

def cover(im):
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((l, t, l + W, t + H))

def pad(im):
    bg = Image.new("RGB", (W, H), (255, 255, 255))
    fg = im.copy(); fg.thumbnail((W - 60, H - 40), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg

def save(im, name):
    im.save(f"assets/header/{name}.jpg", "JPEG", quality=80, progressive=True, optimize=True)
    im.save(f"assets/header/{name}.avif", "AVIF", quality=62, speed=4)

if __name__ == "__main__":
    for k in SRC: save(cover(load(k)), k)
    for k, p in PAD.items(): save(pad(Image.open(p).convert("RGB")), k)
    print("done", len(SRC) + len(PAD))
