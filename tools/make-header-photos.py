"""Build the plain real-life photos used in the page-header slideshows (assets/header/, 960x640).

One-off: the stock photos come from the project's cover-photo-options folder
(Adobe Stock free collection + one Pexels photo, already used for the home cover).
Square photos on a white background (printed canopies, plain products) are placed
on white so they fill the 3:2 frame without cropping.
"""
import io
from PIL import Image, ImageFilter
STOCK = "/mnt/project-files/product-pages/cover-photo-options/full/"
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
    for k, p in SRC.items(): save(cover(Image.open(p).convert("RGB")), k)
    for k, p in PAD.items(): save(pad(Image.open(p).convert("RGB")), k)
    print("done", len(SRC) + len(PAD))
