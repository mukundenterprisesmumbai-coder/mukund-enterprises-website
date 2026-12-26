"""Build the festival & event gazebo pages.

  festival-event-gazebos.html          hub (root)
  events/<slug>.html                   one page per occasion

Run from the repo root:  python3 tools/gen-event-pages.py
Edit the PAGES list (and PRICE_ROWS / FESTIVAL_DATES) here and re-run; don't edit
the HTML by hand. Header, head assets and footer are copied from
industries/event-exhibition-agencies.html, so footer changes there flow in.
Facts used (prices, minimums, lead times, delivery charges) are the same as
gazebo-tents.html and faq.html: update them in both places.
"""
import html, json, os, re

ROOT = "."
SITE = "https://shadowumbrellas.in"
TPL = open(os.path.join(ROOT, "industries/event-exhibition-agencies.html"), encoding="utf-8").read()
HEAD_ASSETS = TPL[TPL.index('<link rel="icon"'):TPL.index('<script type="application/ld+json">')]
HEADER = TPL[TPL.index("<header>"):TPL.index("</header>") + len("</header>")]
FOOTER = TPL[TPL.index("<footer>"):]
WA_PHONE = "+91 91378 78456"

# ---------------------------------------------------------------- shared facts
PRICE_ROWS = [  # (label, link from root, best for at events, price incl. GST)
    ("10x10 ft pop-up canopy (folding gazebo)", "products/pop-up-canopy-10x10.html", "Counters and stalls that move or get set up daily", "₹4,950"),
    ("10x10 ft gazebo tent", "products/gazebo-tent.html", "Prasad, ticket, food and sponsor counters", "₹5,220"),
    ("6x6 ft gazebo tent", "products/gazebo-tent.html", "Shoe stand, help desk, small counters", "₹5,400"),
    ("Canopy tent with side walls", "products/canopy-tent-with-side-walls.html", "Rain cover, store room, first aid", "₹9,810"),
    ("10x20 ft gazebo tent", "products/gazebo-tent.html", "Queue shelter, seating, buffet line", "₹14,400"),
    ("Promotional table (plain / printed)", "products/promotional-advertising-table.html", "Counter in front of any gazebo", "₹2,961 / ₹3,240"),
]

FESTIVAL_DATES = [  # checked 26 Dec 2026 (Drik Panchang, Prokerala); confirm locally
    ("Ganeshotsav", "Ganesh Chaturthi on Saturday 4 September 2027, 10 days of celebrations", "events/ganeshotsav-mandal-gazebos.html"),
    ("Navratri &amp; garba", "Sharad Navratri from Thursday 30 September 2027", "events/navratri-garba-durga-puja-canopies.html"),
    ("Durga Puja", "Early October 2027, at the end of Navratri", "events/navratri-garba-durga-puja-canopies.html"),
    ("Weddings", "Winter and summer wedding seasons; dates follow the muhurat", "events/wedding-gazebo-tents.html"),
    ("Melas, marathons &amp; society events", "All year, busiest from Diwali to March", "events/mela-marathon-public-event-canopies.html"),
]

HEADER_ALT = {
    "canopy-festival": "Yellow printed canopy tents at a festival ground",
    "canopy-yellow-market": "Yellow printed canopy with a scalloped edge over a pottery market",
    "canopy-green-walls": "Green canopy tent with a printed back wall at a market",
    "canopy-navy-table": "Navy and white printed canopy with a matching table cover",
    "canopy-umbrella-display": "Blue printed canopy tent with an umbrella display and a printed table cover",
    "canopy-frame-closeup": "Close-up of a printed canopy and its folding frame",
    "gazebo-plain": "Printed gazebo tent",
    "canopy-plain": "Printed promotional canopy tent",
    "gazebo-blue-walls": "Blue gazebo tent with white side walls and a table",
    "gazebo-red-walls": "Red gazebo with side walls and a printed front panel",
    "gazebo-red-water": "Red gazebo with a printed table cover at a water station",
    "gazebo-white-navy": "White and navy printed gazebo tent on a lawn",
    "gazebo-white-resort": "Large white gazebo over lounge seating at sunset",
    "gazebo-poolside": "Cream gazebos with curtains by a pool at night",
    "lawn": "Garden umbrellas on a hotel lawn",
    "stall-tea": "Blue and white stall umbrella with a printed logo over a tea cart",
    "stall-ice-cream": "Red and ivory umbrella over an ice cream cart on the beach",
}

MUMBAI_AREAS = [("mumbai", "Mumbai"), ("thane", "Thane"), ("navi-mumbai", "Navi Mumbai"),
                ("kalyan-dombivli", "Kalyan &amp; Dombivli"), ("bhiwandi", "Bhiwandi"),
                ("vasai-virar-palghar", "Vasai-Virar &amp; Palghar"), ("panvel", "Panvel &amp; Raigad"),
                ("pune", "Pune"), ("nashik", "Nashik"), ("lonavala-alibaug", "Lonavala &amp; Alibaug"),
                ("surat-vapi", "Surat, Vapi &amp; South Gujarat"), ("goa", "Goa")]

