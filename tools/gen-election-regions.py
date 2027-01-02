#!/usr/bin/env python3
"""Builds the election region pages (elections/<region>.html), the Goa and
Manipur election pages, and keeps the six existing state pages in sync:
a "Regions and districts" block, every district in the Service schema, and
the "Other elections" links. Also adds the new pages to sitemap.xml and
runs tools/add-hero-galleries.py for the header slideshows.

Re-run after editing STATES below; it overwrites the files it builds.
Head, header and footer are copied from elections/uttar-pradesh.html.

Sources for districts (checked 26 Dec 2026): Wikipedia lists of districts /
administrative divisions for each state; Goa's third district Kushavati was
notified on 31 Dec 2025, Gujarat's Vav-Tharad on 2 Oct 2025. Poll months are
the expected windows from public reports (BOOM Elections, Oneindia); the
Election Commission had not announced dates on 26 Dec 2026.

Transit times and delivery charges repeat what the FAQ already says: ready
stock dispatched in 24-48 hours; transit 4-5 days to metro cities, 5-6 days
in western India, 6-7 days to the rest of India, 7-8 days to remote areas;
printed bulk orders get their date in the quote.
"""
import html, json, pathlib, re, subprocess, sys, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://shadowumbrellas.in/"
TODAY = datetime.date.today().isoformat()
TPL = (ROOT / "elections/uttar-pradesh.html").read_text(encoding="utf-8")
HEAD_LINKS = re.search(r'(<link rel="icon".*?<link rel="stylesheet" href="../style.css[^"]*">)', TPL, re.S).group(1)
HEADER = re.search(r"(<header>.*?</header>)", TPL, re.S).group(1)
FOOTER = re.search(r"(<footer>.*?</html>)", TPL, re.S).group(1)
e = html.escape

TRANSIT = {
    "metro": "4–5 days",
    "west": "5–6 days",
    "rest": "6–7 days",
    "remote": "7–8 days",
}

HI_LINE = "चुनाव प्रचार के लिए पार्टी रंग और चुनाव चिह्न वाले छाते, कैनोपी और गज़ेबो टेंट – थोक में, हर ज़िले और कस्बे तक डिलीवरी।"
PA_LINE = "ਪਾਰਟੀ ਦੇ ਰੰਗ ਅਤੇ ਚੋਣ ਨਿਸ਼ਾਨ ਵਾਲੀਆਂ ਛਤਰੀਆਂ ਅਤੇ ਕੈਨੋਪੀ – ਥੋਕ ਵਿੱਚ, ਪੂਰੇ ਪੰਜਾਬ ਵਿੱਚ ਡਿਲੀਵਰੀ।"

