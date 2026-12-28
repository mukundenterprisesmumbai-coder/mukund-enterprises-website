# Mukund Enterprises website

Static website (plain HTML/CSS/JS, no build step) for Mukund Enterprises — promotional umbrella, canopy tent and gazebo manufacturer & wholesaler, Kalbadevi (Mumbai) and Dombivli West.

Owner is non-technical: explain changes in plain language and show a preview after every change.

## Files
- `index.html`, `products.html`, `about.html`, `contact.html` — the four pages
- `style.css` — all styling; `script.js` — phone number, WhatsApp links, menu, product filter, contact-form prefill
- `products/*.html` — one SEO page per product; `faq.html` — FAQ
- Keyword landing pages: `promotional-umbrellas.html`, `promotional-garden-umbrellas.html`, `canopy-tent-printing.html`, `gazebo-tents.html`, `corporate-gift-umbrellas.html`; buyer pages in `industries/`; city pages in `locations/`; hub `areas-we-serve.html`. Linked from every footer ("For businesses") and listed in `sitemap.xml`.
- Analytics: fill `ga4` / `clarity` IDs in `SITE` at the top of `script.js` (blank = off). Events: whatsapp_click, price_request, call_click, quote_click, generate_lead.
- Deploys cost Netlify credits: batch changes and deploy only on the owner's go-ahead.
- `assets/umbrella.svg`, `assets/tent.svg` — fallback icons shown when a product photo is missing
- `assets/products/` — product photos