COMMON_FAQ = [
    ("What is the minimum order?",
     "Gazebos and canopy tents can be ordered from 1 piece, and promotional tables from 144 pieces plain or 300 with your logo. The single-piece price is different from the wholesale price for several pieces."),
    ("How quickly can you deliver printed gazebos?",
     "Within 2 days of mock-up approval and advance payment in Mumbai, Thane, Navi Mumbai, Kalyan-Dombivli, Bhiwandi, Vasai-Virar, Panvel, Pune, Nashik, Lonavala, Alibaug and South Gujarat, for standard sizes and regular quantities. Ready stock is dispatched in 24–48 hours. For large bulk orders we confirm the date in the quote."),
    ("What are the payment terms?",
     "For printed orders: 50% advance with the order and the balance before dispatch, by UPI, NEFT, RTGS, cheque or cash. Every order comes with a GST invoice (GSTIN 27AGCPJ9001C1ZX)."),
    ("What does delivery cost?",
     "₹500 per parcel within Maharashtra and ₹1,000 per parcel to other states; for bulk orders it is negotiable. You can also collect from our Dombivli West shop or Bhiwandi factory outlet by appointment."),
]

# ---------------------------------------------------------------- pages
# uses: (job, size we suggest, tip)
PAGES = [
 dict(
  slug="ganeshotsav-mandal-gazebos", name="Ganeshotsav Mandals", short="Ganeshotsav mandals",
  title="Gazebos &amp; Canopies for Ganpati Mandals – Ganeshotsav 2027, Mumbai",
  desc="Printed gazebos and canopy tents for Ganeshotsav mandals: prasad, donation and shoe counters, darshan queue shelter and sponsor stalls. From 1 piece, made in Bhiwandi.",
  eyebrow="Ganeshotsav 2027 · Ganesh Chaturthi Saturday 4 September",
  h1="Gazebos &amp; Canopies for <em>Ganpati Mandals</em>",
  lead="Covered counters, queue shelter and sponsor stalls for your mandal's ten days, printed with the mandal's name and your sponsors' logos. Made in our own Bhiwandi factory and delivered across Mumbai, Thane and Navi Mumbai.",
  gallery=["canopy-festival", "gazebo-red-walls", "gazebo-blue-walls", "canopy-navy-table", "gazebo-plain", "canopy-frame-closeup"],
  intro_h="Ten days of crowds, rain and sponsors",
  intro=["A mandal needs more covered space than the pandal itself: a place for shoes and bags, a prasad and donation counter, a desk for volunteers, shelter for the darshan line and a few spots for sponsors. Folding gazebos give you all of these in minutes, and they fold away for next year.",
         "Ganeshotsav often falls at the tail end of the monsoon in Mumbai, so plan for rain: side walls on the counters that hold cash, prasad or electricals, and a firm way to hold every leg down."],
  uses=[("Shoe stand and bag counter", "6x6 ft or 10x10 ft", "Side walls on two sides keep footwear and bags dry"),
        ("Prasad and donation counter", "10x10 ft + promotional table", "Printed backdrop with the mandal's name and receipt details"),
        ("Darshan queue shelter", "10x20 ft gazebos in a row", "Plain white keeps the line bright and a little cooler"),
        ("Volunteer, first-aid and lost-and-found desk", "10x10 ft, blue", "Blue reads as help desk from a distance"),
        ("Sponsor stalls", "10x10 ft printed pop-up canopy", "Sponsor's logo on the canopy and table cover"),
        ("Aagman and visarjan route water point", "10x10 ft pop-up canopy", "Folds down quickly when the procession moves on")],
  brand_h="Print the mandal's name and your sponsors",
  brand=["Most mandals print their name and year on the front edge of each gazebo so every counter looks like one set. If local shops and businesses sponsor your mandal, their names can go on the canopy edges, side walls, backdrop or table cover. We send a PDF mock-up for the committee to approve before anything is printed.",
         "Screen printing suits logos with up to 3 colours; digital printing reproduces any number of colours, including photos of Bappa for a backdrop. Share your artwork as CDR or PDF."],
  plan=[("Count your counters", "List every job that needs a roof: shoes, prasad, donations, volunteers, first aid, sponsors, queue. That gives you the number and sizes."),
        ("Collect sponsor artwork early", "Logos in CDR or PDF from each sponsor, so the mock-up can be approved in one round."),
        ("Book well before the festival", "Share your list with us as soon as the committee decides. Ganesh Chaturthi is on Saturday 4 September 2027; the earlier we get the order, the easier it is to confirm your date."),
        ("Approve the mock-up and pay the advance", "Printing starts only after approval. Standard sizes in regular quantities reach the Mumbai region within 2 days of approval."),
        ("Set up, then store for next year", "Dry the canopy fully before folding it away after visarjan, so the same set serves next Ganeshotsav and Navratri.")],
  tips_h="Rain and crowd tips",
  tips=["Tie or weigh down every leg. A gazebo catches wind like a sail, more so when crowds lean on it.",
        "Close the side facing the weather and keep the front open as a counter.",
        "Keep electrical boards, sound equipment and cash off the floor and under a walled gazebo.",
        "Keep diyas, agarbatti stands and any open flame outside the canopy, with good clearance."],
  faq=[("Can you print our mandal's name and sponsor logos on the gazebos?", "Yes. We print by screen or digital printing on the canopy, side walls, backdrop or table cover, and send a PDF mock-up for approval first."),
       ("When is Ganeshotsav in 2027?", "Ganesh Chaturthi falls on Saturday 4 September 2027, with the celebrations running for ten days to Anant Chaturdashi. Share your requirement with us well before that."),
       ("Can we use the same gazebos for Navratri?", "Yes. Plain gazebos, or gazebos printed only with the mandal's name, can be used again for Navratri and next year's Ganeshotsav.")],
  wa="Hi, we are a Ganpati mandal and need gazebos / canopies for Ganeshotsav 2027. Sizes: __, quantity: __, area: __.",
 ),
 dict(
  slug="navratri-garba-durga-puja-canopies", name="Navratri, Garba &amp; Durga Puja", short="Navratri, garba and Durga Puja",
  title="Canopy Tents &amp; Gazebos for Navratri Garba and Durga Puja 2027",
  desc="Printed gazebos and canopy tents for garba and dandiya nights and Durga Puja pandals: pass counters, food courts, sponsor stalls and bhog counters. From 1 piece.",
  eyebrow="Navratri 2027 · from Thursday 30 September",
  h1="Canopies for <em>Navratri, Garba &amp; Durga Puja</em>",
  lead="Pass counters, food courts and sponsor stalls for nine nights of garba and dandiya, and bhog and help counters for Durga Puja pandals. Bright printed canopies, made in our own factory and delivered across Mumbai and India.",
  gallery=["canopy-yellow-market", "gazebo-red-walls", "canopy-festival", "canopy-umbrella-display", "gazebo-white-navy", "canopy-green-walls"],
  intro_h="Nine nights, thousands of visitors",
  intro=["A garba ground runs like a small fair: an entry gate with pass and ticket counters, a security check, a food court, stalls for chaniya choli, dandiya sticks and jewellery, a first-aid post and a row of sponsor stalls. Matching gazebos make the whole ground look organised and easy to find your way around.",
         "Many organisers buy one uniform set of gazebos and let vendor stalls out to food and shopping sellers for the nine nights, then use the same set again for Diwali melas and New Year events."],
  uses=[("Pass and ticket counter", "10x10 ft + promotional table", "Printed backdrop with timings and rates"),
        ("Security and bag check", "10x10 ft with side walls", "Walls give the check some privacy"),
        ("Food court stalls", "10x10 ft gazebos in a row", "One colour across the food court looks planned"),
        ("Shopping stalls (chaniya choli, dandiya, jewellery)", "6x6 ft or 10x10 ft", "Back wall for hanging stock"),
        ("Sponsor stalls and brand activations", "10x10 ft printed pop-up canopy", "Sponsor's logo on canopy and table cover"),
        ("Durga Puja bhog and help counter", "10x20 ft for bhog, 10x10 ft for help desk", "White or red, printed with the pandal's name")],
  brand_h="Colour and branding for festival nights",
  brand=["Red and white are our regular colours, and any other shade, such as your event's saffron, yellow or pink, is digitally printed to your colour code. Print the event's name and the title sponsor's logo on the front edge of every gazebo so photos and videos from the ground carry it.",
         "Sponsor stalls can carry the sponsor's own design on the canopy, back wall and table cover. We send a PDF mock-up of each design before printing."],
  plan=[("Draw the ground layout", "Mark the gate, security, food court, shopping row, first aid and sponsor area. Count the gazebos for each."),
        ("Confirm sponsors and their artwork", "Each sponsor's logo in CDR or PDF, and which stalls they take."),
        ("Book before the season", "Navratri 2027 starts on Thursday 30 September and Durga Puja follows in early October. Share your count early so we can confirm the date in the quote."),
        ("Approve mock-ups and pay the advance", "Printing starts after approval. Standard sizes in regular quantities reach the Mumbai region within 2 days."),
        ("Reuse the set", "The same gazebos serve Diwali melas, New Year events and next year's Navratri.")],
  tips_h="Ground tips",
  tips=["Tie or weigh down every leg, especially on open grounds where evening wind picks up.",
        "Keep food stalls with stoves or tandoors under a separate canopy, with open flames outside and well away from the fabric.",
        "Leave clear walkways between rows for crowds and emergency access.",
        "Keep sound and lighting electricals off the ground and under cover."],
  faq=[("When is Navratri in 2027?", "Sharad Navratri starts on Thursday 30 September 2027 and Durga Puja follows in early October. Confirm the exact days with your local panchang."),
       ("Can you print in our event's colour?", "Yes. Besides our regular white, blue and red, we digitally print the fabric to your exact colour code."),
       ("Do you supply stalls for vendors at a garba ground?", "We supply the gazebos and tables; many organisers buy a uniform set and let the stalls out to vendors for the nine nights.")],
  wa="Hi, we are organising a Navratri / garba / Durga Puja event and need gazebos / canopies. Sizes: __, quantity: __, city: __.",
 ),
 dict(
  slug="wedding-gazebo-tents", name="Weddings &amp; Functions", short="weddings and functions",
  title="Wedding Gazebo Tents – Mehendi, Haldi &amp; Lawn Functions | Mumbai",
  desc="White and printed gazebo tents for weddings: mehendi and haldi seating, welcome and gift counters, photo booths and buffet counters. Wholesale for decorators and tent houses.",
  eyebrow="Weddings · mehendi · haldi · sangeet · receptions",
  h1="Gazebo Tents for <em>Weddings &amp; Functions</em>",
  lead="White gazebos for mehendi and haldi seating, welcome and gift counters, photo booths and buffet counters at lawn, terrace and society-ground weddings. Plain or printed, from 1 piece, with wholesale rates for decorators and tent houses.",
  gallery=["gazebo-white-resort", "gazebo-poolside", "gazebo-white-navy", "lawn", "gazebo-blue-walls", "gazebo-plain"],
  intro_h="Shade and structure for outdoor functions",
  intro=["Outdoor weddings at lawns, farmhouses, terraces and society grounds need shaded spots for guests and service: a welcome desk, seating for the mehendi artists and guests, the haldi corner, a gift counter and the caterer's live counters. Gazebos set up in minutes, look neat in a row and can be dressed by your decorator.",
         "A white gazebo is the usual choice for weddings: it looks clean in photos, takes flowers and drapes well, and keeps the space under it bright."],
  uses=[("Mehendi seating for artists and guests", "10x20 ft, white", "Two in a row make one long shaded area"),
        ("Haldi corner", "10x10 ft, white", "Easy to decorate with marigold strings and drapes"),
        ("Welcome, registration and gift counter", "10x10 ft + backdrop + table", "Backdrop printed with names or monogram"),
        ("Photo booth", "10x10 ft with printed backdrop", "Backdrop design approved as a PDF mock-up"),
        ("Buffet and live food counters", "10x20 ft for the buffet line", "See our caterer page for counter layouts"),
        ("Valet, driver and staff rest area", "10x10 ft with side walls", "Walls give shade through the afternoon")],
  brand_h="For decorators, wedding planners and tent houses",
  brand=["If you rent out gazebos for weddings, buy your stock directly from the manufacturer at wholesale rates for several pieces, plain or printed with your own company name so every booking advertises your business. We make and frame the gazebos in our own Bhiwandi factory.",
         "For a single family function you can still order from 1 piece. A printed backdrop with the couple's names or monogram is made to size; send the design and we share a PDF mock-up first."],
  plan=[("Walk the venue", "Note where guests sit, where the caterer works and where photos happen. Count the shaded spots you need."),
        ("Choose plain or printed", "Plain white for decorating, or printed backdrops for the welcome desk and photo booth."),
        ("Order ahead of the wedding dates", "Weddings cluster on muhurat dates, so share your dates and quantities early. Decorators can book season stock in one order."),
        ("Approve and pay the advance", "50% advance, balance before dispatch, with a GST invoice."),
        ("Delivery or pick-up", "Delivered across Mumbai, Thane and Navi Mumbai, or collect from Dombivli West or Bhiwandi by appointment.")],
  tips_h="Function-day tips",
  tips=["Weigh down every leg, more so on terraces and open lawns.",
        "Keep the caterer's flames and tandoors outside the gazebos guests sit in.",
        "Ask your decorator to tie drapes and flowers to the frame, not just the fabric.",
        "Set the gazebos up a day early if the venue allows, so the decorator has time."],
  faq=[("Which colour is best for a wedding gazebo?", "White is the usual choice: it looks clean in photos and takes decoration well. We also make blue and red, and print any other colour to your code."),
       ("Do you give wholesale rates to decorators and tent houses?", "Yes. Buy several pieces at wholesale rates, plain or printed with your company name. WhatsApp us the sizes and quantity for the dealer price."),
       ("Can you print a backdrop with the couple's names?", "Yes. Backdrops are made to the gazebo size and printed digitally; we send a PDF mock-up before printing.")],
  wa="Hi, I need gazebo tents for a wedding / function. Sizes: __, quantity: __, date: __, venue area: __.",
 ),
 dict(
  slug="caterer-food-stall-gazebos", name="Caterers &amp; Food Stalls", short="caterers and food stalls",
  title="Gazebos &amp; Canopies for Caterers, Buffets and Food Stalls | Mumbai",
  desc="Gazebo tents for caterers and food stalls: buffet lines, live counters, dessert and drinks counters and prep areas, printed with your name. From 1 piece, made in Bhiwandi.",
  eyebrow="Caterers · live counters · food stalls",
  h1="Gazebos for <em>Caterers &amp; Food Stalls</em>",
  lead="Buffet lines, live counters, dessert and drinks counters and a covered prep area for outdoor catering, printed with your business name so every event advertises you. From 1 piece, with wholesale rates for several.",
  gallery=["gazebo-red-water", "canopy-navy-table", "stall-tea", "canopy-green-walls", "gazebo-blue-walls", "stall-ice-cream"],
  intro_h="Your own counters at every venue",
  intro=["Caterers who own their gazebos turn up at any lawn, society ground or office event with counters that match, instead of relying on whatever the venue has. Printed with your name and phone number, each counter tells guests who did the food.",
         "Food stall owners at melas, garba grounds and weekend markets use the same 10x10 ft gazebo as a ready-made stall roof that sets up in minutes."],
  uses=[("Buffet line", "10x20 ft gazebos in a row", "Long side open to guests, back closed for staff"),
        ("Live counters (dosa, chaat, pasta, tawa)", "10x10 ft each", "Keep open flames outside the canopy"),
        ("Dessert, paan and drinks counter", "6x6 ft or 10x10 ft + promotional table", "Printed table cover with your name"),
        ("Covered prep and dish-wash area", "10x10 ft with side walls", "Keeps the work area out of guests' sight"),
        ("Mela and market food stall", "10x10 ft pop-up canopy", "Sets up and packs down every day"),
        ("Staff and stock area", "6x6 ft with side walls", "Dry place for stock and staff bags")],
  brand_h="Print your catering brand",
  brand=["Print your business name, logo and phone number on the front edge and side walls of each gazebo, and on the table covers. Screen printing suits a logo with up to 3 colours; digital printing matches any colour from your hex code.",
         "Buy a matching set at wholesale rates for several pieces. You deal directly with the manufacturer, with a GST invoice on every order."],
  plan=[("Count your usual counters", "Buffet, live counters, desserts, drinks and the prep area at a typical event."),
        ("Pick sizes and colours", "One colour across all counters looks professional in photos."),
        ("Send your logo", "CDR or PDF. We share a PDF mock-up before printing."),
        ("Approve and pay the advance", "Standard sizes in regular quantities reach the Mumbai region within 2 days of approval."),
        ("Use them all season", "The same set serves weddings, festivals, society events and corporate lunches.")],
  tips_h="Safety tips for food counters",
  tips=["Keep tandoors, open burners and gas cylinders outside the canopy, with good clearance from the fabric and walls.",
        "Tie or weigh down every leg before loading the counters.",
        "Close the side facing the wind to keep dust off the food.",
        "Dry the canopy before folding it after an evening event."],
  faq=[("Can you print our catering company's name on the gazebos?", "Yes, on the canopy, side walls and table covers, with a PDF mock-up for approval before printing."),
       ("Which size is best for a live counter?", "A 10x10 ft gazebo per live counter gives the cook and the guests enough room. A 10x20 ft gazebo suits a buffet line."),
       ("Can I cook under the gazebo?", "Keep open flames, tandoors and gas cylinders outside the canopy with good clearance; use the gazebo to cover serving and prep.")],
  wa="Hi, I am a caterer / food stall owner and need gazebos printed with my name. Sizes: __, quantity: __, city: __.",
 ),
 dict(
  slug="mela-marathon-public-event-canopies", name="Melas, Marathons &amp; Public Events", short="melas, marathons and public events",
  title="Canopy Tents for Melas, Marathons, Fests &amp; Society Events | Mumbai",
  desc="Printed canopy tents and gazebos for event organisers: registration and bib collection, water stations, medical posts, sponsor villages and mela stalls. From 1 piece.",
  eyebrow="Melas · marathons · college fests · society events",
  h1="Canopies for <em>Melas, Marathons &amp; Public Events</em>",
  lead="Registration desks, water stations, medical posts, sponsor villages and rows of stalls for public events, printed with the event and sponsor names. Made in our own Bhiwandi factory and delivered across Mumbai and India.",
  gallery=["gazebo-red-water", "canopy-festival", "canopy-yellow-market", "gazebo-blue-walls", "canopy-umbrella-display", "canopy-plain"],
  intro_h="One supplier for the whole ground",
  intro=["Melas, exhibitions, marathons, cyclothons, college fests and housing society annual days all need the same things: covered desks for registration and information, shade for water and medical points, and stalls for vendors and sponsors. Matching printed gazebos help visitors find each point at a glance.",
         "If you are a branding or BTL agency running activations for a client, see our page for <a href=\"{p}industries/event-exhibition-agencies.html\">event and branding agencies</a>."],
  uses=[("Registration and bib or kit collection", "10x20 ft + promotional tables", "Printed backdrop with the route map or schedule"),
        ("Water and hydration station", "10x10 ft pop-up canopy", "Quick to set up along the route before the start"),
        ("Medical and first-aid post", "10x10 ft with side walls, blue or white", "Walls give patients privacy"),
        ("Information and lost-and-found desk", "6x6 ft", "Tall printed edge so it is seen above the crowd"),
        ("Sponsor village", "10x10 ft printed pop-up canopies", "Each sponsor's design on canopy and table cover"),
        ("Mela and exhibition stalls", "10x10 ft gazebos in rows", "Rent stalls out to vendors for the event")],
  brand_h="Event and sponsor branding",
  brand=["Print the event name and title sponsor on every gazebo so photos from the ground carry the branding, and give each sponsor its own printed stall. Digital printing matches any brand colour from a hex code; screen printing suits logos with up to 3 colours.",
         "We send PDF mock-ups for every design before printing, so the organising team and sponsors can approve them in one go."],
  plan=[("Plan the ground or route", "Mark the start, finish, water points, medical posts and stall rows, and count the gazebos for each."),
        ("Collect sponsor artwork", "CDR or PDF logos and stall allocation for each sponsor."),
        ("Book early", "Share the count and event date early; for large bulk orders we confirm the date in the quote."),
        ("Approve mock-ups and pay the advance", "Standard sizes in regular quantities reach the Mumbai region within 2 days of approval."),
        ("Reuse for the next event", "Plain or event-branded gazebos serve every edition.")],
  tips_h="Ground tips",
  tips=["Tie or weigh down every leg; route points along the sea face and open grounds catch strong wind.",
        "Set up water stations before the route closes to vehicles.",
        "Keep clear walkways and emergency access between stall rows.",
        "Keep cash, electricals and medical supplies under walled gazebos."],
  faq=[("Do you supply canopies for marathon water stations?", "Yes. A 10x10 ft pop-up canopy is quick to set up along a route, and can be printed with the event and sponsor names."),
       ("Can each sponsor have a different design?", "Yes. Each canopy, side wall and table cover can carry its own design; we send a mock-up for every design."),
       ("We are a housing society. Can we order a few gazebos?", "Yes, from 1 piece. Societies use them for annual days, festivals, vaccination or health camps and meetings.")],
  wa="Hi, we are organising an event (mela / marathon / fest / society event) and need canopies / gazebos. Sizes: __, quantity: __, date: __.",
 ),
]