# district: (name, "HQ and main towns")
# Each region lists its official divisions (where the state has them) and every district in them.
STATES = {
    "uttar-pradesh": dict(
        name="Uttar Pradesh", short="UP", when="February to March 2027", seats=403, lang=("hi", HI_LINE),
        script="Hindi or Urdu",
        parties=[("bjp", "BJP"), ("samajwadi-party", "Samajwadi Party"), ("bsp", "BSP"), ("congress", "Congress")],
        regions=[
            dict(slug="western-uttar-pradesh", name="Western Uttar Pradesh", alt="Paschim UP", transit="rest",
                 cities="Meerut, Ghaziabad, Noida, Saharanpur and Moradabad",
                 intro="Western UP runs from the Delhi border at Noida and Ghaziabad through the sugarcane belt of Meerut, Muzaffarnagar and Saharanpur to Moradabad, Rampur and Bijnor. In the last two UP elections, these districts voted in the first phases, so campaign material here is usually needed before the rest of the state.",
                 tip="Noida and Ghaziabad are part of Delhi NCR, so parcels there travel at metro-city speed (4–5 days). Towns further from the expressways, such as Kairana, Najibabad or Chandausi, take the usual 6–7 days.",
                 divisions=[
                     ("Meerut division", [("Meerut", "Meerut, Sardhana, Mawana"), ("Ghaziabad", "Ghaziabad, Loni, Modinagar"),
                                          ("Gautam Buddha Nagar", "Noida, Greater Noida, Jewar"), ("Bulandshahr", "Bulandshahr, Khurja, Sikandrabad"),
                                          ("Hapur", "Hapur, Pilkhuwa, Garhmukteshwar"), ("Baghpat", "Baghpat, Baraut, Khekra")]),
                     ("Saharanpur division", [("Saharanpur", "Saharanpur, Deoband, Gangoh"), ("Muzaffarnagar", "Muzaffarnagar, Khatauli, Budhana"),
                                              ("Shamli", "Shamli, Kairana, Thana Bhawan")]),
                     ("Moradabad division", [("Moradabad", "Moradabad, Thakurdwara, Bilari"), ("Rampur", "Rampur, Milak, Swar"),
                                             ("Amroha", "Amroha, Gajraula, Hasanpur"), ("Sambhal", "Sambhal, Chandausi, Bahjoi"),
                                             ("Bijnor", "Bijnor, Najibabad, Nagina")]),
                 ]),
            dict(slug="rohilkhand-braj-uttar-pradesh", name="Rohilkhand and Braj", alt="Bareilly, Agra and Aligarh divisions", transit="rest",
                 cities="Agra, Bareilly, Aligarh, Mathura and Firozabad",
                 intro="This belt covers Rohilkhand around Bareilly, Budaun, Pilibhit and Shahjahanpur, and the Braj and Doab districts around Agra, Mathura, Aligarh and Firozabad. Pilgrim towns such as Mathura and Vrindavan and busy market towns such as Firozabad and Hathras mean many rallies and nukkad sabhas in crowded streets.",
                 tip="In narrow market streets, a 10x10 ft pop-up canopy or a big stall umbrella sets up a booth in minutes, where a gazebo would not fit.",
                 divisions=[
                     ("Bareilly division", [("Bareilly", "Bareilly, Aonla, Baheri"), ("Budaun", "Budaun, Sahaswan, Bisauli"),
                                            ("Pilibhit", "Pilibhit, Puranpur, Bisalpur"), ("Shahjahanpur", "Shahjahanpur, Tilhar, Jalalabad")]),
                     ("Agra division", [("Agra", "Agra, Fatehabad, Kiraoli"), ("Firozabad", "Firozabad, Shikohabad, Tundla"),
                                        ("Mathura", "Mathura, Vrindavan, Kosi Kalan"), ("Mainpuri", "Mainpuri, Karhal, Bhongaon")]),
                     ("Aligarh division", [("Aligarh", "Aligarh, Atrauli, Khair"), ("Etah", "Etah, Jalesar, Aliganj"),
                                           ("Hathras", "Hathras, Sikandra Rao, Sadabad"), ("Kasganj", "Kasganj, Soron, Patiyali")]),
                 ]),
            dict(slug="central-uttar-pradesh", name="Central Uttar Pradesh", alt="Awadh and Kanpur", transit="rest",
                 cities="Lucknow, Kanpur, Ayodhya, Barabanki and Gonda",
                 intro="Central UP takes in the capital Lucknow, the industrial city of Kanpur, Ayodhya and the Awadh districts, and the Devipatan districts along the Nepal border such as Bahraich, Balrampur and Shravasti. Party state offices sit in Lucknow, while candidates in seats such as Raebareli, Amethi, Sitapur and Lakhimpur Kheri order for their own constituencies.",
                 tip="One order can be sent as a single consignment to Lucknow or Kanpur, or split into parcels for different district towns. Each parcel is charged separately, so tell us the towns when you ask for a quote.",
                 divisions=[
                     ("Lucknow division", [("Lucknow", "Lucknow, Malihabad, Mohanlalganj"), ("Hardoi", "Hardoi, Sandila, Shahabad"),
                                           ("Lakhimpur Kheri", "Lakhimpur, Gola Gokarannath, Palia Kalan"), ("Raebareli", "Raebareli, Unchahar, Lalganj"),
                                           ("Sitapur", "Sitapur, Biswan, Mahmudabad"), ("Unnao", "Unnao, Shuklaganj, Bangarmau")]),
                     ("Kanpur division", [("Kanpur Nagar", "Kanpur, Bilhaur, Ghatampur"), ("Kanpur Dehat", "Akbarpur, Rura, Pukhrayan"),
                                          ("Etawah", "Etawah, Jaswantnagar, Saifai"), ("Auraiya", "Auraiya, Bidhuna, Dibiyapur"),
                                          ("Farrukhabad", "Fatehgarh, Farrukhabad, Kaimganj"), ("Kannauj", "Kannauj, Chhibramau, Tirwa")]),
                     ("Ayodhya division", [("Ayodhya", "Ayodhya, Rudauli, Milkipur"), ("Ambedkar Nagar", "Akbarpur, Tanda, Jalalpur"),
                                           ("Amethi", "Gauriganj, Amethi, Jagdishpur"), ("Barabanki", "Barabanki, Ramnagar, Haidergarh"),
                                           ("Sultanpur", "Sultanpur, Kadipur, Lambhua")]),
                     ("Devipatan division", [("Gonda", "Gonda, Colonelganj, Mankapur"), ("Bahraich", "Bahraich, Nanpara, Kaiserganj"),
                                             ("Balrampur", "Balrampur, Tulsipur, Utraula"), ("Shravasti", "Bhinga, Ikauna")]),
                 ]),
            dict(slug="purvanchal-eastern-uttar-pradesh", name="Purvanchal", alt="Eastern Uttar Pradesh", transit="rest",
                 cities="Varanasi, Gorakhpur, Prayagraj, Azamgarh and Jaunpur",
                 intro="Purvanchal is the eastern end of the state: Varanasi, Gorakhpur, Prayagraj, Azamgarh, Ballia and the Vindhyachal districts of Mirzapur and Sonbhadra. In the last two UP elections, these districts voted in the final phases in early March, when afternoons are already hot, so umbrellas for workers on foot are among the most ordered items here.",
                 tip="Because polling in the east has come last, there is a little more time to order, but printing capacity is also busiest by then. Booking once the schedule is out keeps your dates safe.",
                 divisions=[
                     ("Varanasi division", [("Varanasi", "Varanasi, Ramnagar, Sarnath"), ("Chandauli", "Chandauli, Mughalsarai (Pt. Deen Dayal Upadhyaya Nagar), Sakaldiha"),
                                            ("Ghazipur", "Ghazipur, Zamania, Mohammadabad"), ("Jaunpur", "Jaunpur, Shahganj, Machhlishahr")]),
                     ("Gorakhpur division", [("Gorakhpur", "Gorakhpur, Sahjanwa, Chauri Chaura"), ("Deoria", "Deoria, Salempur, Barhaj"),
                                             ("Kushinagar", "Padrauna, Kushinagar, Kasia"), ("Maharajganj", "Maharajganj, Nautanwa, Pharenda")]),
                     ("Azamgarh division", [("Azamgarh", "Azamgarh, Mubarakpur, Phulpur"), ("Ballia", "Ballia, Rasra, Bansdih"),
                                            ("Mau", "Mau, Ghosi, Madhuban")]),
                     ("Basti division", [("Basti", "Basti, Harraiya, Rudhauli"), ("Sant Kabir Nagar", "Khalilabad, Mehdawal, Dhanghata"),
                                         ("Siddharthnagar", "Naugarh, Bansi, Domariyaganj")]),
                     ("Prayagraj division", [("Prayagraj", "Prayagraj, Phulpur, Handia"), ("Fatehpur", "Fatehpur, Bindki, Khaga"),
                                             ("Kaushambi", "Manjhanpur, Sirathu, Chail"), ("Pratapgarh", "Pratapgarh (Bela), Kunda, Patti")]),
                     ("Vindhyachal division", [("Mirzapur", "Mirzapur, Vindhyachal, Chunar"), ("Bhadohi", "Gyanpur, Bhadohi, Aurai"),
                                               ("Sonbhadra", "Robertsganj, Obra, Renukoot")]),
                 ]),
            dict(slug="bundelkhand-uttar-pradesh", name="Bundelkhand", alt="Jhansi and Chitrakoot divisions", transit="rest",
                 cities="Jhansi, Banda, Orai, Lalitpur and Mahoba",
                 intro="UP's Bundelkhand is the dry, rocky south of the state: Jhansi, Jalaun, Lalitpur, Banda, Chitrakoot, Hamirpur and Mahoba. Towns are far apart and campaigns cover long rural stretches, so candidates often want material that one team can carry and set up anywhere.",
                 tip="A pop-up canopy with a printed promo table travels in one vehicle and makes a full booth at a village crossing. Umbrellas for workers on foot are the other main order.",
                 divisions=[
                     ("Jhansi division", [("Jhansi", "Jhansi, Mauranipur, Garautha"), ("Jalaun", "Orai, Kalpi, Konch"),
                                          ("Lalitpur", "Lalitpur, Talbehat, Mahroni")]),
                     ("Chitrakoot division", [("Banda", "Banda, Atarra, Baberu"), ("Chitrakoot", "Karwi, Mau, Manikpur"),
                                              ("Hamirpur", "Hamirpur, Rath, Maudaha"), ("Mahoba", "Mahoba, Charkhari, Kulpahar")]),
                 ]),
        ]),
    "punjab": dict(
        name="Punjab", short="Punjab", when="February 2027", seats=117, lang=("pa", PA_LINE),
        script="Gurmukhi (Punjabi), Hindi or English",
        parties=[("aap", "AAP"), ("congress", "Congress"), ("akali-dal", "Akali Dal"), ("bjp", "BJP"), ("bsp", "BSP")],
        regions=[
            dict(slug="majha-punjab", name="Majha", alt="Amritsar, Gurdaspur, Pathankot and Tarn Taran", transit="rest", seats=25,
                 cities="Amritsar, Batala, Pathankot, Gurdaspur and Tarn Taran",
                 intro="Majha is the region north of the Beas, along the border: Amritsar, Tarn Taran, Gurdaspur and Pathankot. It has 25 of Punjab's 117 assembly seats, with Amritsar the biggest city and Batala and Pathankot the main towns further north.",
                 tip="Border villages are spread out, so many candidates order canopy tents that a small team can put up at each village stop, plus umbrellas for workers.",
                 divisions=[("Districts of Majha", [("Amritsar", "Amritsar, Ajnala, Baba Bakala"), ("Gurdaspur", "Gurdaspur, Batala, Dera Baba Nanak"),
                                                    ("Pathankot", "Pathankot, Sujanpur"), ("Tarn Taran", "Tarn Taran, Patti, Khadoor Sahib")])]),
            dict(slug="doaba-punjab", name="Doaba", alt="Jalandhar, Kapurthala, Hoshiarpur and Nawanshahr", transit="rest", seats=23,
                 cities="Jalandhar, Phagwara, Hoshiarpur, Kapurthala and Nawanshahr",
                 intro="Doaba is the land between the Beas and the Sutlej: Jalandhar, Kapurthala, Hoshiarpur and Shaheed Bhagat Singh Nagar (Nawanshahr). It has 23 assembly seats and closely spaced towns such as Phagwara, Nakodar, Mukerian and Banga.",
                 tip="With towns close together, one consignment to Jalandhar can serve several constituencies. We can also split the order into parcels for each town.",
                 divisions=[("Districts of Doaba", [("Jalandhar", "Jalandhar, Phillaur, Nakodar"), ("Kapurthala", "Kapurthala, Phagwara, Sultanpur Lodhi"),
                                                    ("Hoshiarpur", "Hoshiarpur, Mukerian, Dasuya, Garhshankar"),
                                                    ("Shaheed Bhagat Singh Nagar", "Nawanshahr, Banga, Balachaur")])]),
            dict(slug="malwa-punjab", name="Malwa", alt="south and east of the Sutlej", transit="rest", seats=69,
                 cities="Ludhiana, Patiala, Bathinda, Mohali and Sangrur",
                 intro="Malwa, south and east of the Sutlej, is Punjab's largest region with 69 of the 117 seats. It runs from Mohali, Ropar and Patiala to Ludhiana, Sangrur and Malerkotla, and on to the cotton belt of Bathinda, Mansa, Muktsar, Fazilka and Firozpur.",
                 tip="Campaigns in Malwa cover long distances between towns, so the most common order is a large run of umbrellas for workers plus a few canopies and promo tables for each candidate's office.",
                 divisions=[("Districts of Malwa", [
                     ("Ludhiana", "Ludhiana, Khanna, Jagraon, Samrala"), ("Patiala", "Patiala, Rajpura, Nabha, Samana"),
                     ("Sahibzada Ajit Singh Nagar (Mohali)", "Mohali, Kharar, Zirakpur, Dera Bassi"), ("Rupnagar", "Ropar, Anandpur Sahib, Nangal, Morinda"),
                     ("Fatehgarh Sahib", "Fatehgarh Sahib, Sirhind, Mandi Gobindgarh, Khamano"), ("Sangrur", "Sangrur, Sunam, Dhuri"),
                     ("Malerkotla", "Malerkotla, Ahmedgarh"), ("Barnala", "Barnala, Tapa"), ("Bathinda", "Bathinda, Rampura Phul, Talwandi Sabo"),
                     ("Mansa", "Mansa, Budhlada, Sardulgarh"), ("Faridkot", "Faridkot, Kotkapura, Jaitu"), ("Moga", "Moga, Bagha Purana, Nihal Singh Wala"),
                     ("Sri Muktsar Sahib", "Muktsar, Malout, Gidderbaha"), ("Firozpur", "Firozpur, Zira, Guru Har Sahai"),
                     ("Fazilka", "Fazilka, Abohar, Jalalabad")])]),
        ]),
    "uttarakhand": dict(
        name="Uttarakhand", short="Uttarakhand", when="February 2027", seats=70, lang=("hi", HI_LINE),
        script="Hindi or English",
        parties=[("bjp", "BJP"), ("congress", "Congress"), ("bsp", "BSP"), ("aap", "AAP")],
        regions=[
            dict(slug="garhwal-uttarakhand", name="Garhwal", alt="Garhwal division", transit="rest", hills=True,
                 cities="Dehradun, Haridwar, Roorkee, Rishikesh and Kotdwar",
                 intro="Garhwal division has the capital Dehradun, the plains towns of Haridwar and Roorkee, and the hill districts of Pauri, Tehri, Uttarkashi, Chamoli and Rudraprayag. If polling is in February, the upper districts can be cold and wet, and snow can close high roads.",
                 tip="For booths and meetings in the hills, canopy tents with side walls and gazebos keep out wind and rain better than open umbrellas. Dehradun, Haridwar and Roorkee get the normal 6–7 days; hill towns can take 7–8 days.",
                 divisions=[("Garhwal division", [
                     ("Dehradun", "Dehradun, Rishikesh, Mussoorie, Vikasnagar"), ("Haridwar", "Haridwar, Roorkee, Laksar"),
                     ("Pauri Garhwal", "Pauri, Kotdwar, Srinagar"), ("Tehri Garhwal", "New Tehri, Chamba, Narendranagar"),
                     ("Uttarkashi", "Uttarkashi, Barkot, Purola"), ("Chamoli", "Gopeshwar, Jyotirmath (Joshimath), Karnaprayag"),
                     ("Rudraprayag", "Rudraprayag, Agastyamuni, Ukhimath")])]),
            dict(slug="kumaon-uttarakhand", name="Kumaon", alt="Kumaon division", transit="rest", hills=True,
                 cities="Haldwani, Rudrapur, Kashipur, Nainital and Almora",
                 intro="Kumaon division has the Terai plains of Udham Singh Nagar, with industrial towns such as Rudrapur, Kashipur and Kichha, the gateway city of Haldwani, and the hill districts of Nainital, Almora, Pithoragarh, Bageshwar and Champawat.",
                 tip="Plains towns such as Haldwani, Rudrapur and Kashipur get the normal 6–7 days. For Pithoragarh, Dharchula or Bageshwar, allow 7–8 days and order canopies with side walls for the cold.",
                 divisions=[("Kumaon division", [
                     ("Nainital", "Nainital, Haldwani, Ramnagar, Bhowali"), ("Udham Singh Nagar", "Rudrapur, Kashipur, Kichha, Khatima, Sitarganj"),
                     ("Almora", "Almora, Ranikhet, Dwarahat"), ("Pithoragarh", "Pithoragarh, Dharchula, Didihat"),
                     ("Bageshwar", "Bageshwar, Kapkot"), ("Champawat", "Champawat, Tanakpur, Lohaghat")])]),
        ]),
    "himachal-pradesh": dict(
        name="Himachal Pradesh", short="Himachal", when="November 2027", seats=68, lang=("hi", HI_LINE),
        script="Hindi or English",
        parties=[("bjp", "BJP"), ("congress", "Congress")],
        regions=[
            dict(slug="shimla-division-himachal-pradesh", name="Shimla division", alt="Shimla, Solan, Sirmaur and Kinnaur", transit="remote", hills=True,
                 cities="Shimla, Solan, Baddi, Nahan and Paonta Sahib",
                 intro="Shimla division covers the capital Shimla and its apple belt, Solan with the Baddi-Nalagarh industrial area, Sirmaur with Nahan and Paonta Sahib, and Kinnaur on the Tibet border. With polling expected in November, Kinnaur and upper Shimla can already be cold.",
                 tip="Solan, Baddi, Parwanoo and Paonta Sahib are close to the plains and reach sooner. For Kinnaur and upper Shimla, allow 7–8 days and choose canopies with side walls.",
                 divisions=[("Shimla division", [
                     ("Shimla", "Shimla, Rampur Bushahr, Theog, Rohru"), ("Solan", "Solan, Baddi, Nalagarh, Parwanoo"),
                     ("Sirmaur", "Nahan, Paonta Sahib, Rajgarh"), ("Kinnaur", "Reckong Peo, Kalpa, Sangla")])]),
            dict(slug="mandi-division-himachal-pradesh", name="Mandi division", alt="Mandi, Kullu, Bilaspur, Hamirpur and Lahaul-Spiti", transit="remote", hills=True,
                 cities="Mandi, Kullu, Manali, Sundernagar and Hamirpur",
                 intro="Mandi division takes in Mandi and Sundernagar, the Kullu valley up to Manali, Bilaspur and Hamirpur in the lower hills, and Lahaul and Spiti beyond the Atal Tunnel. By November, high passes and Spiti roads can be affected by snow.",
                 tip="Hamirpur, Bilaspur and Mandi are the quickest to reach. For Lahaul and Spiti, order early and tell us the town, because road conditions decide the route.",
                 divisions=[("Mandi division", [
                     ("Mandi", "Mandi, Sundernagar, Jogindernagar"), ("Kullu", "Kullu, Manali, Bhuntar"),
                     ("Bilaspur", "Bilaspur, Ghumarwin"), ("Hamirpur", "Hamirpur, Nadaun"), ("Lahaul and Spiti", "Keylong, Kaza")])]),
            dict(slug="kangra-division-himachal-pradesh", name="Kangra division", alt="Kangra, Chamba and Una", transit="remote", hills=True,
                 cities="Dharamshala, Kangra, Palampur, Una and Chamba",
                 intro="Kangra division is Kangra, the district with the most assembly seats in the state (15 of 68), plus Chamba and Una. Dharamshala, Palampur and Nurpur are the busy towns in Kangra, while Una borders Punjab and is the easiest to reach by road.",
                 tip="Una and lower Kangra are on good road links from Punjab. Chamba, Dalhousie and the upper valleys take longer, so allow 7–8 days there.",
                 divisions=[("Kangra division", [
                     ("Kangra", "Dharamshala, Kangra, Palampur, Nurpur"), ("Chamba", "Chamba, Dalhousie"), ("Una", "Una, Amb, Gagret")])]),
        ]),
    "gujarat": dict(
        name="Gujarat", short="Gujarat", when="December 2027", seats=182, lang=None,
        script="Gujarati, Hindi or English",
        parties=[("bjp", "BJP"), ("congress", "Congress"), ("aap", "AAP")],
        regions=[
            dict(slug="saurashtra-kutch-gujarat", name="Saurashtra and Kutch", alt="Rajkot, Jamnagar, Bhavnagar and Kutch", transit="west",
                 cities="Rajkot, Jamnagar, Bhavnagar, Junagadh and Bhuj",
                 intro="Saurashtra is the peninsula of Rajkot, Jamnagar, Bhavnagar, Junagadh, Amreli, Morbi and the coastal districts of Porbandar, Devbhoomi Dwarka and Gir Somnath. Kutch, Gujarat's largest district by area, has Bhuj, Gandhidham and the port towns of Mundra and Mandvi.",
                 tip="Open grounds in Kutch and on the coast can be windy, so tie canopies down with guy ropes or weights at every booth. Gujarat is in western India, so transit is 5–6 days.",
                 divisions=[
                     ("Kutch", [("Kutch", "Bhuj, Gandhidham, Anjar, Mundra, Mandvi")]),
                     ("Saurashtra", [("Rajkot", "Rajkot, Gondal, Jetpur, Dhoraji"), ("Jamnagar", "Jamnagar, Dhrol, Jamjodhpur"),
                                     ("Bhavnagar", "Bhavnagar, Mahuva, Palitana"), ("Junagadh", "Junagadh, Keshod, Manavadar"),
                                     ("Amreli", "Amreli, Savarkundla, Rajula"), ("Surendranagar", "Surendranagar, Wadhwan, Dhrangadhra, Limbdi"),
                                     ("Morbi", "Morbi, Wankaner, Halvad"), ("Porbandar", "Porbandar, Ranavav, Kutiyana"),
                                     ("Botad", "Botad, Gadhada, Barwala"), ("Devbhoomi Dwarka", "Khambhalia, Dwarka, Okha"),
                                     ("Gir Somnath", "Veraval, Somnath, Una, Kodinar")]),
                 ]),
            dict(slug="north-gujarat", name="North Gujarat", alt="Gandhinagar, Mehsana, Banaskantha and Patan", transit="west",
                 cities="Gandhinagar, Mehsana, Palanpur, Patan and Himmatnagar",
                 intro="North Gujarat runs from the capital Gandhinagar and the Mehsana dairy belt to Patan, Sabarkantha and Aravalli, and up to the Rajasthan and Pakistan borders in Banaskantha and the new Vav-Tharad district, formed in 2025.",
                 tip="Vav-Tharad is a new district, so some candidates' addresses still say Banaskantha. Give us the town name and we route the parcel correctly.",
                 divisions=[("North Gujarat", [
                     ("Gandhinagar", "Gandhinagar, Kalol, Mansa"), ("Mehsana", "Mehsana, Visnagar, Unjha, Kadi"),
                     ("Patan", "Patan, Sidhpur, Radhanpur"), ("Banaskantha", "Palanpur, Deesa, Ambaji"),
                     ("Vav-Tharad", "Tharad, Vav"), ("Sabarkantha", "Himmatnagar, Idar, Prantij"), ("Aravalli", "Modasa, Bayad")])]),
            dict(slug="central-gujarat", name="Central Gujarat", alt="Ahmedabad, Vadodara, Kheda and Panchmahal", transit="west",
                 cities="Ahmedabad, Vadodara, Anand, Nadiad and Godhra",
                 intro="Central Gujarat has the two biggest cities, Ahmedabad and Vadodara, the Charotar towns of Anand and Nadiad, and the eastern districts of Panchmahal, Dahod, Mahisagar and Chhota Udaipur along the Madhya Pradesh border.",
                 tip="Ahmedabad is one of our metro routes, so parcels there take 4–5 days. The rest of central Gujarat takes 5–6 days.",
                 divisions=[("Central Gujarat", [
                     ("Ahmedabad", "Ahmedabad, Sanand, Dholka, Viramgam"), ("Vadodara", "Vadodara, Padra, Dabhoi, Savli"),
                     ("Anand", "Anand, Petlad, Khambhat"), ("Kheda", "Nadiad, Kheda, Kapadvanj"), ("Panchmahal", "Godhra, Halol, Shehra"),
                     ("Dahod", "Dahod, Jhalod, Limkheda"), ("Mahisagar", "Lunawada, Balasinor, Santrampur"),
                     ("Chhota Udaipur", "Chhota Udaipur, Bodeli, Pavi Jetpur")])]),
            dict(slug="south-gujarat", name="South Gujarat", alt="Surat, Bharuch, Navsari and Valsad", transit="2day",
                 cities="Surat, Bharuch, Ankleshwar, Navsari and Vapi",
                 intro="South Gujarat is Surat and its textile and diamond trade, the industrial belt of Bharuch, Ankleshwar and Dahej, Navsari and Valsad with Vapi, and the tribal districts of Narmada, Tapi and Dang.",
                 tip="Surat, Navsari, Valsad and Vapi are within our 2-day printed delivery area from Bhiwandi for standard sizes. Narmada, Tapi and Dang take a little longer.",
                 divisions=[("South Gujarat", [
                     ("Surat", "Surat, Bardoli, Kamrej, Olpad"), ("Bharuch", "Bharuch, Ankleshwar, Jambusar, Dahej"),
                     ("Navsari", "Navsari, Bilimora, Gandevi"), ("Valsad", "Valsad, Vapi, Pardi, Umbergaon"),
                     ("Narmada", "Rajpipla, Ekta Nagar (Kevadia), Dediapada"), ("Tapi", "Vyara, Songadh"), ("Dang", "Ahwa, Saputara, Waghai")])]),
        ]),
}