## Product photos
- Each product card in `products.html` loads `assets/products/<name>.jpg`; the expected names are listed in `assets/products/README-file-names.txt`.
- Names must match exactly: lowercase, hyphens, `.jpg`.
- Before adding a photo, check its real format (owner's photos are sometimes PNGs renamed to .jpg). Convert to a real JPEG, max 800×800, quality ~82, progressive — target under ~150 KB.
- After adding or replacing any photo in `assets/products`, `assets/branding`, `assets/factory` or `assets/hero`, run `python3 tools/make-avif.py` (needs Pillow with AVIF). It makes the smaller AVIF copies at the same pixel size. Pages show them through `<picture><source type="image/avif" ...>` around the `<img>`, with the JPG as fallback; new `<img>` tags for these photos should get the same wrapper.
- Browser caching is set in `_headers`: photos are cached for 30 days, so give a replaced photo a new file name.
- Client designs (23 Dec 2026): Fedbank, Gmmco CAT, Arvind Maurizio and rayOs are shown as open-umbrella mockups (`assets/branding/*-promotional-umbrella-open.jpg`, header keys `*-open`), not the flat panel layouts (those are in git history). The Promotional and Corporate gift product photos reuse the Fedbank and Arvind mockups as `promotional-umbrella-v2.jpg` and `corporate-gift-umbrella-v2.jpg`.
- Header slideshows (26 Dec 2026): the stall, gazebo (+ colours), canopy printing, garden and promotional pages, and the two guides sharing their sets, show the owner's Mukund-100 photos (AI images carrying the Mukund Enterprises logo; keys in `M100_KEYS` in `tools/make-header-photos.py`, sources in `/mnt/project-files/product-pages/mukund-100-header/`). Alt texts describe the scene only, never "our shop/order/factory". `FIRST` in `tools/add-hero-galleries.py` sets the photo a page starts on.

## Speed
- Poppins is self-hosted in `assets/fonts/` (latin + latin-ext, weights 400-700); every page preloads the 4 latin files. Don't add Google Fonts links back.
- On `products.html` only the first card photo loads eagerly (`fetchpriority="high"`); the rest stay `loading="lazy"`.

## Lead pages and extras (31 Oct 2026)
- `bulk-government-orders.html` and `monsoon-umbrella-booking.html`: lead pages linked from every footer ("For businesses") and the sitemap. Built by a one-off script; edit the HTML directly.
- The floating WhatsApp button (`a.wa`) is pre-filled by `script.js` with the page's H1 and URL (home page keeps the generic text).
- Catalogue PDF is linked from Home, Products, Promotional umbrellas and the two lead pages; clicks are tracked as `catalogue_download`. Keep it near 3 MB (images recompressed with PyMuPDF `rewrite_images`, quality 62, 144 dpi).
- Home page has a "What our buyers say" block with 4 Google reviews (same texts as the review pop-up).
- Product structured data: each product page uses a single `Offer` with `price` = the "From" price, plus `sku` and `itemCondition` (Google's merchant listings reject `AggregateOffer`). Only `promotional-umbrellas.html` keeps an `AggregateOffer` (low/high of the cards on that page); update it when prices change.
- `tools.js` (loaded on Home, Contact, Bulk orders and Logo preview): product finder quiz (`#finder`), price estimator (`#estimator`), logo-on-umbrella canvas (`logo-preview.html`). It reads product names, photos and "From" prices from `products.html` at runtime, so price changes need no edit here. GA events: finder_complete, logo_preview, product_search, catalogue_download.
- `script.js` adds the floating call button (`a.call-float`, same number as WhatsApp) above the WhatsApp button on every page, and the Products search box.

## Political party pages (5 Nov 2026)
- `political-party-umbrellas.html` (hub) and `parties/*.html` (12 parties) are built by `python3 tools/gen-party-pages.py`. Edit the `PARTIES` list there and re-run; don't edit the HTML by hand.
- Party names and symbols appear in text only. Never add party logos or symbol artwork. Every page carries the "not affiliated with any party" line.
- Linked from `industries/election-campaigns.html`, each `elections/*.html` page ("By party" block), `areas-we-serve.html` and `sitemap.xml`.

## What's new page (8 Dec 2026)
- `whats-new.html` shows the daily Google Business Profile posts, newest first. Built by `python3 tools/gen-whats-new.py` from `tools/whats-new-posts.json` (also updates its `sitemap.xml` date); add a post at the top of the JSON and re-run, don't edit the HTML by hand. A post's `photo` must be a name from `assets/products/README-file-names.txt` (the script stops otherwise).
- Linked from every footer ("Explore" → What's new).

## Flip-through catalogue (23 Dec 2026)
- `catalogue.html` shows the catalogue PDF as a page-turning flipbook (StPageFlip, MIT, self-hosted as `assets/js/page-flip-2.0.7.js`). Built by `python3 tools/gen-catalogue-flipbook.py` (needs PyMuPDF): it renders each PDF page to `assets/catalogue/page-NN.webp` (1600 px) and `-800.webp`. When the PDF changes, update `PAGE_TITLES` there and re-run; give the images new names if pages change (30-day photo cache).
- The "Flip through our catalogue" buttons (Home, Products, Promotional umbrellas, the two lead pages) and the footer "Explore" link open it; the PDF download is on that page. GA event: catalogue_flip.

## Election region pages (26 Dec 2026)
- `elections/<region>.html` (17 region pages: 5 UP, 3 Punjab, 2 Uttarakhand, 3 Himachal, 4 Gujarat) plus `elections/goa.html` and `elections/manipur.html` are built by `python3 tools/gen-election-regions.py`. Edit `STATES` / `NEW_STATES` there and re-run; don't edit those pages by hand.
- The script also rewrites, inside the six older state pages, the block between `<!-- regions:start -->` and `<!-- regions:end -->`, the district list in their Service schema and their "Other elections" links, and adds the pages to `sitemap.xml`. It runs `tools/add-hero-galleries.py` at the end.
- Every district of each state is listed once, grouped by official division. Transit times repeat the FAQ (24–48 h dispatch; 4–5 / 5–6 / 6–7 / 7–8 days). Poll months are expected windows; update them when the Election Commission announces dates.
- After changing election lists, also re-run `tools/gen-party-pages.py` (its `ELECTIONS` dict includes Goa and Manipur).
## Festival & event gazebo pages (27 Dec 2026)
- `festival-event-gazebos.html` (hub) and `events/*.html` (Ganeshotsav mandals, Navratri/garba/Durga Puja, weddings, caterers, melas/marathons/public events) are built by `python3 tools/gen-event-pages.py`. Edit `PAGES`, `PRICE_ROWS` and `FESTIVAL_DATES` there and re-run; don't edit the HTML by hand. Prices, minimums and lead times repeat `gazebo-tents.html` / `faq.html`, so update both when they change. Festival dates (Ganesh Chaturthi 4 Sep 2027, Navratri from 30 Sep 2027) were checked on 26 Dec 2026; refresh them each year.
- Linked from every footer ("For businesses" → Festival & event gazebos), `gazebo-tents.html`, `gazebo-tent-colours.html`, `industries/event-exhibition-agencies.html`, `areas-we-serve.html`, the Mumbai and Kalyan-Dombivli hubs (strings in `tools/gen-mumbai-hubs.py`) and `sitemap.xml`.

## Sitemap dates (28 Dec 2026)
- `python3 tools/update-sitemap-lastmod.py` sets every `<lastmod>` in `sitemap.xml` to the date its page was last committed. Run it (and commit) after page changes, right before a deploy, so Google sees which pages changed.
- Links between pages use clean addresses (`about`, `../products`, `/` for home), never `.html`, so Google keeps one copy of each page. The generator scripts still write `.html` links: after running any `tools/gen-*.py`, run `python3 tools/clean-links.py`, then `tools/update-sitemap-lastmod.py` once the changes are committed.