HUB = dict(
  slug="festival-event-gazebos",
  title="Gazebos for Festivals, Weddings &amp; Events – Manufacturer, Mumbai",
  desc="Gazebos and canopy tents for Ganeshotsav, Navratri, Durga Puja, weddings, caterers and public events. Printed or plain, from 1 piece, made in our Bhiwandi factory.",
  eyebrow="Ganeshotsav · Navratri · weddings · caterers · events",
  h1="Gazebos for <em>Festivals, Weddings &amp; Events</em>",
  lead="Folding gazebos and canopy tents for mandals, garba organisers, wedding decorators, caterers and event teams, printed with your name and sponsors or left plain. From 1 piece, made in our own Bhiwandi factory and delivered across India.",
  gallery=["canopy-festival", "gazebo-white-resort", "canopy-yellow-market", "gazebo-red-water", "gazebo-white-navy", "gazebo-red-walls"],
  wa="Hi, I need gazebos / canopies for a festival or event. Occasion: __, sizes: __, quantity: __, date: __.",
)

# ---------------------------------------------------------------- helpers
def gallery(keys, p):
    out = []
    for i, k in enumerate(keys):
        cls = "gslide on" if i == 0 else "gslide"
        load = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        out.append(f'<picture class="{cls}"><source type="image/avif" srcset="{p}assets/header/{k}.avif">'
                   f'<img src="{p}assets/header/{k}.jpg" alt="{HEADER_ALT[k]}" width="960" height="640" {load}></picture>')
    return "\n      ".join(out)