# New state pages without regions (small states: one page lists every district)
NEW_STATES = {
    "goa": dict(
        name="Goa", when="February 2027", seats=40, top="Panaji, Mapusa, Margao, Vasco da Gama, Ponda", transit="west", script="Konkani, Marathi or English",
        parties=[("bjp", "BJP"), ("congress", "Congress"), ("aap", "AAP")],
        intro="Goa's 40 assembly seats are small, so candidates order fewer pieces than in big states but want them quickly and in their own colours. Polling is expected in February 2027.",
        tip="We are a Mumbai manufacturer, so Goa is a short road trip from our Bhiwandi factory (western India: 5–6 days in transit). One consignment to Panaji or Margao can be split into parcels for each constituency.",
        lead="Umbrellas, canopy tents and gazebos printed in your party colours, symbol and candidate name – made in bulk at our own factory and delivered across North Goa, South Goa and Kushavati.",
        divisions=[
            ("North Goa district", [("Tiswadi", "Panaji, Old Goa, Taleigao"), ("Bardez", "Mapusa, Porvorim, Calangute"), ("Pernem", "Pernem, Mandrem"),
                                    ("Bicholim", "Bicholim, Sanquelim"), ("Sattari", "Valpoi"), ("Ponda", "Ponda, Marcel")]),
            ("South Goa district", [("Salcete", "Margao, Cuncolim, Benaulim"), ("Mormugao", "Vasco da Gama, Dabolim")]),
            ("Kushavati district (new, 2025)", [("Quepem", "Quepem, Curchorem"), ("Sanguem", "Sanguem"),
                                                 ("Dharbandora", "Dharbandora"), ("Canacona", "Chaudi, Palolem")]),
        ],
        unit="taluka", district_note="Goa has three districts since Kushavati was carved out of South Goa on 31 December 2025. We list them by taluka:",
        extra_link=("../locations/goa.html", "Promotional umbrellas for businesses in Goa")),
    "manipur": dict(
        name="Manipur", when="March 2027", seats=60, top="Imphal, Thoubal, Kakching, Bishnupur, Churachandpur", transit="remote", script="Manipuri (Meitei Mayek or Bengali script), English or Hindi",
        parties=[("bjp", "BJP"), ("congress", "Congress")],
        intro="Manipur's 60 assembly seats are expected to vote in early 2027. Campaigns here run in the valley around Imphal and across the hill districts, and road access to some districts can change at short notice.",
        tip="Manipur counts as a remote route for us, so allow 7–8 days in transit, and longer if roads are closed. Tell us the town when you ask for a quote; we confirm the route and the date before you pay the advance.",
        lead="Umbrellas, canopy tents and gazebos printed in your party colours, symbol and candidate name – made in bulk at our own factory and sent by transport to Imphal and the district towns of Manipur.",
        divisions=[("Districts of Manipur", [
            ("Imphal West", "Imphal, Lamphelpat"), ("Imphal East", "Imphal, Porompat"), ("Thoubal", "Thoubal, Yairipok"),
            ("Kakching", "Kakching"), ("Bishnupur", "Bishnupur, Moirang"), ("Jiribam", "Jiribam"),
            ("Churachandpur", "Churachandpur"), ("Chandel", "Chandel"), ("Tengnoupal", "Tengnoupal, Moreh"),
            ("Kangpokpi", "Kangpokpi"), ("Senapati", "Senapati"), ("Ukhrul", "Ukhrul"), ("Kamjong", "Kamjong"),
            ("Tamenglong", "Tamenglong"), ("Noney", "Noney"), ("Pherzawl", "Pherzawl")])],
        unit="district", district_note="Manipur has 16 districts. We dispatch to the district headquarters and main towns:",
        extra_link=None),
}