def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))

def head(title, desc, url, schemas, p):
    js = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n' for s in schemas)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/assets/header/canopy-festival.jpg">
<meta property="og:url" content="{url}">
{fix(HEAD_ASSETS, p)}{js}</head>
<body>
"""

def fix(s, p):
    """Template chunks use ../ (they come from industries/). Re-point to prefix p."""
    return s.replace('href="../', f'href="{p}').replace('src="../', f'src="{p}')

def faq_block(faqs):
    items = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faqs)
    return items

def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": strip_tags(q),
                            "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in faqs]}

def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": strip_tags(n), "item": u}
                                for i, (n, u) in enumerate(items)]}

def wa_attr(text):
    return html.escape(text, quote=True)

def price_table(p):
    rows = "".join(f'<tr><td><b><a href="{p}{link}">{label}</a></b></td><td>{best}</td><td>{price}</td></tr>'
                   for label, link, best, price in PRICE_ROWS)
    return f"""<section>
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Prices</p><h2>Gazebo prices <em>for events</em></h2><p>Starting prices including 18% GST, plain, from 1 piece (the single-piece price differs from wholesale). Logo printing and delivery are extra: ₹500 per parcel in Maharashtra, ₹1,000 to other states. For several pieces, ask for the wholesale rate.</p></div>
    <table class="spec"><tr><th>Gazebo / canopy</th><th>Best for at events</th><th>From (incl. GST)</th></tr>{rows}</table>
    <p style="margin-top:18px"><b>Colours:</b> white, blue and red as standard, or any colour printed to your code. See <a href="{p}gazebo-tent-colours.html">gazebo colours, side walls and backdrops</a>.</p>
  </div>
</section>"""

def steps_block():
    steps = [("Share your requirement", f"WhatsApp {WA_PHONE} or send the enquiry form with the sizes, quantity, date, area and your artwork. We usually reply on WhatsApp within 15 minutes."),
             ("Get a quote and mock-up", "We confirm the price and delivery date and send a PDF mock-up of the printing."),
             ("Approve and pay the advance", "Printing starts after you approve. Printed orders: 50% advance, balance before dispatch. GST invoice with every order."),
             ("Made in our Bhiwandi factory", "Printed, stitched and framed under one roof, and checked before packing."),
             ("Delivery or collection", "Delivered across India, or collect from our Dombivli West shop or Bhiwandi factory outlet by appointment.")]
    cards = "".join(f'<div class="card step"><p class="label">Step {i+1}</p><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(steps))
    return f"""<section class="alt">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">How ordering works</p><h2>From your list to <em>delivery</em></h2></div>
    <div class="grid g5 steps">{cards}</div>
  </div>
</section>"""

def areas_block(p):
    lis = "".join(f'<li><a href="{p}locations/{s}.html">{n}</a></li>' for s, n in MUMBAI_AREAS)
    return f"""<section class="alt">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Mumbai &amp; all India</p><h2>Areas we serve</h2><p>Printed standard sizes reach the Mumbai region, Pune, Nashik and South Gujarat within 2 days of approval. Outside Maharashtra we dispatch to every state by transport or courier. See <a href="{p}areas-we-serve.html">all areas we serve</a>.</p></div>
    <ul class="related">{lis}</ul>
  </div>