OTHER_ELECTIONS = [  # slug, label (order = poll order)
    ("goa", "Goa"), ("punjab", "Punjab"), ("uttarakhand", "Uttarakhand"), ("uttar-pradesh", "Uttar Pradesh"),
    ("manipur", "Manipur"), ("tamil-nadu", "Tamil Nadu"), ("himachal-pradesh", "Himachal Pradesh"), ("gujarat", "Gujarat"),
]


def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faqs]}


def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def provider():
    return {"@type": "LocalBusiness", "name": "Mukund Enterprises", "url": SITE, "telephone": "+919137878456",
            "address": {"@type": "PostalAddress", "streetAddress": "26/28 Nirnay Sagar, Dr. M.B. Velkar Street, Kalbadevi",
                        "addressLocality": "Mumbai", "postalCode": "400002", "addressRegion": "MH", "addressCountry": "IN"}}


def head(title, desc, url, schemas):
    s = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in schemas)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)} | Mukund Enterprises">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}assets/products/promotional-umbrella-v2.jpg">
<meta property="og:url" content="{url}">
{HEAD_LINKS}
{s}
</head>
<body>
{HEADER}
"""


def faq_html(faqs):
    return "".join(f"<details><summary>{e(q)}</summary><p>{a}</p></details>" for q, a in faqs)


def products_table():
    return ('<table class="spec">'
            '<tr><th><a href="../promotional-umbrellas.html">Printed umbrellas</a></th><td>For workers, volunteers and supporters · from ₹269 · min. 300 pcs</td></tr>'
            '<tr><th><a href="../products/pop-up-canopy-10x10.html">10x10 ft pop-up canopy</a></th><td>Booths, nukkad sabhas, roadshows · from ₹4,950 · from 1 pc</td></tr>'
            '<tr><th><a href="../products/canopy-tent-with-side-walls.html">Canopy tent with side walls</a></th><td>Booths in wind, rain or cold · from 1 pc</td></tr>'
            '<tr><th><a href="../gazebo-tents.html">Gazebo tents</a></th><td>Campaign offices and help desks · from ₹5,220</td></tr>'
            '<tr><th><a href="../products/promotional-advertising-table.html">Printed promo table</a></th><td>Voter help desks and booth tables · from ₹2,961 · min. 144 plain / 300 printed</td></tr>'
            '<tr><th><a href="../products/vendor-umbrella.html">Big stall umbrella</a></th><td>Shade over a booth table · from ₹1,799 · plain from 1 pc / printed min. 300</td></tr>'
            '</table>'
            '<p style="margin-top:12px"><small>Starting prices incl. GST (5% on umbrellas, 18% on canopies, gazebos, tables and stands), delivery extra. Final price depends on quantity and printing.</small></p>')


def district_table(divisions, unit="district"):
    rows = []
    multi = len(divisions) > 1
    col = "Taluka" if unit == "taluka" else "District"
    for div, ds in divisions:
        if multi:
            rows.append(f'<tr><th colspan="2" style="padding-top:18px">{e(div)}</th></tr>')
        for d, towns in ds:
            rows.append(f"<tr><th>{e(d)}</th><td>{e(towns)}</td></tr>")
    return f'<table class="spec"><tr><th>{col}</th><td><b>Headquarters and main towns</b></td></tr>{"".join(rows)}</table>'


def all_districts(divisions):
    return [d for _, ds in divisions for d, _ in ds]


def all_towns(divisions):
    out = []
    for _, ds in divisions:
        for _, towns in ds:
            for t in towns.split(", "):
                t = re.sub(r"\s*\(.*?\)", "", t).strip()
                if t and t not in out:
                    out.append(t)
    return out


def delivery_text(transit, place):
    if transit == "2day":
        return (f"Ready stock leaves our Bhiwandi factory within 24–48 hours. Surat, Navsari, Valsad and Vapi are in our "
                f'<a href="../2-day-delivery.html">2-day printed delivery</a> area for standard sizes, counted from mock-up approval and the 50% advance. '
                f"Other towns in {place} take 5–6 days in transit, as for the rest of western India.")
    days = TRANSIT[transit]
    zone = {"west": "western India", "rest": "most of north and east India", "remote": "remote and hill areas", "metro": "metro cities"}[transit]
    return (f"Ready stock leaves our Bhiwandi factory within 24–48 hours, and transit to {place} takes about {days}, as for {zone}. "
            f"Printed bulk orders get their dispatch date in the quote, because it depends on quantity and how busy printing is.")


def others_block(current):
    items = "".join(f'<li><a href="{s}.html">{n}</a></li>' for s, n in OTHER_ELECTIONS if s != current)
    return (f'<ul class="related">{items}<li><a href="../locations/kolkata.html">Kolkata</a></li>'
            f'<li><a href="../industries/election-campaigns.html">All election material</a></li></ul>')


def parties_block(parties):
    return "".join(f'<li><a href="../parties/{s}.html">{e(n)} umbrellas</a></li>' for s, n in parties) + \
        '<li><a href="../political-party-umbrellas.html">All parties</a></li>'


def common_faqs(place, script):
    return [
        ("Can you print the party symbol, colours and candidate name?",
         f"Yes. We print party colours, the election symbol, the candidate's photo and name, or a slogan in {script}, from the artwork you send. You get a PDF mock-up to approve before printing. Screen printing suits up to 3 colours; digital printing handles photos and any number of colours."),
        ("What is the minimum order?", "Printed umbrellas: 300 pieces. Printed garden umbrellas: 300 pieces. Canopy tents and gazebos: from 1 piece. Promo tables: 144 pieces plain or 300 with your logo."),
        ("Can the umbrellas be given out to voters?",
         "Gifts to voters are not allowed while the model code of conduct is in force. During the election, use them for party workers, booths and rallies."),
        ("Do you give a GST invoice for the election expense account?",
         f"Yes. Every order to {place} comes with a GST invoice (GSTIN 27AGCPJ9001C1ZX), which candidates can use for their election expenditure records."),
    ]


def page(rel, title, desc, crumbs, schemas, body):
    url = SITE + rel[:-5]
    return head(title, desc, url, [crumbs_schema(crumbs)] + schemas) + body + "\n" + FOOTER + "\n"


def region_page(skey, st, r):
    rel = f"elections/{r['slug']}.html"
    url = SITE + rel[:-5]
    sname, rname = st["name"], r["name"]
    place = f"{rname}, {sname}"
    ds = all_districts(r["divisions"])
    towns = all_towns(r["divisions"])
    n = len(ds)
    seats = f" · {r['seats']} of its {st['seats']} seats are in {rname}" if r.get("seats") else ""
    tag = "" if sname in rname else f", {st['short']}"
    title = f"Election Umbrellas & Canopies – {rname}{tag} {st['when'][-4:]}"
    if len(title) > 60:  # keep titles short enough for Google to show in full
        title = f"Election Umbrellas & Canopies – {rname} {st['when'][-4:]}"
    cities3 = ", ".join(c.strip() for c in r["cities"].replace(" and ", ", ").split(",")[:3])
    desc = (f"Party-colour umbrellas, canopies and gazebos for {rname}{'' if sname in rname else f' ({sname})'}: {cities3}. "
            f"All {n} districts, GST invoice.")
    if len(desc) > 155:
        desc = f"Party-colour umbrellas, canopies and gazebos for {rname}: {cities3}. All {n} districts, GST invoice."
    first_city = r["cities"].split(",")[0]
    transit_q = ("How long does delivery take?",
                 delivery_text(r["transit"], rname) + (" Hill towns can take longer when roads are affected by weather." if r.get("hills") else ""))
    faqs = [
        (f"Do you deliver to every district in {rname}?",
         f"Yes. We dispatch from our Bhiwandi factory by transport or courier to all {n} districts of {rname}: {', '.join(ds)}. "
         "Delivery is ₹1,000 per parcel to other states; for bulk orders it is negotiable."),
        transit_q,
    ] + common_faqs(rname, st["script"])
    quote = f"../contact.html?topic=Bulk%20or%20B2B%20order&amp;product=Election%20material%20for%20{rname.replace(' ', '%20')}"
    wa = f"Hi, I need election campaign umbrellas / canopies for {rname}, {sname} (town: __, quantity: __)."
    area = [{"@type": "AdministrativeArea", "name": f"{d} district"} for d in ds] + [{"@type": "City", "name": t} for t in towns[:60]]
    schemas = [faq_schema(faqs), {"@context": "https://schema.org", "@type": "Service",
               "name": f"Election campaign umbrellas and canopy tents in {place}", "serviceType": "Printed election campaign material",
               "provider": provider(), "areaServed": area}]
    crumbs = [("Home", SITE), ("Election campaigns", SITE + "industries/election-campaigns"),
              (sname, SITE + f"elections/{skey}"), (rname, url)]
    siblings = "".join(f'<li><a href="{x["slug"]}.html">{e(x["name"])}</a></li>' for x in st["regions"] if x is not r)
    lang_line = f'<p lang="{st["lang"][0]}" style="margin-top:12px">{st["lang"][1]}</p>' if st["lang"] else ""
    body = f"""