</section>"""

def cta_block(p, product, wa):
    q = f"{p}contact.html?topic=Bulk%20or%20B2B%20order&amp;product={product}"
    return f"""<section class="band dark">
  <div class="wrap">
    <p class="eyebrow">Festival &amp; event orders</p>
    <h2>Send us your list</h2>
    <p class="lead">Sizes, quantity, date and area, plus any artwork. We usually reply on WhatsApp within 15 minutes.</p>
    <div class="btns"><a class="btn" href="{q}">Send a requirement</a><a class="btn ghost" data-wa="{wa_attr(wa)}">WhatsApp us</a></div>
  </div>
</section>"""

def hero(p, crumbs_html, eyebrow, h1, lead, product, wa, keys):
    return f"""{fix(HEADER, p)}

<section class="hero small lp-hero has-gallery">
  <div class="wrap hero-split">
    <div class="hero-text">
    <p class="crumbs">{crumbs_html}</p>
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    <div class="btns">
      <a class="btn" href="{p}contact.html?topic=Bulk%20or%20B2B%20order&amp;product={product}">Get a quote</a>
      <a class="btn ghost" data-wa="{wa_attr(wa)}">WhatsApp us</a>
    </div>
    </div>
    <div class="hero-gallery wide" aria-label="Photo slideshow">
      {gallery(keys, p)}
    </div>
  </div>