<section class="hero small lp-hero">
  <div class="wrap">
    <p class="crumbs"><a href="../index.html">Home</a> / <a href="../industries/election-campaigns.html">Election campaigns</a> / <a href="{skey}.html">{e(sname)}</a> / {e(rname)}</p>
    <p class="eyebrow">{e(sname)} assembly election, expected {e(st['when'])}{e(seats)}</p>
    <h1>Election Umbrellas &amp; Canopies for <em>{e(rname)}</em></h1>
    <p class="lead">Umbrellas, canopy tents and gazebos printed in your party colours, symbol and candidate name for campaigns in {e(r['cities'])} – and every smaller town across the {n} districts of {e(rname)} ({e(r['alt'])}).</p>{lang_line}
    <div class="btns">
      <a class="btn" href="{quote}">Get a quote</a>
      <a class="btn ghost" data-wa="{e(wa)}">WhatsApp us</a>
    </div>
  </div>
</section>
<section>
  <div class="wrap two">
    <div><p class="eyebrow">The region</p><h2>Campaigning in <em>{e(rname)}</em></h2></div>
    <div><p>{e(r['intro'])}</p><p style="margin-top:12px">{e(r['tip'])}</p>
    <p style="margin-top:12px"><small>Poll dates are the expected window from public reports; the Election Commission announces the final schedule and phases.</small></p></div>
  </div>