</section>"""

def other_occasions(p, current):
    cards = "".join(
        f'<a class="card" href="{p}events/{d["slug"]}.html"><p class="label">Occasion</p><h3>{d["name"]}</h3><p>{strip_tags(d["lead"]).split(". ")[0]}.</p></a>'
        for d in PAGES if d["slug"] != current)
    return cards

def tail(p):
    return fix(FOOTER, p)

def write(path, s):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)

# ---------------------------------------------------------------- occasion page
def occasion_page(d):
    p = "../"
    url = f"{SITE}/events/{d['slug']}"
    hub_url = f"{SITE}/festival-event-gazebos"
    faqs = d["faq"] + COMMON_FAQ
    product = "Gazebos%20for%20" + re.sub(r"[^A-Za-z]+", "%20", strip_tags(d["name"])).strip("%20")
    crumbs = f'<a href="{p}index.html">Home</a> / <a href="{p}festival-event-gazebos.html">Festival &amp; event gazebos</a> / {d["name"]}'
    uses = "".join(f"<tr><td><b>{j}</b></td><td>{s}</td><td>{t}</td></tr>" for j, s, t in d["uses"])
    plan = "".join(f'<div class="card step"><p class="label">Step {i+1}</p><h3>{t}</h3><p>{x}</p></div>' for i, (t, x) in enumerate(d["plan"]))
    tips = "".join(f"<li>{t}</li>" for t in d["tips"])
    intro = "".join(f"<p>{x.format(p=p)}</p>" for x in d["intro"])
    brand = "".join(f"<p>{x}</p>" for x in d["brand"])
    s = head(d["title"], d["desc"], url,
             [crumbs_schema([("Home", SITE + "/"), ("Festival & event gazebos", hub_url), (d["name"], url)]), faq_schema(faqs)], p)
    s += hero(p, crumbs, d["eyebrow"], d["h1"], d["lead"], product, d["wa"], d["gallery"])
    s += f"""
<section>
  <div class="wrap two">
    <div><p class="eyebrow">Why gazebos</p><h2>{d["intro_h"]}</h2></div>
    <div>{intro}</div>
  </div>
</section>
<section class="alt">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Where they go</p><h2>Which gazebo for <em>which job</em></h2><p>Sizes we suggest for {d["short"]}. Every size is available plain or printed, from 1 piece.</p></div>
    <table class="spec"><tr><th>Job</th><th>Size we suggest</th><th>Tip</th></tr>{uses}</table>
  </div>
</section>
<section>
  <div class="wrap two">
    <div><p class="eyebrow">Printing</p><h2>{d["brand_h"]}</h2></div>
    <div>{brand}</div>
  </div>
</section>
{price_table(p)}
<section class="alt">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Planning</p><h2>How to plan <em>your order</em></h2></div>
    <div class="grid g5 steps">{plan}</div>
  </div>
</section>
<section>
  <div class="wrap two">
    <div><p class="eyebrow">On the day</p><h2>{d["tips_h"]}</h2></div>
    <div><ul class="ticks">{tips}</ul></div>
  </div>
</section>
{steps_block()}
<section>
  <div class="wrap two">
    <div><p class="eyebrow">FAQ</p><h2>Common <em>questions</em></h2><p class="lead">More on our <a href="{p}gazebo-tents.html">gazebo tents</a> page and in the <a href="{p}faq.html">FAQ</a>.</p></div>
    <div class="faq">{faq_block(faqs)}</div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Other occasions</p><h2>Gazebos for <em>every season</em></h2></div>
    <div class="grid g4">{other_occasions(p, d["slug"])}</div>
  </div>
</section>
{areas_block(p)}
{cta_block(p, product, d["wa"])}

{tail(p)}"""
    write(f"events/{d['slug']}.html", s)

# ---------------------------------------------------------------- hub
def hub_page():
    h = HUB
    p = ""
    url = f"{SITE}/festival-event-gazebos"
    faqs = [
        ("Do you supply gazebos for Ganeshotsav and Navratri?", "Yes. Mandals and garba organisers order plain or printed gazebos for counters, queue shelter, food courts and sponsor stalls. See our pages for Ganeshotsav mandals and for Navratri, garba and Durga Puja."),
        ("Do you rent gazebos?", "No, we manufacture and sell them. Many tent houses, decorators and caterers buy their stock from us at wholesale rates and rent it out through the season."),
    ] + COMMON_FAQ
    crumbs = f'<a href="index.html">Home</a> / Festival &amp; event gazebos'
    cards = "".join(
        f'<a class="card" href="events/{d["slug"]}.html"><p class="label">Occasion</p><h3>{d["name"]}</h3><p>{strip_tags(d["lead"])}</p></a>'
        for d in PAGES)
    dates = "".join(f'<tr><td><b><a href="{link}">{n}</a></b></td><td>{when}</td></tr>' for n, when, link in FESTIVAL_DATES)
    product = "Festival%20and%20event%20gazebos"
    s = head(h["title"], h["desc"], url,
             [crumbs_schema([("Home", SITE + "/"), ("Festival & event gazebos", url)]), faq_schema(faqs)], p)
    s += hero(p, crumbs, h["eyebrow"], h["h1"], h["lead"], product, h["wa"], h["gallery"])
    s += f"""