</section>
<section class="alt">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">All {n} districts</p><h2>Districts and towns we deliver to in <em>{e(rname)}</em></h2><p>We send to district headquarters and to smaller towns. Don't see your town? We deliver there too – send the town name with your enquiry.</p></div>
    {district_table(r['divisions'])}
  </div>
</section>
<section>
  <div class="wrap two">
    <div><p class="eyebrow">Delivery and timing</p><h2>How we get it <em>to you</em></h2></div>
    <div><p>{delivery_text(r['transit'], rname)}</p>
    <ul class="ticks" style="margin-top:18px"><li>Send the product, quantity, town and your approved artwork</li><li>Get a quote and a PDF mock-up, usually the same day</li><li>Approve with a 50% advance; we print in our own Bhiwandi factory</li><li>Dispatch by transport or courier once the balance is paid, with a GST invoice</li></ul></div>
  </div>
</section>
<section class="alt">
  <div class="wrap two">
    <div><p class="eyebrow">What to order</p><h2>Campaign <em>material</em></h2></div>
    <div>{products_table()}</div>
  </div>
</section>
<section>
  <div class="wrap two">
    <div><p class="eyebrow">FAQ</p><h2>Common <em>questions</em></h2><p class="lead">More answers on our <a href="../faq.html">FAQ page</a>.</p></div>
    <div class="faq">{faq_html(faqs)}</div>
  </div>