<section>
  <div class="wrap pd-grid">
    <div class="pd-img"><picture><source type="image/avif" srcset="assets/products/gazebo-tent.avif"><img src="assets/products/gazebo-tent.jpg" alt="Gazebo tent made by Mukund Enterprises, Mumbai" width="800" height="800" loading="lazy"></picture></div>
    <div class="pd-info"><p class="eyebrow">At a glance</p><h2>Key facts</h2><table class="spec"><tr><th>Sizes</th><td>6x6, 10x10, 10x15, 10x20 ft and other standard sizes</td></tr><tr><th>Colours</th><td>White, blue, red, or any colour printed to your code</td></tr><tr><th>Add-ons</th><td>Side walls, printed backdrop, promotional table</td></tr><tr><th>Minimum order</th><td>From 1 piece (wholesale rates for several)</td></tr><tr><th>Printing</th><td>Screen and digital printing, PDF mock-up first</td></tr><tr><th>Payment</th><td>50% advance, balance before dispatch · GST invoice</td></tr><tr><th>Delivery time</th><td>Printed standard sizes in the Mumbai region within 2 days of approval · ready stock dispatched in 24–48 hours · large bulk: date confirmed in the quote</td></tr></table></div>
  </div>
</section>
<section class="alt">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Pick your occasion</p><h2>Gazebos for <em>every celebration</em></h2></div>
    <div class="grid g4">{cards}<a class="card" href="industries/event-exhibition-agencies.html"><p class="label">For agencies</p><h3>Event, BTL &amp; Branding Agencies</h3><p>Printed canopies and gazebos for client activations and roadshows, white-labelled at factory prices.</p></a></div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Plan ahead</p><h2>Festival and event <em>calendar 2027</em></h2><p>Share your requirement early: printed standard sizes take 2 days in the Mumbai region, but large orders and busy weeks need their date confirmed in the quote. Festival dates are from published panchangs; confirm them locally.</p></div>
    <table class="spec"><tr><th>Occasion</th><th>When</th></tr>{dates}</table>
  </div>
</section>
<section class="alt">
  <div class="wrap two">
    <div><p class="eyebrow">Wholesale</p><h2>For tent houses, decorators &amp; caterers</h2></div>
    <div><p>If you rent gazebos out for festivals and weddings, buy your stock straight from the manufacturer. We make, print and frame gazebos in our own Bhiwandi factory, so you get wholesale rates for several pieces, plain or printed with your company name so every booking advertises your business.</p><p style="margin-top:12px"><a data-wa="{wa_attr('Hi, I am a tent house / decorator / caterer. Please share your wholesale gazebo price. Sizes: __, quantity: __.')}">Ask for the dealer price on WhatsApp →</a></p></div>
  </div>
</section>
<section>
  <div class="wrap two">
    <div><p class="eyebrow">Sizes</p><h2>Which size for <em>which job</em></h2></div>
    <div><ul class="ticks"><li><b>6x6 ft</b>: shoe stand, help desk, information point, small counter.</li><li><b>10x10 ft</b>: the all-rounder for prasad, ticket, food and sponsor counters, water points and first aid.</li><li><b>10x20 ft</b>: queue shelter, mehendi seating, buffet lines, registration.</li><li><b>Side walls</b>: rain cover, store room, first aid, prep area.</li><li><b>Backdrop</b>: welcome desk, photo booth, sponsor wall.</li></ul></div>
  </div>
</section>
{price_table(p)}
<section class="alt">
  <div class="wrap two">
    <div><p class="eyebrow">On the day</p><h2>Setting up safely</h2></div>
    <div><ul class="ticks"><li>Tie or weigh down every leg; a gazebo catches wind like a sail.</li><li>Keep open flames, diyas, tandoors and gas cylinders outside the canopy, with good clearance.</li><li>Close the side facing the weather and keep the front open as a counter.</li><li>Dry the canopy fully before folding it away, so the set lasts for many seasons.</li></ul></div>
  </div>
</section>
{steps_block()}
<section>
  <div class="wrap two">
    <div><p class="eyebrow">FAQ</p><h2>Common <em>questions</em></h2><p class="lead">More on our <a href="gazebo-tents.html">gazebo tents</a> page and in the <a href="faq.html">FAQ</a>.</p></div>
    <div class="faq">{faq_block(faqs)}</div>
  </div>
</section>
{areas_block(p)}
{cta_block(p, product, h["wa"])}

{tail(p)}"""
    write("festival-event-gazebos.html", s)

if __name__ == "__main__":
    for d in PAGES:
        occasion_page(d)
    hub_page()
    print("built", len(PAGES) + 1, "pages")