</section>
<section class="alt">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Rest of {e(sname)}</p><h2>Other regions of <em>{e(sname)}</em></h2></div>
    <ul class="related"><li><a href="{skey}.html">All of {e(sname)}</a></li>{siblings}</ul>
    <div class="section-head" style="margin-top:28px"><p class="eyebrow">By party</p><h2>Party umbrellas <em>we print</em></h2></div>
    <ul class="related">{parties_block(st['parties'])}</ul>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Other elections</p><h2>Upcoming elections we supply</h2></div>
    {others_block(None)}
  </div>
</section>
<section class="band dark">
  <div class="wrap">
    <p class="eyebrow">Bulk orders</p>
    <h2>Planning your campaign in {e(first_city)} or nearby?</h2>
    <p class="lead">Send the product, quantity, town, party colours and symbol. We usually reply on WhatsApp within 15 minutes.</p>
    <div class="btns"><a class="btn" href="{quote}">Send a requirement</a><a class="btn ghost" data-wa="{e(wa)}">WhatsApp us</a></div>
  </div>
</section>
"""
    return rel, page(rel, title, desc, crumbs, schemas, body)


def new_state_page(skey, st):
    rel = f"elections/{skey}.html"
    url = SITE + rel[:-5]
    sname = st["name"]
    ds = all_districts(st["divisions"])
    towns = all_towns(st["divisions"])
    title = f"Election Umbrellas & Canopies – {sname} {st['when'][-4:]}"
    top = st["top"]
    desc = f"Party-colour umbrellas, canopies and gazebos for the {sname} elections: {top} and every town. GST invoice."
    unit_pl = "talukas" if st["unit"] == "taluka" else "districts"
    faqs = [
        (f"Do you deliver election umbrellas everywhere in {sname}?",
         f"Yes. We dispatch from our Bhiwandi factory by transport or courier to every {st['unit']} of {sname}: {', '.join(ds)}. "
         "Delivery is ₹1,000 per parcel to other states; for bulk orders it is negotiable."),
        ("How long does delivery take?", delivery_text(st["transit"], sname)),
    ] + common_faqs(sname, st["script"])
    quote = f"../contact.html?topic=Bulk%20or%20B2B%20order&amp;product=Election%20material%20for%20{sname}"
    wa = f"Hi, I need election campaign umbrellas / canopies for {sname} (town: __, quantity: __)."
    area = [{"@type": "State", "name": sname}] + [{"@type": "City", "name": t} for t in towns]
    schemas = [faq_schema(faqs), {"@context": "https://schema.org", "@type": "Service",
               "name": f"Election campaign umbrellas and canopy tents in {sname}", "serviceType": "Printed election campaign material",
               "provider": provider(), "areaServed": area}]
    crumbs = [("Home", SITE), ("Election campaigns", SITE + "industries/election-campaigns"), (sname, url)]
    extra = f'<li><a href="{st["extra_link"][0]}">{e(st["extra_link"][1])}</a></li>' if st["extra_link"] else ""
    body = f"""
<section class="hero small lp-hero">
  <div class="wrap">
    <p class="crumbs"><a href="../index.html">Home</a> / <a href="../industries/election-campaigns.html">Election campaigns</a> / {e(sname)}</p>
    <p class="eyebrow">Assembly election, expected {e(st['when'])} ({st['seats']} seats)</p>
    <h1>Election Umbrellas &amp; Canopies for <em>{e(sname)}</em></h1>
    <p class="lead">{e(st['lead'])}</p>
    <div class="btns">
      <a class="btn" href="{quote}">Get a quote</a>
      <a class="btn ghost" data-wa="{e(wa)}">WhatsApp us</a>
    </div>
  </div>
</section>
<section>
  <div class="wrap two">
    <div><p class="eyebrow">Election timing</p><h2>{e(sname)} goes to the polls</h2></div>
    <div><p>{e(st['intro'])}</p><p style="margin-top:12px">{e(st['tip'])}</p><p style="margin-top:12px"><small>Dates are the expected window from public reports; the Election Commission announces the final schedule.</small></p>
    <ul class="ticks" style="margin-top:18px"><li>Candidates and their campaign teams</li><li>Party state and district units</li><li>Political campaign and BTL agencies</li><li>Independent candidates</li></ul></div>
  </div>
</section>
<section class="alt">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Every {st['unit']}</p><h2>Towns we deliver to in <em>{e(sname)}</em></h2><p>{e(st['district_note'])}</p></div>
    {district_table(st['divisions'], st['unit'])}
    <p style="margin-top:18px">Don't see your town? We deliver there too – send the town name with your enquiry.</p>
  </div>
</section>
<section>
  <div class="wrap two">
    <div><p class="eyebrow">What to order</p><h2>Campaign <em>material</em></h2></div>
    <div>{products_table()}</div>
  </div>
</section>
<section class="alt">
  <div class="wrap two">
    <div><p class="eyebrow">FAQ</p><h2>Common <em>questions</em></h2><p class="lead">More answers on our <a href="../faq.html">FAQ page</a>.</p></div>
    <div class="faq">{faq_html(faqs)}</div>
  </div>
</section>
<section class="alt">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">By party</p><h2>Party umbrellas <em>we print</em></h2><p>Colours, symbol and candidate name for every party's units and candidates.</p></div>
    <ul class="related">{parties_block(st['parties'])}{extra}</ul>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Other elections</p><h2>Upcoming elections we supply</h2></div>
    {others_block(skey)}
  </div>
</section>
<section class="band dark">
  <div class="wrap">
    <p class="eyebrow">Bulk orders</p>
    <h2>Planning your {e(sname)} campaign?</h2>
    <p class="lead">Send the product, quantity, town, party colours and symbol. We usually reply on WhatsApp within 15 minutes.</p>
    <div class="btns"><a class="btn" href="{quote}">Send a requirement</a><a class="btn ghost" data-wa="{e(wa)}">WhatsApp us</a></div>
  </div>
</section>
"""
    return rel, page(rel, title, desc, crumbs, schemas, body)


START, END = "<!-- regions:start -->", "<!-- regions:end -->"


def regions_section(skey, st):
    cards = []
    total = 0
    for r in st["regions"]:
        ds = all_districts(r["divisions"])
        total += len(ds)
        seats = f" · {r['seats']} seats" if r.get("seats") else ""
        cards.append(f'<a class="card" href="{r["slug"]}.html"><p class="label">{len(ds)} districts{seats}</p><h3>{e(r["name"])}</h3>'
                     f'<p>{e(", ".join(ds))}</p></a>')
    return (f'{START}\n<section>\n  <div class="wrap">\n    <div class="section-head"><p class="eyebrow">All {total} districts</p>'
            f'<h2>Regions and districts of <em>{e(st["name"])}</em></h2><p>Pick your region for the full list of district towns, delivery times and what to order there.</p></div>\n'
            f'    <div class="grid g3">{"".join(cards)}</div>\n  </div>\n</section>\n{END}\n')


def update_state_page(skey, st):
    f = ROOT / f"elections/{skey}.html"
    s = f.read_text(encoding="utf-8")
    block = regions_section(skey, st)
    if START in s:
        s = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n", lambda m: block, s, flags=re.S)
    else:
        # after the "Towns we deliver to" section
        m = re.search(r'<section class="alt">\s*<div class="wrap">\s*<div class="section-head"><p class="eyebrow">Small towns too</p>.*?</section>\n', s, re.S)
        if not m:
            sys.exit(f"no towns section in {f}")
        s = s[:m.end()] + block + s[m.end():]
    # every district in the Service schema
    def fix_schema(m):
        data = json.loads(m.group(1))
        if data.get("@type") != "Service":
            return m.group(0)
        keep = [a for a in data["areaServed"] if a.get("@type") != "AdministrativeArea"]
        ds = [d for r in st["regions"] for d in all_districts(r["divisions"])]
        data["areaServed"] = keep + [{"@type": "AdministrativeArea", "name": f"{d} district"} for d in ds]
        return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_schema, s)
    s = fix_others(s, skey)
    f.write_text(s, encoding="utf-8")


def fix_others(s, skey):
    return re.sub(r'(<p class="eyebrow">Other elections</p><h2>Upcoming elections we supply</h2></div>\n    )<ul class="related">.*?</ul>',
                  lambda m: m.group(1) + others_block(skey), s, flags=re.S)


def update_sitemap(rels):
    f = ROOT / "sitemap.xml"
    s = f.read_text(encoding="utf-8")
    for rel in rels:
        loc = SITE + rel[:-5]
        line = f"  <url><loc>{loc}</loc><lastmod>{TODAY}</lastmod></url>"
        if f"<loc>{loc}</loc>" in s:
            s = re.sub(rf"  <url><loc>{re.escape(loc)}</loc><lastmod>[^<]*</lastmod></url>", line, s)
        else:
            s = s.replace("</urlset>", line + "\n</urlset>")
    f.write_text(s, encoding="utf-8")


def main():
    written = []
    for skey, st in STATES.items():
        for r in st["regions"]:
            rel, out = region_page(skey, st, r)
            (ROOT / rel).write_text(out, encoding="utf-8")
            written.append(rel)
        update_state_page(skey, st)
    for skey, st in NEW_STATES.items():
        rel, out = new_state_page(skey, st)
        (ROOT / rel).write_text(out, encoding="utf-8")
        written.append(rel)
    # Tamil Nadu page: only its "Other elections" links
    tn = ROOT / "elections/tamil-nadu.html"
    tn.write_text(fix_others(tn.read_text(encoding="utf-8"), "tamil-nadu"), encoding="utf-8")
    changed = written + [f"elections/{k}.html" for k in list(STATES) + ["tamil-nadu"]]
    update_sitemap(changed)
    print("pages written:", len(written))
    subprocess.run([sys.executable, str(ROOT / "tools/add-hero-galleries.py")], check=True)


if __name__ == "__main__":
    main()
