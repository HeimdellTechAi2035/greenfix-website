# -*- coding: utf-8 -*-
"""
GreenFix Exterior Care — static site generator.

This is a local authoring tool, not a runtime dependency. It renders plain
.html files from the data tables below; nothing here executes at Netlify
deploy time (netlify.toml build.command is empty, publish = "."). Run:

    python scripts/build_site.py

from the repo root to (re)generate every page listed in SERVICES, SECTORS,
plus index.html, about-greenfix.html and before-after.html.
"""
import json
import os
import re
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DOMAIN = "https://greenfixexterior-care.co.uk"
BUSINESS_NAME = "GreenFix"
PHONE_DISPLAY = "03330 411938"
PHONE_TEL = "+443330411938"
EMAIL = "admin@greenfixexterior-care.co.uk"
WINTER_PATH = "/winter-property-maintenance-preston"
GRITTING_SERVICE = "Salt Spreading & Gritting"
GRITTING_HERO = "/assets/gritting-push-spreader-driveway"
RESEALING_PATH = "/window-door-resealing-preston"
WINTER_SERVICE = "Winter Property Maintenance"
DRAINAGE_SERVICE = "Blocked Drains & Drainage"
RESEALING_SERVICE = "Window & Door Resealing"
WINTER_QUOTE = f"/?service={quote(WINTER_SERVICE)}#quote-form"
GRITTING_QUOTE = f"/?service={quote(GRITTING_SERVICE)}#quote-form"
GRITTING_WHATSAPP = "mailto:admin@greenfixexterior-care.co.uk?subject=" + quote("Gritting quote") + "&body=" + quote("Hi GreenFix, please can I get a gritting quote? Site or home postcode: ")  # name kept; now an email link
ADDRESS_LOCALITY = "Preston"
ADDRESS_REGION = "Lancashire"
# Towns confirmed by the owner: Penwortham, Fulwood and Leyland on 2 Oct 2026;
# Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale
# on 27 Nov 2026. Do not add towns that are not in this list.
AREA_SERVED = [
    "Preston", "Penwortham", "Fulwood", "Leyland",
    "Cottam", "Ingol", "Lea", "Ashton-on-Ribble",
    "Hutton", "Longton", "Walton-le-Dale",
]
AREA_SERVED_TEXT = (
    "Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, "
    "Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale"
)
FOUNDED = "2026"
INSURANCE = "Fully Insured"
WASTE_CARRIER = "Environment Agency registered Waste Carrier"
TRAINED = "Fully trained, experienced team"
FACEBOOK = "https://www.facebook.com/profile.php?id=61589641812157"
LINKEDIN = "https://www.linkedin.com/company/greenfix-exterior-care/"
TIKTOK = "https://www.tiktok.com/@greenfixpreston"
LOGO_IMG = "assets/greenfix-property-care.svg"
OG_IMAGE = "hero-commercial-grounds-1200.jpg"
LEGAL_NAME = "Greenfix Exterior Care Ltd"
COMPANY_NUMBER = "17241761"
COMPANIES_HOUSE_URL = (
    "https://find-and-update.company-information.service.gov.uk/company/"
    + COMPANY_NUMBER
)

# Geo/map data — sourced from the live Google Business Profile listing for
# "greenfix exterior care" so the embed, schema geo and Maps link all agree
# with each other and with GBP (a real E-E-A-T/local-SEO consistency signal).
STREET_ADDRESS = "11 Lower Croft"
# Visible NAP. Penwortham is the registered-office locality on the Companies
# House record for this address; schema locality stays Preston (see 4A).
DISPLAY_ADDRESS = "11 Lower Croft, Penwortham, Preston PR1 9DJ"
POSTAL_LOCALITY = "Preston"
POSTAL_CODE = "PR1 9DJ"
HOURS_DISPLAY = "Monday - Friday, 9:00am - 5:00pm; Saturday, 9:00am - 3:30pm (12:00-1:00pm lunch); Sunday closed"
OPENING_HOURS_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
OPENING_HOURS_SPEC = [
    {"@type": "OpeningHoursSpecification",
     "dayOfWeek": OPENING_HOURS_DAYS,
     "opens": "09:00", "closes": "12:00"},
    {"@type": "OpeningHoursSpecification",
     "dayOfWeek": OPENING_HOURS_DAYS,
     "opens": "13:00", "closes": "17:00"},
]
OPENING_HOURS_SPEC.extend([
    {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Saturday"], "opens": "09:00", "closes": "12:00"},
    {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Saturday"], "opens": "13:00", "closes": "15:30"},
])
GEO_LATITUDE = "53.77025605"
GEO_LONGITUDE = "-2.69715175"
GOOGLE_MAPS_CID = "7185723301089874500"
GOOGLE_MAPS_SHARE_URL = f"https://www.google.com/maps?cid={GOOGLE_MAPS_CID}"
GOOGLE_MAPS_EMBED_SRC = (
    "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d2360.157296838098"
    "!2d-2.7206403999999997!3d53.7332732!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1"
    "!3m3!1m2!1s0x922e72176a362ef%3A0x63b8d1454fb59244!2sgreenfix%20exterior%20care"
    "!5e0!3m2!1sen!2suk!4v1785751584980!5m2!1sen!2suk"
)

COMPLAINTS_STEPS = [
    ("Contact us", f"Call {PHONE_DISPLAY}, or email {EMAIL}, as soon as possible after noticing the issue. Please describe the problem and include photos if you can."),
    ("We respond within 24 hours", "We'll acknowledge your complaint and arrange to inspect the work, in person or from photos."),
    ("We put it right", "Where we're at fault, we return to correct the work at no extra charge, on a timeframe agreed directly with you."),
    ("If we can't agree a resolution", "You can raise the matter with the Citizens Advice consumer service or your local Trading Standards office for independent advice."),
]

BUSINESS_ID = f"{DOMAIN}/#business"

# ---------------------------------------------------------------------------
# Cluster / nav definitions
# ---------------------------------------------------------------------------

CLUSTERS = [
    {
        "key": "grounds",
        "label": "Grounds & Garden Care",
        # Nav group, not its own page. Breadcrumb item points at the homepage section.
        "path": "/#grounds-garden-care",
        "slugs": ["grounds-maintenance", "garden-maintenance", "lawn-mowing",
                  "hedge-trimming", "weed-control", "garden-tidy-ups",
                  "window-cleaning", "internal-window-cleaning", "external-window-cleaning"],
    },
    {
        "key": "repairs",
        "label": "Repairs & Maintenance",
        "path": "/#repairs-and-maintenance",
        "slugs": ["exterior-structural-repairs", "repairs-and-maintenance",
                  "brick-repointing", "lime-repointing", "brick-repairs", "stone-repairs",
                  "garden-wall-repairs",
                  "fence-repairs", "fence-panel-replacement", "gate-repairs", "patio-repairs",
                  "paving-repairs", "slab-relaying", "roof-tile-repairs", "chimney-repairs",
                  "lintel-replacement",
                  "drain-repairs", "drainage-repairs", "window-repairs",
                  "door-repairs", "porch-repairs", "porch-roof-repairs",
                  "residential-property-maintenance",
                  "planned-preventative-maintenance", "drone-property-inspections"],
    },
]

# Same pattern: category labels that live as homepage sections, not standalone URLs.
SECTORS_CRUMB_PATH = "/#sectors-we-work-with"
AREAS_CRUMB_PATH = "/#areas-we-cover"

SECTORS = [
    ("commercial-maintenance.html", "Commercial Maintenance"),
    ("factory-warehouse-grounds-maintenance.html", "Factories & Warehouses"),
    ("care-home-grounds-maintenance-preston.html", "Care Homes"),
    ("church-grounds-maintenance-preston.html", "Churches"),
    ("estate-grounds-maintenance-lancashire.html", "Estates & Heritage Grounds"),
    ("event-venue-grounds-maintenance-preston.html", "Events & Venues"),
    ("school-nursery-grounds-maintenance-preston.html", "Schools & Nurseries"),
    ("pub-restaurant-grounds-maintenance-preston.html", "Pubs & Restaurants"),
    ("shop-retail-exterior-maintenance-preston.html", "Shops & Retail Units"),
]

# ---------------------------------------------------------------------------
# SERVICES — the 21 final GBP-aligned URLs + window-cleaning (owner-approved extra)
# Each entry:
#   slug, cluster, h1, tagline, price, price_note, meta_title, meta_description,
#   intro, cards (title, text)x4, faqs (q,a)x3-5, related (slugs), schema_desc
# ---------------------------------------------------------------------------

SERVICES = [
    # ---------------- Grounds & Garden Care ----------------
    dict(
        slug="grounds-maintenance", cluster="grounds",
        h1="Grounds Maintenance in Preston",
        tagline="Regular contract grounds care for larger plots, estates and business premises",
        price="From £40", price_note="per visit, guide price only",
        meta_title="Grounds Maintenance Preston | Commercial &amp; Residential | GreenFix",
        meta_description="Grounds maintenance in Preston for estates, business premises and larger plots. Scheduled visits, one point of contact. From £40.",
        intro="GreenFix provides scheduled grounds maintenance for larger residential plots, managed estates, and business premises across Preston. Where garden maintenance covers a single household garden, grounds maintenance is built for bigger areas and ongoing contracts: communal grounds, verges, car park borders, and multi-visit schedules where one point of contact and consistent standards matter more than a one-off visit.",
        cards=[
            ("Scheduled Visits", "Weekly, fortnightly or monthly rounds set up to suit your grounds and the growing season, not a one-size-fits-all schedule."),
            ("One Point of Contact", "A single contact for multi-site or multi-visit contracts, so nothing gets lost between different teams or subcontractors."),
            ("Communal & Managed Areas", "Verges, borders, communal lawns, and shared grounds kept consistently tidy for residents, tenants, staff and visitors."),
            ("Fully Insured Contractor", f"{INSURANCE} and {WASTE_CARRIER}, so green waste is removed and disposed of properly on every visit."),
        ],
        faqs=[
            ("What's the difference between grounds maintenance and garden maintenance?",
             "Grounds maintenance is built for larger or managed sites — estates, business premises, communal areas — usually on a scheduled contract. Garden maintenance is for a single household garden. Call us if you're not sure which fits your site; we'll point you the right way."),
            ("Can you set up a regular contract?",
             "Yes. We can agree a weekly, fortnightly or monthly schedule and keep to it, with one point of contact for the whole contract."),
            ("Do you cover multiple sites for the same client?",
             "Yes. We regularly work with clients who manage more than one site or plot, keeping standards and scheduling consistent across all of them."),
            ("What's included in a typical visit?",
             "Grass cutting, edging, hedge and border upkeep, and general tidying of communal or grounds areas. Tell us what your site needs and we'll quote accordingly."),
        ],
        related=["garden-maintenance", "lawn-mowing", "hedge-trimming", "repairs-and-maintenance"],
        schema_desc="Scheduled grounds maintenance contracts for estates, managed sites and business premises across Preston.",
    ),
    dict(
        slug="garden-maintenance", cluster="grounds",
        h1="Garden Maintenance in Preston",
        tagline="Regular, reliable garden care for your home",
        price="From £40", price_note="per visit, guide price only",
        meta_title="Garden Maintenance &amp; Garden Services in Preston | From £40 | GreenFix",
        meta_description="Local garden maintenance in Preston, Penwortham, Fulwood and Leyland. Mowing, edging, weeding, hedges and green waste removed. Regular or one-off visits from £40. Free quote.",
        intro="GreenFix keeps residential gardens tidy, healthy and under control across Preston. That covers the everyday jobs that keep a garden looking cared-for between the bigger seasonal work: mowing and edging, weeding beds and borders, light pruning, and general upkeep. Book a one-off visit or set up a regular round — whichever suits how you use your garden.",
        local_section={
            "heading": "Local garden maintenance across Preston",
            "paragraphs": [
                "We're based at Lower Croft in Penwortham (PR1), so most of our regular rounds are a short drive away: Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton, Walton-le-Dale and Ribbleton, across the wider Preston area (PR1–PR5, PR25, PR26).",
                "Typical jobs on a Preston round: lawn mowing and edging, weeding beds and borders, hedge and shrub trimming, leaf clearance in autumn, and taking every bag of green waste away with us.",
            ],
            "points": [
                "Regular fortnightly or monthly rounds, or a single visit",
                "Guide price from £40 per visit, fixed quote before we start",
                "Fully insured",
                "Environment Agency registered waste carrier",
            ],
        },
        cards=[
            ("Regular or One-Off", "Set up a fortnightly or monthly round, or book a single visit when your garden needs bringing back under control."),
            ("Lawns, Beds & Borders", "Mowing, edging, weeding and light pruning to keep the whole garden looking after itself between visits."),
            ("Seasonal Adjustments", "Visit frequency and jobs adjusted through the growing season, so summer growth and autumn tidy-ups are both covered properly."),
            ("Green Waste Removed", f"All cuttings and garden waste taken away and disposed of responsibly — we're a {WASTE_CARRIER}."),
        ],
        faqs=[
            ("Do I need to be in for a garden maintenance visit?",
             "No. As long as we can access the garden safely, most regular garden maintenance visits don't need you to be home."),
            ("Can you take away the cuttings and waste?",
             f"Yes. We remove all garden waste from every visit and dispose of it properly as a {WASTE_CARRIER}."),
            ("What's the difference between this and a garden tidy-up?",
             "Garden maintenance is ongoing upkeep — regular visits that keep an already-reasonable garden looking good. A garden tidy-up is a one-off reset for a garden that's become overgrown or neglected."),
            ("How often should I book a visit?",
             "Most gardens do well on a fortnightly or monthly round through spring and summer, less often over winter. We'll suggest a schedule based on your garden when we quote."),
            ("Which areas of Preston do you cover for garden maintenance?",
             "Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale. Ribbleton is covered as well. If you're nearby and not listed, call and ask."),
            ("How much does garden maintenance cost in Preston?",
             "Visits start from around £40 for a standard residential garden. The price depends on size, how much work is needed and how often we visit. We give a fixed quote first."),
            ("Do you do one-off garden clearances as well as regular maintenance?",
             "Yes. For an overgrown garden we do a one-off tidy-up first, then you can move onto a regular round if you want."),
            ("Are you insured?",
             "Yes, we are fully insured and we're an Environment Agency registered waste carrier."),
        ],
        related=["lawn-mowing", "hedge-trimming", "weed-control", "garden-tidy-ups", "grounds-maintenance"],
        schema_desc="Regular and one-off garden maintenance for homeowners across Preston, including mowing, edging, weeding and seasonal upkeep.",
    ),
    dict(
        slug="lawn-mowing", cluster="grounds",
        h1="Lawn Mowing and Grass Cutting in Preston",
        tagline="Grass cutting and lawn mowing, with edging included",
        price="From £20", price_note="per cut, guide price only",
        meta_title="Lawn Care, Mowing & Grass Cutting Preston | From £20 | GreenFix",
        meta_description="Lawn mowing and grass cutting in Preston. Regular cuts or a one-off, with edging included. From £20 per cut.",
        intro="Grass cutting and lawn mowing are the same GreenFix service across Preston: from a single overdue cut to a regular weekly or fortnightly round through the growing season. Every cut includes edging so borders and paths stay crisp, and we adjust blade height and frequency as the season changes — shorter, more frequent cuts in peak growth, longer intervals when growth slows.",
        cards=[
            ("Regular Grass Cutting", "Weekly or fortnightly grass cutting booked in through spring and summer, so you're never chasing an overgrown lawn."),
            ("Edging Included", "Every mow includes edging along borders, paths and driveways for a genuinely finished look."),
            ("One-Off Cuts", "Lawn got away from you? We can bring an overgrown lawn back under control with a first cut, then set up a regular round from there."),
            ("Clippings Handled", "Grass clippings collected and removed as standard, so you're not left to rake and bag them up yourself."),
        ],
        faqs=[
            ("How often should my lawn be cut?",
             "Weekly during peak growth (spring/early summer), fortnightly is usually enough the rest of the season. We'll recommend a schedule when we see your lawn."),
            ("Can you cut a very overgrown lawn?",
             "Yes. Very long or overgrown grass may need a first cut at a higher blade height before we can get it down to a normal length, but we handle this as standard."),
            ("Do you take the clippings away?",
             "Yes, clippings are collected and removed as part of the service."),
            ("Is edging included in the price?",
             "Yes, every cut includes edging along borders, paths and driveway edges."),
            ("Is grass cutting the same as lawn mowing?",
             "Yes. Grass cutting and lawn mowing are the same service. We cut the lawn, edge it and take the clippings away, as a regular round or a one-off, from £20 per cut as a guide price."),
        ],
        related=["garden-maintenance", "hedge-trimming", "garden-tidy-ups", "weed-control"],
        schema_desc="Regular and one-off lawn mowing and grass cutting, with edging included, for homes across Preston. From £20 per cut.",
    ),
    dict(
        slug="hedge-trimming", cluster="grounds",
        h1="Hedge Trimming in Preston",
        tagline="Neat, healthy hedges cut to shape",
        price="From £40", price_note="per visit, guide price only",
        meta_title="Hedge Trimming &amp; Pruning Preston | From £40 | GreenFix",
        meta_description="Professional hedge trimming in Preston. Shaping, height reduction and waste removal, one-off or seasonal. From £40.",
        intro="Hedge trimming in Preston is a cut to a clean line, with the cuttings taken away. GreenFix trims and shapes hedges from a routine seasonal cut to bringing an overgrown or misshapen hedge back under control. We reduce height and width where you want that. A straightforward trim starts from £40 as a guide price. The final figure depends on the length, the height and access, and is confirmed after a free look.",
        cards=[
            ("Shaping & Height Reduction", "Hedges cut to a clean, level line, with height and width brought back under control where they've grown out."),
            ("Right Time of Year", "We time cuts sensibly through the growing season and take care around nesting birds in spring, in line with standard good practice."),
            ("All Hedge Types", "Conifer, privet, beech, laurel and mixed boundary hedges — different growth habits, same tidy finish."),
            ("Waste Cleared Away", f"All cuttings removed and disposed of properly — we're a {WASTE_CARRIER}."),
        ],
        sections=[
            {
                "heading": "What a hedge trim includes",
                "paragraphs": [
                    "A hedge trim is the cut itself, not a redesign of the garden. We cut the face and top to an even line, take the sides back where the hedge has spread, and reduce the height where you have asked for that. Cuttings are cleared and taken away. GreenFix is an Environment Agency registered waste carrier, so the waste is not left in bags for you to sort out.",
                    "The guide price is from £40 per visit. That is the starting point for a straightforward hedge, not a fixed quote for every boundary. A short front hedge is a smaller job than a tall run along the back of a garden, or a hedge that has not been cut for years. We confirm the price after a free look.",
                ],
            },
            {
                "heading": "When to trim, and nesting birds",
                "paragraphs": [
                    "Most hedges are best cut in late spring or early summer, and again in early autumn. Fast-growing hedges such as privet or leylandii may need two or three trims a year to stay tidy. Slower hedges such as beech or yew often need one good cut a year. We advise on timing for your hedge when we quote.",
                    "Many hedges are used by nesting birds. It is an offence under UK law to damage or destroy an active nest, so we check before cutting and we leave an active nest alone. Through the main nesting season, roughly March to August, anything more than a careful light trim waits until the nest is clear. That is the same advice as on our hedge timing article.",
                ],
                "html": '<p>Read <a href="/blog/best-time-of-year-to-trim-hedges">when to trim hedges</a>.</p>',
            },
            {
                "heading": "Overgrown hedges and tall hedges",
                "paragraphs": [
                    "An overgrown hedge is usually brought back in stages. Cutting a neglected hedge hard in one go can leave bare wood that is slow to green up. We reduce height and width gradually where a single hard cut would damage the plant.",
                    "Tell us how tall the hedge is and how we get to it, including whether there is room to work from your side. We do not give a fixed time until we have seen the hedge. The visit length depends on the size of the hedge and the access.",
                ],
            },
        ],
        faqs=[
            ("What time of year should hedges be trimmed?",
             "Most hedges benefit from a cut in late spring or early summer and again in early autumn. We'll advise on timing for your specific hedge type when we quote."),
            ("How much does hedge trimming cost?",
             "From £40 per visit as a guide price. The final price depends on the length and height of the hedge, how overgrown it is, and access, and is confirmed after a free look."),
            ("How long does hedge trimming take?",
             "It depends on the size of the hedge and how easy it is to reach. We tell you what to expect when we quote. We do not give a fixed time until the hedge has been seen."),
            ("Can you reduce the height of an overgrown hedge?",
             "Yes. Height reduction is a common job. We bring overgrown hedges back down gradually where a hard cut all at once could damage the hedge."),
            ("Do you check for nesting birds?",
             "Yes. We check before cutting and leave an active nest alone. Through the main nesting season, roughly March to August, we keep work to a careful light trim until the nest is clear."),
            ("Do you remove the cuttings?",
             "Yes, all hedge cuttings and waste are cleared away and disposed of after every visit."),
            ("Can you set up a regular hedge trimming schedule?",
             "Yes. Hedge trimming can be booked on its own from £40, added to a garden maintenance round, or included in the monthly plans. Silver is £59 a month and Gold is £79 a month. Silver and Gold are fortnightly visits. Silver adds hedge trimming for up to 3 hedges."),
            ("Which hedges can you trim?",
             "Conifer, privet, beech, laurel, leylandii and mixed boundary hedges. The finish is a clean line; the timing depends on how fast that hedge grows."),
        ],
        related=["garden-maintenance", "lawn-mowing", "garden-tidy-ups", "weed-control"],
        extra_related=[("/garden-maintenance-subscription", "Monthly Garden Maintenance Plans")],
        schema_desc="Hedge trimming, shaping and height reduction with waste removal, for homes across Preston. From £40 per visit.",
    ),
    dict(
        slug="garden-tidy-ups", cluster="grounds",
        h1="Garden Tidy-Ups and Garden Clearance in Preston",
        tagline="A full reset for an overgrown or neglected garden",
        price="From £80", price_note="per visit, guide price only",
        meta_title="Garden Clearance & Tidy-Ups Preston | From £80 | GreenFix",
        meta_description="Garden clearance and tidy-ups in Preston for overgrown gardens. Cutting back, weeding, mowing and waste taken away. From £80.",
        intro="Garden clearance and a garden tidy-up are the same one-off reset, from £80 per visit (guide price only), not a routine visit. It is for gardens that have been left, overgrown, or that need bringing back under control before regular maintenance can take over. We clear overgrown beds, cut back shrubs and brambles, remove weeds, and take away everything we clear, leaving a garden that is manageable again. The final price depends on the size of the garden and how much work is needed, and is confirmed after a free assessment.",
        sections=[{'heading': 'What a garden tidy-up includes', 'paragraphs': ['The guide price is from £80 per visit. That is the starting point for a straightforward tidy-up, not a fixed quote. Garden size, access and how much work is actually needed all change the price. Nothing on this site is a fixed quote until the job has been seen, and the figure is confirmed after a free assessment.', 'On the visit we clear overgrown beds, cut back shrubs and brambles, remove weeds, and take away everything that is cleared. Beds, borders and lawns are cut back as a full reset rather than a partial tidy. The growth this service already covers is brambles, self-seeded growth, dead plants and overgrown shrubs, plus weeds in beds and borders.', 'An overgrown garden usually has several of those problems at once. Grass may be too long for a normal mow. Beds can be lost under weeds and self-seeded growth. Shrubs may have spread well beyond their space, and debris can have built up. A standard fortnightly maintenance visit is not the right first step when there is that much to do. The tidy-up is the reset for that situation.', 'Most gardens can be reset in a single visit. A very large or badly overgrown garden may need a second visit, including where the lawn has to be brought back to a manageable length over more than one cut. We confirm that after a free look, once you have told us the current state of the garden.', 'Green waste, cuttings and cleared material are removed and disposed of properly. GreenFix is an Environment Agency registered waste carrier, so what we clear is not left in bags for you to sort out.']}, {'heading': 'Typical tidy-up jobs', 'paragraphs': ['People ask for a tidy-up when a garden has been neglected, after a house move, or when it has been left unattended for a long time. In Fulwood the same one-off visit is used between tenancies. The work is available across Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale.', 'Depending on the garden, a tidy-up can include cutting back brambles and overgrown shrubs, clearing weeds from beds and borders, cutting back self-seeded growth and dead plants, and bringing an overgrown lawn back to a length that can be mowed. If the grass is too long for a single pass, that can take more than one cut. What is cut is taken away rather than left in piles.', 'Once the garden is manageable, regular garden maintenance is the ongoing upkeep: mowing, edging, weeding beds and borders, light pruning and seasonal work, from £40 a visit as a guide. Lawn mowing on its own starts from £20 a cut, with edging included. Hedge trimming starts from £40. Those are separate jobs with their own guide prices, quoted before work starts.'], 'html': '<p>See <a href="/garden-maintenance">garden maintenance</a>, <a href="/lawn-mowing">lawn mowing</a> and <a href="/hedge-trimming">hedge trimming</a>.</p>'}, {'heading': 'How quoting works', 'paragraphs': ['Call 03330 411938, or use the quote form. Tell us the current state of the garden: which of the beds, the lawn and the shrubs need work, and how we get into the garden. We respond within 24 hours.', 'If you have photos, email them to admin@greenfixexterior-care.co.uk for a faster quote. We respond the same day when photos are sent that way. The from £80 price is the starting point for a straightforward tidy-up. Most jobs are quoted individually, because the size of the garden and the amount of clearing change the time on site.', 'A preferred date on the form is not a guaranteed slot. We call or text to confirm a visit before it is booked. Prices shown are guide prices only.']}, {'heading': 'Areas we cover', 'paragraphs': ['GreenFix visits the property. Garden tidy-ups and garden clearance are carried out in Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale. The registered office is 11 Lower Croft, Penwortham, Preston PR1 9DJ. There is no customer reception at that address.'], 'local': True, 'html': '<p>Local pages: <a href="/penwortham">Penwortham</a>, <a href="/fulwood">Fulwood</a>, <a href="/leyland">Leyland</a>, <a href="/cottam">Cottam</a>, <a href="/ingol">Ingol</a>, <a href="/lea">Lea</a>, <a href="/ashton-on-ribble">Ashton-on-Ribble</a>, <a href="/hutton">Hutton</a>, <a href="/longton">Longton</a> and <a href="/walton-le-dale">Walton-le-Dale</a>.</p>'}, {'heading': 'After the tidy-up', 'paragraphs': ['Many clients book a one-off tidy-up first and then move onto a regular garden maintenance round once the garden is back under control. The initial reset is the heavy work. The regular visit is what keeps the garden that way afterwards.', 'Monthly garden maintenance plans are paid monthly. They are set up by Direct Debit, with no contract lock-in, and you can cancel any time. The Lawn package is £39 a month for an average-sized garden: fortnightly lawn mowing and edging, with cuttings cleared. Silver is £59 a month and Gold is £79 a month. Silver and Gold are fortnightly visits. Silver adds hedge trimming (up to 3 hedges). Gold adds weeding of beds and borders, and seasonal tidy-ups are included in Gold.', 'A garden that has been left still starts with the one-off tidy-up from £80. The monthly plans are for keeping a garden that is already in reasonable shape.'], 'html': '<p><a href="/garden-maintenance-subscription">See monthly garden maintenance plans</a>.</p>'}],
        cards=[
            ("Full Garden Reset", "Overgrown beds, borders and lawns cleared and cut back in a single visit, not a partial tidy."),
            ("Cutting Back & Clearing", "Brambles, self-seeded growth, dead plants and overgrown shrubs cut back and cleared."),
            ("All Waste Removed", f"Everything we clear is taken away and disposed of responsibly — we're a {WASTE_CARRIER}, so nothing is left in bags for you to sort out."),
            ("A Fresh Starting Point", "Once a garden's been reset, we can set up a regular garden maintenance round to keep it that way."),
        ],
        faqs=[('How is this different from garden maintenance?', "A garden tidy-up is a one-off deep clear for a garden that's become overgrown or neglected. Garden maintenance is the regular, ongoing upkeep that keeps a garden looking good once it's already in reasonable shape."), ('Do you take away everything you clear?', "Yes. All green waste, cuttings and cleared material is removed and disposed of properly — we're a Environment Agency registered Waste Carrier."), ('Can you deal with a very overgrown or neglected garden?', "Yes, this is exactly the job a garden tidy-up is for. Tell us the current state of the garden when you call and we'll quote accordingly."), ('Can I set up regular maintenance after the tidy-up?', 'Yes, many clients book a one-off tidy-up first and then move onto a regular garden maintenance round once the garden is back under control.'), ('How much does a garden tidy-up cost?', 'From £80 per visit as a guide price. The final price depends on the size of the garden and how much needs clearing, and is confirmed after a free assessment. Most jobs are quoted individually.'), ('Which areas do you cover for garden tidy-ups and garden clearance?', 'Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale.'), ('Is garden clearance the same as a garden tidy-up?', 'Yes. Garden clearance is the same one-off service as a garden tidy-up, from £80 per visit as a guide price. The final price depends on the size of the garden and how much needs clearing, and is confirmed after a free assessment.'), ('How do I get a quote?', 'Call 03330 411938, or use the quote form on this site. We respond within 24 hours. Email photos of the garden to admin@greenfixexterior-care.co.uk if you have them, for a faster quote. We respond the same day when photos are sent that way.'), ('Can you tidy a garden between tenancies?', 'Yes. One-off garden tidy-ups start from £80, including between tenancies.'), ('Will a tidy-up take more than one visit?', 'Most gardens are reset in a single visit. A very large or badly overgrown garden may need a second visit. We confirm that after a free look.'), ('Can I move onto a monthly plan afterwards?', 'Yes. Many clients book a one-off tidy-up first and then move onto a regular garden maintenance round. Monthly plans are paid monthly and you can cancel any time. Lawn is £39 a month for fortnightly visits. Silver is £59 a month and Gold is £79 a month, and Silver and Gold are fortnightly visits.')],
        related=["garden-maintenance", "lawn-mowing", "hedge-trimming"],
        extra_related=[("/garden-maintenance-subscription", "Monthly Garden Maintenance Plans")],
        schema_desc="One-off garden tidy-ups and garden clearance from £80 per visit for overgrown or neglected gardens across Preston and the surrounding towns we cover. Guide price only.",
    ),
    dict(
        slug="window-cleaning", cluster="grounds",
        h1="Window Cleaning in Preston",
        tagline="Domestic and commercial window cleaning",
        price="Free Quote", price_note="price depends on property size and frequency",
        meta_title="Window Cleaning Preston | Homes & Businesses | GreenFix",
        meta_description="Domestic and commercial window cleaning in Preston, inside and out. Regular rounds or one-off cleans, frames and sills included. Free quote.",
        intro="GreenFix provides window cleaning for homes and businesses across Preston, as a regular round or a one-off clean. Frames and sills are cleaned as standard, not just the glass, so you get a genuinely finished result rather than streak-free panes surrounded by grubby frames.",
        cards=[
            ("Domestic Rounds", "Regular monthly or fortnightly window cleaning for houses, or a one-off clean when you need it."),
            ("Commercial Window Cleaning", "Shopfronts, offices and commercial premises cleaned on a schedule that fits your trading hours."),
            ("Frames & Sills Included", "We clean frames and sills as part of every visit, not just the glass."),
            ("Reliable Scheduling", "Set up a regular round and we turn up when we say we will — no chasing needed."),
        ],
        faqs=[
            ("Do you offer regular window cleaning rounds?",
             "Yes, monthly or fortnightly rounds are available, as well as one-off cleans."),
            ("Do you clean commercial and shop windows?",
             "Yes, we clean shopfronts, office windows and commercial premises as well as domestic homes."),
            ("How much does window cleaning cost?",
             "Pricing depends on property size and how often you'd like it done. Call for a free, no-obligation quote."),
            ("Is this the same as window repairs?",
             "No — window cleaning is cleaning the glass, frames and sills. If a window itself is damaged, stuck, or the glazing seal has failed, see our window repairs page instead."),
        ],
        related=["external-window-cleaning", "internal-window-cleaning", "window-repairs"],
        schema_desc="Domestic and commercial window cleaning across Preston, regular rounds or one-off cleans.",
    ),
    # ---------------- Repairs & Maintenance ----------------
    dict(
        slug="exterior-structural-repairs", cluster="repairs",
        h1="Exterior Structural Repairs in Preston, Penwortham, Fulwood and Leyland",
        tagline="Masonry, walls and structural brickwork put right",
        price="Quotation Required", price_note="every structural job is assessed individually",
        meta_title="Exterior Structural Repairs Preston | GreenFix",
        meta_description="Exterior structural repairs in Preston, Penwortham, Fulwood and Leyland. Cracked brickwork, masonry and garden walls surveyed and quoted. Free quote.",
        intro="Exterior structural repairs cover cracked or failing brickwork, leaning or unstable garden walls, and other masonry problems on the outside of a property, for homes and businesses in Preston, Penwortham, Fulwood and Leyland. Every job is assessed on site and quoted individually — there is no fixed guide price. Call 03330 411938 or request a free quote and we respond within 24 hours.",
        local_section={
            "heading": "Local exterior structural repairs across Preston",
            "paragraphs": [
                "We're based at Lower Croft in Penwortham (PR1), so most structural repairs are a short drive away: Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton, Walton-le-Dale and Ribbleton, across the wider Preston area (PR1–PR5, PR25, PR26).",
                "Typical jobs: cracked, spalled or unstable brickwork assessed and repaired, and leaning, cracked or partially collapsed garden and boundary walls looked at before any work starts. If you already know the job is repointing, a few damaged bricks, or a defined garden wall repair, those pages have guide prices.",
            ],
            "points": [
                "Free site assessment and a written quote before work starts",
                "Brickwork, masonry and garden wall repairs, quoted individually",
                "Fully insured",
                "Environment Agency registered waste carrier",
            ],
        },
        cards=[
            ("Free Site Assessment", "We visit, assess the extent of the issue, and explain what's actually needed before any work starts."),
            ("Brickwork & Masonry", "Cracked, spalled or unstable brickwork assessed and repaired to restore both appearance and structural integrity."),
            ("Garden & Boundary Walls", "Leaning, cracked or partially collapsed walls assessed for safe, lasting repair."),
            ("Clear, Honest Quotes", "A written quote before any work begins, so you know exactly what you're agreeing to."),
        ],
        faqs=[
            ("Why is this quotation-only rather than a fixed price?",
             "Structural repairs vary enormously in scope — a hairline crack and a partially collapsed wall are very different jobs. We assess each one individually so the quote actually reflects the work needed."),
            ("Do you do a free assessment?",
             "Yes, we'll visit, assess the issue, and provide a written quote before any work starts."),
            ("What's the difference between this and brick repairs or garden wall repairs?",
             "This page is for bigger or less clear-cut structural issues that need assessing first. If you already know it's specifically a repointing job, a few damaged bricks, or a garden wall repair, those pages have guide prices to start from."),
            ("Is this covered by insurance?",
             f"We hold {INSURANCE} for all work we carry out. Whether a specific repair is covered by your own buildings insurance depends on your policy and the cause of the damage."),
            ("Which areas of Preston do you cover for exterior structural repairs?",
             "Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale. Ribbleton is covered as well. If you're nearby and not listed, call and ask."),
            ("How do I get a quote for exterior structural repairs?",
             "Call 03330 411938 or use the quote form. We'll visit, assess the issue, and provide a written quote before any work starts. We respond within 24 hours."),
            ("Do you offer lime repointing for older brickwork?",
             "Yes. Lime repointing is a separate service for older, softer brickwork, quoted after a free assessment. Standard brick repointing has a guide price from £30 per m². See our lime repointing and brick repointing pages."),
            ("Do you repair porches as well?",
             "Yes. Porch repairs are a separate service for homes and businesses across Preston, quoted after a free assessment. See our porch repairs page."),
        ],
        related=["brick-repairs", "stone-repairs", "brick-repointing", "lime-repointing", "chimney-repairs", "lintel-replacement", "garden-wall-repairs", "porch-repairs", "repairs-and-maintenance"],
        schema_desc="Structural brickwork, masonry and garden wall repair assessment and quotation across Preston, Penwortham, Fulwood and Leyland.",
    ),
    dict(
        slug="repairs-and-maintenance", cluster="repairs",
        h1="Repairs and Maintenance in Preston",
        tagline="General exterior upkeep, from small fixes to ongoing contracts",
        price="Quotation Required", price_note="scope varies job to job",
        meta_title="Repairs and Maintenance Preston | GreenFix",
        meta_description="General exterior repairs and maintenance in Preston — bin store upkeep, exterior tidying and small property fixes. Call for a quote.",
        intro="Repairs and Maintenance is our general property upkeep service — for the smaller, ongoing exterior jobs that don't need a dedicated specialist page of their own, and for clients who'd rather have one contractor handle a list of odd jobs than book several separate trades. That includes bin store area upkeep, general exterior tidying, and small fixes around a property, either as a one-off visit or an ongoing maintenance arrangement.",
        cards=[
            ("Exterior Tidying", "General exterior tidying around a property, on its own or alongside other small fixes."),
            ("Bin Store & Communal Areas", "Bin storage areas and shared exterior spaces kept clean and presentable for managed or commercial sites."),
            ("General Property Fixes", "Smaller exterior maintenance jobs that don't fit neatly into a single trade, handled as part of a wider visit."),
            ("One-Off or Ongoing", "Book a single visit to work through a list of jobs, or set up a regular maintenance arrangement."),
        ],
        faqs=[
            ("What does a general repairs and maintenance visit cover?",
             "Smaller exterior jobs that don't fit a single trade, including bin store upkeep and general exterior tidying, quoted together as one visit."),
            ("Can you look after bin store or communal areas for a managed site?",
             "Yes, we work with managed and commercial sites to keep bin storage and shared exterior areas clean and presentable."),
            ("What if I have several small jobs that don't fit one category?",
             "That's exactly what this service is for — tell us the list and we'll quote for the visit as a whole rather than needing you to book separate trades."),
            ("Can this become a regular arrangement?",
             "Yes, many clients start with a one-off visit and move onto a regular maintenance schedule once we know their site."),
        ],
        related=["exterior-structural-repairs", "grounds-maintenance", "gate-repairs"],
        schema_desc="General exterior repairs and maintenance, including bin store upkeep and small exterior fixes, across Preston.",
    ),
    dict(
        slug="brick-repointing", cluster="repairs",
        h1="Brick Repointing in Preston, Penwortham, Fulwood and Leyland",
        tagline="Restoring worn or crumbling mortar joints",
        price="From £30 per m²", price_note="guide price only, confirmed after assessment",
        meta_title="Brick Repointing Preston | From £30/m² | GreenFix",
        meta_description="Local brick repointing in Preston, Penwortham, Fulwood and Leyland. Crumbling mortar joints repaired, including lime mortar on request. From £30 per m². Free quote.",
        intro="Brick repointing repairs crumbling, cracked or missing mortar between bricks — not the bricks themselves — for homes and businesses in Preston, Penwortham, Fulwood and Leyland. We rake out the failed mortar and repoint with a matching mix, including lime mortar on request for older, softer brickwork. From £30 per m² as a guide price, confirmed after assessment: call 03330 411938 or request a free quote and we respond within 24 hours.",
        local_section={
            "heading": "Local brick repointing across Preston",
            "paragraphs": [
                "We're based at Lower Croft in Penwortham (PR1), so most repointing jobs are a short drive away: Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton, Walton-le-Dale and Ribbleton, across the wider Preston area (PR1–PR5, PR25, PR26).",
                "Typical jobs: eroded, crumbling or missing mortar raked out and repointed with a mix matched to the existing brickwork, including lime mortar on request where older, softer brick needs it.",
            ],
            "points": [
                "Mortar joints repaired to restore weatherproofing",
                "Guide price from £30 per m², confirmed after assessment",
                "Fully insured",
                "Environment Agency registered waste carrier",
            ],
        },
        cards=[
            ("Mortar Joint Repair", "Eroded, crumbling or missing mortar raked out and repointed to stop water getting into the wall."),
            ("Matched Mortar Mix", "Mortar colour and mix matched to the existing brickwork wherever possible, for a consistent finish."),
            ("Weatherproofing Restored", "Properly repointed brickwork keeps water out and prevents the frost damage that follows once mortar has failed."),
            ("Priced Per Square Metre", "Priced by area, so you get a clear guide cost based on how much brickwork actually needs repointing."),
        ],
        faqs=[
            ("How do I know if I need repointing?",
             "Signs include mortar that's crumbling, cracked, or missing between bricks, and damp patches appearing on internal walls near affected brickwork."),
            ("Is this the same as brick repairs?",
             "No. Repointing repairs the mortar between bricks. Brick repairs deals with damaged, cracked, or spalled bricks themselves. Often a wall needs one or the other, sometimes both — we'll advise after an assessment."),
            ("Will the new mortar match my existing brickwork?",
             "We match the mortar mix and colour to the existing pointing as closely as possible for a consistent finish."),
            ("How is repointing priced?",
             "From £30 per m² as a guide price, confirmed once we've assessed the area and extent of the work needed."),
            ("Do you offer lime mortar repointing?",
             "Yes. We repoint in lime mortar on request, which is often the right choice for older, softer brickwork. Lime repointing is quoted after a free assessment. See our lime repointing page for details."),
            ("Which areas of Preston do you cover for brick repointing?",
             "Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale. Ribbleton is covered as well. If you're nearby and not listed, call and ask."),
            ("How much does brick repointing cost in Preston?",
             "From £30 per m² as a guide price, confirmed after assessment. The final figure depends on the area of wall and how accessible it is."),
            ("Are you insured?",
             "Yes, we are fully insured and we're an Environment Agency registered waste carrier."),
        ],
        related=["lime-repointing", "brick-repairs", "garden-wall-repairs", "exterior-structural-repairs"],
        schema_desc="Brick repointing to repair eroded or crumbling mortar joints, priced per square metre, across Preston, Penwortham, Fulwood and Leyland.",
    ),
    dict(
        slug="brick-repairs", cluster="repairs",
        h1="Brick Repairs in Preston",
        tagline="Repairing damaged, cracked or missing bricks",
        price="From £50 minimum", price_note="guide price only, confirmed after assessment",
        meta_title="Brick Repairs Preston | From £50 | GreenFix",
        meta_description="Brick repairs in Preston — replacing damaged, cracked or spalled bricks. From £50 minimum, guide price.",
        intro="Brick repairs deal with the bricks themselves, not just the mortar between them: cracked, spalled (flaking) or missing bricks caused by frost damage, impact, or age. We remove and replace the damaged bricks, matching the size, colour and bond of the surrounding brickwork as closely as possible. Where the surrounding mortar has also failed, we'd usually recommend repointing alongside the repair.",
        cards=[
            ("Cracked & Spalled Bricks", "Damaged bricks removed and replaced, addressing frost damage, impact damage or general deterioration."),
            ("Matched Replacement Bricks", "New bricks matched to the existing wall's size, colour and bond wherever possible."),
            ("Minimum Callout Applies", "A minimum charge applies to brick repair jobs to reflect the setup and matching work involved, even for a small number of bricks."),
            ("Combined with Repointing", "Where surrounding mortar has also failed, we'll flag this and quote for repointing alongside the brick repair."),
        ],
        faqs=[
            ("What causes bricks to crack or spall?",
             "Frost damage is the most common cause — water gets into a brick, freezes, and expands, causing the surface to flake or crack. Impact damage and age also contribute."),
            ("Will the replacement bricks match the rest of the wall?",
             "We match size, colour and bond as closely as possible, though an exact match isn't always available for older or reclaimed brick types."),
            ("Why is there a minimum charge?",
             "Sourcing matching bricks and setting up for a brick repair takes similar time whether it's one brick or several, so a minimum charge applies from £50."),
            ("Do I need repointing as well as brick repairs?",
             "Sometimes — if the mortar around the damaged bricks has also failed, we'll point this out and quote for both."),
        ],
        related=["brick-repointing", "stone-repairs", "garden-wall-repairs", "exterior-structural-repairs"],
        schema_desc="Repair and replacement of damaged, cracked or spalled bricks, matched to existing brickwork, across Preston.",
    ),
    dict(
        slug="garden-wall-repairs", cluster="repairs",
        h1="Garden Wall Repairs in Preston",
        tagline="Rebuilding and repairing freestanding boundary walls",
        price="From £50", price_note="guide price only, confirmed after assessment",
        meta_title="Garden Wall Repairs Preston | From £50 | GreenFix",
        meta_description="Garden wall repairs in Preston. Leaning, cracked or collapsed boundary walls rebuilt and repaired. From £50.",
        intro="Garden and boundary walls take a lot of punishment — ground movement, weather, and simple age can leave them leaning, cracked, or with sections partially collapsed. We repair and rebuild freestanding garden and boundary walls, including coping stones and wall piers, restoring both stability and appearance. This is specifically for standalone garden/boundary walls, as distinct from a house's structural brickwork (see brick repairs) or fencing (see fence repairs).",
        cards=[
            ("Leaning & Unstable Walls", "Walls that have started to lean or move assessed for safe rebuilding or partial reconstruction."),
            ("Cracked & Collapsed Sections", "Damaged or collapsed sections rebuilt to match the rest of the wall."),
            ("Coping Stones & Piers", "Damaged coping stones and wall piers repaired or replaced as part of the job."),
            ("Boundary & Garden Walls Only", "Specifically for freestanding garden and boundary walls — for a house's structural brickwork, see our brick repairs page."),
        ],
        faqs=[
            ("My garden wall is leaning — is that dangerous?",
             "A leaning wall can be a safety concern, especially near a path or boundary with public access. We'd recommend having it assessed promptly rather than waiting."),
            ("Can you rebuild just the damaged section, not the whole wall?",
             "In many cases, yes — we assess how much of the wall actually needs rebuilding versus what can be repaired in place."),
            ("Do you repair coping stones as well as the brickwork?",
             "Yes, coping stones and wall piers are repaired or replaced as part of a garden wall repair where needed."),
            ("Is this the same as fence repairs?",
             "No — this page covers brick, block or stone garden walls. For timber or panel fencing, see our fence repairs page instead."),
        ],
        related=["brick-repairs", "brick-repointing", "fence-repairs", "exterior-structural-repairs"],
        schema_desc="Repair and rebuilding of freestanding garden and boundary walls, including coping stones and piers, across Preston.",
    ),
    dict(
        slug="fence-repairs", cluster="repairs",
        h1="Fence Repairs in Preston",
        tagline="Panels, posts and boundary fencing repaired",
        price="From £85", price_note="guide price only, confirmed after assessment",
        meta_title="Fence Repairs Preston | From £85 | GreenFix",
        meta_description="Fence repairs in Preston — broken panels, damaged posts and boundary fencing repaired for homes and businesses. From £85.",
        intro="GreenFix repairs fences for homes and businesses across Preston: broken or blown-down panels, rotten or leaning posts, loose boards, and general boundary fence repairs. Fences take the worst of the weather, so a repair now — rather than waiting — usually costs a lot less than replacing the whole run later.",
        cards=[
            ("Panels & Boards", "Broken, blown-down or rotten panels and individual boards replaced to match the rest of the fence line."),
            ("Posts & Foundations", "Leaning, rotten or snapped posts replaced and properly re-set, since a failing post is usually why a fence keeps coming down."),
            ("Storm Damage", "Fences blown down or damaged in high winds repaired promptly — we know these jobs often can't wait."),
            ("Domestic & Commercial", "Garden fences, boundary fencing and commercial site fencing, all repaired to the same standard."),
        ],
        faqs=[
            ("Can you repair just one section, not the whole fence?",
             "Yes, most fence repairs are for a specific damaged section or post rather than the whole run — we'll only replace what actually needs it."),
            ("My fence blew down in a storm — can you fix it quickly?",
             "Yes, storm-damaged fencing is one of the most common jobs we get and we prioritise it where we can."),
            ("Why has my fence post rotted but not the panels?",
             "Posts sit in or near the ground and take the most moisture, so they often fail before the panels above them. Replacing a rotten post properly usually solves recurring fence problems."),
            ("How much does a fence repair cost?",
             "From £85 as a guide price, depending on what needs repairing — a single panel is a smaller job than a rotten post that needs digging out and resetting."),
        ],
        related=["fence-panel-replacement", "gate-repairs", "garden-wall-repairs"],
        schema_desc="Fence panel, post and boundary fence repairs for homes and businesses across Preston.",
    ),
    dict(
        slug="gate-repairs", cluster="repairs",
        quote_name="Gate Repairs",
        # Homepage card keeps the wording published before this rebuild.
        card_name="Gate Repairs",
        card_tagline="Hinges, latches and gate alignment fixed",
        h1="Garden Gate Repair in Preston",
        tagline="Hinges and latches from £65. Free quote.",
        price="From £65", price_note="guide price only, confirmed after assessment",
        meta_title="Garden Gate Repairs Preston | From £65 | GreenFix",
        meta_description="Garden gate repair in Preston for sagging, sticking and dropped gates. Timber and metal. Hinges and latches from £65. No electric gate motors. Free quote.",
        intro="Garden gate repair in Preston is for manual garden and driveway gates that sag, stick or drop, or that have broken hinges or latches. A gate that sticks, sags, or won't latch properly is usually a hinge, alignment or frame problem rather than something that needs a full replacement. We repair and adjust timber and metal gates so they open, close and latch. Hinges and latches from £65. The quote is free. We do not repair automatic or electric gate motors.",
        local_section={
            "heading": "Sagging Gate Repair in Preston",
            "paragraphs": [
                "We're based at Lower Croft in Penwortham (PR1), so most gate repairs are a short drive away: Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton, Walton-le-Dale and Ribbleton, across the wider Preston area (PR1–PR5, PR25, PR26).",
                "Typical jobs are manual garden and driveway gates: worn, rusted or broken hinges and latches replaced, and sagging, sticking or dropped gates adjusted and re-hung so they open, close and latch. Timber and metal gates are both repaired. This does not cover automatic or electric gate motors.",
            ],
            "points": [
                "Hinge, latch and alignment repairs, usually without replacing the whole gate",
                "Manual garden and driveway gates only: automatic and electric gate motors are not covered",
                "Guide price from £65, confirmed after assessment",
                "Fully insured",
                "Environment Agency registered waste carrier",
            ],
        },
        cards=[('Hinges and Latches', 'Worn, rusted or broken hinges and latches replaced. Hinges and latches from £65, confirmed after assessment. The quote is free.'), ('Sagging Gate Repair', 'Sagging, sticking or dropped gates adjusted and re-hung so they swing freely and close properly.'), ('Timber and Metal Gates', 'Manual garden and driveway gates in timber and metal, repaired to suit the material.'), ('No Electric Gate Motors', 'Automatic and electric gate motors are not covered. The work is the gate, the hinges and the latches.')],
        faqs=[('Why is my gate sagging or dragging on the ground?', 'This is usually a hinge or post problem rather than the gate itself — worn hinges or a settling post let the gate drop out of alignment over time.'), ('Can you repair the gate instead of replacing it?', 'In most cases, yes — hinge, latch and alignment problems can usually be fixed without replacing the whole gate.'), ('Do you repair metal gates as well as timber?', 'Yes. We repair timber and metal manual garden and driveway gates. We do not repair automatic or electric gate motors.'), ('Do you repair automatic or electric gate motors?', 'No. This service is for manual garden and driveway gates: sagging, sticking and dropped gates, and broken hinges and latches on timber and metal. We do not repair automatic or electric gate motors.'), ('How much does a gate repair cost?', 'From £65 as a guide price, depending on what needs fixing — a hinge adjustment is a smaller job than replacing a full gate frame.'), ('Which areas of Preston do you cover for gate repairs?', "Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale. Ribbleton is covered as well. If you're nearby and not listed, call and ask."), ('How much does a gate repair cost in Preston?', 'From £65 as a guide price, confirmed after assessment. The price depends on what needs fixing — a hinge adjustment is a smaller job than replacing a full gate frame.'), ("Can you fix a gate that won't close or latch?", "Yes. A gate that sticks, sags, or won't latch properly is usually a hinge, alignment or frame problem. In most cases that can be fixed without replacing the whole gate."), ('Are you insured?', "Yes, we are fully insured and we're an Environment Agency registered waste carrier.")],
        related=["fence-repairs", "door-repairs", "repairs-and-maintenance"],
        schema_desc="Manual garden and driveway gate repairs in Preston for sagging, sticking and dropped timber and metal gates, hinges and latches. Does not cover automatic or electric gate motors.",
    ),
    dict(
        slug="patio-repairs", cluster="repairs",
        h1="Patio Repairs in Preston",
        tagline="Cracked, sunken or loose patio slabs repaired",
        price="From £95", price_note="guide price only, confirmed after assessment",
        meta_title="Patio Repairs Preston | From £95 | GreenFix",
        meta_description="Patio repairs in Preston — cracked, sunken or loose slabs fixed. From £95.",
        intro="Patio repairs deal with a patio that's actually damaged — cracked, sunken, loose or unstable slabs. We re-bed loose slabs, replace cracked ones, and correct sunken areas so the surface is safe and level again.",
        cards=[
            ("Cracked & Damaged Slabs", "Individual cracked or damaged slabs lifted and replaced to match the surrounding patio."),
            ("Sunken & Uneven Areas", "Sunken sections re-bedded and levelled, removing trip hazards and standing water."),
            ("Loose & Rocking Slabs", "Loose slabs re-bedded on a proper base so they no longer rock or shift underfoot."),
            ("Safe, Level Surface", "Re-bedded and replaced slabs leave the patio safe to walk on and level again."),
        ],
        faqs=[
            ("When does a patio need a repair?",
             "If slabs are cracked, sunken, loose or rocking, the patio needs a repair. We re-bed loose slabs, replace cracked ones and correct sunken areas."),
            ("Can you fix just the damaged slabs, not the whole patio?",
             "Yes, in most cases we can lift and replace or re-bed specific damaged or sunken slabs without redoing the whole patio."),
            ("What causes a patio to sink or slabs to come loose?",
             "Usually a failing or unstable base underneath — poor original installation, ground movement, or water washing out the bedding material over time."),
            ("Do you match the replacement slabs to my existing patio?",
             "We match slab type and size wherever possible; exact colour matching depends on whether your original slabs are still available."),
        ],
        related=["paving-repairs", "slab-relaying", "drainage-repairs"],
        schema_desc="Repair of cracked, sunken or loose patio slabs across Preston.",
    ),
    dict(
        slug="paving-repairs", cluster="repairs",
        h1="Paving Repairs in Preston",
        tagline="Driveways and paths repaired, not just cleaned",
        price="From £65", price_note="guide price only, confirmed after assessment",
        meta_title="Paving Repairs Preston | From £65 | GreenFix",
        meta_description="Paving repairs in Preston — cracked block paving, potholes and sunken driveway or path areas fixed. From £65.",
        intro="Paving repairs cover driveways, paths and walkways where the paving itself has failed — cracked block paving, small potholes, sunken sections, or edging that's come loose and let the paving spread. We lift, re-lay or replace the affected paving and restore proper edge restraint so the repair actually lasts, rather than sinking again within a season.",
        cards=[
            ("Cracked Block Paving", "Individual cracked or damaged blocks lifted and replaced to match the surrounding paving."),
            ("Sunken Areas & Potholes", "Sunken driveway or path sections re-based and re-laid to remove trip hazards and pooling water."),
            ("Edge Restraint Repairs", "Loose or missing edging replaced — this is often why paving has started spreading or sinking in the first place."),
            ("Driveways & Paths", "Domestic driveways, footpaths and walkways, in block paving, tarmac patch repair, or slabbed surfaces."),
        ],
        faqs=[
            ("What's the difference between paving repairs and patio repairs?",
             "Paving repairs covers driveways and paths; patio repairs covers patio areas specifically. The underlying problems (cracking, sinking, loose edges) are similar, so if you're not sure which applies, just call us and describe the area."),
            ("Why has my driveway started sinking in one spot?",
             "Usually a localised base failure — often from water getting under the paving through a gap, or from loose edge restraint letting the blocks spread and settle."),
            ("Can you match new blocks to my existing driveway?",
             "We match block type, size and colour as closely as possible; older or discontinued block ranges may not be an exact match."),
            ("Do you repair tarmac driveways too?",
             "Yes, we can patch-repair cracked or sunken tarmac areas as well as block paving and slabbed surfaces."),
        ],
        related=["patio-repairs", "slab-relaying", "drainage-repairs"],
        schema_desc="Repair of cracked, sunken or poorly edged driveway and path paving across Preston.",
    ),
    dict(
        slug="slab-relaying", cluster="repairs",
        h1="Slab Relaying in Preston",
        tagline="Lifting and relaying uneven or poorly-laid slabs",
        price="From £95", price_note="guide price only, confirmed after assessment",
        meta_title="Slab Relaying Preston | Uneven Patio Slabs Relaid from £95",
        meta_description="Uneven, rocking or puddling patio and path slabs lifted, re-based and relaid level in Preston. From £95 guide price, confirmed after a free look.",
        intro="Slab relaying is about levelling: lifting existing slabs that have become uneven, don't drain properly, or were poorly laid in the first place, and relaying them on a corrected, properly-fallen base. Unlike patio or paving repairs, the slabs themselves aren't necessarily damaged — the problem is how they're sitting, not the slab material.",
        cards=[
            ("Uneven & Rocking Slabs", "Slabs that rock, sit unevenly, or have settled at different heights lifted and relaid level."),
            ("Poor Drainage Falls", "Slabs corrected to the proper fall so water drains away from the house rather than pooling or running the wrong way."),
            ("Existing Slabs Reused", "Where the slabs themselves are in good condition, we relay the same slabs rather than replacing them — keeping cost down."),
            ("Proper Base Preparation", "A corrected, well-compacted base underneath, so the relaid area stays level rather than moving again."),
        ],
        faqs=[
            ("How is this different from patio or paving repairs?",
             "Those pages are for damaged (cracked, sunken, broken) slabs or blocks. Slab relaying is for slabs that are still sound but sitting unevenly, badly, or with poor drainage falls — the fix is relaying them properly, not replacing them."),
            ("Do you reuse my existing slabs?",
             "Where the slabs are in good condition, yes — we lift, re-base and relay the same slabs, which is usually more cost-effective than full replacement."),
            ("Why is water pooling on my patio or path?",
             "Usually the slabs weren't laid with the correct fall (slope) to direct water away, or the base has settled unevenly since installation. Relaying corrects this."),
            ("Can you relay just part of a patio or path?",
             "Yes, we can relay a specific uneven section rather than the whole area, where that's all that needs correcting."),
        ],
        related=["patio-repairs", "paving-repairs", "drainage-repairs"],
        schema_desc="Lifting and relaying uneven or poorly-drained patio and path slabs across Preston.",
    ),
    dict(
        slug="roof-tile-repairs", cluster="repairs",
        h1="Roof Tile Repairs in Preston",
        tagline="Slipped, cracked or missing tiles refitted",
        price="From £250", price_note="guide price only, confirmed after assessment",
        meta_title="Roof Tile Repairs Preston | From £250 | GreenFix",
        meta_description="Roof tile repairs in Preston. Slipped, cracked or missing roof and ridge tiles refitted or replaced. From £250.",
        intro="Slipped, cracked or missing roof tiles are more than a cosmetic problem — they let water into the roof structure, and a small repair now is far cheaper than the damp or timber damage that follows if it's left. We refit slipped tiles, replace cracked or missing ones, and repair ridge tiles, matching tile type where possible to keep the roof looking consistent.",
        cards=[
            ("Slipped Tiles Refitted", "Tiles that have slipped out of position refitted and properly secured, before wind gets underneath them and causes further damage."),
            ("Cracked & Missing Tiles", "Damaged or missing tiles replaced, matched to the existing roof covering wherever possible."),
            ("Ridge Tile Repairs", "Loose or cracked ridge tiles re-bedded and repointed, a common source of roof leaks."),
            ("Assessed for Safety", "All roof work carried out with proper access equipment and safety precautions."),
        ],
        faqs=[
            ("How do I know if I have a slipped or missing tile?",
             "Often it's spotted from the ground — a gap or an oddly-angled tile — or after noticing a damp patch appearing inside near the roofline. We can assess from the ground or by safe access."),
            ("Is a small number of tiles worth repairing, or should I wait?",
             "It's worth repairing promptly. A single slipped or missing tile lets water into the roof structure, and what starts as a small repair can become a much bigger (and more expensive) one if left."),
            ("Can you match the replacement tiles to my roof?",
             "We match tile type, profile and colour as closely as possible; exact matches depend on whether your existing tile type is still available."),
            ("Do you repair ridge tiles as well as the main roof?",
             "Yes, ridge tile repointing and re-bedding is a common part of roof tile repair work."),
        ],
        related=["chimney-repairs", "drainage-repairs", "drain-repairs", "exterior-structural-repairs"],
        schema_desc="Repair and replacement of slipped, cracked or missing roof and ridge tiles across Preston.",
    ),
    dict(
        slug="drain-repairs", cluster="repairs",
        h1="Drain Repairs in Preston",
        tagline="Outdoor drain, gully and downpipe clearance and repairs",
        price="From £95", price_note="guide price only, confirmed after assessment",
        meta_title="Blocked Drains & Drain Repairs Preston | GreenFix",
        meta_description="Drain repairs in Preston — blocked, cracked or collapsed drain runs, downpipes and gullies fixed. From £95.",
        intro="Drain repairs cover an individual drain, downpipe or gulley that's blocked, cracked, or has collapsed — the kind of problem that shows up as slow-draining water, a bad smell, or water surfacing where it shouldn't. We diagnose the specific cause, clear blockages, and repair or reseal damaged pipework and joints. For broader surface-water or land drainage issues, see our drainage repairs page instead.",
        cards=[
            ("Blocked Drains Cleared", "Blockages in drain runs, downpipes and gullies cleared so water flows away properly again."),
            ("Cracked & Collapsed Pipework", "Damaged sections of drain pipe repaired or replaced where a blockage is caused by physical damage rather than debris."),
            ("Gullies & Downpipe Connections", "Leaking or poorly-sealed joints between downpipes and drains resealed and reconnected."),
            ("Individual Drains, Not Whole Systems", "For a single problem drain. If water is pooling more broadly across a garden or driveway, see drainage repairs."),
        ],
        faqs=[
            ("How do I know if a drain is blocked or actually damaged?",
             "A simple blockage usually clears with rodding; if the problem keeps coming back at the same spot, that often points to a cracked or collapsed section of pipe needing repair rather than just clearing."),
            ("What's the difference between drain repairs and drainage repairs?",
             "Drain repairs is for a specific drain, downpipe or gulley that's blocked or damaged. Drainage repairs covers broader surface-water problems — waterlogged lawns, poor land drainage — that aren't about one single pipe."),
            ("What causes drains to crack or collapse?",
             "Ground movement, tree root ingress, age, and sometimes the original installation being poor quality can all cause pipework to crack or collapse over time."),
            ("Can you fix a smell coming from a drain?",
             "Often, yes — a bad smell is frequently caused by a blockage, a dried-out trap, or a damaged seal, all of which we can diagnose and fix."),
        ],
        related=["drainage-repairs", "roof-tile-repairs", "repairs-and-maintenance"],
        schema_desc="Repair of blocked, cracked or collapsed individual drains, downpipes and gullies across Preston.",
    ),
    dict(
        slug="drainage-repairs", cluster="repairs",
        h1="Drainage Repairs in Preston",
        tagline="Waterlogged gardens and surface water put right",
        price="From £95", price_note="guide price only, confirmed after assessment",
        meta_title="Garden Drainage & Waterlogged Gardens Preston | GreenFix",
        meta_description="Garden drainage in Preston for waterlogged lawns, pooling driveways and yards. Channel drain, French drain and soakaway assessment and repairs.",
        intro="Drainage repairs deal with broader surface-water problems — waterlogged lawns, patios or driveways that hold water long after rain has stopped, and land or garden drainage that isn't working properly. Rather than a single blocked pipe (see drain repairs), this is about how water moves, or fails to move, across a whole area: soakaways, French drains, and channel drains that need repairing, clearing, or installing to solve the problem properly.",
        cards=[
            ("Waterlogged Lawns & Gardens", "Areas that stay wet or boggy long after rain assessed and fitted with proper land drainage."),
            ("Soakaways & French Drains", "Existing soakaways and French drains that have stopped working cleared, repaired, or replaced."),
            ("Channel Drains", "Surface channel drains across driveways and patios repaired or unblocked so water is carried away rather than pooling."),
            ("Diagnose the Actual Cause", "We identify why water isn't draining properly before recommending a fix, rather than guessing."),
        ],
        faqs=[
            ("Why does part of my garden stay waterlogged after rain?",
             "Usually poor natural drainage in that area, a failed or missing soakaway, or ground that's become compacted over time. We assess the specific cause before recommending a fix."),
            ("What's a soakaway and how do I know if mine has failed?",
             "A soakaway is an underground structure that lets water disperse into the surrounding ground. If it's failed — often through silting up — water will surface or pool nearby instead of draining away."),
            ("Is this the same as drain repairs?",
             "No — drain repairs is for a specific blocked or damaged drain pipe. Drainage repairs is for broader surface-water and land drainage issues affecting a garden, patio or driveway area."),
            ("Can you install a new drainage solution, not just repair an old one?",
             "Yes, where an existing system has failed beyond repair or there's no drainage in place at all, we can recommend and install a suitable solution such as a French drain or soakaway."),
        ],
        related=["drain-repairs", "slab-relaying", "grounds-maintenance"],
        schema_desc="Repair of waterlogged gardens, failed soakaways and surface-water drainage across Preston.",
    ),
    dict(
        slug="window-repairs", cluster="repairs",
        h1="Window Repairs in Preston",
        tagline="Frames, seals and hardware repaired — not cleaning",
        price="From £65", price_note="guide price only, confirmed after assessment",
        meta_title="Window Repairs Preston | Frames, Seals & Handles from £65",
        meta_description="Window won't close or seal? GreenFix fixes damaged frames, failed seals, hinges and handles in Preston. From £65. Repair work, not cleaning.",
        intro="Window repairs fix the window itself — damaged or rotten frames, failed glazing seals letting in draughts, and worn or broken hinges and handles that stop a window opening, closing or locking properly. This is a repair service, distinct from our window cleaning page, which covers cleaning glass, frames and sills rather than fixing them.",
        cards=[
            ("Frame Repairs", "Damaged or rotten window frame sections repaired, avoiding the cost of a full window replacement where possible."),
            ("Failed Seals & Draughts", "Failed glazing seals and draught-letting gaps repaired to restore weatherproofing and comfort."),
            ("Hinges & Handles", "Worn, stiff or broken hinges and handles replaced so windows open, close and lock properly again."),
            ("Not Window Cleaning", "This page is for repairing a damaged window. For cleaning glass, frames and sills, see our window cleaning page."),
        ],
        faqs=[
            ("My window won't close properly — is that a repair job?",
             "Yes, this is a common window repair issue, usually down to worn hinges, a warped frame, or the window having dropped slightly out of alignment."),
            ("Can you fix a draughty window without replacing it?",
             "Often, yes. We check gaps around the exterior frame and worn opening seals, then quote for suitable resealing or seal replacement. Misting between panes usually points to the glazing unit."),
            ("Do you repair timber and uPVC windows?",
             "Yes, we repair both timber and uPVC window frames, hinges and handles."),
            ("Is this the same as window cleaning?",
             "No — window repairs fixes a damaged window (frame, seal, hinge, handle). Window cleaning cleans the glass, frame and sill of a window that's otherwise working fine."),
        ],
        related=[RESEALING_PATH.lstrip("/"), "door-repairs", "window-cleaning", "repairs-and-maintenance"],
        schema_desc="Repair of damaged window frames, seals, hinges and handles across Preston.",
    ),
    dict(
        slug="door-repairs", cluster="repairs",
        h1="Door Repairs in Preston",
        tagline="Sticking, damaged or draughty exterior doors fixed",
        price="From £65", price_note="guide price only, confirmed after assessment",
        meta_title="Door & Porch Repairs Preston | From £65 | GreenFix",
        meta_description="Sticking doors, damaged frames, hinges, locks and porch repairs in Preston. Door repairs from £65 guide price, confirmed after a free assessment.",
        intro="A sticking, dragging or draughty exterior door is usually a hinge, frame, or alignment problem rather than something needing a full replacement. We repair external doors for homes and businesses across Preston — fixing hinges, locks, damaged frame sections, and worn weatherproofing seals so the door opens, closes and locks properly again.",
        cards=[
            ("Sticking & Dragging Doors", "Doors that stick, drag on the floor, or won't close properly adjusted and re-hung correctly."),
            ("Damaged Frames", "Rotten or damaged sections of door frame repaired, avoiding the cost of a full frame replacement where possible."),
            ("Hinges & Locks", "Worn hinges and faulty locks replaced so the door is secure and functions properly."),
            ("Door Resealing & Weatherstrips", "We check gaps around the exterior frame, thresholds and worn weather seals. Where suitable, we quote to renew failed perimeter sealant or replace worn weatherstrips."),
        ],
        faqs=[
            ("Why does my door stick or drag on the floor?",
             "Usually worn hinges or a frame that's shifted slightly out of alignment — both are repairable without replacing the door."),
            ("Can you fix a door instead of replacing it?",
             "In most cases, yes. Hinge, lock, frame and seal problems can usually be repaired, which is considerably cheaper than a full door replacement."),
            ("Do you repair both front doors and back/side doors?",
             "Yes, we repair all exterior doors, domestic and commercial."),
            ("How much does a door repair cost?",
             "From £65 as a guide price, depending on what needs fixing — a hinge adjustment is a smaller job than a damaged frame section."),
            ("Do you repair porches as well?",
             "Yes. We carry out porch repairs too. See our porch repairs page; porch work is quoted after a free assessment."),
        ],
        related=[RESEALING_PATH.lstrip("/"), "porch-repairs", "lintel-replacement", "window-repairs", "gate-repairs", "repairs-and-maintenance"],
        schema_desc="Repair of sticking, damaged or draughty exterior doors for homes and businesses across Preston.",
    ),
    dict(
        slug="porch-repairs", cluster="repairs",
        h1="Porch Repairs in Preston",
        tagline="Damaged, leaking or draughty porches put right",
        price="Free Quote", price_note="quoted after a free assessment",
        meta_title="Porch Repairs Preston | Free Quote | GreenFix",
        meta_description="Porch repairs in Preston for homes and businesses: damaged frames, sticking porch doors, failed seals and weatherproofing. Free assessment and quote.",
        intro="A porch takes the brunt of the weather at the front of the house, so frames, doors and seals wear out faster than the rest of the property. GreenFix repairs porches for homes and businesses across Preston, alongside our door and window repair work, so you deal with one contractor for the whole job. Every porch is different, so we look at the problem first and give you a clear quote before any work starts.",
        cards=[
            ("Porch Doors", "Sticking, dropped or draughty porch doors adjusted and repaired so they open, close and lock properly."),
            ("Frames & Seals", "Damaged frame sections and failed seals repaired to stop draughts and water getting in."),
            ("Weatherproofing", "Leaks and gaps around the porch traced and sealed, so the space stays dry."),
            ("Free Assessment", "We look at the porch first and quote in writing before starting, so you know the cost up front."),
        ],
        faqs=[
            ("Do you repair porches?",
             "Yes. GreenFix carries out porch repairs for homes and businesses across Preston, alongside our door and window repairs."),
            ("How much does a porch repair cost?",
             "Porch repairs are quoted after a free assessment, because the cost depends on what needs fixing. Call or Email photos to admin@greenfixexterior-care.co.uk for a quick first view."),
            ("Can you repair the porch door at the same time?",
             "Yes. Porch doors are repaired the same way as other exterior doors: hinges, locks, frames and seals."),
        ],
        related=["porch-roof-repairs", "door-repairs", "window-repairs", "roof-tile-repairs", "repairs-and-maintenance"],
        schema_desc="Porch repairs for homes and businesses in Preston, including porch doors, frames, seals and weatherproofing.",
    ),
    dict(
        slug="lime-repointing", cluster="repairs",
        h1="Lime Repointing in Lancashire",
        tagline="Lime mortar repointing for older brickwork across Lancashire",
        price="Free Quote", price_note="quoted after a free assessment",
        meta_title="Lime Repointing Lancashire | Lime Mortar Pointing | GreenFix",
        meta_description="Lime mortar repointing across Lancashire for older and softer brickwork. Eroded joints raked out and repointed in lime. Free assessment and quote.",
        intro="Lime repointing uses a lime mortar in place of a hard cement mix, which is the usual choice for older, softer brickwork. GreenFix carries out lime repointing across Lancashire from our base in Penwortham. We look at the wall first, rake out the failed mortar, repoint in lime, and quote before any work starts. There is no fixed lime price on this page.",
        local_section={
            "heading": "Lime repointing across Lancashire",
            "paragraphs": [
                "We are based at Lower Croft in Penwortham and regularly repoint in lime across Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale. If the property is elsewhere in Lancashire, send the postcode and we will say whether we can take the job.",
                "Lime repointing is for the mortar joints. If the bricks or stone themselves are damaged, that is a separate repair. Standard cement-mix brick repointing, where lime is not what the wall needs, is priced from £30 per m² as a guide.",
            ],
            "points": [
                "Lime mortar for older and softer brickwork",
                "Free assessment, then a written quote",
                "No fixed lime price until the wall has been seen",
                "Fully insured",
            ],
        },
        cards=[
            ("Lime Mortar on Request", "Joints repointed in lime mortar rather than a cement mix, where that's what the brickwork needs."),
            ("Raked Out Properly", "Failed and crumbling mortar raked out to a sound depth before repointing."),
            ("Breathable Joints", "Lime lets moisture escape through the joints, helping protect softer bricks from damp and frost damage."),
            ("Across Lancashire", "Regular work across Preston and the towns we cover, and enquiries from elsewhere in Lancashire by postcode."),
        ],
        faqs=[
            ("Why use lime mortar instead of cement?",
             "Lime mortar is softer and more breathable than cement, so it is generally used on older, softer brickwork. It lets moisture leave through the joints. A hard cement mortar can trap that moisture and push it through the bricks, which is a common reason bricks crack or spall."),
            ("How much does lime repointing cost?",
             "Lime repointing is a free quote after we have seen the wall. We do not publish a separate lime rate. Standard brick repointing, where a cement mix is suitable, has a guide price from £30 per m². The lime price depends on the area of wall, the condition of the joints and access."),
            ("How long does lime repointing take?",
             "The time on site depends on how much wall needs doing and how easy it is to reach. We confirm that after a free look, before the work is booked. We do not give a fixed number of days until the wall has been seen."),
            ("Do you offer lime repointing across Lancashire?",
             "Yes. GreenFix repoints in lime mortar across Lancashire. We regularly cover Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale. Send the postcode if the property is elsewhere in the county."),
            ("Is lime repointing the same as brick repointing?",
             "Both repair the mortar joints rather than the bricks. Lime repointing uses a lime mortar and is quoted after a look. Brick repointing is the cement-mix service, from £30 per m² as a guide. We say which one the wall needs after we have seen it."),
        ],
        related=["brick-repointing", "brick-repairs", "stone-repairs", "garden-wall-repairs", "exterior-structural-repairs"],
        schema_desc="Lime mortar repointing for older and softer brickwork across Lancashire. Quoted after a free assessment.",
    ),
    dict(
        slug="internal-window-cleaning", cluster="grounds",
        h1="Internal Window Cleaning in Preston",
        tagline="Streak-free window cleaning from the inside",
        price="Free Quote", price_note="price depends on property size and access",
        meta_title="Internal Window Cleaning Preston | GreenFix",
        meta_description="Internal window cleaning in Preston for homes, offices, schools and healthcare facilities. Streak-free glass cleaned from the inside. Free quote.",
        intro="Some windows can only be reached and finished properly from the inside — high-level glazing, windows next to furniture or fittings, or properties where external access isn't practical. We provide dedicated internal window cleaning for homes, offices, schools and healthcare facilities across Preston, working carefully around furniture and fixtures to leave glass streak-free without disturbing the room.",
        cards=[
            ("Homes & Offices", "Internal glass cleaned in houses, offices and commercial premises, working around furniture and fittings."),
            ("Schools & Healthcare Facilities", "Internal window cleaning for schools, nurseries and healthcare settings, fitted around your working hours."),
            ("High-Level & Awkward Glazing", "Internal-only access windows and hard-to-reach glazing cleaned safely from inside."),
            ("Careful, Tidy Work", "Dust sheets and care taken around furniture, flooring and fittings on every visit."),
        ],
        faqs=[
            ("Why would I need internal as well as external window cleaning?",
             "Some windows only show streaks or grime on the inside, or can only be safely accessed from indoors — internal cleaning covers what external cleaning alone can't reach."),
            ("Do you clean internal windows in schools and healthcare settings?",
             "Yes, we clean internal glazing in schools, nurseries and healthcare facilities, scheduled around your operating hours."),
            ("Will you need to move my furniture?",
             "We work carefully around existing furniture and fittings; let us know in advance about anything particularly delicate or hard to move."),
            ("How much does internal window cleaning cost?",
             "Pricing depends on property size and how many windows need doing. Call for a free, no-obligation quote."),
        ],
        related=["external-window-cleaning", "window-cleaning", "window-repairs"],
        schema_desc="Internal window cleaning for homes, offices, schools and healthcare facilities across Preston.",
    ),
    dict(
        slug="external-window-cleaning", cluster="grounds",
        h1="External Window Cleaning in Preston",
        tagline="Purified water window cleaning, from £1.10 per pane",
        price="From £1.10 per pane", price_note="guide price only, confirmed after assessment",
        meta_title="External Window Cleaning Preston | From £1.10/pane | GreenFix",
        meta_description="External window cleaning in Preston using purified water systems for a spotless, streak-free finish. From £1.10 per pane.",
        intro="We clean the outside of windows using purified water fed through a pole system, reaching upper floors safely from ground level without ladders leaning against the property. Purified water dries completely clear with no soap residue, leaving glass, frames and sills spotless.",
        cards=[
            ("Purified Water System", "Pole-fed purified water reaches upper-floor windows safely from the ground, with no residue left behind on drying."),
            ("Frames & Sills Included", "Frames and sills cleaned as standard, not just the glass, for a genuinely finished result."),
            ("Domestic & Commercial", "Houses, shopfronts, offices and commercial premises, on a one-off or regular scheduled basis."),
            ("Regular Rounds Available", "Set up a monthly or fortnightly round and we turn up when we say we will."),
        ],
        faqs=[
            ("What's a purified water system and why use it?",
             "Water is purified to remove minerals, so it dries completely clear with no soap or residue, and reaches upper floors safely via a pole system rather than a ladder."),
            ("How is external window cleaning priced?",
             "From £1.10 per pane as a guide price, depending on the number and size of panes and ease of access — confirmed after a quick assessment."),
            ("Do you offer regular external cleaning rounds?",
             "Yes, monthly or fortnightly rounds are available as well as one-off cleans."),
            ("Is this the same as internal window cleaning?",
             "No — this covers the outside of the glass, frames and sills. For cleaning from indoors, see our internal window cleaning page."),
        ],
        related=["internal-window-cleaning", "window-cleaning", "window-repairs"],
        schema_desc="External window cleaning using purified water systems for homes and businesses across Preston, from £1.10 per pane.",
    ),
    dict(
        slug="fence-panel-replacement", cluster="repairs",
        h1="Fence Panel Replacement in Preston",
        tagline="Damaged or blown-down panels replaced to match",
        price="From £85", price_note="guide price only, confirmed after assessment",
        meta_title="Fence Panel Replacement Preston | From £85 | GreenFix",
        meta_description="Fence panel replacement in Preston — broken, rotten or storm-damaged panels replaced to match the rest of the fence line. From £85.",
        intro="When a specific panel has broken, rotted through, or blown down in a storm, replacing just that panel is usually all that's needed rather than the whole fence run. We replace individual fence panels for homes and businesses across Preston, matching style and height to the rest of the fence wherever possible.",
        cards=[
            ("Like-for-Like Matching", "New panels matched to style, height and finish of the existing fence line wherever possible."),
            ("Storm-Damaged Panels", "Blown-down or wind-damaged panels replaced promptly, since a gap in a boundary fence can't always wait."),
            ("Posts Checked Too", "Posts and fixings checked as part of the job, since a failing post is often why a panel came down in the first place."),
            ("Domestic & Commercial", "Garden fence panels and commercial site fencing, replaced to the same standard."),
        ],
        faqs=[
            ("Do you replace just one panel, or the whole fence?",
             "Just the damaged panel in most cases — there's no need to replace a whole fence run for one broken or storm-damaged section."),
            ("Can you match the new panel to my existing fence?",
             "We match panel style, height and finish as closely as possible; exact matches depend on whether your existing style is still available."),
            ("My panel blew down in a storm — can this be done quickly?",
             "Yes, storm-damaged panels are one of the most common jobs we get and we prioritise them where we can."),
            ("Is this different from general fence repairs?",
             "Fence panel replacement is specifically swapping a damaged panel; our fence repairs page also covers posts, hinges and other fence problems that don't need a full panel swap."),
        ],
        related=["fence-repairs", "gate-repairs", "garden-wall-repairs"],
        schema_desc="Fence panel replacement for homes and businesses across Preston, matching style and height to the existing fence line.",
    ),
    dict(
        slug="residential-property-maintenance", cluster="repairs",
        h1="Residential Property Maintenance in Preston",
        tagline="One contractor for the inside-out upkeep of your home",
        price="Quotation Required", price_note="tailored to your property and needs",
        meta_title="Residential Property Maintenance Preston | GreenFix",
        meta_description="Residential property maintenance in Preston for homeowners and landlords — grounds care and exterior repairs from one reliable contractor.",
        intro="Keeping a home looking good and working properly usually means juggling several different trades — a gardener for the grounds, someone else for fencing, another for guttering or brickwork. We provide residential property maintenance as a single point of contact for homeowners and landlords across Preston, covering both regular grounds and garden care and one-off exterior repairs, so you're not managing multiple contractors for the outside of your property.",
        cards=[
            ("One Point of Contact", "A single contractor for grounds care and exterior repairs, rather than coordinating several different trades yourself."),
            ("Homeowners & Landlords", "Suited to owner-occupied homes and rental properties, including routine upkeep between tenancies."),
            ("Grounds & Garden Care", "Lawn mowing, hedge trimming and garden tidy-ups, on a one-off or regular basis."),
            ("Exterior Repairs", "Brickwork, fencing, gates, paving, roofing, drainage, windows and doors repaired as and when needed."),
        ],
        faqs=[
            ("What's included in residential property maintenance?",
             "It covers both regular grounds and garden care and one-off exterior repairs for your home — effectively any outside maintenance job, from one contractor."),
            ("Is this only for owner-occupiers, or landlords too?",
             "Both — we work with homeowners and landlords, including routine upkeep between tenancies."),
            ("Do I need a contract, or can I book jobs as they come up?",
             "Either — some customers set up a regular grounds care schedule, others call us as specific repairs come up. There's no obligation to commit to ongoing work."),
            ("How is this priced?",
             "It depends entirely on what's needed — a quote is tailored to your property and the specific jobs involved."),
        ],
        related=["repairs-and-maintenance", "grounds-maintenance", "planned-preventative-maintenance"],
        schema_desc="Residential property maintenance for homeowners and landlords across Preston, covering grounds care and exterior repairs from one contractor.",
    ),
    dict(
        slug="planned-preventative-maintenance", cluster="repairs",
        h1="Planned Preventative Maintenance in Preston",
        tagline="Scheduled inspections to catch problems before they grow",
        price="Quotation Required", price_note="tailored to your property and needs",
        meta_title="Planned Preventative Maintenance Preston | GreenFix",
        meta_description="Planned preventative maintenance programmes in Preston — scheduled property inspections to catch and resolve problems early, for homes and businesses.",
        intro="Most repair jobs are cheaper and simpler the earlier they're caught — a slipped tile spotted early is a small repair; left through a wet winter, it can mean far more extensive damage. Planned preventative maintenance means scheduled inspections of your property's exterior, identifying developing problems (roofing, drainage, brickwork, fencing) before they turn into bigger, more expensive jobs.",
        cards=[
            ("Scheduled Inspections", "Regular visits to check roofing, drainage, brickwork, fencing and other exterior elements for early signs of wear."),
            ("Catch Problems Early", "Small issues identified and fixed before they develop into more extensive, costlier repairs."),
            ("Homes & Businesses", "Suited to homeowners, landlords and commercial or managed sites wanting to avoid reactive, emergency repairs."),
            ("Tailored Schedule", "Inspection frequency set to suit your property, rather than a one-size-fits-all programme."),
        ],
        faqs=[
            ("How is this different from a one-off repair?",
             "A one-off repair fixes a problem you've already noticed; planned preventative maintenance is about spotting problems before they're obvious, through scheduled inspections."),
            ("What does an inspection actually check?",
             "Typically roofing, drainage, brickwork, fencing and other exterior elements most prone to gradual wear — the exact scope is agreed based on your property."),
            ("Is this only for larger commercial sites?",
             "No — it suits any property owner who'd rather catch small issues early than deal with a bigger repair later, homes included."),
            ("How often are inspection visits?",
             "Frequency is set to suit your property and budget; we'll agree a schedule that makes sense for you rather than applying a fixed interval to everyone."),
        ],
        related=["repairs-and-maintenance", "exterior-structural-repairs", "drone-property-inspections"],
        schema_desc="Planned preventative maintenance inspection programmes for homes and businesses across Preston, catching exterior problems early.",
    ),
    dict(
        slug="drone-property-inspections", cluster="repairs",
        h1="Drone Property Inspections in Preston",
        tagline="Aerial imagery and video for roofs and hard-to-reach areas",
        price="Quotation Required", price_note="tailored to your property and needs",
        meta_title="Drone Property Inspections Preston | GreenFix",
        meta_description="Drone property inspections in Preston — high-resolution aerial imagery and video of roofs and hard-to-reach areas, without scaffolding or ladders.",
        intro="Some parts of a property — roofs, chimneys, high gutters, tall boundary trees — are difficult and sometimes risky to inspect up close without scaffolding or ladder access. We provide drone property inspections across Preston, capturing high-resolution aerial imagery and video so problems can be identified and assessed safely from the ground, before deciding what access (if any) is needed to fix them.",
        cards=[
            ("Roof & Ridge Inspections", "Aerial imagery of roof coverings, ridge tiles and chimneys, spotting slipped or damaged tiles without ladder access."),
            ("High-Level & Hard-to-Reach Areas", "Gutters, high brickwork and tall trees inspected safely from the air rather than risky close-up access."),
            ("High-Resolution Imagery & Video", "Clear photo and video footage supplied, useful for insurance, surveys or simply seeing the full picture before work starts."),
            ("Safer Assessment First", "Identify the actual scope of a job by air before committing to scaffolding or access equipment that may not be needed."),
        ],
        faqs=[
            ("What can a drone inspection actually show me?",
             "High-resolution photos and video of roofs, chimneys, gutters and other high or hard-to-reach areas, clear enough to spot slipped tiles, damaged pointing or blocked gutters."),
            ("Is this useful if I just want to check before getting a full quote?",
             "Yes — a drone inspection is a good way to see the actual condition of a roof or high area before deciding what work, if any, is needed."),
            ("Do you need special access or permission to fly a drone at my property?",
             "We operate within standard UK drone flying rules and will discuss anything site-specific (like nearby restricted areas) before the visit."),
            ("Can I get footage or images afterwards?",
             "Yes, footage and images are provided, which can also be useful for insurance or survey purposes."),
        ],
        related=["planned-preventative-maintenance", "roof-tile-repairs", "exterior-structural-repairs"],
        schema_desc="Drone property inspections providing high-resolution aerial imagery and video of roofs and hard-to-reach areas across Preston.",
    ),
]


# Expanded maintenance services. PAT remains information-only until launch readiness is confirmed.
SERVICES.extend([
    dict(slug="services/painting-decorating", cluster="repairs",
         h1="Painting & Decorating in Preston", tagline="Interior and exterior decorating for homes, rentals and businesses",
         price="Free Quote", price_note="Scope, preparation and materials agreed before work starts",
         meta_title="Painters and Decorators in Preston, Penwortham & Leyland | GreenFix",
         meta_description="Interior and exterior painters and decorators for homes, landlords and businesses across Preston and Lancashire. Request a free quote.",
         intro="Freshen up a home, prepare a rental between tenancies or improve a business premises. GreenFix provides painting and decorating across Preston, Penwortham, Fulwood and Leyland, with the preparation, finish, access arrangements and materials agreed in your written quote.",
         cards=[("Interior Decorating", "Walls, ceilings and woodwork, from a single room to a wider property refresh. Tell us about the condition of the surfaces and the finish you want."),
                ("Exterior Painting", "Suitable exterior walls, doors, gates and timberwork. We assess surface condition, weather and access before agreeing the work."),
                ("Rental Property Refreshes", "Decorating between tenancies for landlords, HMOs and letting agents. Agree the rooms, access and target handover date with us."),
                ("Preparation & Clear Pricing", "Your quote sets out preparation, coatings, materials and clean-up. Damp, significant damage or specialist work is assessed before decorating starts.")],
         faqs=[("Do you work for landlords and letting agents?", "Yes. We can quote for one property or discuss a planned programme across several properties. Each job needs an agreed scope and access arrangements."),
               ("Do you paint inside and outside?", "Yes. Interior and suitable exterior work can be quoted. Exterior work depends on surface condition, safe access and weather."),
               ("How do I get an accurate quote?", "Tell us the property area, rooms or surfaces, approximate sizes, condition, desired finish and deadline. Photos help; we may need a site visit."),
               ("Are materials included?", "We confirm materials, preparation and labour in the quote, so you know what is included before accepting.")],
         related=["services/landlord-property-maintenance", "residential-property-maintenance", "commercial-maintenance"],
         schema_desc="Interior and exterior painting and decorating, including rental property refreshes across Preston."),
    dict(slug="services/landlord-property-maintenance", cluster="repairs",
         h1="Landlord & Letting Agent Property Maintenance in Preston", tagline="One point of contact for rental refreshes, decorating and exterior care",
         price="Quotation Required", price_note="One-off jobs or planned maintenance by agreement",
         meta_title="Landlord Property Maintenance Preston | GreenFix",
         meta_description="Property refreshes, painting, garden clearances, exterior repairs and planned maintenance for Preston landlords and letting agents. Request a quote.",
         intro="Keep rental properties presentable and organise work between tenancies with one point of contact. GreenFix supports landlords, letting agents and property managers across Preston, Penwortham, Fulwood and Leyland with decorating, minor repairs and exterior care. Send a single job or a list of properties and we will agree priorities, access and quotes with you.",
         cards=[("Between-Tenancy Refreshes", "Combine decorating, garden tidy-ups and agreed minor repairs into a practical schedule before the next tenancy."),
                ("Ongoing Exterior Care", "Regular gardens and communal grounds, plus agreed fencing or gate repairs."),
                ("Several Properties, One Contact", "Send the address and work required for each property. We coordinate the agreed jobs and keep you informed of progress."),
                ("Clear Approval Before Work", "We agree scope, price and access before starting. Additional work needs approval. Specialist or regulated work is assessed separately.")],
         faqs=[("Can you look after more than one property?", "Yes. Contact us with the locations and maintenance needs to discuss a planned schedule. Each property's work and cost are agreed before starting."),
               ("Can you work between tenancies?", "Yes. Share the checkout and proposed handover dates. We confirm availability and a realistic schedule after assessing the work."),
               ("Does this include gas or fixed electrical certification?", "No. Gas safety certificates and fixed electrical installation inspections are separate specialist services and are not included in this maintenance offer."),
               ("Can I book PAT testing?", "PAT testing is planned but is not yet available to book. We will confirm its launch once training, equipment and insurance arrangements are complete.")],
         related=["services/painting-decorating", "garden-tidy-ups", "planned-preventative-maintenance"],
         schema_desc="Property maintenance for landlords and letting agents, including decorating, rental refreshes and exterior care in Preston."),
    dict(slug="services/pat-testing", cluster="repairs", coming_soon=True,
         h1="PAT Testing in Preston — Coming Soon", tagline="Planned portable appliance inspection and testing service — bookings are not open",
         price="Coming soon", price_note="Launch date and pricing to be confirmed",
         meta_title="PAT Testing Preston — Coming Soon | GreenFix",
         meta_description="GreenFix is preparing a PAT testing service for Preston landlords and businesses. Not yet available to book. Learn about the planned service and reporting.",
         intro="We are preparing a portable appliance inspection and testing service for landlords and businesses around Preston. This service is not yet available to book. Launch depends on confirmed competence and training, suitable equipment and insurance cover. No launch date has been set.",
         cards=[("Planned Inspection Process", "The intended service combines visual inspection with appropriate electrical tests, based on the equipment type and its use."),
                ("Equipment & Access", "At launch we will confirm which appliances we can inspect, safe access requirements and any exclusions before quoting."),
                ("Planned Customer Records", "The intended report will identify inspected appliances, locations, results and items requiring action. Report format will be confirmed before bookings open."),
                ("Risk-Based Intervals", "Inspection and testing frequency depends on equipment, environment and risk. Annual PAT testing is not a universal legal requirement.")],
         faqs=[("Can I book a PAT testing visit now?", "No. Bookings are not open. This page describes a planned service; availability and prices will be published after launch readiness is confirmed."),
               ("Does every appliance need an annual PAT test?", "No. HSE guidance explains that there is no universal annual PAT testing requirement. The maintenance approach and intervals should reflect equipment, its use and the environment."),
               ("Is PAT testing the same as an EICR?", "No. PAT relates to electrical appliances; an EICR assesses the fixed electrical installation. This planned service does not include EICRs, electrical installation work or gas safety certification."),
               ("Will reports be available through the portal?", "Downloadable reports and an appliance register are planned future improvements. They are not currently available.")],
         related=["services/landlord-property-maintenance", "commercial-maintenance"],
         schema_desc="Information about GreenFix's planned PAT testing service. Coming soon; bookings are not open.")
])
CLUSTERS[1]["slugs"] = ["services/painting-decorating", "services/landlord-property-maintenance", "services/pat-testing"] + CLUSTERS[1]["slugs"]

SERVICES.extend([
    dict(
        slug="salt-spreading", cluster="grounds",
        h1="Commercial Gritting & Salt Spreading in Preston",
        tagline="Car parks, business sites, communal areas and home driveways",
        price="Free Quote", price_note="one-off treatments or planned visits by agreement",
        meta_title="Commercial & Car Park Gritting Preston | GreenFix",
        meta_description="Commercial gritting and salt spreading in Preston for car parks, business sites and homes. Snow, ice and winter access. Free quote.",
        intro="GreenFix Exterior Care provides commercial and domestic gritting and salt spreading across Preston. We quote for car parks, business entrances, communal paths and home driveways, steps and ramps. Tell us the areas that need treating, how we can access them and whether you want one visit or planned winter cover. We agree the areas, timings and price before you book.",
        local_section={
            "heading": "Gritting across Preston",
            "paragraphs": [
                "Request a quote for sites and homes in Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale. Share your postcode so we can confirm coverage and availability.",
            ],
            "points": [
                "Car parks, drop-off zones and business entrances",
                "Communal paths, ramps and shared access",
                "Private driveways, front paths, steps and entrances",
            ],
        },
        cards=[
            ("Car Parks & Business Entrances", "Quote for customer and staff car parks, drop-off zones, entrances and pedestrian routes on the premises."),
            ("Paths, Steps & Communal Access", "Tell us which walkways, steps, ramps and shared entrances need treating when frost or ice is a concern."),
            ("Driveways & Home Entrances", "Ask about private driveways, front paths and outdoor steps. Flag steep or shaded sections."),
            ("One-Off or Planned Visits", "Ask about a single treatment or planned visits. We confirm availability and timings before you book."),
        ],
        faqs=[
            ("Can I book a one-off visit or planned winter gritting?", "Yes. We confirm availability, access, timings and areas to treat before you book a single visit or an agreed series of visits."),
            ("How much does winter gritting in Preston cost?", "We quote each car park, site or home based on the size and surface of the area, access and how often you need a visit. Send the postcode and approximate sizes or photos if you have them."),
            ("Do you grit car parks and commercial sites in Preston?", "Yes. We quote for agreed car parks, business entrances, drop-off zones and pedestrian routes, as well as home driveways, paths and steps. Public highway gritting is managed separately by Lancashire County Council."),
            ("Can you help with snow and ice on paths and car parks?", "Yes. We quote for salt spreading and gritting when frost, ice or snow is affecting car parks, paths, steps and entrances. Tell us the areas and whether you need one visit or planned cover."),
            ("How long does a treatment last?", "Rain, foot traffic and further freezing can change conditions. Keep an eye on the treated areas and contact GreenFix to agree any repeat visits."),
        ],
        related=["drain-repairs", "drainage-repairs", "storm-damage-repairs"],
        extra_related=[("/commercial-maintenance", "Commercial Maintenance")],
        schema_desc="Commercial and domestic winter gritting and salt spreading for car parks, business entrances, communal paths, driveways, steps and ramps in Preston, Penwortham, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale.",
    ),
    dict(
        slug=RESEALING_PATH.lstrip("/"), cluster="repairs",
        h1=f"{RESEALING_SERVICE} in Preston",
        tagline="Exterior frame sealant, worn weatherstrips and draughty porch doors",
        price="Free Quote", price_note="following assessment of frames, seals and access",
        meta_title="Window & Door Resealing Preston | Draughts & Leaks | GreenFix",
        meta_description="Preston exterior window and door resealing. GreenFix assesses draughts, failed frame sealant and rain ingress at windows, doors and porches. Free quote.",
        intro="GreenFix assesses draughts and rain getting in around exterior windows, doors and porches across Preston. We check where air or water is entering before quoting to renew suitable perimeter sealant or replace worn weatherstrips.",
        cards=[
            ("Window Frame Resealing", "Inspect gaps and deteriorated sealant around exterior frames and quote to renew failed sections where suitable."),
            ("Door Seals & Thresholds", "Check worn weatherstrips, threshold gaps and how the door closes before recommending resealing or adjustment."),
            ("Porches & Side Doors", "Assess gaps or failed seals around porch frames, side doors and other exposed entrances."),
            ("Draught & Rain Ingress Assessment", "Share photos of the affected frame or threshold and tell us when you notice the draught or leak."),
        ],
        faqs=[
            ("Can resealing fix a draughty window or door?", "It can help where air is getting through failed sealant or a worn weatherstrip. We check the seals, frame and closing alignment before quoting."),
            ("What if the mist is between the panes?", "Persistent misting between panes usually points to the sealed glazing unit. Tell us where you can see the moisture so we can advise on the appropriate work."),
            ("Do you reseal several windows or doors in one visit?", "Send the postcode, number of windows or doors and which ones are affected. We confirm the scope, access, price and a visit time before booking."),
        ],
        related=["window-repairs", "door-repairs", "porch-repairs"],
        schema_desc="Exterior window, door and porch resealing in Preston, including assessment of failed perimeter sealant, worn weatherstrips and rain ingress around frames.",
    ),
    dict(
        slug="storm-damage-repairs", cluster="repairs",
        h1="Storm Damage Repairs in Preston",
        tagline="Help with damaged fences, gates, roof tiles and exterior property repairs",
        price="Quotation Required", price_note="following assessment of damage and safe access",
        meta_title="Storm Damage Repairs Preston | GreenFix",
        meta_description="Storm damage repairs in Preston, Penwortham, Fulwood and Leyland. Damaged fences, gates, roof tiles and exterior repairs assessed and quoted. Contact GreenFix.",
        intro="A damaged fence, broken gate or slipped roof tile can leave your property exposed after bad weather. GreenFix assesses storm damage and quotes for suitable exterior repairs across Preston, Penwortham, Fulwood and Leyland. We help homeowners, landlords, letting agents and businesses organise the next steps, with the repair scope, safe access and price agreed before work starts. Send photos taken from a safe position and your property address, or call to discuss the damage and our availability.",
        local_section={
            "heading": "From storm damage assessment to agreed repairs",
            "paragraphs": [
                "Tell us what has been damaged, when you noticed it and whether access is affected. Photos help us understand the job, but a site visit may be needed before we can confirm the work and cost. We can discuss fencing, gates, roof tiles and suitable exterior masonry repairs together where several areas are affected.",
                "Repairs are scheduled around the condition of the property, safe access and weather. Where scaffolding, specialist assessment or additional work is needed, we explain this before you commit. Keep clear of unstable walls, loose roof materials and damaged structures while arrangements are made.",
            ],
            "points": ["Fence repairs and replacement panels", "Damaged gates and boundary repairs", "Slipped, cracked or missing roof tiles", "Agreed exterior repairs for homes and managed properties"],
        },
        cards=[
            ("Fences & Gates", "Assess wind-damaged fence panels, posts and gates, then agree which parts can be repaired and which need replacing."),
            ("Roof Tile Repairs", "Slipped, cracked or missing tiles assessed for repair or replacement. Work depends on weather, the condition of the roof and suitable access."),
            ("Walls & Exterior Repairs", "Discuss damaged garden walls, pointing and other exterior areas. Unstable structures may need specialist assessment before repair work can be agreed."),
            ("Landlords & Property Managers", "Send the property address, damage details and access contact. We agree priorities and a quote with you before starting approved repairs."),
        ],
        faqs=[
            ("What storm damage can GreenFix repair?", "We assess damaged fencing, gates, roof tiles and suitable exterior masonry or property repairs. The work we can accept depends on the damage, safe access and whether specialist assessment is needed."),
            ("Can you repair a fence that has blown down?", "Yes. We can assess panels, posts and fixings and quote for repair or replacement. Photos taken from a safe location help us understand how much of the fence is affected."),
            ("Can you attend immediately after a storm?", "Call to check current availability. We confirm a realistic appointment once we understand the damage, access and weather conditions. Same-day attendance and 24-hour emergency cover are not guaranteed."),
            ("How much do storm damage repairs cost?", "We provide a quote for the specific damage. Materials, labour, access equipment and waste removal depend on the job. Any scaffolding or specialist requirements are discussed before you approve the work."),
            ("What should I send when requesting a quote?", "Send your name, phone number, property address, a description of the damage and photos taken without approaching unsafe areas. For a rental property, include the person who can arrange access and who will approve the work."),
            ("Can I use your quote for an insurance enquiry?", "You can share our repair quote with your insurer. Check their approval requirements before authorising work; cover and claim decisions are made by your insurer."),
        ],
        related=["fence-repairs", "fence-panel-replacement", "gate-repairs", "roof-tile-repairs", "garden-wall-repairs"],
        schema_desc="Storm damage assessment and agreed repairs to fences, gates, roof tiles and suitable property exteriors in Preston, Penwortham, Fulwood and Leyland. Quoted following assessment and safe access checks.",
    ),
])
CLUSTERS[0]["slugs"].append("salt-spreading")
CLUSTERS[1]["slugs"].append("storm-damage-repairs")

# Services confirmed by the owner on 27 Nov 2026. No published price:
# every one of these is a free quote after the job has been seen.
SERVICES.extend([
    dict(
        slug="weed-control", cluster="grounds",
        h1="Weed Control in Preston",
        tagline="Weeds removed from beds, borders, paths and gravel",
        price="Free Quote", price_note="quoted after a free look",
        meta_title="Weed Control Preston | Beds, Borders & Paths | GreenFix",
        meta_description="Weed control in Preston. Weeds removed from beds, borders, paths and gravel, and taken away. One-off or part of regular garden care. Free quote.",
        intro="Weed control in Preston means the weeds are taken out and taken away. GreenFix clears weeds from beds, borders, paths and gravel, by hand and with tools. There is no separate published price for weeding on its own: the visit is a free quote after we have seen the garden. Weeding is also part of regular garden maintenance, which starts from £40 a visit, and of the Gold monthly plan at £79 a month.",
        cards=[
            ("Beds and Borders", "Weeds pulled and cut out of planted beds and borders, including growth that has filled the gaps between plants."),
            ("Paths and Gravel", "Weeds removed from paths, gravel and the edges where they meet the lawn."),
            ("Waste Taken Away", f"What we pull out is taken away. We are a {WASTE_CARRIER}."),
            ("One-Off or Regular", "Book a single weed clear, or keep on top of it with garden maintenance or the Gold monthly plan."),
        ],
        faqs=[
            ("What does weed control include?",
             "We remove weeds from beds, borders, paths and gravel and take them away. It is a free quote after we have seen the garden. We do not publish a separate price for weeding on its own."),
            ("Is this the same as a garden tidy-up?",
             "No. Weed control is the weeding. A garden tidy-up, also called a garden clearance, is the full reset of an overgrown garden and starts from £80. If the garden needs more than weeding, we will say so and quote the tidy-up instead."),
            ("Can weeding be part of a regular visit?",
             "Yes. Garden maintenance starts from £40 a visit and includes weeding beds and borders along with mowing and edging. The Gold plan is £79 a month and includes weeding of beds and borders on fortnightly visits."),
            ("Do you cover the towns around Preston?",
             f"Yes. Weed control is available across {AREA_SERVED_TEXT}."),
        ],
        related=["garden-maintenance", "garden-tidy-ups", "lawn-mowing", "hedge-trimming"],
        extra_related=[("/garden-maintenance-subscription", "Monthly Garden Maintenance Plans")],
        schema_desc="Weed control for beds, borders, paths and gravel across Preston. Quoted after a free look. Weeding is also included in garden maintenance from £40 and the Gold plan at £79 a month.",
    ),
    dict(
        slug="chimney-repairs", cluster="repairs",
        h1="Chimney Repairs in Preston",
        tagline="Cracked stacks, failed mortar and loose pots",
        price="Free Quote", price_note="quoted after a free assessment",
        meta_title="Chimney Repairs Preston | Free Quote | GreenFix",
        meta_description="Chimney repairs in Preston for cracked stacks, failed mortar and loose or damaged pots. Assessed first. Free quote. No published price.",
        intro="Chimney repairs in Preston put a damaged stack back into sound condition: cracked brickwork, mortar that has failed, and pots that are loose or damaged. GreenFix looks at the chimney first and quotes before any work starts. There is no published price, because the cost depends on the damage and how we reach the stack.",
        cards=[
            ("Cracked Stacks", "Cracked or loose brickwork on the chimney stack repaired after we have seen how far the damage goes."),
            ("Failed Mortar", "Joints that have crumbled are raked out and repointed. Lime mortar is used where the brickwork needs it."),
            ("Pots", "Loose or damaged chimney pots refitted or replaced where that is what the stack needs."),
            ("Quoted After a Look", "Every chimney is a free quote. We tell you the work and the cost before we start."),
        ],
        faqs=[
            ("What chimney repairs do you carry out?",
             "We repair cracked or loose brickwork on the stack, failed mortar, and loose or damaged pots. The job is a free quote after we have seen the chimney. We do not publish a price for it."),
            ("How much does a chimney repair cost in Preston?",
             "It is a free quote. The cost depends on the damage and the access. Call or send photos taken from a safe position and we will tell you whether we need to visit before quoting."),
            ("Do you sweep chimneys or line flues?",
             "No. This service is the repair of the stack itself. Sweeping and flue lining are not part of it."),
            ("Can you repair the roof tiles around the chimney at the same time?",
             "Where the tiles around the stack also need work, that is quoted as a roof tile repair. Roof tile repairs start from £250 as a guide price, confirmed after assessment."),
            ("Which areas do you cover?",
             f"Chimney repairs are available across {AREA_SERVED_TEXT}."),
        ],
        related=["roof-tile-repairs", "brick-repairs", "brick-repointing", "lime-repointing", "exterior-structural-repairs"],
        schema_desc="Chimney stack repairs in Preston, including cracked brickwork, failed mortar and loose or damaged pots. Free quote after assessment.",
    ),
    dict(
        slug="stone-repairs", cluster="repairs",
        h1="Stone Repairs in Preston",
        tagline="Damaged stone on walls, sills and steps",
        price="Free Quote", price_note="quoted after a free assessment",
        meta_title="Stone Repairs Preston | Walls, Sills & Steps | GreenFix",
        meta_description="Stone repairs in Preston for cracked, loose or weathered stone on walls, sills and steps. Matched as closely as we can. Free quote.",
        intro="Stone repairs in Preston are for stone that has cracked, come loose or weathered on walls, sills and steps. GreenFix repairs the damaged stone and, where the joints have failed, repoints them. Older stone often needs lime mortar, which we quote separately after a look. There is no published price for stone repairs: every job is a free quote.",
        cards=[
            ("Walls and Boundary Stone", "Cracked, loose or weathered stone on garden and boundary walls repaired after we have seen the wall."),
            ("Sills and Steps", "Damaged stone sills and steps repaired or the failed section made sound."),
            ("Joints", "Failed joints repointed. Lime repointing is used where the wall needs a breathable mortar."),
            ("Matched to the Wall", "The repair is matched to the existing stone as closely as we can. An exact match is not always possible on older stone."),
        ],
        faqs=[
            ("What stone repairs do you do?",
             "We repair cracked, loose or weathered stone on walls, sills and steps, and we repoint failed joints. The work is a free quote after a look. We do not publish a stone repair price."),
            ("How much do stone repairs cost?",
             "Stone repairs are a free quote. The cost depends on how much stone is damaged and how we reach it. Lime repointing, if the joints need lime, is also quoted after a look. Cement-mix brick repointing, where that is the right job, starts from £30 per m²."),
            ("Can you match the existing stone?",
             "We match the repair to the stone that is already there as closely as we can. On older walls an exact match is not always available, and we will say so before you agree the work."),
            ("What if the property is listed?",
             "We can quote the repair. If the building is listed or in a conservation area, you may need consent before work starts. That consent is for you to confirm."),
            ("Which areas do you cover?",
             f"Stone repairs are available across {AREA_SERVED_TEXT}."),
        ],
        related=["lime-repointing", "brick-repairs", "garden-wall-repairs", "brick-repointing", "exterior-structural-repairs"],
        schema_desc="Stone repairs for walls, sills and steps in Preston, including failed joints. Free quote after assessment.",
    ),
    dict(
        slug="lintel-replacement", cluster="repairs",
        h1="Lintel Replacement in Preston",
        tagline="Failed lintels over windows and doors",
        price="Free Quote", price_note="quoted after a free assessment",
        meta_title="Lintel Replacement Preston | Windows & Doors | GreenFix",
        meta_description="Lintel replacement in Preston where a lintel over a window or door has failed and the brickwork above is cracking or dropping. Free quote.",
        intro="Lintel replacement in Preston is for a lintel over a window or door that has failed, where the brickwork above the opening is cracking or starting to drop. GreenFix assesses the opening and quotes the replacement before any work starts. There is no published price. If the opening needs a structural design before it can be repaired, we tell you that before anything is booked.",
        cards=[
            ("Windows and Doors", "Failed lintels over window and door openings, assessed from the cracking or movement above them."),
            ("Brickwork Above the Opening", "The courses above the lintel made good once the lintel itself has been dealt with."),
            ("Told Before We Start", "You get the scope and the quote in writing. Extra work is not added without you agreeing it."),
            ("Structural Design Called Out", "If the job needs a structural calculation, we say so before the work is booked. We do not start on a guess."),
        ],
        faqs=[
            ("How do I know a lintel needs replacing?",
             "The usual signs are cracks in the brickwork above a window or door, or a course of bricks that has started to drop. We look at the opening before saying whether the lintel needs replacing."),
            ("How much does lintel replacement cost?",
             "It is a free quote after we have seen the opening. We do not publish a price. The cost depends on the opening, the lintel and the access."),
            ("Do you replace lintels over both windows and doors?",
             "Yes. Window openings and door openings are both covered. Window repairs and door repairs are separate services where the frame, hinges or seals are the problem rather than the lintel."),
            ("Will you need a structural engineer?",
             "Some openings do. If a structural design is needed, we tell you before the work is booked. We do not include that design in a guess at the price."),
            ("Which areas do you cover?",
             f"Lintel replacement is available across {AREA_SERVED_TEXT}."),
        ],
        related=["window-repairs", "door-repairs", "brick-repairs", "exterior-structural-repairs", "porch-repairs"],
        schema_desc="Lintel replacement over windows and doors in Preston, where the lintel has failed and the brickwork above is cracking or dropping. Free quote.",
    ),
    dict(
        slug="porch-roof-repairs", cluster="repairs",
        h1="Porch Roof Repairs in Preston",
        tagline="Leaking or damaged porch roofs",
        price="Free Quote", price_note="quoted after a free assessment",
        meta_title="Porch Roof Repairs Preston | Free Quote | GreenFix",
        meta_description="Porch roof repairs in Preston for a leaking or damaged porch roof. Separate from porch door and frame repairs. Assessed first. Free quote.",
        intro="Porch roof repairs in Preston fix a porch roof that is leaking or damaged. This is the roof itself, not the porch door, frame or seals, which are on our porch repairs page. GreenFix looks at the roof and quotes the repair before starting. Porch roofs are not all built the same way, so there is no published price.",
        cards=[
            ("Leaking Roofs", "We find where the porch roof is letting water in and quote the repair that stops it."),
            ("Damaged Covering", "The roof covering repaired or the failed part replaced, once we have seen how the porch is built."),
            ("Separate from the Door", "Porch doors, frames and seals are porch repairs. This page is the roof."),
            ("Free Assessment", "Photos help. The quote follows a look when we need one, and you agree the cost before work starts."),
        ],
        faqs=[
            ("Do you repair porch roofs?",
             "Yes. We repair leaking or damaged porch roofs across Preston. The job is a free quote after we have seen the roof. We do not publish a porch roof price."),
            ("Is this the same as porch repairs?",
             "No. Porch repairs cover the porch door, the frame and the seals. Porch roof repairs are the roof. Both can be quoted together if the porch needs both."),
            ("How much does a porch roof repair cost?",
             "It is a free quote. The cost depends on the covering, the damage and the access. Send photos taken from a safe position if you have them."),
            ("Can you repair the house roof at the same time?",
             "Slipped, cracked or missing tiles on the main roof are a roof tile repair, from £250 as a guide price. We will say if that is a separate job from the porch roof."),
            ("Which areas do you cover?",
             f"Porch roof repairs are available across {AREA_SERVED_TEXT}."),
        ],
        related=["porch-repairs", "roof-tile-repairs", "door-repairs", "repairs-and-maintenance"],
        schema_desc="Porch roof repairs in Preston for leaking or damaged porch roofs. Free quote after assessment. Separate from porch door, frame and seal repairs.",
    ),
])

SERVICE_BY_SLUG = {s["slug"]: s for s in SERVICES}


# ---------------------------------------------------------------------------
# Shared rendering helpers
# ---------------------------------------------------------------------------

def esc(text):
    """Minimal HTML-escape for text we interpolate (data above is trusted,
    but this guards against stray & characters breaking markup)."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cluster_crumb(slug):
    """(name, path) for the service's category breadcrumb."""
    cluster = SERVICE_BY_SLUG[slug]["cluster"]
    return next((c["label"], c["path"]) for c in CLUSTERS if c["key"] == cluster)


def sector_url(fname):
    """Extensionless canonical path for a sector page file."""
    slug = fname[:-5] if fname.endswith(".html") else fname
    return f"/{slug}"


def render_head(*, title, description, canonical_path, og_image=None, extra_schema="", preload_image=None):
    canonical = f"{DOMAIN}{canonical_path}"
    og_image = og_image or f"{DOMAIN}/{OG_IMAGE}"
    preload_html = (
        f'\n    <link rel="preload" as="image" href="{preload_image}" type="image/webp">'
        if preload_image else ""
    )
    return f"""<meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{esc(title)}</title>
    <meta name="description" content="{esc(description)}">
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
    <meta name="theme-color" content="#1a5d3a">
    <link rel="canonical" href="{canonical}">
    <link rel="icon" type="image/x-icon" href="/favicon.ico">
    <link rel="icon" type="image/svg+xml" href="/favicon.svg">
    <link rel="stylesheet" href="/assets/site.css">{preload_html}
    <meta property="og:title" content="{esc(title)}">
    <meta property="og:description" content="{esc(description)}">
    <meta property="og:type" content="business.business">
    <meta property="og:url" content="{canonical}">
    <meta property="og:image" content="{og_image}">
    <meta property="og:site_name" content="{BUSINESS_NAME}">
    <meta property="og:locale" content="en_GB">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{esc(title)}">
    <meta name="twitter:description" content="{esc(description)}">
    <meta name="twitter:image" content="{og_image}">
{extra_schema}"""


def local_business_schema():
    """Sitewide LocalBusiness block. areaServed is the owner-confirmed list
    in AREA_SERVED (27 Nov 2026)."""
    data = {
        "@context": "https://schema.org",
        "@type": ["HomeAndConstructionBusiness", "GeneralContractor", "LandscapingBusiness"],
        "@id": BUSINESS_ID,
        "name": BUSINESS_NAME,
        "legalName": LEGAL_NAME,
        "alternateName": ["GreenFix", "GreenFix Exterior Care"],
        "description": (
            "Property maintenance, painting and decorating, garden care and exterior repairs "
            "for homeowners, landlords, letting agents and businesses across "
            f"{AREA_SERVED_TEXT}. "
            "Garden care includes maintenance, grass cutting, hedge trimming, weed control and garden clearance. "
            "Repairs include chimney repairs, stone repairs, lintel replacement, porch roof repairs and lime repointing."
        ),
        "url": DOMAIN + "/",
        "telephone": PHONE_TEL,
        "email": EMAIL,
        "logo": f"{DOMAIN}/{LOGO_IMG}",
        "image": f"{DOMAIN}/{OG_IMAGE}",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": STREET_ADDRESS,
            "addressLocality": POSTAL_LOCALITY,
            "addressRegion": ADDRESS_REGION,
            "postalCode": POSTAL_CODE,
            "addressCountry": "GB",
        },
        "geo": {
            "@type": "GeoCoordinates",
            "latitude": float(GEO_LATITUDE),
            "longitude": float(GEO_LONGITUDE),
        },
        "hasMap": GOOGLE_MAPS_SHARE_URL,
        "openingHoursSpecification": OPENING_HOURS_SPEC,
        "areaServed": [
            {"@type": "City" if name == "Preston" else "Place", "name": name}
            for name in AREA_SERVED
        ],
        "foundingDate": FOUNDED,
        "priceRange": "££",
        "currenciesAccepted": "GBP",
        "identifier": {
            "@type": "PropertyValue",
            "propertyID": "Companies House",
            "value": COMPANY_NUMBER,
        },
        "sameAs": [FACEBOOK, LINKEDIN, TIKTOK, COMPANIES_HOUSE_URL],
        "hasCredential": [{
            "@type": "EducationalOccupationalCredential",
            "name": "Environment Agency registered waste carrier",
            "credentialCategory": "Registration",
        }],
    }
    return json.dumps(data, indent=2)


def service_schema(service):
    data = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": service["h1"].split(" in ")[0],
        "description": service["schema_desc"],
        "provider": {"@id": BUSINESS_ID},
        "areaServed": AREA_SERVED,
        "url": f"{DOMAIN}/{service['slug']}",
    }
    if service["slug"] == "salt-spreading":
        data["@id"] = f"{data['url']}#service"
        data["serviceType"] = "Commercial and domestic gritting and salt spreading"
    if not service["price"].lower().startswith(("quotation", "free quote")):
        # Extract a leading numeric guide price for structured data.
        import re as _re
        m = _re.search(r"\d+", service["price"])
        if m:
            data["offers"] = {
                "@type": "Offer",
                "priceCurrency": "GBP",
                "price": m.group(0),
                "description": f"{service['price']} — {service['price_note']}",
            }
    return json.dumps(data, indent=2)


def breadcrumb_schema(items):
    """items: list of (name, path_or_None) tuples.

    Google requires every ListItem to have position, name, and item as an
    absolute URL. The last item may omit item; Google then uses the page URL.
    """
    elements = []
    last = len(items)
    for i, (name, path) in enumerate(items, 1):
        el = {"@type": "ListItem", "position": i, "name": name}
        if path:
            el["item"] = path if path.startswith(("http://", "https://")) else f"{DOMAIN}{path}"
        elif i != last:
            raise ValueError(
                f"Breadcrumb ListItem {i} ({name!r}) needs an absolute item URL"
            )
        elements.append(el)
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": elements,
    }, indent=2)


def faq_schema(faqs):
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faqs
        ],
    }, indent=2)


def render_breadcrumb_html(items):
    """items: list of (name, path_or_None)"""
    lis = []
    for name, path in items:
        if path is None:
            lis.append(f'<li aria-current="page">{esc(name)}</li>')
        else:
            lis.append(f'<li><a href="{path}">{esc(name)}</a></li>')
    return f"""    <nav class="breadcrumb" aria-label="Breadcrumb">
        <ol>{''.join(lis)}</ol>
    </nav>
"""


def render_nav_item(label, panel_id, links):
    panel = "\n                        ".join(
        f'<a href="{url}">{esc(text)}</a>' for url, text in links
    )
    return f"""<div class="nav-item">
                    <button type="button" class="nav-label" aria-expanded="false" aria-controls="{panel_id}">{esc(label)}</button>
                    <div class="mega-panel" id="{panel_id}" hidden>
                        {panel}
                    </div>
                </div>"""


def render_header():
    service_groups = []
    for cluster in CLUSTERS:
        links = [
            (f"/{slug}", SERVICE_BY_SLUG[slug]["h1"].split(" in ")[0])
            for slug in cluster["slugs"]
        ]
        service_groups.append(render_nav_item(cluster["label"], f"nav-{cluster['key']}", links))
    sector_links = [(sector_url(fname), label) for fname, label in SECTORS]
    town_links = [(f"/{town['slug']}", town["name"]) for town in TOWN_PAGES]
    navigation_groups = "\n                ".join([
        *service_groups,
        render_nav_item("Sectors We Work With", "nav-sectors", sector_links),
        render_nav_item("Areas", "nav-areas", town_links),
    ])
    return f"""    <a href="#main-content" class="skip-link">Skip to main content</a>
    <header>
        <div class="header-content">
            <div class="header-row">
                <a href="/" class="logo">
                    <img src="/{LOGO_IMG}" alt="{BUSINESS_NAME} logo" width="300" height="72" loading="eager">
                </a>
                <div class="header-actions">
                    <a href="tel:{PHONE_TEL}" class="phone-link">📞 <span class="phone-link-full">Call GreenFix</span><span class="phone-link-short">Call</span></a>
                    <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="primary-nav">Menu</button>
                </div>
            </div>
            <nav class="primary-nav" id="primary-nav" aria-label="Main navigation">
                {navigation_groups}
                <a href="/pricing-guide">Pricing</a>
                <a href="/blog">Blog</a>
                <a href="/about-greenfix">About</a>
                <a href="/before-after">Gallery</a>
                <a href="/#quote-form">Get a Quote</a>
            </nav>
        </div>
    </header>
"""


def render_footer():
    grounds = next(c for c in CLUSTERS if c["key"] == "grounds")
    repairs = next(c for c in CLUSTERS if c["key"] == "repairs")

    def col_links(slugs):
        return "\n                    ".join(
            f'<li><a href="/{s}">{esc(SERVICE_BY_SLUG[s]["h1"].split(" in ")[0])}</a></li>'
            for s in slugs
        )

    sector_lis = "\n                    ".join(
        f'<li><a href="{sector_url(fname)}">{esc(label)}</a></li>' for fname, label in SECTORS
    )
    town_lis = "\n                    ".join(
        f'<li><a href="/{t["slug"]}">{esc(t["name"])}</a></li>' for t in TOWN_PAGES
    )

    return f"""    <footer>
        <div class="footer-grid">
            <div class="footer-col">
                <h4>Grounds &amp; Garden Care</h4>
                <ul>
                    {col_links(grounds["slugs"])}
                </ul>
            </div>
            <div class="footer-col">
                <h4>Repairs &amp; Maintenance</h4>
                <ul>
                    {col_links(repairs["slugs"])}
                </ul>
            </div>
            <div class="footer-col">
                <h4>Sectors We Work With</h4>
                <ul>
                    {sector_lis}
                </ul>
                <h4 style="margin-top:1.25rem;">Areas We Cover</h4>
                <ul>
                    {town_lis}
                </ul>
            </div>
            <div class="footer-col">
                <h4>Company</h4>
                <ul>
                    <li><a href="/about-greenfix">About GreenFix</a></li>
                    <li><a href="/about-greenfix#complaints">Complaints Procedure</a></li>
                    <li><a href="/terms">Terms &amp; Conditions</a></li>
                    <li><a href="/privacy">Privacy Notice</a></li>
                    <li><a href="/health-and-safety-policy">Health and Safety Policy</a></li>
                    <li><a href="/pricing-guide">Pricing Guide</a></li>
                    <li><a href="/knowledge-base">Knowledge Base</a></li>
                    <li><a href="/blog">Blog</a></li>
                    <li><a href="/before-after">Before &amp; After Gallery</a></li>
                    <li><a href="tel:{PHONE_TEL}">\U0001F4DE {PHONE_DISPLAY}</a></li>
                    <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
                    <li><a href="{FACEBOOK}" target="_blank" rel="noopener noreferrer">Facebook</a></li>
                    <li><a href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">LinkedIn</a></li>
                    <li><a href="{TIKTOK}" target="_blank" rel="noopener noreferrer">TikTok</a></li>
                </ul>
            </div>
        </div>
        <div class="footer-map">
            <h4>Service Area</h4>
            <p>{AREA_SERVED_TEXT}.</p>
            <p>We visit your property. There is no customer reception at our registered office.</p>
            <p>Open: {HOURS_DISPLAY}</p>
        </div>
        <div class="footer-bottom">
            <p><strong>{BUSINESS_NAME}</strong> &mdash; Property Maintenance &amp; Exterior Care across Preston.</p>
            <p>{INSURANCE} &middot; {TRAINED} &middot; {WASTE_CARRIER} &middot; Prices shown are guide prices only.</p>
            <p>{LEGAL_NAME} &middot; Registered office: {DISPLAY_ADDRESS} &middot; <a href="tel:{PHONE_TEL}">03330 411938</a> &middot; Andrew direct: <a href="tel:+447447804597">07447 804597</a> &middot; <a href="mailto:{EMAIL}">{EMAIL}</a> &middot; Registered in England &amp; Wales, company no. {COMPANY_NUMBER}</p>
        </div>
    </footer>
"""


def render_trust_strip():
    return f"""    <section class="section-white" style="padding-top:0;">
        <div class="container">
            <div class="trust-strip">
                <span>✓ <strong>{INSURANCE}</strong></span>
                <span>✓ <strong>{TRAINED}</strong></span>
                <span>✓ <strong>{WASTE_CARRIER}</strong></span>
                <span>✓ <strong>New for {FOUNDED}</strong></span>
            </div>
        </div>
    </section>
"""


def render_blog_callout(service_slug):
    """Two-way link: if a blog post covers this service, surface it here.
    BLOG_BY_SERVICE is defined later in the file but resolved at call time,
    once build_service_pages() actually runs from main()."""
    post_slug = BLOG_BY_SERVICE.get(service_slug)
    if not post_slug:
        return ""
    post = BLOG_BY_SLUG[post_slug]
    return f"""    <section class="section-white">
        <div class="container" style="max-width:760px;text-align:center;">
            <h2 class="center">From the Blog</h2>
            <div class="card" style="text-align:left;">
                <h3><a href="/blog/{post_slug}" style="text-decoration:none;color:var(--dark-green);">{esc(post["title"])}</a></h3>
                <p>{esc(post["answer"])}</p>
                <p style="margin-top:0.75rem;"><a href="/blog/{post_slug}" style="color:var(--dark-green);font-weight:700;">Read the full answer &rarr;</a></p>
            </div>
        </div>
    </section>
"""


def render_page(*, head_html, body_html, extra_script=""):
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
{head_html}
</head>
<body>
{render_header()}
{body_html}
{render_footer()}
{extra_script}    <script src="/assets/site-nav.js" defer></script>
    <script src="/assets/quote-service.js" defer></script>
    <script src="/assets/chatbot.js" defer></script>
</body>
</html>
"""


def write_page(filename, html):
    path = os.path.join(ROOT, filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    print(f"wrote {filename} ({len(html)} bytes)")


# ---------------------------------------------------------------------------
# Service page rendering
# ---------------------------------------------------------------------------

def render_local_section(section):
    """Optional local-area block. Sits after the intro, before Why Choose."""
    if not section:
        return ""
    paragraphs = "\n            ".join(
        f'<p class="lede">{esc(p)}</p>' for p in section["paragraphs"]
    )
    items = "\n                ".join(f"<li>{esc(item)}</li>" for item in section["points"])
    return f"""
    <section class="section-white local-areas">
        <div class="container">
            <h2>{esc(section["heading"])}</h2>
            {paragraphs}
            <ul>
                {items}
            </ul>
        </div>
    </section>
"""


def render_extra_sections(sections):
    """Optional long-form sections for a service page. Inserted before the cards."""
    if not sections:
        return ""
    blocks = []
    for i, section in enumerate(sections):
        klass = "section-grey" if i % 2 == 0 else "section-white"
        if section.get("local"):
            klass += " local-areas"
        parts = ["<p>%s</p>" % esc(p) for p in section.get("paragraphs", [])]
        if section.get("html"):
            parts.append(section["html"])
        inner = "\n            ".join(parts)
        blocks.append(
            '    <section class="%s">\n'
            '        <div class="container" style="max-width:760px;">\n'
            '            <h2 class="center">%s</h2>\n'
            '            %s\n'
            '        </div>\n'
            '    </section>' % (klass, esc(section["heading"]), inner)
        )
    return "\n" + "\n".join(blocks) + "\n"


def render_service_page(service):
    canonical_path = f"/{service['slug']}"
    crumbs = [
        ("Home", "/"),
        cluster_crumb(service["slug"]),
        (service["h1"].split(" in ")[0], None),
    ]
    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema(crumbs)}\n    </script>',
        f'    <script type="application/ld+json">\n{service_schema(service)}\n    </script>',
        f'    <script type="application/ld+json">\n{faq_schema(service["faqs"])}\n    </script>',
    ])
    gritting = service["slug"] == "salt-spreading"
    head = render_head(
        title=service["meta_title"],
        description=service["meta_description"],
        canonical_path=canonical_path,
        og_image=f"{DOMAIN}{GRITTING_HERO}-1280.webp" if gritting else None,
        extra_schema=schema,
    )

    breadcrumb = render_breadcrumb_html(crumbs)

    cards_html = "\n                ".join(
        f'<div class="card"><h3>{esc(t)}</h3><p>{esc(txt)}</p></div>'
        for t, txt in service["cards"]
    )

    faqs_html = "\n                ".join(
        f'<div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>'
        for q, a in service["faqs"]
    )

    related_html = "\n                ".join(
        f'<a href="/{slug}">{esc(SERVICE_BY_SLUG[slug]["h1"].split(" in ")[0])}</a>'
        for slug in service["related"] if slug in SERVICE_BY_SLUG
    )
    extra_related = "".join(
        f'\n                <a href="{href}">{esc(label)}</a>'
        for href, label in service.get("extra_related", [])
    )

    price_note_html = f'<span class="price-note">{esc(service["price_note"])}</span>' if service.get("price_note") else ""
    service_name = service.get("quote_name") or service["h1"].split(" in ")[0]
    if service["slug"] in {"drain-repairs", "drainage-repairs"}:
        service_name = DRAINAGE_SERVICE
    quote_label = "Get a Gritting Quote" if gritting else "Request a Free Quote"
    quote_path = GRITTING_QUOTE if gritting else f'/?service={quote(service_name)}#quote-form'
    gritting_contact = (
        f'\n                <a href="{GRITTING_WHATSAPP}" class="btn btn-secondary">Email Your Details</a>'
        if gritting else ""
    )
    extra_services = (
        f'\n                <a href="{WINTER_PATH}">Winter Property Maintenance</a>'
        if gritting else ""
    )
    quote_message = (
        "Send the site or home postcode, the areas you need gritted and whether you want one visit or planned cover."
        if gritting else f"Call {PHONE_DISPLAY} or fill in our quote form &mdash; we respond within 24 hours."
    )

    body = f"""{breadcrumb}
    <section id="main-content" class="hero">
        <div class="hero-content">
            <h1>{esc(service["h1"])}</h1>
            <p class="tagline">{esc(service["tagline"])}</p>
            <div class="price-badge">{esc(service["price"])}{price_note_html}</div>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="{quote_path}" class="btn btn-secondary">{quote_label}</a>{gritting_contact}
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <p class="lede">{esc(service["intro"])}</p>
        </div>
    </section>
{render_trust_strip()}{render_local_section(service.get("local_section"))}{render_extra_sections(service.get("sections"))}
    <section class="section-grey">
        <div class="container">
            <h2 class="center">{"Sites and Areas We Grit" if gritting else "Why Choose GreenFix"}</h2>
            <div class="grid grid-2">
                {cards_html}
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2 class="center">Frequently Asked Questions</h2>
            <div class="grid grid-2">
                {faqs_html}
            </div>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2 class="center">Related Services</h2>
            <div class="related-links" style="justify-content:center;">
                {related_html}{extra_related}{extra_services}
            </div>
        </div>
    </section>
{render_blog_callout(service["slug"])}
    <section class="final-cta">
        <div class="container">
            <h2>Get a Free Quote for {esc(service["h1"].split(" in ")[0])}</h2>
            <p>{quote_message}</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="{quote_path}" class="btn btn-secondary">{quote_label}</a>
            </div>
        </div>
    </section>
"""

    if service.get("coming_soon"):
        body = body.replace(render_trust_strip(), "")
        body = body.replace(f'href="{quote_path}" class="btn btn-secondary">{quote_label}', 'href="#service-status" class="btn btn-secondary">Service status')
        start = body.index('    <section class="final-cta">')
        body = body[:start] + '\n<section class="section-white" id="service-status"><div class="container"><h2>PAT testing is not yet available</h2><p>Bookings will open only once training, suitable equipment and insurance are confirmed.</p><p>Read <a href="https://www.hse.gov.uk/electricity/faq-portable-appliance-testing.htm" target="_blank" rel="noopener">HSE guidance on portable appliance testing</a>.</p></div></section>\n'
    return render_page(head_html=head, body_html=body)


def build_service_pages():
    for service in SERVICES:
        html = render_service_page(service)
        write_page(f"{service['slug']}.html", html)


import datetime as _datetime
TODAY_ISO = _datetime.date.today().isoformat()

QUOTE_FORM_HTML = f"""    <section class="section-white" id="quote-form">
        <div class="form-container">
            <h2 class="center">Request a Free Quote or Book a Site Visit</h2>
            <p class="lede center" style="margin-bottom:1.5rem;">Decorating, a rental refresh or exterior care? Tell us the work, property and target date. We will confirm the scope and availability by phone. PAT testing bookings are not open.</p>
            <form class="quote-form" name="quote-request" method="POST" action="https://forms.heimdell-tech-ai.co.uk/greenfix/quote-request" id="quoteForm">
                <input type="hidden" name="form-name" value="quote-request" />
                <input type="text" name="bot-field" class="bot-field" tabindex="-1" aria-hidden="true" />
                <div class="form-group">
                    <label for="fullname">Full Name <span class="required">*</span></label>
                    <input type="text" id="fullname" name="full_name" required>
                </div>
                <div class="form-group">
                    <label for="phone">Phone Number <span class="required">*</span></label>
                    <input type="tel" id="phone" name="phone_number" required placeholder="07xxx xxxxxx">
                </div>
                <div class="form-group">
                    <label for="address">Property Address or Area <span class="required">*</span></label>
                    <input type="text" id="address" name="property_address" required placeholder="E.g., Preston / 123 High Street">
                </div>
                <div class="form-group">
                    <label for="service">Which service do you need?</label>
                    <select id="service" name="service_type">
                        <option value="">Please select</option>
                        <option>Painting &amp; decorating</option>
                        <option>Landlord &amp; letting agent maintenance</option>
                        <option>Garden &amp; grounds maintenance</option>
                        <option>Exterior care &amp; repairs</option>
                        <option>Planned property maintenance</option>
                        <option>{esc(GRITTING_SERVICE)}</option>
                        <option>{esc(WINTER_SERVICE)}</option>
                        <option>{esc(DRAINAGE_SERVICE)}</option>
                        <option>{esc(RESEALING_SERVICE)}</option>
                        <option>Storm Damage Repairs</option>
                        <option>Other / several services</option>
                    </select>
                    <small>PAT testing is coming soon and cannot currently be booked.</small>
                </div>
                <div class="form-group">
                    <label for="message">What work needs doing? <span class="required">*</span></label>
                    <textarea id="message" name="message" required placeholder="Tell us the service, rooms or exterior areas, condition, approximate sizes and target date. For several properties, include each location."></textarea>
                    <small id="winter-quote-hint" hidden></small>
                </div>
                <div class="form-group">
                    <label for="visit-date">Preferred Visit Date <span style="font-weight:400;color:var(--grey);">(optional)</span></label>
                    <input type="date" id="visit-date" name="preferred_visit_date" min="{TODAY_ISO}">
                </div>
                <div class="form-group">
                    <label for="visit-time">Preferred Time of Day</label>
                    <select id="visit-time" name="preferred_time_of_day">
                        <option value="">No preference</option>
                        <option value="morning">Morning</option>
                        <option value="afternoon">Afternoon</option>
                        <option value="either">Either — whatever's soonest</option>
                    </select>
                </div>
                <div class="form-note">
                    <strong>Booking a visit?</strong> A preferred date isn't a guaranteed slot — we'll call or text you to confirm it works before it's locked in.
                </div>
                <div class="form-group">
                    <label>Property Type</label>
                    <div class="checkbox-group">
                        <label><input type="checkbox" name="property_type[]" value="residential"> Home / Residential</label>
                        <label><input type="checkbox" name="property_type[]" value="care-home"> Care Home / Supported Living</label>
                        <label><input type="checkbox" name="property_type[]" value="factory-warehouse"> Factory / Warehouse</label>
                        <label><input type="checkbox" name="property_type[]" value="estate-heritage"> Estate / Heritage Grounds</label>
                        <label><input type="checkbox" name="property_type[]" value="church"> Church / Community Building</label>
                        <label><input type="checkbox" name="property_type[]" value="school-nursery"> School / Nursery</label>
                        <label><input type="checkbox" name="property_type[]" value="pub-restaurant"> Pub / Restaurant</label>
                        <label><input type="checkbox" name="property_type[]" value="shop-retail"> Shop / Retail Unit</label>
                        <label><input type="checkbox" name="property_type[]" value="event-venue"> Event Site / Venue</label>
                        <label><input type="checkbox" name="property_type[]" value="commercial-unit"> Commercial Unit / Business</label>
                        <label><input type="checkbox" name="property_type[]" value="other"> Other</label>
                    </div>
                </div>
                <div class="consent-checkbox">
                    <input type="checkbox" id="consent" name="consent" value="yes" required>
                    <p><label for="consent">I agree for {BUSINESS_NAME} to contact me about this quote request.</label></p>
                </div>
                <div class="form-note">
                    <strong>Have photos?</strong> Email them to <strong>admin@greenfixexterior-care.co.uk</strong> for a faster quote. We'll respond the same day.
                </div>
                <button type="submit" class="btn-submit btn">Get My Free Quote</button>
            </form>
        </div>
    </section>
"""


HOMEPAGE_FAQS = [
    ("What property maintenance services do you offer?",
     "GreenFix offers painting and decorating, rental property refreshes, minor repairs, grounds and garden maintenance and exterior care. We support homeowners, landlords, letting agents and businesses. PAT testing is coming soon and is not yet available to book."),
    ("What areas do you cover?",
     f"{AREA_SERVED_TEXT}."),
    ("Are you insured?",
     f"Yes, {BUSINESS_NAME} holds {INSURANCE} and is a {WASTE_CARRIER}."),
    ("How does pricing work?",
     "Most services have a guide 'from' price shown on their page. The final price depends on the size and specifics of the job, confirmed after a free assessment or quote."),
    ("Do you work with businesses as well as homeowners?",
     "Yes, alongside residential work we support care homes, churches, schools, pubs, restaurants, shops, factories, warehouses, estates and event venues."),
    ("Can I book gritting for my driveway in Preston?",
     "Yes. GreenFix offers commercial and domestic gritting for car parks, business entrances, driveways, paths, steps, ramps and entrances. Send your postcode and which areas need treating so we can check availability."),
    ("Can I book winter gritting for a single visit?",
     "Yes. Ask for one visit or discuss planned winter cover. We confirm the areas, access, visit times and price before booking."),
    ("How do I get a quote?",
     f"Call {PHONE_DISPLAY}, or use the quote form on this site. We respond within 24 hours."),
]


GARDEN_SUBSCRIPTION_HTML = '    <section class="services-section" style="background:#f0f7f3;padding:3rem 1.25rem;" aria-labelledby="subscription-heading">\n      <div class="container" style="max-width:960px;margin:0 auto;text-align:center;">\n        <h2 id="subscription-heading" style="color:var(--dark-green);font-size:1.6rem;margin-bottom:0.5rem;">Monthly Garden Maintenance Plans</h2>\n        <p style="color:#555;margin-bottom:2rem;font-size:1rem;">Set up once by Direct Debit - no contract lock-in, cancel any time.</p>\n        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1.25rem;margin-bottom:2rem;">\n          <div style="background:#fff;border:2px solid #d4e8d8;border-radius:1rem;padding:1.75rem 1.25rem;">\n            <p style="font-size:1.1rem;font-weight:700;color:var(--dark-green);margin-bottom:0.5rem;">Lawn Package</p>\n            <p style="font-size:2rem;font-weight:800;color:#1a1a1a;margin:0;">£39<span style="font-size:0.95rem;font-weight:400;color:#777;">/mo</span></p>\n            <p style="font-size:0.85rem;color:#555;margin:0.75rem 0;">Fortnightly visits: lawn mowing and edge tidy</p>\n          </div>\n          <div style="background:#fff;border:2px solid var(--dark-green);border-radius:1rem;padding:1.75rem 1.25rem;position:relative;">\n            <span style="position:absolute;top:-0.75rem;left:50%;transform:translateX(-50%);background:var(--dark-green);color:#fff;font-size:0.7rem;font-weight:700;padding:0.2rem 0.8rem;border-radius:999px;">MOST POPULAR</span>\n            <p style="font-size:1.1rem;font-weight:700;color:var(--dark-green);margin-bottom:0.5rem;">Silver Package</p>\n            <p style="font-size:2rem;font-weight:800;color:#1a1a1a;margin:0;">£59<span style="font-size:0.95rem;font-weight:400;color:#777;">/mo</span></p>\n            <p style="font-size:0.85rem;color:#555;margin:0.75rem 0;">Fortnightly visits. Lawns + hedge trimming included</p>\n          </div>\n          <div style="background:#fff;border:2px solid #d4e8d8;border-radius:1rem;padding:1.75rem 1.25rem;">\n            <p style="font-size:1.1rem;font-weight:700;color:var(--dark-green);margin-bottom:0.5rem;">Gold Package</p>\n            <p style="font-size:2rem;font-weight:800;color:#1a1a1a;margin:0;">£79<span style="font-size:0.95rem;font-weight:400;color:#777;">/mo</span></p>\n            <p style="font-size:0.85rem;color:#555;margin:0.75rem 0;">Fortnightly visits. Lawns + hedges + weeding</p>\n          </div>\n        </div>\n        <a href="/garden-maintenance-subscription" style="display:inline-block;padding:0.9rem 2.5rem;font-size:1rem;font-weight:700;background:var(--dark-green);color:#fff;border-radius:0.5rem;text-decoration:none;">Sign Up and Set Up Direct Debit</a>\n        <p style="font-size:0.8rem;color:#888;margin-top:0.75rem;">Powered by GoCardless - Cancel any time</p>\n      </div>\n    </section>'


def render_google_reviews():
    """Homepage section quoting the Google reviews file verbatim.

    scripts/google-reviews.json is the only source. Names, star ratings,
    relative times and review text are inserted unchanged, including
    spelling, punctuation and line breaks. Owner replies are not published.
    Review and AggregateRating schema are omitted: these are Google's
    reviews, not first-party markup.
    """
    path = os.path.join(ROOT, "scripts", "google-reviews.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    reviews = data["reviews"]
    if not isinstance(reviews, list) or not reviews:
        raise ValueError("Google reviews file has no reviews")
    if len(reviews) != data["listing_review_count"]:
        raise ValueError("listing_review_count does not match the number of reviews")
    cards = []
    for review in reviews:
        extra = set(review) - {"name", "stars", "when", "text"}
        if extra:
            raise ValueError(
                "Unexpected Google review fields (do not publish owner replies): "
                + ", ".join(sorted(extra))
            )
        name = review["name"]
        when = review["when"]
        text = review["text"]
        stars = review["stars"]
        if not all(isinstance(value, str) for value in (name, when, text)):
            raise ValueError("Google review name, time and text must be strings")
        if isinstance(stars, bool) or not isinstance(stars, int) or not 1 <= stars <= 5:
            raise ValueError(f"Google review star rating must be 1 to 5 for {name}")
        cards.append(
            '                <blockquote class="card google-review">\n'
            '                    <p class="google-review-meta">'
            f'<cite class="google-review-name">{esc(name)}</cite>'
            f'<span class="google-review-stars" aria-hidden="true">{"★" * stars}</span>'
            f'<span class="visually-hidden">{stars} out of 5 stars.</span>'
            '<span class="google-review-source">Google review</span>'
            f'<span class="google-review-when">{esc(when)}</span>'
            '</p>\n'
            f'                    <p class="google-review-text">{esc(text)}</p>\n'
            '                </blockquote>'
        )
    rating = data["listing_rating"]
    count = data["listing_review_count"]
    url = data["reviews_url"]
    if not isinstance(rating, str) or not isinstance(url, str) or not url.startswith("https://"):
        raise ValueError("Google reviews rating or URL is missing")
    html = (
        '    <section class="section-grey google-reviews" id="google-reviews" aria-labelledby="google-reviews-heading">\n'
        '        <div class="container">\n'
        '            <h2 class="center" id="google-reviews-heading">What our customers say on Google</h2>\n'
        f'            <p class="google-reviews-summary">{esc(rating)} from {count} Google reviews</p>\n'
        f'            <p class="google-reviews-all"><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">See all reviews on Google</a></p>\n'
        '            <div class="grid grid-2">\n'
        + "\n".join(cards)
        + "\n"
        '            </div>\n'
        '        </div>\n'
        '    </section>\n'
    )
    _assert_google_reviews_verbatim(html, reviews, rating, count, url)
    return html


def _assert_google_reviews_verbatim(html, reviews, rating, count, url):
    """Fail the build if a review is rewritten, trimmed or given schema."""
    from html.parser import HTMLParser

    class Parser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.texts = []
            self.names = []
            self.whens = []
            self._mode = None
            self._buf = []

        def handle_starttag(self, tag, attrs):
            classes = dict(attrs).get("class", "").split()
            if tag == "p" and "google-review-text" in classes:
                self._mode = "text"
                self._buf = []
            elif tag == "cite" and "google-review-name" in classes:
                self._mode = "name"
                self._buf = []
            elif tag == "span" and "google-review-when" in classes:
                self._mode = "when"
                self._buf = []

        def handle_endtag(self, tag):
            if self._mode == "text" and tag == "p":
                self.texts.append("".join(self._buf))
                self._mode = None
            elif self._mode == "name" and tag == "cite":
                self.names.append("".join(self._buf))
                self._mode = None
            elif self._mode == "when" and tag == "span":
                self.whens.append("".join(self._buf))
                self._mode = None

        def handle_data(self, data):
            if self._mode:
                self._buf.append(data)

    forbidden_schema = (
        "AggregateRating",
        "itemtype=",
        "itemscope",
        "schema.org/Review",
        '"@type": "Review"',
        '"@type":"Review"',
    )
    if any(token in html for token in forbidden_schema):
        raise ValueError("Google reviews section must not include review schema")
    parser = Parser()
    parser.feed(html)
    parser.close()
    if parser.texts != [review["text"] for review in reviews]:
        raise ValueError("Generated review text does not match scripts/google-reviews.json")
    if parser.names != [review["name"] for review in reviews]:
        raise ValueError("Generated reviewer names do not match scripts/google-reviews.json")
    if parser.whens != [review["when"] for review in reviews]:
        raise ValueError("Generated review times do not match scripts/google-reviews.json")
    summary = f"{rating} from {count} Google reviews"
    if summary not in html:
        raise ValueError("Google reviews summary line is missing")
    if f'href="{esc(url)}"' not in html:
        raise ValueError("Google reviews link does not match the file")


def render_homepage():
    # The published index.html has later copy this function does not
    # reproduce. Regenerating the whole page would overwrite it. The Google
    # reviews block below is inserted into the existing homepage as well.
    grounds = next(c for c in CLUSTERS if c["key"] == "grounds")
    repairs = next(c for c in CLUSTERS if c["key"] == "repairs")

    def service_card(slug):
        s = SERVICE_BY_SLUG[slug]
        name = s.get("card_name") or s["h1"].split(" in ")[0]
        blurb = s.get("card_tagline") or s["tagline"]
        return (f'<a class="card" style="text-decoration:none;display:block;" href="/{slug}">'
                f'<h3>{esc(name)}</h3><p>{esc(blurb)}</p>'
                f'<p style="color:var(--dark-green);font-weight:700;margin-top:0.5rem;">{esc(s["price"])}</p></a>')

    grounds_cards = "\n                ".join(
        service_card(slug) for slug in sorted(grounds["slugs"], key=lambda slug: slug != "salt-spreading")
    )
    repairs_cards = "\n                ".join(service_card(s) for s in repairs["slugs"])

    sector_cards = "\n                ".join(
        f'<a class="card" style="text-decoration:none;display:block;" href="{sector_url(fname)}"><h3>{esc(label)}</h3></a>'
        for fname, label in SECTORS
    )

    faqs_html = "\n                ".join(
        f'<div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in HOMEPAGE_FAQS
    )

    town_cards = "\n                ".join(
        f'<a class="card" style="text-decoration:none;display:block;" href="/{t["slug"]}">'
        f'<h3>{esc(t["name"])}</h3><p>{esc(t["card"])}</p></a>'
        for t in TOWN_PAGES
    )
    town_area_links = ", ".join(
        f'<a href="/{t["slug"]}">{esc(t["name"])}</a>' for t in TOWN_PAGES[:-1]
    ) + f' and <a href="/{TOWN_PAGES[-1]["slug"]}">{esc(TOWN_PAGES[-1]["name"])}</a>'

    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{faq_schema(HOMEPAGE_FAQS)}\n    </script>',
        f'    <script type="application/ld+json">\n{winter_webpage_schema("/", "Garden Maintenance, Grounds Care, Painting and Repairs in Preston")}\n    </script>',
    ])

    head = render_head(
        title="Garden & Grounds Maintenance, Painting and Repairs Preston | GreenFix",
        description="Garden services, grounds maintenance, painting and decorating, exterior repairs and winter gritting in Preston, Penwortham, Fulwood and Leyland. Free quotes.",
        canonical_path="/",
        og_image=f"{DOMAIN}{GRITTING_HERO}-1280.webp",
        extra_schema=schema,
    )

    body = f"""    <main id="main-content">
    <section class="hero winter-hero">
        <div class="hero-content">
            <img class="hero-image winter-hero-image"
                 src="{GRITTING_HERO}-1280.webp"
                 srcset="{GRITTING_HERO}-480.webp 480w, {GRITTING_HERO}-800.webp 800w, {GRITTING_HERO}-1280.webp 1280w"
                 sizes="(max-width: 880px) calc(100vw - 2.5rem), 820px"
                 alt="A worker pushing a wheeled salt spreader across a residential driveway"
                 width="1280" height="640" fetchpriority="high">
            <h1>Garden Maintenance, Grounds Care, Painting and Repairs in Preston</h1>
            <h2>Winter Gritting for Car Parks, Driveways, Paths and Entrances</h2>
            <p class="hero-desc">GreenFix provides garden maintenance, exterior repairs and commercial and domestic gritting across Preston and the nearby towns listed below. Get a free quote for one-off gritting or planned winter visits for car parks, driveways, paths, steps and entrances.</p>
            <p class="hero-desc"><a href="/garden-maintenance">Garden maintenance</a>, <a href="/garden-tidy-ups">garden tidy-ups</a>, <a href="/gate-repairs">garden gate repairs</a>, <a href="/brick-repointing">brick repointing</a> and <a href="/exterior-structural-repairs">exterior structural repairs</a>. Areas we cover: {town_area_links}.</p>
            <div class="button-group">
                <a href="{GRITTING_QUOTE}" class="btn btn-primary">Get a Gritting Quote</a>
                <a href="{WINTER_PATH}" class="btn btn-secondary">See All Winter Services</a>
            </div>
            <p class="winter-hero-contact"><a href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a> · <a href="{GRITTING_WHATSAPP}">Email Your Details</a></p>
        </div>
    </section>

    <section class="section-white" aria-labelledby="preston-winter-services">
        <div class="container">
            <h2 id="preston-winter-services">Preston Winter Services</h2>
            <div class="grid grid-3">
                <div class="card"><h3><a href="/salt-spreading">Car Park &amp; Site Gritting</a></h3><p>Ask about one-off salting or planned winter visits for car parks, business entrances, driveways, paths and steps.</p></div>
                <div class="card"><h3><a href="/drain-repairs">Blocked Drains</a> &amp; <a href="/drainage-repairs">Garden Drainage</a></h3><p>Outdoor gullies, downpipes, channel drains and pooling on gardens, yards and driveways.</p></div>
                <div class="card"><h3><a href="{RESEALING_PATH}">Window &amp; Door Resealing</a></h3><p>Assessment of failed sealant, worn draught seals and rain getting in around exterior frames.</p></div>
            </div>
            <div class="related-links winter-links">
                <a href="/repairs-and-maintenance">Repairs and Maintenance</a>
                <a href="/storm-damage-repairs">Storm Damage Repairs</a>
                <a href="/paving-repairs">Paving Repairs</a>
            </div>
        </div>
    </section>

{render_google_reviews()}
    <section class="section-white" aria-labelledby="service-groups">
        <div class="container">
            <h2 class="center" id="service-groups">One contact for your property</h2>
            <p class="lede center">From a single decorating job to regular care across several properties.</p>
            <div class="grid grid-3">
                <div class="card"><h3>Exterior Care</h3><p>Gardens, communal grounds, fencing and gates.</p><a href="/#grounds-garden-care">Explore exterior services</a></div>
                <div class="card"><h3>Property Maintenance</h3><p>Interior and exterior painting, decorating, rental refreshes and agreed minor repairs.</p><p><a href="/services/painting-decorating">Painting &amp; decorating</a></p><p><a href="/services/landlord-property-maintenance">Landlords &amp; letting agents</a></p></div>
                <div class="card"><h3>PAT Testing <span class="launch-label">Coming soon</span></h3><p>Planned appliance inspections and testing for landlords and businesses. Bookings are not open.</p><a href="/services/pat-testing">Read about the planned service</a></div>
            </div>
        </div>
    </section>

{GARDEN_SUBSCRIPTION_HTML}

    <section class="section-white" id="grounds-garden-care">
        <div class="container">
            <h2 class="center">Grounds &amp; Garden Care</h2>
            <p class="lede center" style="margin-bottom:1.5rem;">Regular garden care and ground maintenance for homes and larger sites.</p>
            <div class="grid grid-3">
                {grounds_cards}
            </div>
        </div>
    </section>

    <section class="section-grey" id="repairs-and-maintenance">
        <div class="container">
            <h2 class="center">Repairs &amp; Maintenance</h2>
            <p class="lede center" style="margin-bottom:1.5rem;">Painting, decorating, rental refreshes, planned upkeep and exterior repairs.</p>
            <div class="grid grid-3">
                {repairs_cards}
            </div>
        </div>
    </section>

    <section class="section-white" id="sectors-we-work-with">
        <div class="container">
            <h2 class="center">Sectors We Work With</h2>
            <p class="lede center" style="margin-bottom:1.5rem;">Alongside homeowners, we support these sectors across Preston.</p>
            <div class="grid grid-3">
                {sector_cards}
            </div>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2 class="center">Why Choose GreenFix</h2>
            <div class="trust-strip">
                <span>✓ <strong>{INSURANCE}</strong></span>
                <span>✓ <strong>{TRAINED}</strong></span>
                <span>✓ <strong>{WASTE_CARRIER}</strong></span>
                <span>✓ <strong>New for {FOUNDED}</strong></span>
            </div>
        </div>
    </section>

{QUOTE_FORM_HTML}
    <section class="section-grey">
        <div class="container">
            <h2 class="center">Frequently Asked Questions</h2>
            <div class="grid grid-2">
                {faqs_html}
            </div>
        </div>
    </section>

    <section class="section-white" id="areas-we-cover">
        <div class="container">
            <h2 class="center">Areas We Cover</h2>
            <p class="lede center" style="margin-bottom:1.5rem;">We work across {AREA_SERVED_TEXT}.</p>
            <div class="grid grid-3">
                {town_cards}
            </div>
        </div>
    </section>

    <section class="final-cta">
        <div class="container">
            <h2>Get a Free Quote Today</h2>
            <p>Decorating, rental refresh or exterior care &mdash; call {PHONE_DISPLAY} or email photos for a fast estimate.</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
            </div>
        </div>
    </section>
    </main>
"""
    return render_page(head_html=head, body_html=body)


def build_homepage():
    write_page("index.html", render_homepage())


WINTER_CARDS = [
    ("/salt-spreading", "Salt Spreading & Gritting",
     "Commercial and domestic winter gritting for car parks, entrances, paths, steps, ramps and driveways. Ask about a one-off visit or planned cover."),
    ("/drain-repairs", "Blocked Drains & Drain Repairs",
     "Clearing blocked outdoor drains, gullies and downpipes, and repairing suitable cracked or collapsed drain sections."),
    ("/drainage-repairs", "Waterlogged Gardens & Surface Drainage",
     "Investigate pooling in gardens and on driveways and patios. Quote for channel drains, land drainage and soakaway work where suitable."),
    (RESEALING_PATH, "Window, Door & Porch Resealing",
     "Assess draughts and rain getting in around exterior frames. Quote for failed perimeter sealant or worn weather seals where suitable."),
    ("/storm-damage-repairs", "Storm, Fence, Gate & Roof Tile Repairs",
     "Assess damaged fencing, gates and slipped or broken tiles. Repair scope and access are confirmed for each job."),
    ("/paving-repairs", "Loose, Sunken & Damaged Paving",
     "Repair damaged paths, patios and access paving or relay loose and uneven slabs after assessment."),
    ("/garden-tidy-ups", "Winter Garden & Grounds Clearance",
     "Clear leaves and suitable garden debris from home paths, entrances and gardens."),
    ("/brick-repointing", "Frost-Damaged Brickwork & Pointing",
     "Assess loose mortar joints, damaged bricks and garden walls and quote for suitable repairs."),
    ("/planned-preventative-maintenance", "Planned Winter Property Checks",
     "Agree checks on drainage, paths, fencing, roof tiles and other exposed areas around your home."),
]

WINTER_FAQS = [
    ("Can GreenFix quote for several winter jobs?",
     "Yes. Send your postcode and a short list of the jobs. We can quote for gritting, drainage, resealing or exterior repairs at homes and managed sites."),
    ("Is a blocked drain the same as a waterlogged garden?",
     "A blocked drain is an issue with a specific pipe, gully or channel. A garden, driveway or yard that repeatedly holds water may need its wider surface drainage assessed."),
    ("Can you reseal a draughty window or external door?",
     "Yes, where a failed frame seal or worn weatherstrip is the cause. We check the frame, opening seals and route the water is taking before recommending work. Misting between panes usually indicates a problem with the glazing unit."),
    ("Can you grit a car park, business site or home driveway in Preston?",
     "Yes. Commercial and domestic gritting is covered on the salt spreading and gritting page. We quote for car parks, entrances, paths, steps and driveways. Send the postcode and the areas you need treated."),
    ("What information do you need for a winter quote?",
     "Send your postcode, the areas that need attention and any access restrictions. For gritting, tell us whether you need one visit or planned cover. Photos help us assess drainage or resealing work."),
]


def winter_webpage_schema(path, title, description=None):
    url = f"{DOMAIN}{path}"
    data = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "@id": f"{url}#webpage",
        "url": url,
        "name": title,
        "inLanguage": "en-GB",
        "publisher": {"@id": BUSINESS_ID},
    }
    if description:
        data["description"] = description
        data["mainEntity"] = {
            "@type": "Service",
            "@id": f"{url}#service",
            "name": title,
            "description": description,
            "provider": {"@id": BUSINESS_ID},
            "areaServed": AREA_SERVED,
            "hasOfferCatalog": {
                "@type": "OfferCatalog",
                "name": "GreenFix Winter Property Services",
                "itemListElement": [
                    {
                        "@type": "Offer",
                        "itemOffered": {
                            "@type": "Service",
                            "name": label,
                            "description": detail,
                            "url": f"{DOMAIN}{service_path}",
                        },
                    }
                    for service_path, label, detail in WINTER_CARDS
                ],
            },
        }
    else:
        data["about"] = [
            {"@id": f"{DOMAIN}/salt-spreading#service"},
            {"@id": f"{DOMAIN}{WINTER_PATH}#service"},
            {"@type": "Service", "name": "Garden Maintenance", "url": f"{DOMAIN}/garden-maintenance"},
            {"@type": "Service", "name": "Garden Tidy-Ups", "url": f"{DOMAIN}/garden-tidy-ups"},
            {"@type": "Service", "name": "Garden Gate Repairs", "url": f"{DOMAIN}/gate-repairs"},
            {"@type": "Service", "name": "Brick Repointing", "url": f"{DOMAIN}/brick-repointing"},
            {"@type": "Service", "name": "Exterior Structural Repairs", "url": f"{DOMAIN}/exterior-structural-repairs"},
        ]
    return json.dumps(data, indent=2)


def render_winter_page():
    title = "Winter Property Maintenance in Preston"
    description = (
        "Preston winter maintenance for homes and sites: gritting, blocked drains, resealing and storm repairs. Free quotes."
    )
    crumbs = [("Home", "/"), (title, None)]
    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema(crumbs)}\n    </script>',
        f'    <script type="application/ld+json">\n{faq_schema(WINTER_FAQS)}\n    </script>',
        f'    <script type="application/ld+json">\n{winter_webpage_schema(WINTER_PATH, title, description)}\n    </script>',
    ])
    cards = "\n                ".join(
        f'<div class="card"><h3><a href="{url}">{esc(label)}</a></h3><p>{esc(detail)}</p></div>'
        for url, label, detail in WINTER_CARDS
    )
    faqs = "\n                ".join(
        f'<div class="faq-item"><h3>{esc(question)}</h3><p>{esc(answer)}</p></div>'
        for question, answer in WINTER_FAQS
    )
    head = render_head(
        title="Winter Property Maintenance Preston | GreenFix", description=description,
        canonical_path=WINTER_PATH, og_image=f"{DOMAIN}{GRITTING_HERO}-1280.webp", extra_schema=schema,
    )
    body = f"""{render_breadcrumb_html(crumbs)}
    <main id="main-content">
    <section class="hero">
        <div class="hero-content">
            <h1>{title}</h1>
            <h2 class="winter-hero-subtitle">Gritting, Blocked Drains, Resealing &amp; Storm Repairs</h2>
            <div class="button-group">
                <a href="{WINTER_QUOTE}" class="btn btn-primary">Request a Winter Quote</a>
                <a href="/salt-spreading" class="btn btn-secondary">Commercial &amp; Car Park Gritting</a>
            </div>
        </div>
    </section>
    <section class="section-white" aria-labelledby="winter-services">
        <div class="container">
            <h2 id="winter-services">Winter Services for Homes and Sites</h2>
            <p class="lede winter-intro">GreenFix Exterior Care helps homes and managed sites across Preston with icy car parks, driveways and paths, blocked drains and other winter property repairs. For commercial gritting, car park salt spreading and ice treatment, see <a href="/salt-spreading">salt spreading and gritting</a>.</p>
            <div class="grid grid-2">
                {cards}
            </div>
            <div class="related-links winter-links">
                <a href="/?service={quote(DRAINAGE_SERVICE)}#quote-form">Get a Drainage Quote</a>
                <a href="/?service={quote(RESEALING_SERVICE)}#quote-form">Get a Resealing Quote</a>
                <a href="/window-repairs">Window Repairs</a>
                <a href="/door-repairs">Exterior Door Repairs</a>
                <a href="/porch-repairs">Porch Repairs</a>
                <a href="/slab-relaying">Slab Relaying</a>
                <a href="/garden-wall-repairs">Garden Wall Repairs</a>
            </div>
        </div>
    </section>
    <section class="section-grey">
        <div class="container">
            <h2>Winter Maintenance Questions</h2>
            <div class="grid grid-2">
                {faqs}
            </div>
        </div>
    </section>
    <section class="final-cta">
        <div class="container">
            <h2>Get a Winter Quote</h2>
            <p>Send your postcode, the work you need and any access details. Photos help us see what needs attention.</p>
            <div class="button-group">
                <a href="{WINTER_QUOTE}" class="btn btn-primary">Request a Winter Quote</a>
                <a href="tel:{PHONE_TEL}" class="btn btn-secondary">Call {PHONE_DISPLAY}</a>
            </div>
        </div>
    </section>
    </main>
"""
    return render_page(head_html=head, body_html=body)


# ---------------------------------------------------------------------------
# About page
# ---------------------------------------------------------------------------

def render_about():
    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema([("Home", "/"), ("About GreenFix", None)])}\n    </script>',
    ])
    head = render_head(
        title="About GreenFix | Property Maintenance & Exterior Care Preston",
        description=f"About {BUSINESS_NAME} — property maintenance, painting, decorating and exterior care across Preston, new for {FOUNDED}.",
        canonical_path="/about-greenfix",
        extra_schema=schema,
    )
    breadcrumb = render_breadcrumb_html([("Home", "/"), ("About GreenFix", None)])
    body = f"""{breadcrumb}
    <section id="main-content" class="hero">
        <div class="hero-content">
            <h1>About GreenFix</h1>
            <p class="tagline">Property Maintenance &amp; Exterior Care, New for {FOUNDED}</p>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2>Who We Are</h2>
            <p class="lede">GreenFix Exterior Care looks after gardens, grounds, painting and repairs across Preston and nearby towns. We traded as a sole trader before the limited company was registered on 26 May 2026, and we bring 16 years' trade experience to every job. Our work includes painting and decorating, rental refreshes, regular grounds and garden care and agreed exterior repairs. We're built on turning up when we say we will and doing the job properly, every time.</p>
            <p class="lede" style="margin-top:1rem;"><strong>Registered office (no customer visits):</strong> {DISPLAY_ADDRESS}</p>
            <p class="lede" style="margin-top:0.35rem;"><strong>Hours:</strong> {HOURS_DISPLAY}</p>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2 class="center">What We Cover</h2>
            <div class="grid grid-2">
                <div class="card">
                    <h3>Grounds &amp; Garden Care</h3>
                    <p>Lawn mowing, hedge trimming, garden tidy-ups, grounds maintenance for larger sites and window cleaning.</p>
                </div>
                <div class="card">
                    <h3>Repairs &amp; Maintenance</h3>
                    <p>Structural and brick repairs, garden wall and fence repairs, paving and patio repairs, roof tile repairs, drainage repairs, and window and door repairs.</p>
                </div>
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2 class="center">Fully Insured &amp; Compliant</h2>
            <div class="trust-strip">
                <span>✓ <strong>{INSURANCE}</strong></span>
                <span>✓ <strong>{TRAINED}</strong></span>
                <span>✓ <strong>{WASTE_CARRIER}</strong></span>
                <span>✓ <strong>New for {FOUNDED}</strong></span>
            </div>
        </div>
    </section>

    <section class="section-grey" id="complaints">
        <div class="container">
            <h2 class="center">Complaints Procedure</h2>
            <p class="lede center" style="margin-bottom:1.5rem;">We aim to get every job right first time. If something isn't right, here's what happens:</p>
            <div class="grid grid-2">
                {"".join(f'<div class="card"><h3>{i+1}. {esc(t)}</h3><p>{esc(d)}</p></div>' for i, (t, d) in enumerate(COMPLAINTS_STEPS))}
            </div>
        </div>
    </section>

    <section class="final-cta">
        <div class="container">
            <h2>Get a Free Quote</h2>
            <p>Call {PHONE_DISPLAY} or use our quote form &mdash; we respond within 24 hours.</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="/#quote-form" class="btn btn-secondary">Request a Free Quote</a>
            </div>
        </div>
    </section>
"""
    return render_page(head_html=head, body_html=body)


def build_about():
    write_page("about-greenfix.html", render_about())


# ---------------------------------------------------------------------------
# Gallery / recent work page
# ---------------------------------------------------------------------------

# Captions approved by Andrew, in photo order. Files under assets/gallery/
# are resized copies of those photos (same framing, no crop). Photo 8 is
# photo-08-plate-blurred, the copy with the van number plate blurred.
GALLERY_INTRO = (
    "Before-and-after photos of recent jobs by GreenFix across Preston and nearby areas."
)

# stem, width, height, title, detail (the approved words after the colon)
GALLERY_PHOTOS = [
    ("photo-01", 1280, 565,
     "Garden clearance and new patio",
     "an overgrown garden cleared, levelled and laid with new paving slabs."),
    ("photo-02", 1280, 848,
     "Lawn and garden tidy-up",
     "an overgrown side garden cut back, with the lawn mowed and the shrubs trimmed."),
    ("photo-03", 1280, 848,
     "Side passage clearance",
     "an overgrown side passage cleared of weeds, rubbish and waste, then slabbed."),
    ("photo-04", 1280, 848,
     "Lawn mowing",
     "a back lawn left to grow long, mowed and tidied."),
    ("photo-05", 1280, 1050,
     "Driveway block paving",
     "a gravel driveway lifted and replaced with a new block-paved driveway."),
    ("photo-06", 1280, 849,
     "Fallen tree removal",
     "a fallen tree cut up and lifted out by crane."),
    ("photo-07", 1280, 640,
     "Patio re-flagging, moss removal and fence painting",
     "the patio was re-flagged with new slabs, the moss cleared, the old washing machine drainage pipe under the window removed, and the fence painted."),
    ("photo-08-plate-blurred", 1280, 640,
     "Driveway weed control",
     "weeds cleared from the joints and edges of a block-paved driveway."),
    ("photo-09", 1280, 640,
     "Garden tidy-up",
     "long grass and weeds along the fence line cut back and cleared."),
    ("photo-10", 1280, 853,
     "Lawn restoration",
     "a lawn left to grow into long grass, cut back and mowed."),
    ("photo-11", 1280, 640,
     "Front lawn mowing",
     "an overgrown front lawn cut back and mowed."),
    ("photo-12", 1280, 619,
     "Garden clearance",
     "an overgrown back garden cleared back to short grass."),
]

# Matches section, container and card padding in assets/site.css.
GALLERY_IMG_SIZES = (
    "(max-width: 699px) calc(100vw - 7.5rem), "
    "(max-width: 1240px) calc((100vw - 11.25rem) / 2), 530px"
)


def gallery_photo_html(index, stem, width, height, title, detail):
    """One approved photo. The first sits near the top of the page; the rest
    are below the fold on a phone, so they are lazy-loaded."""
    sentence = detail[0].upper() + detail[1:]
    alt = f"Before-and-after photo: {title}. {sentence}"
    loading = "eager" if index == 0 else "lazy"
    srcset = ", ".join(
        f"/assets/gallery/{stem}-{w}.webp {w}w" for w in (480, 800, 1280)
    )
    return f"""<figure class="card job-photo">
                    <img src="/assets/gallery/{stem}-1280.webp"
                         srcset="{srcset}"
                         sizes="{GALLERY_IMG_SIZES}"
                         alt="{esc(alt)}"
                         width="{width}" height="{height}"
                         loading="{loading}" decoding="async">
                    <figcaption>
                        <h3>{esc(title)}</h3>
                        <p>{esc(sentence)}</p>
                    </figcaption>
                </figure>"""


def render_gallery():
    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema([("Home", "/"), ("Recent Work", None)])}\n    </script>',
    ])
    head = render_head(
        title="Recent Work | GreenFix Exterior Care Preston",
        description=GALLERY_INTRO,
        canonical_path="/before-after",
        extra_schema=schema,
    )
    breadcrumb = render_breadcrumb_html([("Home", "/"), ("Recent Work", None)])
    photos = "\n                ".join(
        gallery_photo_html(i, *photo) for i, photo in enumerate(GALLERY_PHOTOS)
    )
    body = f"""{breadcrumb}
    <section id="main-content" class="hero">
        <div class="hero-content">
            <h1>Recent Work</h1>
            <p class="tagline">The kind of jobs we handle across Preston</p>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <p class="lede center">{esc(GALLERY_INTRO)}</p>
        </div>
    </section>

    <section class="section-grey" aria-labelledby="job-photos-heading">
        <div class="container">
            <h2 id="job-photos-heading" class="center">Before and after</h2>
            <div class="grid grid-2">
                {photos}
            </div>
        </div>
    </section>

    <section class="final-cta">
        <div class="container">
            <h2>Get a Free Quote</h2>
            <p>Call {PHONE_DISPLAY} or use our quote form &mdash; we respond within 24 hours.</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="/#quote-form" class="btn btn-secondary">Request a Free Quote</a>
            </div>
        </div>
    </section>
"""
    return render_page(head_html=head, body_html=body)


def build_gallery():
    write_page("before-after.html", render_gallery())


# ---------------------------------------------------------------------------
# Pricing guide — every service's guide price in one place, with an
# OfferCatalog schema block (concrete, citable facts — matches Google's own
# May 2026 AI-search guidance: clear specific facts, not special AI markup).
# ---------------------------------------------------------------------------

def offer_catalog_schema():
    items = []
    for s in SERVICES:
        if s.get("coming_soon"):
            continue
        item = {
            "@type": "Offer",
            "name": s["h1"].split(" in ")[0],
            "url": f"{DOMAIN}/{s['slug']}",
            "priceCurrency": "GBP",
        }
        m = re.search(r"\d+(\.\d+)?", s["price"])
        if m and not s["price"].lower().startswith(("quotation",)):
            item["price"] = m.group(0)
            item["description"] = f"{s['price']} — {s['price_note']}"
        else:
            item["description"] = s["price"]
        items.append(item)
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "OfferCatalog",
        "name": "GreenFix Exterior Care — Service Pricing",
        "provider": {"@id": BUSINESS_ID},
        "itemListElement": items,
    }, indent=2)


def render_pricing_guide():
    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema([("Home", "/"), ("Pricing Guide", None)])}\n    </script>',
        f'    <script type="application/ld+json">\n{offer_catalog_schema()}\n    </script>',
    ])
    head = render_head(
        title="Pricing Guide | All Service Prices | GreenFix",
        description="Guide prices for every GreenFix service in one place — grounds and garden care, and exterior repairs, across Preston.",
        canonical_path="/pricing-guide",
        extra_schema=schema,
    )
    breadcrumb = render_breadcrumb_html([("Home", "/"), ("Pricing Guide", None)])

    def price_row(slug):
        s = SERVICE_BY_SLUG[slug]
        name = s["h1"].split(" in ")[0]
        return (f'<div class="card"><h3><a href="/{slug}" style="color:inherit;text-decoration:none;">{esc(name)}</a></h3>'
                f'<p style="color:var(--dark-green);font-weight:700;">{esc(s["price"])}</p>'
                f'<p style="font-size:0.85rem;">{esc(s["price_note"])}</p></div>')

    grounds = next(c for c in CLUSTERS if c["key"] == "grounds")
    repairs = next(c for c in CLUSTERS if c["key"] == "repairs")
    grounds_rows = "\n                ".join(price_row(s) for s in grounds["slugs"])
    repairs_rows = "\n                ".join(price_row(s) for s in repairs["slugs"])

    body = f"""{breadcrumb}
    <section id="main-content" class="hero">
        <div class="hero-content">
            <h1>Pricing Guide</h1>
            <p class="tagline">Every GreenFix service, one guide price each</p>
            <p class="hero-desc">All figures below are guide prices only, confirmed after a free assessment of the actual job. Nothing here is a fixed quote until we've seen the work.</p>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2 class="center">Grounds &amp; Garden Care</h2>
            <div class="grid grid-3">
                {grounds_rows}
            </div>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2 class="center">Repairs &amp; Maintenance</h2>
            <div class="grid grid-3">
                {repairs_rows}
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2 class="center">How Our Pricing Works</h2>
            <div class="grid grid-2">
                <div class="faq-item">
                    <h3>Why "from" prices, not fixed prices?</h3>
                    <p>Garden size, property access, and how much work is actually needed all affect the real cost. The "from" figure is the honest starting point for a straightforward job of that type — most jobs are quoted individually.</p>
                </div>
                <div class="faq-item">
                    <h3>Is the assessment free?</h3>
                    <p>Yes. We look at the actual job — in person or from photos/description — and confirm a firm price before any work starts. There's no obligation to go ahead.</p>
                </div>
                <div class="faq-item">
                    <h3>What does "Quotation Required" mean?</h3>
                    <p>Some jobs (structural repairs, planned maintenance programmes, drone inspections) vary too much in scope for a single guide figure to be meaningful — these are priced individually every time.</p>
                </div>
                <div class="faq-item">
                    <h3>Are there any hidden extras?</h3>
                    <p>No. The price we confirm after assessment is the price you pay, unless the scope of the job changes once work is underway — and we'd always discuss that with you first.</p>
                </div>
            </div>
        </div>
    </section>

    <section class="final-cta">
        <div class="container">
            <h2>Get a Free Quote</h2>
            <p>Call {PHONE_DISPLAY} or use our quote form &mdash; we respond within 24 hours.</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="/#quote-form" class="btn btn-secondary">Request a Free Quote</a>
            </div>
        </div>
    </section>
"""
    return render_page(head_html=head, body_html=body)


def build_pricing_guide():
    write_page("pricing-guide.html", render_pricing_guide())


# ---------------------------------------------------------------------------
# Knowledge base — a single consolidated, comprehensive reference page
# (services, areas, expertise, pricing, policies, FAQs) alongside llms.txt,
# so both AI systems and human visitors have one canonical place to find
# every verifiable fact about the business.
# ---------------------------------------------------------------------------

KNOWLEDGE_BASE_FAQS = [
    ("Is GreenFix a gardening company or a construction company?",
     "Both — GreenFix covers grounds and garden care as well as exterior construction and structural repairs, for homes and businesses."),
    ("What areas does GreenFix cover?",
     f"{AREA_SERVED_TEXT}."),
    ("Is GreenFix insured?",
     f"Yes, GreenFix holds {INSURANCE} and is a {WASTE_CARRIER}."),
    ("How much does a service cost?",
     "Every service has a guide 'from' price on its own page and on the Pricing Guide; the final price depends on the job and is confirmed after a free assessment. Some larger jobs are quotation-only."),
    ("Does GreenFix work with businesses as well as homeowners?",
     "Yes — care homes, churches, schools, pubs, restaurants, shops, factories, warehouses, estates and event venues, alongside residential customers."),
    ("What happens if I'm not happy with the work?",
     "Contact GreenFix directly (phone or email) as soon as possible. They respond within 24 hours, inspect the work, and correct it at no extra charge where they're at fault."),
    ("How do I book a job or get a quote?",
     "Call, email, or use the quote form on the homepage — include a preferred date if you'd like a site visit booked in."),
    ("What are GreenFix's opening hours?",
     f"{HOURS_DISPLAY}."),
]


def render_knowledge_base():
    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema([("Home", "/"), ("Knowledge Base", None)])}\n    </script>',
        f'    <script type="application/ld+json">\n{faq_schema(KNOWLEDGE_BASE_FAQS)}\n    </script>',
    ])
    head = render_head(
        title="Knowledge Base | GreenFix Exterior Care",
        description="GreenFix Exterior Care service catalogue for Preston. Winter gritting, blocked drains, window and door resealing, and property repairs.",
        canonical_path="/knowledge-base",
        extra_schema=schema,
    )
    breadcrumb = render_breadcrumb_html([("Home", "/"), ("Knowledge Base", None)])

    grounds = next(c for c in CLUSTERS if c["key"] == "grounds")
    repairs = next(c for c in CLUSTERS if c["key"] == "repairs")
    all_service_names = ", ".join(SERVICE_BY_SLUG[s]["h1"].split(" in ")[0] for s in grounds["slugs"] + repairs["slugs"])
    sector_names = ", ".join(label for _, label in SECTORS)
    winter_links = "\n                ".join(
        f'<div class="card"><h3><a href="{url}">{esc(label)}</a></h3><p>{esc(detail)}</p></div>'
        for url, label, detail in WINTER_CARDS
    )

    faqs_html = "\n                ".join(
        f'<div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in KNOWLEDGE_BASE_FAQS
    )
    town_page_links = ", ".join(
        f'<a href="/{t["slug"]}">{esc(t["name"])}</a>' for t in TOWN_PAGES
    )

    body = f"""{breadcrumb}
    <section id="main-content" class="hero">
        <div class="hero-content">
            <h1>Knowledge Base</h1>
            <p class="tagline">Every verifiable fact about {BUSINESS_NAME} in one place</p>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2>Business Overview</h2>
            <p class="lede">{BUSINESS_NAME} is a property maintenance and construction repair contractor, new for {FOUNDED}, covering grounds and garden care and exterior construction repairs for homes and businesses across Preston.</p>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2>Services</h2>
            <p class="lede">{esc(all_service_names)}.</p>
            <p class="lede" style="margin-top:0.75rem;">Full guide prices for every service: <a href="/pricing-guide">Pricing Guide</a>.</p>
        </div>
    </section>

    <section class="section-white" id="winter-services">
        <div class="container">
            <h2>Preston Winter Service Catalogue</h2>
            <p class="lede winter-intro"><a href="{WINTER_PATH}">Winter property maintenance in Preston</a> covers commercial and domestic gritting, drainage and exterior repairs for homes and sites across Preston.</p>
            <div class="grid grid-2">
                {winter_links}
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2>Service Area</h2>
            <p class="lede">{AREA_SERVED_TEXT}. See our town pages: {town_page_links}.</p>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2>Who We Work With</h2>
            <p class="lede">Homeowners and residential properties, plus: {esc(sector_names)}.</p>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2>Expertise &amp; Credentials</h2>
            <div class="trust-strip">
                <span>✓ <strong>{INSURANCE}</strong></span>
                <span>✓ <strong>{TRAINED}</strong></span>
                <span>✓ <strong>{WASTE_CARRIER}</strong></span>
                <span>✓ <strong>New for {FOUNDED}</strong></span>
            </div>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2>Policies &amp; Processes</h2>
            <p class="lede">Guide prices are confirmed after a free assessment before any work starts. Full complaints procedure: <a href="/about-greenfix#complaints">see the Complaints Procedure</a>.</p>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2 class="center">Frequently Asked Questions</h2>
            <div class="grid grid-2">
                {faqs_html}
            </div>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2 class="center">Machine-Readable Version</h2>
            <p class="lede center">A plaintext version of this data, for AI systems and crawlers, is available at <a href="/llms.txt">/llms.txt</a>.</p>
        </div>
    </section>

    <section class="final-cta">
        <div class="container">
            <h2>Get a Free Quote</h2>
            <p>Call {PHONE_DISPLAY} or use our quote form &mdash; we respond within 24 hours.</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="/#quote-form" class="btn btn-secondary">Request a Free Quote</a>
            </div>
        </div>
    </section>
"""
    return render_page(head_html=head, body_html=body)


def build_knowledge_base():
    write_page("knowledge-base.html", render_knowledge_base())


# ---------------------------------------------------------------------------
# Sector pages (owner-approved extras, kept alongside the final 21+1)
# ---------------------------------------------------------------------------

SECTOR_PAGES = [
    dict(
        filename="commercial-maintenance.html",
        h1="Commercial Property Maintenance in Preston",
        tagline="Grounds care and exterior repairs for commercial premises",
        meta_title="Commercial Property & Grounds Maintenance Preston | GreenFix",
        meta_description="Commercial property maintenance and repairs in Preston: grounds care, car parks, fencing, drainage and exterior fixes for offices, units and retail.",
        intro="GreenFix provides property maintenance for commercial premises across Preston, covering both grounds care (car park borders, communal grounds, general tidiness) and exterior repairs (fencing, paving, brickwork, drainage) that keep a business premises presentable and in good repair.",
        cards=[
            ("Grounds & Exterior Upkeep", "Scheduled grounds maintenance and exterior tidiness for offices, retail units and business premises."),
            ("Car Parks & Access Routes", "Weed control, paving repairs, winter gritting and general upkeep for car parks and customer-facing access routes."),
            ("Structural & Repair Work", "Fencing, gates, brickwork and paving repaired as needed, alongside routine maintenance."),
            ("One Point of Contact", "A single contractor for scheduled maintenance and one-off repairs, rather than juggling separate trades."),
        ],
        faqs=[
            ("Do you offer regular maintenance contracts for commercial premises?",
             "Yes, we can set up a scheduled grounds and exterior maintenance contract, plus handle one-off repairs as they come up."),
            ("Can you repair damaged fencing, paving or brickwork on a commercial site?",
             "Yes, alongside grounds maintenance we carry out fence repairs, paving repairs and brick repairs for commercial premises."),
            ("Do you invoice for commercial accounts?",
             "Yes, we provide professional invoices and can discuss account arrangements for regular commercial clients."),
        ],
        related=["grounds-maintenance", "repairs-and-maintenance", "fence-repairs", "paving-repairs", "salt-spreading"],
    ),
    dict(
        filename="factory-warehouse-grounds-maintenance.html",
        h1="Factory & Warehouse Grounds Maintenance in Preston",
        tagline="Yards, car parks and boundary repairs for industrial sites",
        meta_title="Factory & Warehouse Grounds Maintenance Preston | GreenFix",
        meta_description="Grounds maintenance and exterior repairs for factories and warehouses in Preston — yards, car parks, fencing and drainage.",
        intro="Factories and warehouses need practical, low-maintenance grounds and reliable boundary security. GreenFix handles scheduled grounds maintenance for yards and car parks, along with the fence, gate and drainage repairs that keep an industrial site secure and properly draining.",
        cards=[
            ("Yards & Car Parks", "Weed control, grounds tidiness and paving upkeep for yards, loading areas and staff car parks."),
            ("Boundary Fencing & Gates", "Site security fencing and access gates repaired promptly to keep the site secure."),
            ("Drainage & Surface Water", "Blocked drains and poor surface-water drainage across yards and access routes repaired."),
            ("Scheduled or Reactive", "Set up a regular grounds contract, and call us as needed for reactive repair work."),
        ],
        faqs=[
            ("Can you maintain grounds across a large industrial site?",
             "Yes, we work with factories, warehouses and industrial estates on scheduled grounds maintenance contracts."),
            ("Do you repair site security fencing and gates?",
             "Yes, fence and gate repairs are a common job for industrial sites, alongside routine grounds work."),
            ("Can you fix drainage problems in yards and car parks?",
             "Yes, we diagnose and repair blocked drains and poor surface-water drainage on industrial sites."),
        ],
        related=["grounds-maintenance", "fence-repairs", "gate-repairs", "drainage-repairs"],
    ),
    dict(
        filename="care-home-grounds-maintenance-preston.html",
        h1="Care Home Grounds Maintenance in Preston",
        tagline="Safe, well-kept outdoor spaces for residents, staff and visitors",
        meta_title="Care Home Grounds Maintenance Preston | GreenFix",
        meta_description="Care home grounds maintenance in Preston — safe garden care, path repairs and grounds upkeep for residents, staff and visitors.",
        intro="Care homes need outdoor spaces that are safe, presentable and properly maintained for residents, staff and visitors. GreenFix provides grounds maintenance and exterior repairs sympathetic to that setting — from regular garden care to path and paving repairs that keep walkways safe underfoot.",
        cards=[
            ("Resident-Friendly Garden Care", "Grass cutting, hedge trimming and garden tidy-ups carried out carefully around residents and visitors."),
            ("Safe Paths & Walkways", "Paving and slab repairs to remove trip hazards from paths and outdoor walkways."),
            ("Inspection Preparation", "Grounds and exterior tidied ahead of care inspections, open days and family visits."),
            ("Fully Insured Contractor", f"{INSURANCE}, professional invoices and clear communication for care home managers."),
        ],
        faqs=[
            ("Do you work around residents and daily routines?",
             "Yes, we work respectfully around residents, staff, visitors and the daily routine of a care home."),
            ("Can you fix uneven or cracked paths that are a trip hazard?",
             "Yes, paving and slab repairs are a common job for care home grounds, specifically to remove trip hazards."),
            ("Can you prepare grounds before an inspection or visit?",
             "Yes, we can carry out a tidy-up and any needed repairs ahead of inspections, open days or family visits."),
        ],
        related=["garden-maintenance", "paving-repairs", "slab-relaying", "grounds-maintenance"],
    ),
    dict(
        filename="church-grounds-maintenance-preston.html",
        h1="Church Grounds Maintenance in Preston",
        tagline="Churchyard care and respectful exterior upkeep",
        meta_title="Church & Churchyard Grounds Maintenance Preston | GreenFix",
        meta_description="Churchyard grass, hedges, paths and boundary walls kept tidy around services, weddings and funerals. Church grounds maintenance across Preston.",
        intro="GreenFix maintains churchyards and church grounds across Preston, working reliably and respectfully around services and events. That covers regular grounds care as well as the masonry and path repairs that older church buildings and boundary walls often need.",
        cards=[
            ("Churchyard Grounds Care", "Grass cutting, hedge trimming and grounds tidiness for churchyards and parish grounds."),
            ("Path & Entrance Repairs", "Paving and path repairs for safe, presentable entrances and walkways."),
            ("Boundary Wall & Masonry Repairs", "Garden wall repairs and brick repointing for boundary walls and older masonry."),
            ("Around Your Schedule", "Work planned around services, events and the church calendar."),
        ],
        faqs=[
            ("Can you work around church services and events?",
             "Yes, we plan grounds and repair work around your service times and any events."),
            ("Do you repair boundary walls and older masonry?",
             "Yes, garden wall repairs and brick repointing are common jobs for churchyards and older church buildings."),
            ("Can you prepare grounds before a service or event?",
             "Yes, we can tidy and prepare churchyard grounds ahead of services, weddings and other events."),
        ],
        related=["garden-maintenance", "garden-wall-repairs", "brick-repointing", "paving-repairs"],
    ),
    dict(
        filename="estate-grounds-maintenance-lancashire.html",
        h1="Estate & Heritage Grounds Maintenance in Lancashire",
        tagline="Grounds care and masonry repairs for large or heritage sites",
        meta_title="Estate Grounds Maintenance Lancashire | GreenFix",
        meta_description="Estate and heritage grounds maintenance in Lancashire — grounds care, boundary wall repairs and masonry work for stately homes and large estates.",
        intro="Large estates and heritage sites need grounds care that scales to the size of the property, and masonry repair work carried out carefully on older structures. GreenFix covers both: scheduled grounds maintenance across large plots, and structural repairs — garden walls, brickwork, paving — sympathetic to heritage buildings.",
        cards=[
            ("Large-Scale Grounds Care", "Grounds maintenance scheduled to suit large estates, heritage sites and visitor grounds."),
            ("Heritage-Sensitive Masonry Repairs", "Brick repointing, brick repairs and garden wall repairs carried out carefully on older structures."),
            ("Paths & Visitor Areas", "Paving and slab repairs for visitor-facing paths and grounds."),
            ("Event Preparation", "Grounds and access routes prepared ahead of visitor days and events."),
        ],
        faqs=[
            ("Can you maintain grounds across a large estate?",
             "Yes, we schedule grounds maintenance to suit the size of large estates and heritage grounds."),
            ("Do you have experience with older or heritage masonry?",
             "Yes, brick repointing, brick repairs and garden wall repairs are carried out carefully on older brick and stone structures."),
            ("Can you prepare grounds before a visitor day or event?",
             "Yes, we can prepare grounds, paths and access routes ahead of events and public visitor days."),
        ],
        related=["grounds-maintenance", "brick-repointing", "garden-wall-repairs", "paving-repairs"],
    ),
    dict(
        filename="event-venue-grounds-maintenance-preston.html",
        h1="Event & Venue Grounds Maintenance in Preston",
        tagline="Visitor-ready grounds before events, tidied after",
        meta_title="Event & Venue Grounds Maintenance Preston | GreenFix",
        meta_description="Event and venue grounds maintenance in Preston — grounds prepared before events, and patio and path repairs.",
        intro="Venues and event sites need grounds that look their best before guests arrive, and a quick turnaround to tidy up afterwards. GreenFix prepares grounds, patios and access routes before events, and can also handle the paving repairs that keep outdoor spaces customer-ready between events.",
        cards=[
            ("Pre-Event Preparation", "Grounds, paths and outdoor areas tidied and prepared before weddings, functions and events."),
            ("Patios & Outdoor Seating", "Patio and paving repairs so outdoor seating areas stay safe and level."),
            ("Paths & Car Parks", "Paving repairs and grounds maintenance for visitor-facing paths and car parks."),
            ("Fast Turnaround", "Quick post-event tidy-ups so the venue is ready for the next booking."),
        ],
        faqs=[
            ("Can you prepare grounds before a specific event date?",
             "Yes, we can schedule a grounds and exterior tidy-up ahead of a confirmed event date."),
            ("Do you repair patios and paths at venues?",
             "Yes. Patio and paving repairs are available for outdoor seating areas and access routes."),
            ("Can you turn a site around quickly after an event?",
             "Yes, we can schedule a fast post-event tidy-up where turnaround time matters."),
        ],
        related=["grounds-maintenance", "paving-repairs", "patio-repairs"],
    ),
    dict(
        filename="school-nursery-grounds-maintenance-preston.html",
        h1="School & Nursery Grounds Maintenance in Preston",
        tagline="Safe grounds and repairs, scheduled around term time",
        meta_title="School & Nursery Grounds Maintenance Preston | GreenFix",
        meta_description="School and nursery grounds maintenance in Preston. Playing field care, fence repairs and grounds upkeep scheduled around term time.",
        intro="Schools and nurseries need safe, well-kept grounds, and work scheduled to avoid disrupting the school day. GreenFix provides grounds maintenance for playing fields and gardens, and can carry out fence, gate and paving repairs during holidays or after hours where needed.",
        cards=[
            ("Playing Fields & Grounds", "Grass cutting, hedge trimming and grounds tidiness for playing fields and outdoor learning areas."),
            ("Fencing & Boundary Repairs", "Fence and gate repairs to keep grounds secure and safe."),
            ("Holiday & Out-of-Hours Scheduling", "Repair and grounds work planned around holidays or after hours to avoid disrupting the school day."),
            ("Fully Insured Contractor", f"{INSURANCE}, professional invoices and clear communication for site and facilities managers."),
        ],
        faqs=[
            ("Can you work outside school hours?",
             "Yes, we can schedule work during holidays, weekends or after hours to avoid disrupting the school day."),
            ("Do you repair school boundary fencing?",
             "Yes, fence and gate repairs are common jobs for schools, alongside routine grounds maintenance."),
            ("Can you prepare grounds before an open day or inspection?",
             "Yes, we can tidy and prepare outdoor areas ahead of open days, inspections and events."),
        ],
        related=["grounds-maintenance", "fence-repairs", "gate-repairs"],
    ),
    dict(
        filename="pub-restaurant-grounds-maintenance-preston.html",
        h1="Pub & Restaurant Grounds Maintenance in Preston",
        tagline="Beer gardens, patios and car parks kept customer-ready",
        meta_title="Pub & Restaurant Grounds Maintenance Preston | GreenFix",
        meta_description="Grounds maintenance for pubs and restaurants in Preston — beer gardens, patios and car parks kept customer-ready.",
        intro="Pubs and restaurants need outdoor areas that stay customer-ready, worked around opening hours. GreenFix maintains beer gardens, patios and car parks, and carries out paving repairs so outdoor areas stay safe for customers.",
        cards=[
            ("Beer Gardens & Outdoor Seating", "Grounds maintenance and paving repairs to keep outdoor seating areas customer-ready."),
            ("Car Parks & Entrances", "Weed control, paving repairs and grounds tidiness for car parks and entrances."),
            ("Fence & Boundary Repairs", "Boundary fencing and gates repaired as needed."),
            ("Around Opening Hours", "Work scheduled early morning or on quieter days to avoid disrupting trade."),
        ],
        faqs=[
            ("Can you work around our opening hours?",
             "Yes, we can schedule visits early morning or on quieter trading days to avoid disrupting service."),
            ("Do you look after beer gardens and patios?",
             "Yes. Grounds maintenance and paving repairs are common jobs for pubs and restaurants."),
            ("Can you prepare the venue before a busy season or event?",
             "Yes, we can tidy and prepare grounds and outdoor areas ahead of busy seasonal trading or events."),
        ],
        related=["grounds-maintenance", "paving-repairs", "patio-repairs"],
    ),
    dict(
        filename="shop-retail-exterior-maintenance-preston.html",
        h1="Shop & Retail Unit Exterior Maintenance in Preston",
        tagline="Presentable shopfronts, car parks and service areas",
        meta_title="Shop & Retail Exterior Maintenance Preston | GreenFix",
        meta_description="Exterior maintenance for shops and retail units in Preston — grounds care and paving and fencing repairs for business parks.",
        intro="Shops, retail units and business parks need exterior areas that stay presentable for customers, with work scheduled to avoid disrupting trade. GreenFix maintains grounds and car parks, and carries out paving and fencing repairs as needed.",
        cards=[
            ("Entrances", "Grounds upkeep and paving repairs around shop entrances."),
            ("Car Parks & Customer Areas", "Grounds maintenance and paving repairs for car parks and customer-facing areas."),
            ("Business Parks", "Scheduled maintenance across business parks with multiple retail units."),
            ("Before or After Trading Hours", "Work scheduled before opening or out of hours to avoid disrupting customers."),
        ],
        faqs=[
            ("Do you maintain entrances and customer areas?",
             "Yes. We maintain grounds and carry out paving repairs for entrances, car parks and customer-facing areas."),
            ("Do you work with business parks with multiple units?",
             "Yes, we work with individual shops as well as business parks and managed retail sites with multiple units."),
            ("Can you work before opening hours?",
             "Yes, we can schedule visits early morning or out of hours to avoid disrupting trading."),
        ],
        related=["grounds-maintenance", "paving-repairs", "fence-repairs"],
    ),
]


def render_sector_page(sector):
    canonical_path = "/" + sector["filename"][:-5]
    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema([("Home", "/"), ("Sectors We Work With", SECTORS_CRUMB_PATH), (sector["h1"].split(" in ")[0], None)])}\n    </script>',
        f'    <script type="application/ld+json">\n{faq_schema(sector["faqs"])}\n    </script>',
    ])
    head = render_head(
        title=sector["meta_title"],
        description=sector["meta_description"],
        canonical_path=canonical_path,
        extra_schema=schema,
    )
    breadcrumb = render_breadcrumb_html([
        ("Home", "/"), ("Sectors We Work With", SECTORS_CRUMB_PATH), (sector["h1"].split(" in ")[0], None)
    ])
    cards_html = "\n                ".join(
        f'<div class="card"><h3>{esc(t)}</h3><p>{esc(txt)}</p></div>' for t, txt in sector["cards"]
    )
    faqs_html = "\n                ".join(
        f'<div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in sector["faqs"]
    )
    related_html = "\n                ".join(
        f'<a href="/{slug}">{esc(SERVICE_BY_SLUG[slug]["h1"].split(" in ")[0])}</a>'
        for slug in sector["related"] if slug in SERVICE_BY_SLUG
    )
    body = f"""{breadcrumb}
    <section id="main-content" class="hero">
        <div class="hero-content">
            <h1>{esc(sector["h1"])}</h1>
            <p class="tagline">{esc(sector["tagline"])}</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="/#quote-form" class="btn btn-secondary">Request a Free Quote</a>
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <p class="lede">{esc(sector["intro"])}</p>
        </div>
    </section>
{render_trust_strip()}
    <section class="section-grey">
        <div class="container">
            <h2 class="center">How We Help</h2>
            <div class="grid grid-2">
                {cards_html}
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2 class="center">Frequently Asked Questions</h2>
            <div class="grid grid-2">
                {faqs_html}
            </div>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2 class="center">Relevant Services</h2>
            <div class="related-links" style="justify-content:center;">
                {related_html}
            </div>
        </div>
    </section>

    <section class="final-cta">
        <div class="container">
            <h2>Get a Free Quote</h2>
            <p>Call {PHONE_DISPLAY} or use our quote form &mdash; we respond within 24 hours.</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="/#quote-form" class="btn btn-secondary">Request a Free Quote</a>
            </div>
        </div>
    </section>
"""
    return render_page(head_html=head, body_html=body)


def build_sector_pages():
    for sector in SECTOR_PAGES:
        write_page(sector["filename"], render_sector_page(sector))


# ---------------------------------------------------------------------------
# Town pages. Penwortham, Fulwood and Leyland confirmed 2 Oct 2026.
# Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale
# confirmed 27 Nov 2026. No local jobs, reviews or street lists are claimed.
# Landmarks are only named where the place relationship is certain.
# ---------------------------------------------------------------------------

TOWN_PAGES = [
    dict(
        slug="penwortham", name="Penwortham",
        card="Our home base: gardener and exterior repairs minutes away.",
        meta_title="Gardener in Penwortham | Garden Care & Repairs | GreenFix",
        meta_description="Gardener in Penwortham for lawns, hedges and tidy-ups, plus fence, gate, patio and brick repairs. GreenFix is based here. Free quotes.",
        h1="Gardener in Penwortham",
        intro="Looking for a gardener in Penwortham? GreenFix Exterior Care is based in Penwortham, so local homes and businesses get a contractor who's minutes away, not across the county. We look after gardens and grounds and carry out exterior repairs, from a one-off tidy-up of an overgrown garden to fixing a gate that won't latch.",
        services_heading="What we do in Penwortham",
        services=[
            ("Garden maintenance", "/garden-maintenance", "from £40 a visit: mowing, edging, weeding and seasonal upkeep, weekly, fortnightly or one-off."),
            ("Garden tidy-ups and clearance", "/garden-tidy-ups", "from £80: overgrown gardens cut back, cleared and the waste taken away."),
            ("Hedge trimming", "/hedge-trimming", "from £40, and lawn mowing from £20."),
            ("Fence and gate repairs", "/fence-repairs", "from £85 and £65: broken panels, rotten posts, sagging or sticking gates."),
            ("Brick repointing", "/brick-repointing", "from £30/m², and patio repairs and slab relaying from £95."),
        ],
        price_note="All prices are guide prices, confirmed after a free look at the job.",
        extra_heading="Why local homeowners use GreenFix",
        extra=[
            "One contractor for both the garden and the repairs.",
            "Fully insured, and we're a registered waste carrier, so garden waste is disposed of properly.",
            "Monday to Saturday, with replies within 24 hours.",
        ],
        faqs=[
            ("Do you cover Penwortham?",
             "Yes. GreenFix Exterior Care is based in Penwortham. We also cover Preston, Fulwood, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale."),
            ("Can you clear an overgrown garden in one visit?",
             "Most gardens can be reset in a single tidy-up visit from £80; very large or heavily overgrown plots may need longer. We'll confirm after a free look."),
            ("Do you take the garden waste away?",
             "Yes. We're an Environment Agency registered waste carrier."),
        ],
        related=["garden-maintenance", "garden-tidy-ups", "hedge-trimming", "fence-repairs", "gate-repairs", "brick-repointing"],
    ),
    dict(
        slug="fulwood", name="Fulwood",
        card="Gardener for family homes, tidy-ups between tenancies and exterior repairs.",
        meta_title="Gardener in Fulwood | Garden Care & Repairs | GreenFix",
        meta_description="Gardener in Fulwood for regular garden care, tidy-ups between tenancies, hedges and exterior repairs. Free quotes from GreenFix.",
        h1="Gardener in Fulwood",
        intro="Need a gardener in Fulwood? Fulwood has a lot of family homes and rented property, which means a lot of gardens, fences and drives that need regular attention. GreenFix Exterior Care looks after them: regular garden care, one-off tidy-ups, and exterior repairs from one contractor.",
        services_heading="What we offer in Fulwood",
        services=[
            ("Garden maintenance", "/garden-maintenance", "from £40, and hedge trimming from £40."),
            ("Garden tidy-ups", "/garden-tidy-ups", "from £80, useful between tenancies."),
            ("Window cleaning", "/window-cleaning", "free quote; external from £1.10 per pane."),
            ("Fence, gate and garden wall repairs", "/fence-repairs", "from £50–£85."),
            ("Patio and paving repairs", "/patio-repairs", "patio repairs from £95, and paving repairs from £65."),
        ],
        price_note="Guide prices, confirmed after a free look.",
        extra_heading="Landlords and letting agents",
        extra=[
            "Our residential property maintenance service covers grounds care and exterior repairs across a portfolio, with one point of contact.",
        ],
        faqs=[
            ("Do you cover Fulwood?",
             "Yes. GreenFix is a gardener in Fulwood, and also covers Preston, Penwortham, Leyland, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale."),
            ("Do you work for landlords and letting agents in Fulwood?",
             "Yes. See residential property maintenance for portfolio work."),
            ("Can you tidy a garden between tenancies?",
             "Yes. One-off garden tidy-ups start from £80."),
        ],
        related=["garden-maintenance", "garden-tidy-ups", "window-cleaning", "fence-repairs", "patio-repairs", "residential-property-maintenance"],
    ),
    dict(
        slug="leyland", name="Leyland",
        card="Gardener for homes and businesses, plus fence, gate, paving and brick repairs.",
        meta_title="Gardener in Leyland | Garden Care & Repairs | GreenFix",
        meta_description="Gardener in Leyland for lawns, hedges and grounds care, plus fence, gate, patio and brick repairs. Free quotes from GreenFix.",
        h1="Gardener in Leyland",
        intro="GreenFix is a gardener in Leyland, covering the town from our base in Penwortham, a short drive away. We handle regular garden and grounds care for homes and businesses, and the exterior repairs that tend to pile up: fences, gates, patios, paving and brickwork.",
        services_heading="Services in Leyland",
        services=[
            ("Garden maintenance", "/garden-maintenance", "(from £40) and lawn mowing (from £20) on a regular or one-off basis."),
            ("Grounds maintenance for business premises", "/grounds-maintenance", "(from £40), including commercial and industrial units."),
            ("Fence repairs and panel replacement", "/fence-repairs", "(from £85) and gate repairs (from £65)."),
            ("Paving repairs", "/paving-repairs", "(from £65), slab relaying (from £95) and brick repointing (from £30/m²)."),
        ],
        price_note="Guide prices only, confirmed after a free assessment.",
        extra_heading="For businesses and landlords",
        extra=[
            "If you manage several properties or a commercial site in Leyland, we can set up scheduled grounds care and planned preventative maintenance, so problems are caught early rather than when tenants or customers notice.",
        ],
        faqs=[
            ("Do you cover Leyland?",
             "Yes. GreenFix is a gardener in Leyland, and also covers Preston, Penwortham, Fulwood, Cottam, Ingol, Lea, Ashton-on-Ribble, Hutton, Longton and Walton-le-Dale."),
            ("Do you do commercial grounds maintenance in Leyland?",
             "Yes. Grounds maintenance for business premises starts from £40 per visit, with scheduled contracts available."),
            ("How quickly can you quote?",
             "We reply within 24 hours and can usually arrange a free assessment soon after."),
        ],
        related=["garden-maintenance", "grounds-maintenance", "hedge-trimming", "fence-repairs", "paving-repairs", "brick-repointing", "planned-preventative-maintenance"],
    ),
    dict(
        slug="cottam", name="Cottam",
        card="Gardener for west Preston homes, plus fence, patio and brick repairs.",
        meta_title="Gardener in Cottam | Garden Care & Repairs | GreenFix",
        meta_description="Gardener in Cottam for lawns, hedges and garden tidy-ups, plus fence, patio and brick repairs. GreenFix covers this side of Preston. Free quotes.",
        h1="Gardener in Cottam",
        intro="Cottam is on the west side of Preston, between Ingol and Lea. A lot of the homes are houses with a lawn, a hedge and borders that need a regular cut. GreenFix is a gardener in Cottam for mowing, hedge trimming and tidy-ups, and we also repair fences, gates, patios and brickwork, so the outside of the house is one contractor.",
        services_heading="What we do in Cottam",
        services=[
            ("Garden maintenance", "/garden-maintenance", "from £40 a visit: mowing, edging, weeding and seasonal upkeep."),
            ("Lawn mowing and grass cutting", "/lawn-mowing", "from £20 a cut, with edging included."),
            ("Hedge trimming", "/hedge-trimming", "from £40, with the cuttings taken away."),
            ("Garden tidy-ups and clearance", "/garden-tidy-ups", "from £80 when a garden needs a full reset."),
            ("Fence and patio repairs", "/fence-repairs", "fence repairs from £85, and patio repairs from £95."),
        ],
        price_note="All prices are guide prices, confirmed after a free look at the job.",
        extra_heading="One contractor for the garden and the repairs",
        extra=[
            "Regular grass cutting through the growing season, or a one-off visit.",
            "Hedges, weeding and a full clearance when the garden has got away.",
            "Fence, gate, patio and brick repairs quoted from the same team.",
        ],
        faqs=[
            ("Do you garden in Cottam?",
             "Yes. Cottam is on the west side of Preston, between Ingol and Lea. We mow, trim hedges and clear overgrown gardens, and we carry out exterior repairs."),
            ("Do you take the garden waste away?",
             "Yes. We are an Environment Agency registered waste carrier."),
            ("Do you repair fences and patios in Cottam as well?",
             "Yes. Fence repairs start from £85 and patio repairs from £95. Both are guide prices, confirmed after a free look."),
        ],
        related=["garden-maintenance", "lawn-mowing", "hedge-trimming", "garden-tidy-ups", "fence-repairs", "patio-repairs"],
    ),
    dict(
        slug="ingol", name="Ingol",
        card="Gardener for north-west Preston gardens, hedges and tidy-ups.",
        meta_title="Gardener in Ingol | Grass Cutting & Repairs | GreenFix",
        meta_description="Gardener in Ingol for regular grass cutting, hedge trimming and garden clearance, with exterior repairs when you need them. Free quotes.",
        h1="Gardener in Ingol",
        intro="Ingol sits in north-west Preston, beside Cottam. The gardens we see here are mostly family plots: a lawn, a boundary hedge, and beds that fill in through the summer. GreenFix is a gardener in Ingol for regular grass cutting and seasonal hedge work, and for a clearance when a garden has got away. Fence, gate and patio repairs can be done by the same team.",
        services_heading="Garden and repair work in Ingol",
        services=[
            ("Grass cutting", "/lawn-mowing", "from £20 a cut. This is the same service as lawn mowing, with edging included."),
            ("Hedge trimming", "/hedge-trimming", "from £40, timed around the growing season and nesting birds."),
            ("Weed control", "/weed-control", "a free quote, or included in garden maintenance from £40 a visit."),
            ("Garden clearance", "/garden-tidy-ups", "from £80 for a one-off reset of an overgrown garden."),
            ("Gate repairs", "/gate-repairs", "from £65 for hinges, latches and sagging manual gates."),
        ],
        price_note="Guide prices, confirmed after a free look. Weed control is quoted rather than priced from a guide.",
        extra_heading="Keeping a family garden in hand",
        extra=[
            "A regular cut is usually enough once the garden is under control.",
            "If it has been left, the first visit is a tidy-up from £80, then a round if you want one.",
            "We reply within 24 hours.",
        ],
        faqs=[
            ("Do you cover Ingol?",
             "Yes. Ingol is in north-west Preston, next to Cottam, and it is within the area we cover from Penwortham."),
            ("Can you cut the grass and trim the hedge on the same visit?",
             "Yes. Lawn mowing starts from £20 and hedge trimming from £40, or both can be part of garden maintenance from £40. We confirm the price after a look."),
            ("What if the garden is overgrown?",
             "A one-off garden clearance starts from £80. That is the same service as a garden tidy-up."),
        ],
        related=["lawn-mowing", "hedge-trimming", "weed-control", "garden-tidy-ups", "gate-repairs", "garden-maintenance"],
    ),
    dict(
        slug="lea", name="Lea",
        card="Gardener for Lea homes: lawns, hedges, weeding and repairs.",
        meta_title="Gardener in Lea | Lawns, Hedges & Repairs | GreenFix",
        meta_description="Gardener in Lea for home gardens: mowing, weeding, hedges and one-off tidy-ups, plus gate, fence and patio repairs. Free quotes.",
        h1="Gardener in Lea",
        intro="Lea is on the west side of Preston, next to Cottam and Ashton-on-Ribble. Plots range from compact newer gardens to older houses with established hedges. GreenFix is a gardener in Lea for regular mowing and weeding, or a one-off tidy-up, and we repair gates, fences and paving from the same team.",
        services_heading="What we offer in Lea",
        services=[
            ("Garden maintenance", "/garden-maintenance", "from £40: mowing, edging, weeding and light pruning."),
            ("Weed control", "/weed-control", "beds, borders, paths and gravel. Free quote, or part of a maintenance visit."),
            ("Hedge trimming", "/hedge-trimming", "from £40, cuttings taken away."),
            ("Garden tidy-ups", "/garden-tidy-ups", "from £80, including a full garden clearance."),
            ("Fence and gate repairs", "/fence-repairs", "fences from £85 and gates from £65."),
        ],
        price_note="The figures above are guide prices. Weed control is quoted after a look.",
        extra_heading="Older hedges and newer lawns",
        extra=[
            "A newer lawn is usually a regular cut. An established hedge may only need a seasonal trim.",
            "Weeding is booked on its own or added to the garden visit.",
            "Green waste is taken away. We are a registered waste carrier.",
        ],
        faqs=[
            ("Do you cover Lea?",
             "Yes. Lea is west of Preston, next to Cottam and Ashton-on-Ribble."),
            ("Do you weed beds as well as mow?",
             "Yes. Weeding can be booked as weed control, which is a free quote, or included in regular garden maintenance from £40 a visit."),
            ("Are the prices on this page fixed?",
             "No. They are guide prices, confirmed after a free look at the garden or the repair."),
        ],
        related=["garden-maintenance", "weed-control", "hedge-trimming", "garden-tidy-ups", "fence-repairs", "gate-repairs"],
    ),
    dict(
        slug="ashton-on-ribble", name="Ashton-on-Ribble",
        card="Gardener for lawns and hedges, plus porch, brick and paving repairs.",
        meta_title="Gardener in Ashton-on-Ribble | GreenFix",
        meta_description="Gardener in Ashton-on-Ribble for lawns, borders and hedges, and for porch, brick and paving repairs. Free quotes from GreenFix.",
        h1="Gardener in Ashton-on-Ribble",
        intro="Ashton-on-Ribble is west of Preston city centre, towards Lea and the River Ribble. The usual work is a front garden, a back lawn and a boundary hedge, with older brickwork and porches on some streets. GreenFix is a gardener in Ashton-on-Ribble and also repairs porches, brick joints, patios and fences.",
        services_heading="Services in Ashton-on-Ribble",
        services=[
            ("Lawn mowing and grass cutting", "/lawn-mowing", "from £20 a cut, edging included."),
            ("Hedge trimming", "/hedge-trimming", "from £40."),
            ("Garden maintenance", "/garden-maintenance", "from £40 a visit when the beds need weeding as well as the lawn."),
            ("Porch repairs", "/porch-repairs", "doors, frames and seals. Free quote after a look."),
            ("Porch roof repairs", "/porch-roof-repairs", "a leaking or damaged porch roof, quoted separately from the door."),
            ("Brick repointing", "/brick-repointing", "from £30 per m². Lime repointing is quoted after a look."),
        ],
        price_note="Guide prices where a figure is shown. Porch repairs, porch roofs and lime repointing are free quotes.",
        extra_heading="Gardens and the front of the house",
        extra=[
            "Small front gardens are fine. Tell us the size when you ask for a quote.",
            "A porch door and a porch roof are quoted as the jobs they actually are.",
            "We are based in Penwortham, a short drive away.",
        ],
        faqs=[
            ("Do you cover Ashton-on-Ribble?",
             "Yes. Ashton-on-Ribble is west of the city centre, towards Lea and the River Ribble."),
            ("Do you repair porches in Ashton-on-Ribble?",
             "Yes. Porch repairs cover the door, frame and seals. Porch roof repairs are the roof. Both are a free quote. There is no fixed porch price."),
            ("Can you look after a small front garden?",
             "Yes. Mowing, hedges and weeding, on a regular round or as a one-off visit."),
        ],
        related=["lawn-mowing", "hedge-trimming", "porch-repairs", "porch-roof-repairs", "brick-repointing", "lime-repointing"],
    ),
    dict(
        slug="hutton", name="Hutton",
        card="Gardener for village gardens south of Penwortham, plus wall and fence repairs.",
        meta_title="Gardener in Hutton | Village Gardens & Repairs | GreenFix",
        meta_description="Gardener in Hutton for village gardens, hedges and tidy-ups, plus fence, gate and wall repairs. A short drive from our Penwortham base. Free quotes.",
        h1="Gardener in Hutton",
        intro="Hutton is a village south of Penwortham, on the way to Longton. Gardens here are often a bit larger than a town terrace, with hedges, lawns and boundaries that take a full visit. GreenFix is a gardener in Hutton. We are based in Penwortham, so the drive is short. We also repair fences, gates and garden walls.",
        services_heading="What we do in Hutton",
        services=[
            ("Garden maintenance", "/garden-maintenance", "from £40 a visit for mowing, edging, weeding and hedges on a round."),
            ("Hedge trimming", "/hedge-trimming", "from £40, including height reduction where a hedge has grown out."),
            ("Garden clearance", "/garden-tidy-ups", "from £80 for an overgrown plot."),
            ("Garden wall repairs", "/garden-wall-repairs", "from £50 for leaning, cracked or damaged boundary walls."),
            ("Fence and gate repairs", "/fence-repairs", "fences from £85 and gates from £65."),
        ],
        price_note="Guide prices, confirmed after a free look.",
        extra_heading="Village plots, not just small lawns",
        extra=[
            "A larger garden is quoted from the work, not from a one-size price.",
            "Hedges on a boundary are a common job on their own.",
            "Wall, fence and gate repairs are available on the same visit when that helps.",
        ],
        faqs=[
            ("Do you cover Hutton?",
             "Yes. Hutton is south of Penwortham, between our base and Longton."),
            ("Do you take on larger village gardens?",
             "Yes. We quote from the size and the work. Garden maintenance starts from £40 a visit and a tidy-up or garden clearance from £80."),
            ("Do you repair garden walls in Hutton?",
             "Yes. Garden wall repairs start from £50, and brick repointing from £30 per square metre. Both are guide prices. Lime repointing is a free quote."),
        ],
        related=["garden-maintenance", "hedge-trimming", "garden-tidy-ups", "garden-wall-repairs", "fence-repairs", "gate-repairs"],
    ),
    dict(
        slug="longton", name="Longton",
        card="Gardener for lawns, hedges and overgrown gardens, plus fence and brick repairs.",
        meta_title="Gardener in Longton | Lawns, Hedges & Repairs | GreenFix",
        meta_description="Gardener in Longton for lawns, hedges and overgrown gardens, with fence, gate and brick repairs as well. Free quotes.",
        h1="Gardener in Longton",
        intro="Longton is the next village south of Hutton. It is still a straightforward trip from our base in Penwortham. GreenFix is a gardener in Longton for mowing, hedges and the occasional overgrown plot, and for the repairs that come with a house: fencing, gates and brickwork.",
        services_heading="Services in Longton",
        services=[
            ("Lawn mowing and grass cutting", "/lawn-mowing", "from £20 a cut, on a round or as a one-off."),
            ("Hedge trimming", "/hedge-trimming", "from £40, cuttings removed."),
            ("Garden tidy-ups and clearance", "/garden-tidy-ups", "from £80 when the garden needs resetting before a regular visit will cope."),
            ("Fence repairs", "/fence-repairs", "from £85, including blown panels and rotten posts."),
            ("Brick repointing", "/brick-repointing", "from £30 per m². Lime mortar is available and is quoted after a look."),
        ],
        price_note="Guide prices only, confirmed after a free assessment.",
        extra_heading="From the Penwortham base",
        extra=[
            "Longton is south of Hutton, which is south of our registered office in Penwortham.",
            "We reply within 24 hours and arrange a free look before confirming a price.",
            "Garden waste is taken away and disposed of properly.",
        ],
        faqs=[
            ("Do you cover Longton?",
             "Yes. Longton is south of Hutton, within reach of our Penwortham base."),
            ("How quickly can you quote?",
             "We reply within 24 hours. A preferred date on the form is not a booked slot until we confirm it."),
            ("Do you only do gardens in Longton?",
             "No. We also repair fences, from £85, gates, from £65, and brickwork. Brick repointing starts from £30 per square metre."),
        ],
        related=["lawn-mowing", "hedge-trimming", "garden-tidy-ups", "fence-repairs", "gate-repairs", "brick-repointing"],
    ),
    dict(
        slug="walton-le-dale", name="Walton-le-Dale",
        card="Gardener south of the Ribble, plus fences, patios and brick repairs.",
        meta_title="Gardener in Walton-le-Dale | Garden Care & Repairs | GreenFix",
        meta_description="Gardener in Walton-le-Dale for garden care and exterior repairs south of the Ribble, including tidy-ups, hedges, fences and brickwork. Free quotes.",
        h1="Gardener in Walton-le-Dale",
        intro="Walton-le-Dale sits south of Preston, across the River Ribble. Homes range from older streets to later housing, with lawns, hedges and brick boundary walls. GreenFix is a gardener in Walton-le-Dale for regular garden care and for a clearance when a plot has been left. We also repair fences, gates, patios and pointing.",
        services_heading="What we do in Walton-le-Dale",
        services=[
            ("Garden maintenance", "/garden-maintenance", "from £40 a visit."),
            ("Garden clearance", "/garden-tidy-ups", "from £80, the same service as a garden tidy-up."),
            ("Hedge trimming", "/hedge-trimming", "from £40."),
            ("Patio repairs", "/patio-repairs", "from £95 for cracked, sunken or loose slabs."),
            ("Brick repointing", "/brick-repointing", "from £30 per m². Lime repointing across Lancashire is a free quote."),
        ],
        price_note="Guide prices, confirmed after a free look. Lime repointing has no published rate.",
        extra_heading="South of the river",
        extra=[
            "We visit the property. There is no customer reception at the Penwortham office.",
            "Clearance and tidy-ups are for gardens that are past a normal maintenance visit.",
            "Pointing, patios, fences and gates are quoted as repairs, not as part of the garden price.",
        ],
        faqs=[
            ("Do you cover Walton-le-Dale?",
             "Yes. Walton-le-Dale is south of Preston, across the River Ribble."),
            ("Do you do garden clearance in Walton-le-Dale?",
             "Yes. Garden clearance starts from £80. It is the same one-off service as a garden tidy-up."),
            ("Can you repoint brickwork in Walton-le-Dale?",
             "Yes. Brick repointing starts from £30 per square metre as a guide price. Lime repointing, for older softer brickwork, is quoted after a free look."),
        ],
        related=["garden-maintenance", "garden-tidy-ups", "hedge-trimming", "patio-repairs", "brick-repointing", "lime-repointing"],
    ),
]


def town_service_schema(town):
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "Service",
        "@id": f"{DOMAIN}/{town['slug']}#service",
        "name": town["h1"],
        "serviceType": "Garden maintenance and exterior property repairs",
        "description": town["meta_description"],
        "provider": {"@id": BUSINESS_ID},
        "areaServed": {"@type": "Place", "name": town["name"]},
        "url": f"{DOMAIN}/{town['slug']}",
    }, indent=2)


def render_town_page(town):
    canonical_path = f"/{town['slug']}"
    crumbs = [("Home", "/"), ("Areas We Cover", AREAS_CRUMB_PATH), (town["name"], None)]
    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema(crumbs)}\n    </script>',
        f'    <script type="application/ld+json">\n{town_service_schema(town)}\n    </script>',
        f'    <script type="application/ld+json">\n{faq_schema(town["faqs"])}\n    </script>',
    ])
    head = render_head(
        title=town["meta_title"],
        description=town["meta_description"],
        canonical_path=canonical_path,
        extra_schema=schema,
    )
    services_html = "\n                ".join(
        f'<div class="card"><h3><a href="{href}" style="text-decoration:none;color:var(--dark-green);">{esc(name)}</a></h3><p>{esc(text[0].upper() + text[1:]) if text[0] != "(" else esc(text)}</p></div>'
        for name, href, text in town["services"]
    )
    extra_html = "\n                    ".join(f"<li>{esc(x)}</li>" for x in town["extra"])
    faqs_html = "\n                ".join(
        f'<div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in town["faqs"]
    )
    related_html = "\n                ".join(
        f'<a href="/{slug}">{esc(SERVICE_BY_SLUG[slug]["h1"].split(" in ")[0])}</a>'
        for slug in town["related"] if slug in SERVICE_BY_SLUG
    )
    other_towns = "\n                ".join(
        f'<a href="/{t["slug"]}">{esc(t["name"])}</a>' for t in TOWN_PAGES if t["slug"] != town["slug"]
    )
    body = f"""{render_breadcrumb_html(crumbs)}
    <section id="main-content" class="hero">
        <div class="hero-content">
            <h1>{esc(town["h1"])}</h1>
            <p class="tagline">Painting, decorating and exterior care across Preston and Lancashire</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="/#quote-form" class="btn btn-secondary">Request a Free Quote</a>
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <p class="lede">{esc(town["intro"])}</p>
            <p class="lede" style="margin-top:0.75rem;">See our <a href="/garden-maintenance-subscription">monthly garden maintenance plans in {esc(town["name"])}</a>. Lawn Package £39/month, Silver Package £59/month and Gold Package £79/month. Fortnightly visits, paid monthly, cancel any time.</p>
        </div>
    </section>
{render_trust_strip()}
    <section class="section-grey">
        <div class="container">
            <h2 class="center">{esc(town["services_heading"])}</h2>
            <div class="grid grid-2">
                {services_html}
            </div>
            <p class="lede center" style="margin-top:1.5rem;">{esc(town["price_note"])}</p>
        </div>
    </section>

    <section class="section-white">
        <div class="container" style="max-width:760px;">
            <h2 class="center">{esc(town["extra_heading"])}</h2>
            <div class="card">
                <ul>
                    {extra_html}
                </ul>
            </div>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2 class="center">Frequently Asked Questions</h2>
            <div class="grid grid-2">
                {faqs_html}
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2 class="center">Related Services</h2>
            <div class="related-links" style="justify-content:center;">
                {related_html}
            </div>
            <h2 class="center" style="margin-top:2rem;">Other Areas We Cover</h2>
            <div class="related-links" style="justify-content:center;">
                <a href="/">Preston</a>
                {other_towns}
            </div>
        </div>
    </section>

    <section class="final-cta">
        <div class="container">
            <h2>Get a Free Quote in {esc(town["name"])}</h2>
            <p>Call {PHONE_DISPLAY}, email <a href="mailto:{EMAIL}" style="color:inherit;">{EMAIL}</a>, or use our quote form &mdash; we respond within 24 hours.</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="/#quote-form" class="btn btn-secondary">Request a Free Quote</a>
            </div>
        </div>
    </section>
"""
    return render_page(head_html=head, body_html=body)


def build_town_pages():
    for town in TOWN_PAGES:
        write_page(f"{town['slug']}.html", render_town_page(town))


# ---------------------------------------------------------------------------
# Blog — one post per priced service, phrased as the actual question a
# homeowner would search, with a direct answer up front (for featured
# snippets / AI answer engines) followed by more detail. The two
# quotation-only hub pages (exterior-structural-repairs, repairs-and-
# maintenance) don't get a post since they're not a single "problem".
# ---------------------------------------------------------------------------

BLOG_PUBLISH_DATE = "2026-08-02"

BLOG_POSTS = [
    dict(
        slug="how-often-should-you-cut-your-lawn",
        title="How Often Should You Cut Your Lawn?",
        service="lawn-mowing",
        meta_description="How often to mow your lawn in the UK, by season — plus why cutting too short or too rarely both cause problems.",
        answer="In the UK growing season (roughly April to September), most lawns need cutting weekly. Over autumn and early spring, fortnightly is usually enough. In winter, when grass growth slows right down, mowing mostly stops altogether.",
        body=[
            "The right frequency depends more on growth rate than the calendar. A mild, wet spring can mean grass needs cutting weekly by April; a dry summer can slow growth right down even in July. The general rule is: never remove more than about a third of the grass blade length in one cut. Cutting too much off in one go stresses the lawn and can leave it patchy or more vulnerable to weeds.",
            "Letting a lawn go too long between cuts causes its own problems — long grass shades out the base of the sward, encourages moss and weeds, and makes the eventual cut harder on the lawn (and the mower). If a lawn has been left for several weeks, it often needs a first cut at a higher blade height, then a second, lower cut a few days later, rather than scalping it back to normal length in one go.",
            "A regular round takes the guesswork out of it — the mower turns up on a schedule that suits the season, rather than you trying to judge it yourself. Preston's mild but wet climate means growth can pick up quickly after a rainy spell, which is exactly why a scheduled round tends to suit gardens in this area better than trying to judge it yourself.",
        ],
    ),
    dict(
        slug="how-much-does-garden-maintenance-cost",
        title="How Much Does Garden Maintenance Cost?",
        service="garden-maintenance",
        meta_description="Guide prices for garden maintenance in the UK and what affects the cost — garden size, how overgrown it is, and how often you want visits.",
        answer="Garden maintenance typically starts from around £40 per visit for a standard residential garden, though the exact price depends on the size of the garden, how much work is needed, and whether it's a one-off or a regular round.",
        body=[
            "Three things drive the price more than anything else: the size of the garden, its current condition, and the frequency of visits. A small, well-kept garden on a fortnightly round costs less per visit than a large or neglected garden needing a longer session to bring it back under control.",
            "One-off visits are usually priced slightly higher per visit than a regular arrangement, since there's more unpredictability in exactly what's needed and no ongoing relationship with the garden. Regular customers often find the price per visit settles once a maintenance routine is established, because the gardener isn't starting from scratch each time.",
            "It's worth getting a specific quote rather than assuming a generic guide price applies — a garden that's mostly lawn costs less to maintain than one with several beds, borders and hedges needing attention on every visit. Gardens across Preston vary a lot in size and layout, so a specific quote for your own garden is always more accurate than a generic figure.",
        ],
    ),
    dict(
        slug="whats-included-in-a-grounds-maintenance-contract",
        title="What's Included in a Grounds Maintenance Contract",
        service="grounds-maintenance",
        meta_description="What a typical grounds maintenance contract covers for estates, business premises and larger sites, and how it differs from one-off garden work.",
        answer="A grounds maintenance contract typically covers scheduled grass cutting, hedge and border upkeep, and general tidiness of communal or site-wide areas, delivered on a set visit schedule rather than as one-off jobs.",
        body=[
            "The key difference from ad-hoc garden work is the contract structure: visits are scheduled in advance (weekly, fortnightly or monthly, depending on the site and season), and the same standard is maintained across every visit rather than being reassessed each time. This matters most for sites where consistency is visible to residents, tenants, staff or visitors — a managed estate or business premises that looks different every few weeks reflects badly on whoever's responsible for it.",
            "Contracts are also useful where there are multiple areas to keep on top of — verges, communal lawns, borders around a car park, access routes — that would be inefficient to book separately. Having one contractor and one point of contact for the whole site avoids the coordination overhead of managing several different visits or subcontractors.",
            "Most contracts can flex with the seasons — more frequent visits during peak growth, less during winter — rather than being a rigid year-round schedule that doesn't match actual growth. This is especially relevant for larger sites and estates across Preston, where consistency across multiple visits matters more than it would for a single household garden.",
        ],
    ),
    dict(
        slug="best-time-of-year-to-trim-hedges",
        title="When Is the Best Time of Year to Trim Hedges?",
        meta_title="When Is the Best Time to Cut Hedges in the UK?",
        service="hedge-trimming",
        meta_description="The best time to trim most UK hedges, and the nesting season (roughly March–August) when you should check carefully for birds first.",
        answer="Most UK hedges are best trimmed in late spring/early summer and again in early autumn, avoiding the main bird nesting season (roughly March to August) for anything more than light, careful trimming.",
        body=[
            "Timing matters for two reasons. First, hedges respond differently depending on when they're cut — cutting right after a flush of new growth helps keep a tidy shape without checking the plant's growth too hard, while cutting too late in the season on some species can remove the next year's flowering wood. Second, many hedges provide nesting habitat for birds, and it's an offence under UK law to damage or destroy an active bird's nest, so hedge cutting is generally avoided or done very carefully during the nesting season.",
            "Fast-growing hedges like privet or leylandii may need two or three trims a year to stay tidy, while slower-growing types like beech or yew often need just one good cut annually. An overgrown hedge that needs serious height or width reduction is usually best tackled gradually over more than one visit, rather than cut back hard in a single session, which can shock the plant and leave bare, woody patches that take a long time to green up again.",
            "If a hedge has been left for a long time and needs significant reduction, it's worth getting it assessed first — the right approach depends on the hedge type and how much it's grown out. Hedges are a common boundary choice across Preston gardens, so getting the timing and technique right matters for a huge number of properties in the area.",
        ],
    ),
    dict(
        slug="garden-completely-overgrown-where-to-start",
        title="My Garden's Overgrown — Where Do I Start?",
        service="garden-tidy-ups",
        meta_description="What to do with a badly overgrown or neglected garden — how a garden tidy-up works and what to expect from the first visit.",
        answer="Start with a full garden tidy-up rather than trying to bring an overgrown garden back under control through routine maintenance visits — a tidy-up is a one-off reset designed specifically for this situation.",
        body=[
            "An overgrown garden usually has several problems layered on top of each other: grass that's grown too long to simply mow, beds lost under weeds and self-seeded growth, hedges or shrubs that have spread well beyond their space, and general accumulated debris. Trying to fix all of this through a normal fortnightly maintenance visit doesn't work — there's simply too much to do in a standard visit, and a garden that's this far gone needs a different kind of session.",
            "A proper tidy-up clears the overgrowth in one focused visit (or occasionally two, for a very large or badly overgrown garden): cutting back brambles and overgrown shrubs, clearing weeds from beds and borders, getting the lawn back down to a manageable length over more than one cut if needed, and removing everything that's cleared rather than leaving it in piles.",
            "Once a garden's been reset this way, it's usually straightforward to move onto a regular garden maintenance schedule to keep it that way — the hard part is the initial reset, not keeping on top of it afterwards. This is one of the most requested jobs we see across Preston, particularly after a house move or a long period where a garden's been left unattended.",
        ],
    ),
    dict(
        slug="how-often-should-windows-be-cleaned",
        title="How Often Should Windows Be Cleaned?",
        service="window-cleaning",
        meta_description="How often windows should be cleaned for homes and businesses in the UK, and what affects the right frequency.",
        answer="Most homes do well with windows cleaned every four to eight weeks; businesses with customer-facing windows, or homes near busy roads or trees, often benefit from a more frequent round.",
        body=[
            "Location makes a real difference. Windows near a busy road pick up traffic grime faster; homes surrounded by trees deal with sap, pollen and bird droppings more often; coastal properties get salt residue that builds up faster than inland homes. A shopfront or office relies on clean windows for how the business presents to customers, so a monthly or even fortnightly round is common for commercial premises, while many homes are happy with a round every six to eight weeks.",
            "Frames and sills collect grime just as much as the glass does, and are often skipped by a quick DIY clean — a proper window clean covers both, not just the glass, for a result that actually looks finished rather than clean panes surrounded by grubby frames.",
            "A regular round tends to work out easier than one-off cleans booked irregularly, since windows cleaned to a schedule never get bad enough to need extra work to bring them back up to standard. Properties near busier roads in and around Preston often benefit from a slightly more frequent round than the general guide above.",
        ],
    ),
    dict(
        slug="fence-needs-repairing-or-replacing",
        title="Does My Fence Need Repairing or Replacing?",
        service="fence-repairs",
        meta_description="How to tell if a damaged fence just needs repairing, or if it's time to replace it — and why posts matter more than panels.",
        answer="If the posts are sound and it's the panels, boards or a hinge that's failed, a repair usually sorts it. If multiple posts are rotten or leaning, a full replacement is often more cost-effective than repeated repairs.",
        body=[
            "Posts are the part that matters most. A fence with solid posts but a blown-down or rotten panel is a straightforward, relatively cheap repair — the panel is replaced and the fence is back to normal. A fence where the posts themselves have rotted at ground level, or where several posts are leaning, is a different problem: propping up panels against failing posts doesn't hold for long, and repairing one post at a time on an old fence often just moves the problem along the fence line.",
            "Age and extent both matter too. A fence that's mostly sound with one damaged section is worth repairing. A fence that's uniformly old, with rot or damage appearing in multiple places at once, is often approaching the point where full replacement makes more sense than an ongoing series of repairs.",
            "If it's not obvious which category a fence falls into, it's worth having it looked at — the cost difference between a repair and a replacement is significant, and it's not always visually obvious from the panels alone whether the posts underneath are still sound. Fencing across Preston takes a battering from regular wind and rain, which is why fence repairs are one of the most common call-outs we see in the area.",
        ],
    ),
    dict(
        slug="why-wont-my-gate-close-properly",
        title="Why Won't My Gate Close Properly?",
        service="gate-repairs",
        meta_description="The most common reasons a garden or driveway gate won't close, latch or swing properly, and whether it needs repairing or replacing.",
        answer="A gate that won't close properly is usually a hinge, alignment or post problem rather than an issue with the gate itself — worn hinges or a settling post let the gate drop or twist out of true over time.",
        body=[
            "Gates are supported at just two or three points (the hinges), so any wear or movement there has an outsized effect on how the whole gate hangs. Worn or rusted hinges let a gate sag on its hinge side, which is why a gate often drags on the ground or won't reach the latch — it's dropped slightly out of its original position, not necessarily grown or warped.",
            "The post the gate is hung from matters just as much as the hinges. If a gate post has started to lean or move in the ground, no amount of hinge adjustment will fully fix the problem, since the whole reference point for the gate has shifted. This is more common with timber posts set in ground that gets waterlogged, or older posts nearing the end of their life.",
            "In most cases a gate can be repaired — re-hung, hinges replaced, or the post reset — without needing a full replacement gate, which is usually the more expensive part of the job. This is a common repair across Preston gardens, particularly on older timber gates that have been in place for many years.",
        ],
    ),
    dict(
        slug="how-much-does-brick-repointing-cost",
        title="How Much Does Brick Repointing Cost?",
        meta_title="How Much Does Brick Repointing Cost in 2026? (UK Guide)",
        service="brick-repointing",
        meta_description="Brick repointing typically starts from about £30 per m² (GreenFix guide price). See what changes the cost: mortar type, access, wall condition.",
        answer="Brick repointing is typically priced per square metre of wall, from around £30 per m² as a guide price, with the final cost depending on how much of the wall needs repointing and how accessible it is.",
        body=[
            "Repointing is priced by area rather than as a flat fee because the amount of work scales directly with how much wall needs doing — a small patch of failed mortar around a single window is a much smaller job than repointing an entire elevation. The condition of the existing mortar matters too: raking out mortar that's already crumbling and loose is quicker than removing mortar that's still largely sound but just needs refreshing.",
            "Access affects price as well. Ground-floor walls are more straightforward than upper storeys needing scaffolding or tower access, and this is usually factored into the quote once the extent and location of the work is known.",
            "It's worth getting an actual assessment rather than assuming a guide price applies to your wall — the per-square-metre rate is a starting point, and the final figure depends on the real area and condition once it's been properly looked at. Older housing stock across Preston, especially Victorian and Edwardian terraces, often reaches this point in the mortar's lifespan, which is why repointing is such a regular job in the area.",
        ],
    ),
    dict(
        slug="what-causes-bricks-to-crack-or-spall",
        title="What Causes Bricks to Crack or Spall?",
        service="brick-repairs",
        meta_description="Why bricks crack or spall (flake) over time, and what to do about damaged brickwork.",
        answer="Frost damage is the most common cause of cracked or spalled (flaking) bricks: water gets into the brick, freezes, expands, and breaks the surface apart. Impact damage and general age also contribute.",
        body=[
            "Bricks are porous, so they absorb some moisture from rain and damp ground. In cold weather, that moisture can freeze inside the brick. Water expands as it freezes, and that expansion, repeated over many freeze-thaw cycles each winter, is what causes the surface of a brick to flake away (spalling) or crack. Older bricks, softer brick types, and bricks that stay damp for longer (for example, near a leaking gutter or at ground level where they're more exposed to standing water) are more prone to this.",
            "Once a brick has started to spall, the problem tends to get worse over time rather than stay the same, because the newly exposed surface is more porous and holds even more water than the original brick face did. This is why a small area of frost damage left unaddressed often spreads to neighbouring bricks over a few winters.",
            "The fix is straightforward: damaged bricks are removed and replaced with matching bricks, and if the surrounding mortar has also failed, repointing that area at the same time stops water getting back into the new brickwork the same way. This is a common issue on older brick properties across Preston, where many buildings have been standing through decades of freeze-thaw winters.",
        ],
    ),
    dict(
        slug="garden-wall-leaning-is-it-dangerous",
        title="My Garden Wall Is Leaning — Is It Dangerous?",
        service="garden-wall-repairs",
        meta_description="Whether a leaning garden or boundary wall is dangerous, and what to do about it.",
        answer="A leaning garden wall can be dangerous, especially if it's near a path, driveway, public footpath, or anywhere people or vehicles pass close by — it's worth having it assessed promptly rather than waiting to see if it gets worse.",
        body=[
            "Garden and boundary walls lean for a few common reasons: the ground underneath has moved or settled unevenly, the original foundations were shallow or inadequate, water has washed out material from behind or beneath the wall over time, or age has simply weakened the mortar and structure. A wall that's leaning has already lost some of the structural integrity that kept it upright and stable, and leaning walls don't generally correct themselves — the lean tends to increase over time, sometimes slowly and sometimes suddenly after a period of wet weather or ground movement.",
            "The risk depends heavily on location and height. A low wall leaning slightly in a spot nobody walks past is a lower priority than a taller wall leaning over a path, pavement, or anywhere children play. Taller walls also store more energy if they do fail, making a sudden collapse more serious.",
            "In many cases only the affected section needs rebuilding, not the whole wall — but that's a judgement that needs an actual assessment of the wall's condition, not a guess from how it looks from a distance. Garden and boundary walls are a common feature on properties across Preston, particularly older housing stock, which is why we're regularly asked to assess and repair them.",
        ],
    ),
    dict(
        slug="why-is-my-patio-sinking-or-cracking",
        title="Why Is My Patio Sinking or Cracking?",
        meta_title="Why Is My Patio Sinking or Cracking? Causes & Fixes | GreenFix",
        service="patio-repairs",
        meta_description="Sinking or cracked patio? The usual causes are a weak sub-base, water and tree roots. Learn what can be fixed and what needs relaying.",
        answer="Patios sink or crack when the base underneath fails — through poor original installation, ground movement, or water washing out the material the slabs are bedded on — rather than through a problem with the slabs themselves.",
        body=[
            "A patio is only as stable as what's underneath it. If the sub-base wasn't properly compacted when the patio was laid, or if water has found a way to erode the bedding material over the years, individual slabs lose their support and start to rock, sink, or crack under normal weight. Tree roots growing underneath a patio can cause similar movement, lifting some slabs while others stay in place.",
            "Cracked, sunken, loose or rocking slabs are caused by what's happening beneath the surface. Dirt or algae on top of the slabs does not explain that movement, and it does not put them back level.",
            "Repairing a patio properly means addressing the base, not just replacing the visible slab — otherwise the same section is likely to sink again within a season or two. This is one of the most common repair enquiries we get from homeowners across Preston, especially on patios more than a few years old.",
        ],
    ),
    dict(
        slug="how-to-fix-a-pothole-or-sunken-driveway",
        title="How Do I Fix a Pothole or Sunken Driveway?",
        service="paving-repairs",
        meta_description="How sunken driveways and potholes in block paving or tarmac are fixed properly, rather than just patched over.",
        answer="A sunken driveway area or pothole is fixed by lifting the affected paving, correcting the base underneath, and relaying or patching the surface — simply filling the dip doesn't address why it sank in the first place.",
        body=[
            "Sunken patches in a driveway almost always come from a problem below the surface: the base wasn't compacted well enough originally, water has got underneath and washed material away, or the edge restraint (the border that holds paving blocks in place) has failed and let the paving spread and settle. Filling a pothole from the top, without addressing what caused it, tends to be a short-term fix — the same spot often sinks again within a season.",
            "A proper repair lifts the affected area, corrects or re-compacts the base, and relays the blocks or patches the tarmac properly. Where the problem is edge restraint failure rather than the base itself, refitting or replacing the edging is often what actually stops the paving spreading and sinking again, even more than the pothole repair itself.",
            "Matching the replacement blocks or tarmac to the existing driveway is usually possible, though an exact colour match depends on how available the original material still is. This is a frequent issue on driveways across Preston, particularly older block paving laid before modern edge-restraint standards became common.",
        ],
    ),
    dict(
        slug="why-do-patio-slabs-become-uneven-over-time",
        title="Why Do Patio Slabs Become Uneven Over Time?",
        meta_title="Why Do Patio Slabs Go Uneven? Causes & Fixes | GreenFix",
        service="slab-relaying",
        meta_description="Patio slabs rock, sink or hold water when the base shifts or was laid badly. Here's why it happens and when relaying beats a full repair.",
        answer="Slabs become uneven when the ground or bedding material underneath settles unevenly over time — the slabs themselves are often still perfectly sound, they're just no longer sitting level or draining correctly.",
        body=[
            "This is a subtly different problem from a damaged patio. Ground settles at different rates in different spots, especially where drainage isn't even across an area, and over several years this can leave a patio or path with slabs at slightly different heights, or with a \"fall\" (slope) that no longer directs rainwater away from the house the way it should have originally. None of this necessarily means the slabs are cracked or broken — they're simply not sitting the way they were laid.",
            "This is why slab relaying is a distinct job from patio or paving repairs: instead of replacing damaged material, the existing (still sound) slabs are lifted, the base underneath is corrected and properly compacted, and the same slabs are relaid level and with the right fall for drainage. This is usually more cost-effective than full replacement, since the slabs themselves don't need to be new — just properly re-based.",
            "A common sign it's needed: water pooling on a patio or path well after rain has stopped, rather than draining away within a reasonable time. This is a common job across Preston gardens, especially on patios and paths laid more than five or so years ago.",
        ],
    ),
    dict(
        slug="how-do-i-know-if-i-have-a-slipped-roof-tile",
        title="How Do I Know If I Have a Slipped Roof Tile?",
        service="roof-tile-repairs",
        meta_description="How to spot a slipped, cracked or missing roof tile, and why it's worth fixing quickly.",
        answer="A slipped roof tile is often visible from the ground as a gap, an oddly angled tile, or a tile that looks out of line with the rest of the roof — it's frequently first noticed after noticing a damp patch appearing inside near the roofline.",
        body=[
            "Roof tiles are held in place partly by their own weight and shape and partly by fixings, battens and the tiles around them. Wind, age, or a fixing failing can let a tile slip out of its original position, creating a gap where wind-driven rain can get into the roof structure underneath. From the ground, this often looks like a tile sitting at a slightly different angle to its neighbours, or an actual visible gap in the tile pattern.",
            "Because roofs aren't inspected day to day, a slipped tile is often first noticed indirectly — a damp patch on a ceiling or upper wall, a slight drip during heavy rain, or (less obviously) a tile found on the ground after a windy spell, which is a clear sign at least one tile has come loose somewhere on the roof.",
            "It's worth acting quickly once a slipped or missing tile is suspected. A single tile is a small, inexpensive repair; the water damage that follows a gap being left over a wet season is considerably more expensive to put right than the original tile. Preston's exposed, often windy weather means roof tiles across the area are more prone to slipping than in more sheltered parts of the country.",
        ],
    ),
    dict(
        slug="why-is-my-drain-blocked-again-after-clearing-it",
        title="Why Is My Drain Blocked Again After Clearing It?",
        service="drain-repairs",
        meta_description="Why a drain keeps blocking at the same spot after clearing, and when a repair is needed instead of just rodding it again.",
        answer="A drain that blocks repeatedly at the same spot usually has a physical problem — a cracked, misaligned or partially collapsed section of pipe — rather than just a debris blockage that keeps coming back by chance.",
        body=[
            "Clearing a blocked drain (rodding, jetting) removes whatever's causing the blockage at that moment, but it doesn't fix a damaged pipe. If the same spot blocks again within weeks or months, that's a strong signal the pipe itself has an issue: a crack or gap letting tree roots in, a section that's sunk out of alignment and now holds debris instead of letting it flow through, or a partially collapsed section narrowing the pipe.",
            "Tree root ingress is one of the most common repeat-blockage causes — roots seek out the moisture inside a drain and can enter through even a small crack or joint gap, then grow inside the pipe and catch debris every time water flows past. Clearing the blockage removes the immediate obstruction but leaves the roots (and the crack that let them in) in place, so it happens again.",
            "If a drain has blocked more than once at the same location, it's worth having the actual pipe assessed and repaired rather than continuing to clear the same blockage repeatedly — the repeat call-outs usually end up costing more than fixing the underlying pipe issue once. This is one of the most common repeat call-outs we see across Preston, particularly on older properties with mature trees nearby.",
        ],
    ),
    dict(
        slug="why-does-my-garden-stay-waterlogged-after-rain",
        title="Why Does My Garden Stay Waterlogged After Rain?",
        service="drainage-repairs",
        meta_description="Why parts of a garden stay waterlogged long after rain, and how proper drainage repairs fix it.",
        answer="A garden stays waterlogged after rain when water has nowhere to go — usually because of poor natural drainage in that spot, a soakaway that's stopped working, or ground that's become compacted over time.",
        body=[
            "Some gardens simply have heavier, less free-draining soil in places, especially clay-heavy ground, which holds water far longer than sandier soil. But a spot that used to drain fine and now doesn't often points to something specific changing: a soakaway (an underground structure designed to let water disperse into the surrounding ground) silting up and losing its capacity, a French drain or channel drain blocking or being damaged, or the ground itself becoming compacted from repeated foot traffic or heavy use, which reduces how well water can soak away naturally.",
            "This is a different problem from a single blocked drain pipe. Drainage repairs address the wider system — or lack of one — across a waterlogged area, rather than one specific pipe. That might mean clearing and repairing an existing soakaway or French drain, or in some cases installing proper drainage where there wasn't an adequate system in the first place.",
            "The right fix depends on identifying the actual cause for that specific spot, rather than guessing — the same symptom (standing water) can have quite different underlying causes from one garden to the next. Heavier clay soil is common across parts of Preston, which is exactly the kind of ground that holds water longer than it should without proper drainage in place.",
        ],
    ),
    dict(
        slug="why-wont-my-window-close-properly",
        title="Why Won't My Window Close Properly?",
        service="window-repairs",
        meta_description="Common reasons a window won't close, latch or seal properly, and whether it needs repairing or replacing.",
        answer="A window that won't close properly is usually down to worn hinges, a frame that's warped or shifted slightly out of alignment, or a build-up of paint or debris in the frame — all of which are normally repairable without replacing the whole window.",
        body=[
            "Timber window frames can swell with damp weather and shrink back in dry conditions, which over time can leave a frame slightly out of true even if it was fitted perfectly originally. uPVC frames don't suffer from swelling in the same way, but their hinges and mechanisms wear over time just like any moving part, and can drop or stiffen enough to stop a window closing and locking cleanly.",
            "A window that closes but lets in a draught is a slightly different problem, usually down to a failed or perished seal around the glazing or frame rather than an alignment issue — the window closes fine, but no longer seals against the weather the way it did when new.",
            "In most cases these are repairable: adjusting or replacing hinges, correcting the frame alignment, or replacing a failed seal. Full window replacement is really only necessary where the frame itself is significantly rotten or structurally damaged, which is a smaller proportion of cases than people often assume. This is a common repair across both older and newer properties in Preston, since hinges and seals wear out regardless of a property's age.",
        ],
    ),
    dict(
        slug="why-does-my-door-stick-or-drag-on-the-floor",
        title="Why Does My Door Stick or Drag on the Floor?",
        # The article explains hinge wear, loose screws, seasonal swelling and
        # frame alignment. It does not list five causes, so the title does not
        # claim a count.
        meta_title="Why Does My Door Stick or Drag? Common Causes | GreenFix",
        service="door-repairs",
        meta_description="An exterior door that sticks or drags usually has dropped hinges, a swollen frame or settlement. How to tell which, and when it needs a repair.",
        answer="A door that sticks or drags on the floor is almost always a hinge or frame alignment problem, not a sign the door itself has grown or changed shape — the door has usually dropped slightly on worn hinges rather than the door being the wrong size.",
        body=[
            "Doors are heavy, and they hang entirely on their hinges. Over time, hinges wear, screws holding them can work loose in the frame, and the door gradually drops on the hinge side — often by only a few millimetres, but enough to catch on the floor or stick against the frame on the opposite side. This is why an exterior door that closed perfectly for years can start sticking without anything obvious having changed.",
            "Timber doors and frames can also be affected by seasonal moisture changes, swelling slightly in damp weather and shrinking back in dry conditions, which can make sticking worse at certain times of year even with sound hinges.",
            "Tightening or replacing worn hinges, and correcting the frame alignment where needed, resolves the great majority of sticking or dragging doors. Full door or frame replacement is usually only needed where there's actual rot or structural damage, which is a different (and less common) problem from ordinary hinge wear. This is one of the most frequent repair call-outs we get from homes across Preston, since every exterior door takes daily use.",
        ],
    ),
]

BLOG_BY_SERVICE = {p["service"]: p["slug"] for p in BLOG_POSTS}
BLOG_BY_SLUG = {p["slug"]: p for p in BLOG_POSTS}


def render_blog_post(post):
    service = SERVICE_BY_SLUG[post["service"]]
    service_name = service.get("quote_name") or service["h1"].split(" in ")[0]
    canonical_path = f"/blog/{post['slug']}"

    article_schema = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": post["title"],
        "description": post["meta_description"],
        "datePublished": BLOG_PUBLISH_DATE,
        "dateModified": BLOG_PUBLISH_DATE,
        "author": {"@type": "Organization", "name": BUSINESS_NAME},
        "publisher": {"@type": "Organization", "name": BUSINESS_NAME,
                       "logo": {"@type": "ImageObject", "url": f"{DOMAIN}/{LOGO_IMG}"}},
        "mainEntityOfPage": {"@type": "WebPage", "@id": f"{DOMAIN}{canonical_path}"},
        "image": f"{DOMAIN}/{OG_IMAGE}",
    }

    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema([("Home", "/"), ("Blog", "/blog"), (post["title"], None)])}\n    </script>',
        f'    <script type="application/ld+json">\n{json.dumps(article_schema, indent=2)}\n    </script>',
    ])

    head = render_head(
        title=post.get("meta_title") or f"{post['title']} | GreenFix Blog",
        description=post["meta_description"],
        canonical_path=canonical_path,
        extra_schema=schema,
    )

    breadcrumb = render_breadcrumb_html([("Home", "/"), ("Blog", "/blog"), (post["title"], None)])

    body_html = "\n            ".join(f'<p>{esc(p)}</p>' for p in post["body"])

    related_posts = [p for p in BLOG_POSTS if p["slug"] != post["slug"]][:3]
    related_html = "\n                ".join(
        f'<a href="/blog/{p["slug"]}">{esc(p["title"])}</a>' for p in related_posts
    )

    body = f"""{breadcrumb}
    <section id="main-content" class="hero">
        <div class="hero-content">
            <h1>{esc(post["title"])}</h1>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <p class="lede" style="font-size:1.1rem;font-weight:600;color:var(--charcoal);">{esc(post["answer"])}</p>
        </div>
    </section>

    <section class="section-white" style="padding-top:0;">
        <div class="container" style="max-width:760px;">
            {body_html}
        </div>
    </section>

    <section class="section-grey">
        <div class="container" style="max-width:760px;text-align:center;">
            <h2>Need Help With This?</h2>
            <p class="lede center" style="margin-bottom:1.25rem;">GreenFix provides {esc(service_name.lower())} across Preston. {esc(service["price"])} ({esc(service["price_note"])}).</p>
            <div class="button-group">
                <a href="/{service['slug']}" class="btn btn-dark">See {esc(service_name)}</a>
                <a href="tel:{PHONE_TEL}" class="btn btn-secondary" style="background:var(--dark-green);">\U0001F4DE Call {PHONE_DISPLAY}</a>
            </div>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2 class="center">More From the Blog</h2>
            <div class="related-links" style="justify-content:center;">
                {related_html}
            </div>
        </div>
    </section>
"""
    return render_page(head_html=head, body_html=body)


def render_blog_index():
    schema = "\n".join([
        f'    <script type="application/ld+json">\n{local_business_schema()}\n    </script>',
        f'    <script type="application/ld+json">\n{breadcrumb_schema([("Home", "/"), ("Blog", None)])}\n    </script>',
    ])
    head = render_head(
        title="Blog | Garden & Property Repair Advice | GreenFix",
        description="Straight answers to common questions about garden maintenance, lawns, hedges, brickwork, fencing, paving, roofing, drainage and more.",
        canonical_path="/blog",
        extra_schema=schema,
    )
    breadcrumb = render_breadcrumb_html([("Home", "/"), ("Blog", None)])

    def post_card(p):
        return (f'<a class="card" style="text-decoration:none;display:block;" href="/blog/{p["slug"]}">'
                f'<h3>{esc(p["title"])}</h3><p>{esc(p["meta_description"])}</p></a>')

    grounds_slugs = {s for s in next(c for c in CLUSTERS if c["key"] == "grounds")["slugs"]}
    grounds_posts = [p for p in BLOG_POSTS if p["service"] in grounds_slugs]
    repair_posts = [p for p in BLOG_POSTS if p["service"] not in grounds_slugs]

    grounds_cards = "\n                ".join(post_card(p) for p in grounds_posts)
    repair_cards = "\n                ".join(post_card(p) for p in repair_posts)

    body = f"""{breadcrumb}
    <section id="main-content" class="hero">
        <div class="hero-content">
            <h1>The GreenFix Blog</h1>
            <p class="tagline">Straight answers to real questions about gardens, grounds and property repairs</p>
        </div>
    </section>

    <section class="section-white">
        <div class="container">
            <h2 class="center">Grounds &amp; Garden Care Questions</h2>
            <div class="grid grid-3">
                {grounds_cards}
            </div>
        </div>
    </section>

    <section class="section-grey">
        <div class="container">
            <h2 class="center">Repairs &amp; Maintenance Questions</h2>
            <div class="grid grid-3">
                {repair_cards}
            </div>
        </div>
    </section>

    <section class="final-cta">
        <div class="container">
            <h2>Can't Find Your Answer?</h2>
            <p>Ask {BOT_NAME} using the chat button, or call {PHONE_DISPLAY} directly.</p>
            <div class="button-group">
                <a href="tel:{PHONE_TEL}" class="btn btn-primary">\U0001F4DE Call {PHONE_DISPLAY}</a>
                <a href="/#quote-form" class="btn btn-secondary">Request a Free Quote</a>
            </div>
        </div>
    </section>
"""
    return render_page(head_html=head, body_html=body)


def build_blog():
    os.makedirs(os.path.join(ROOT, "blog"), exist_ok=True)
    for post in BLOG_POSTS:
        path = os.path.join("blog", f"{post['slug']}.html")
        write_page(path, render_blog_post(post))
    write_page(os.path.join("blog", "index.html"), render_blog_index())


# ---------------------------------------------------------------------------
# Retired-page 301 map (old slug -> new clean URL). Kept explicit rather than
# inferred, since these are one-time historical mappings, not derived from
# the SERVICES table.
# ---------------------------------------------------------------------------

RETIRED_301_MAP = [
    # 12 town garden-maintenance pages -> /garden-maintenance
    *[(f"/garden-maintenance-{t}", f"/{t}" if t in ("fulwood", "leyland", "penwortham", "longton", "walton-le-dale") else "/garden-maintenance") for t in [
        "bamber-bridge", "blackburn", "blackpool", "chorley", "freckleton",
        "fulwood", "kirkham", "leyland", "longton", "penwortham", "preston",
        "walton-le-dale",
    ]],
    ("/grass-cutting-preston", "/lawn-mowing"),
    ("/grass-cutting-leyland", "/leyland"),
    ("/hedge-trimming-preston", "/hedge-trimming"),
    ("/garden-clearance-preston", "/garden-tidy-ups"),
    ("/garden-clearance-penwortham", "/penwortham"),
    ("/garden-clearance-leyland", "/leyland"),
    ("/weed-control-preston", "/weed-control"),
    ("/gutter-clearing-preston", "/repairs-and-maintenance"),
    ("/jet-washing-preston", "/patio-repairs"),
    ("/driveway-cleaning-preston", "/patio-repairs"),
    ("/patio-cleaning-preston", "/patio-repairs"),
    ("/pressure-washing", "/patio-repairs"),
    ("/blog/can-pressure-washing-damage-patio-or-driveway", "/blog"),
    ("/bin-store-cleaning-preston", "/repairs-and-maintenance"),
    ("/fence-repairs-preston", "/fence-repairs"),
    ("/gate-repairs-preston", "/gate-repairs"),
    ("/window-cleaning-preston", "/window-cleaning"),
    ("/letting-agent-services", "/"),
    ("/estate-agent-services", "/residential-property-maintenance"),
    ("/airbnb-property-maintenance", "/"),
    ("/landlord-garden-clearance-preston", "/"),
    ("/end-of-tenancy-garden-tidy-preston", "/"),
    ("/hmo-exterior-maintenance-preston", "/"),
]


def build_redirects():
    lines = [
        "# GreenFix Exterior Care — Netlify redirects",
        "# Generated by scripts/build_site.py — do not hand-edit; update the",
        "# SERVICES / SECTOR_PAGES / RETIRED_301_MAP tables instead and rerun.",
        "",
        "# --- 301s: retired pages -> their nearest current equivalent ---",
    ]
    for old, new in RETIRED_301_MAP:
        lines.append(f"{old}  {new}  301")
        lines.append(f"{old}.html  {new}  301")

    lines += ["", "# --- 200 rewrites: clean URLs for current pages ---"]
    for service in SERVICES:
        lines.append(f"/{service['slug']}  /{service['slug']}.html  200")
    for fname, _ in SECTORS:
        clean = "/" + fname[:-5]
        lines.append(f"{clean}  /{fname}  200")
    for t in TOWN_PAGES:
        lines.append(f"/{t['slug']}  /{t['slug']}.html  200")
    lines.append(f"{WINTER_PATH}  {WINTER_PATH}.html  200")
    lines.append("/about-greenfix  /about-greenfix.html  200")
    lines.append("/terms  /terms.html  200")
    lines.append("/privacy  /privacy.html  200")
    lines.append("/before-after  /before-after.html  200")
    lines.append("/pricing-guide  /pricing-guide.html  200")
    lines.append("/knowledge-base  /knowledge-base.html  200")
    lines.append("/thank-you  /thank-you.html  200")
    lines.append("/blog  /blog/index.html  200")
    for post in BLOG_POSTS:
        lines.append(f"/blog/{post['slug']}  /blog/{post['slug']}.html  200")

    lines += ["", "# --- Custom 404 ---", "/*  /404.html  404", ""]

    path = os.path.join(ROOT, "_redirects")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    print(f"wrote _redirects ({len(lines)} lines)")


# Pages whose <title> or meta description changed on 2026-10-01.
# Everything else keeps the previous sitemap lastmod. Redirect stubs are
# not listed: they are noindex aliases, not pages to crawl.
SITEMAP_LASTMOD = "2026-11-04"
SITEMAP_LASTMOD_REFRESHED = "2026-10-01"
# Preston local copy added to brick repointing and exterior structural repairs.
SITEMAP_LASTMOD_LOCAL = "2026-10-27"
SITEMAP_LOCAL_PATHS = {
    "/brick-repointing",
    "/exterior-structural-repairs",
}
SITEMAP_LASTMOD_OCT30 = "2026-10-30"
SITEMAP_OCT30_PATHS = {
    "/terms",
    "/privacy",
    "/garden-maintenance-subscription",
}
SITEMAP_REFRESHED_PATHS = {
    "/",
    "/about-greenfix",
    "/gate-repairs",
    "/slab-relaying",
    "/church-grounds-maintenance-preston",
    "/commercial-maintenance",
    "/garden-maintenance",
    "/window-cleaning",
    "/window-repairs",
    "/garden-tidy-ups",
    "/blog/how-much-does-brick-repointing-cost",
    "/blog/best-time-of-year-to-trim-hedges",
    "/blog/why-do-patio-slabs-become-uneven-over-time",
    "/blog/why-is-my-patio-sinking-or-cracking",
    "/blog/why-does-my-door-stick-or-drag-on-the-floor",
}

# Pages added or changed after Andrew confirmed towns and services (2 Oct 2026).
SITEMAP_LASTMOD_CONFIRMED = "2026-10-02"
SITEMAP_CONFIRMED_PATHS = {
    "/", "/knowledge-base", "/pricing-guide", "/door-repairs",
    "/porch-repairs", "/lime-repointing", "/penwortham", "/fulwood", "/leyland",
}

# Dead URLs Google still lists. GitHub Pages ignores _redirects and
# .htaccess, so each old path is an HTML file. The Pages workflow copies
# name.html to name/index.html, which is what answers /name.
GITHUB_PAGES_REDIRECTS = [
    ("garden-maintenance-preston.html", "/garden-maintenance", "Garden Maintenance Preston"),
    ("driveway-cleaning-preston.html", "/patio-repairs", "Patio Repairs"),
    ("jet-washing-preston.html", "/patio-repairs", "Patio Repairs"),
    ("patio-cleaning-preston.html", "/patio-repairs", "Patio Repairs"),
    ("pressure-washing.html", "/patio-repairs", "Patio Repairs"),
    ("blog/can-pressure-washing-damage-patio-or-driveway.html", "/blog", "the GreenFix blog"),
    ("window-cleaning-preston.html", "/window-cleaning", "Window Cleaning Preston"),
    ("estate-agent-services.html", "/residential-property-maintenance", "Estate Agent Services"),
    ("garden-clearance-penwortham.html", "/penwortham", "Garden Maintenance & Exterior Repairs Penwortham"),
    ("weed-control-preston.html", "/weed-control", "Weed Control in Preston"),
]


def build_github_pages_redirects():
    for filename, target_path, label in GITHUB_PAGES_REDIRECTS:
        target = f"{DOMAIN}{target_path}"
        html = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<title>Moved: {esc(label)} | GreenFix</title>
<link rel="canonical" href="{target}">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}");</script>
</head>
<body><p>This page has moved to <a href="{target}">{esc(label)}</a>.</p></body>
</html>
"""
        write_page(filename, html)


SITEMAP_SEO_PATHS = ['/', '/about-greenfix', '/before-after', '/blog', '/blog/best-time-of-year-to-trim-hedges', '/blog/fence-needs-repairing-or-replacing', '/blog/garden-completely-overgrown-where-to-start', '/blog/garden-wall-leaning-is-it-dangerous', '/blog/how-do-i-know-if-i-have-a-slipped-roof-tile', '/blog/how-much-does-brick-repointing-cost', '/blog/how-much-does-garden-maintenance-cost', '/blog/how-often-should-windows-be-cleaned', '/blog/how-often-should-you-cut-your-lawn', '/blog/how-to-fix-a-pothole-or-sunken-driveway', '/blog/what-causes-bricks-to-crack-or-spall', '/blog/whats-included-in-a-grounds-maintenance-contract', '/blog/why-do-patio-slabs-become-uneven-over-time', '/blog/why-does-my-door-stick-or-drag-on-the-floor', '/blog/why-does-my-garden-stay-waterlogged-after-rain', '/blog/why-is-my-drain-blocked-again-after-clearing-it', '/blog/why-is-my-patio-sinking-or-cracking', '/blog/why-wont-my-gate-close-properly', '/blog/why-wont-my-window-close-properly', '/brick-repairs', '/brick-repointing', '/care-home-grounds-maintenance-preston', '/church-grounds-maintenance-preston', '/commercial-maintenance', '/door-repairs', '/drain-repairs', '/drainage-repairs', '/drone-property-inspections', '/estate-grounds-maintenance-lancashire', '/event-venue-grounds-maintenance-preston', '/exterior-structural-repairs', '/external-window-cleaning', '/factory-warehouse-grounds-maintenance', '/fence-panel-replacement', '/fence-repairs', '/fulwood', '/garden-maintenance', '/garden-maintenance-subscription', '/garden-tidy-ups', '/garden-wall-repairs', '/gate-repairs', '/grounds-maintenance', '/health-and-safety-policy', '/hedge-trimming', '/internal-window-cleaning', '/knowledge-base', '/lawn-mowing', '/leyland', '/lime-repointing', '/patio-repairs', '/paving-repairs', '/penwortham', '/planned-preventative-maintenance', '/porch-repairs', '/pricing-guide', '/privacy', '/pub-restaurant-grounds-maintenance-preston', '/repairs-and-maintenance', '/residential-property-maintenance', '/roof-tile-repairs', '/salt-spreading', '/school-nursery-grounds-maintenance-preston', '/services/landlord-property-maintenance', '/services/painting-decorating', '/services/pat-testing', '/shop-retail-exterior-maintenance-preston', '/slab-relaying', '/storm-damage-repairs', '/terms', '/window-cleaning', '/window-door-resealing-preston', '/window-repairs', '/winter-property-maintenance-preston']

def build_sitemap():
    urls = [("/", "1.0"), (WINTER_PATH, "0.8")]
    for service in SERVICES:
        urls.append((f"/{service['slug']}", "0.8"))
    urls.append(("/garden-maintenance-subscription", "0.8"))
    for fname, _ in SECTORS:
        urls.append(("/" + fname[:-5], "0.8"))
    for t in TOWN_PAGES:
        urls.append((f"/{t['slug']}", "0.8"))
    urls.append(("/about-greenfix", "0.6"))
    urls.append(("/terms", "0.4"))
    urls.append(("/privacy", "0.4"))
    urls.append(("/health-and-safety-policy", "0.4"))
    urls.append(("/before-after", "0.6"))
    urls.append(("/pricing-guide", "0.8"))
    urls.append(("/knowledge-base", "0.7"))
    urls.append(("/blog", "0.7"))
    for post in BLOG_POSTS:
        urls.append((f"/blog/{post['slug']}", "0.7"))

    entries = []
    for path, priority in urls:
        # 27 Nov 2026: areaServed and the new town and service pages changed
        # the generated HTML, including the shared LocalBusiness block.
        lastmod = "2026-11-27"
        entries.append(f"""  <url>
    <loc>{DOMAIN}{path}</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>{priority}</priority>
  </url>""")

    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "\n".join(entries) + "\n</urlset>\n")
    path = os.path.join(ROOT, "sitemap.xml")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(xml)
    print(f"wrote sitemap.xml ({len(urls)} URLs)")


# ---------------------------------------------------------------------------
# Chatbot widget — rule-based FAQ matching, built entirely from the same
# SERVICES / SECTOR_PAGES / COMPLAINTS_STEPS data used everywhere else, so it
# can never state a price, service or policy that isn't already published
# elsewhere on the site. No API, no server, no hallucination risk.
# ---------------------------------------------------------------------------

STOPWORDS = set("""
a an the is are was were be been being do does did doing have has had having
i you he she it we they me him her us them my your his its our their this
that these those to of in on at for with from by about as into like through
after over between out against during without before under around among
and or but if then so than too very can will just don't do you doesn't
what when where who whom which why how all any both each few more most
other some such no nor not only own same so than too very s t can will
just should now
""".split())


def tokenize(text):
    words = re.findall(r"[a-z0-9']+", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 1]


def winter_chat_topics():
    gritting_faqs = dict(SERVICE_BY_SLUG["salt-spreading"]["faqs"])
    answers = dict(WINTER_FAQS)
    drainage_quote = f"/?service={quote(DRAINAGE_SERVICE)}#quote-form"
    return [
        (
            ("grit", "gritting", "salting", "salt spreading", "deicing", "de icing",
             "icy path", "icy paths", "icy driveway", "icy steps", "ice on", "black ice",
             "car park gritting", "commercial gritting", "snow", "snow removal"),
            "Our gritting service covers car parks, business entrances, communal paths, driveways, steps, ramps and entrances across Preston. "
            "Ask about a one-off treatment or planned visits.",
            GRITTING_QUOTE, "Get a gritting quote",
        ),
        (
            ("gritting cost", "gritting price", "gritting prices", "price for gritting", "cost of gritting",
             "gritting cost per visit", "driveway gritting costs", "cost to grit", "price to grit"),
            gritting_faqs["How much does winter gritting in Preston cost?"],
            GRITTING_QUOTE, "Get a gritting quote",
        ),
        (
            ("blocked drain", "blocked drains", "outdoor drain", "outside drain", "external drain", "gully", "gullies", "downpipe",
             "drain blockage", "collapsed drain", "drain clearing"),
            "We clear suitable blocked outdoor drains, gullies and downpipes and assess damaged drain sections. If the blockage keeps coming back, tell us where it happens.",
            drainage_quote, "Get a drainage quote",
        ),
        (
            ("garden drainage", "waterlogged", "boggy garden", "pooling water", "puddles",
             "soakaway", "french drain", "channel drain", "surface water"),
            answers["Is a blocked drain the same as a waterlogged garden?"],
            "/drainage-repairs", "See garden and surface drainage",
        ),
        (
            ("resealing", "reseal", "sealant", "weatherstrips", "weatherstrip", "draughty window",
             "draughty windows", "draughty door", "draughty doors", "window seals", "window seal",
             "door seals", "door seal", "rain through the window", "water coming through my window",
             "misting between panes"),
            answers["Can you reseal a draughty window or external door?"],
            f"/?service={quote(RESEALING_SERVICE)}#quote-form", "Get a resealing quote",
        ),
        (
            ("gutter", "gutters", "guttering", "gutter clearing", "overflowing gutter"),
            "GreenFix does not offer gutter cleaning or gutter clearing. If you need an exterior repair we do carry out, send the job and your postcode.",
            "/#quote-form", "Request a quote",
        ),
        (
            ("storm damage", "blown down", "fence blew", "damaged gate", "slipped tile",
             "slipped tiles", "roof tiles", "loose roof tile"),
            "We assess storm-damaged fences, gates and roof tiles. Share the postcode and a description so we can check suitable access and arrange a quote.",
            "/storm-damage-repairs", "See storm damage repairs",
        ),
        (
            ("loose slabs", "loose paving", "sunken path", "uneven paving", "broken paving"),
            "We assess damaged paths and patios and can quote to repair or relay suitable uneven slabs.",
            "/paving-repairs", "See paving repairs",
        ),
        (
            ("winter property", "winter maintenance", "winter services", "winter check", "winter checks",
             "winter proof", "winterproof"),
            answers["Can GreenFix quote for several winter jobs?"],
            WINTER_PATH, "See all winter services",
        ),
    ]


def build_chatbot_kb():
    entries = []

    # Per-service: price + FAQs
    for service in SERVICES:
        name = service["h1"].split(" in ")[0]
        name_tokens = tokenize(name)
        entries.append({
            "k": sorted(set(name_tokens + ["price", "cost", "much", "charge"])),
            "a": (f"{name}: {service['price']} ({service['price_note']}). "
                  f"{service['tagline']}. See /{service['slug']} or contact {PHONE_DISPLAY} for details."),
        })
        for q, a in service["faqs"]:
            entries.append({
                "k": sorted(set(name_tokens + tokenize(q))),
                "a": a + f" (See /{service['slug']}.)",
            })

    # Sector pages
    for sector in SECTOR_PAGES:
        name = sector["h1"].split(" in ")[0]
        name_tokens = tokenize(name)
        for q, a in sector["faqs"]:
            entries.append({"k": sorted(set(name_tokens + tokenize(q))), "a": a})

    # Homepage general FAQs
    for q, a in HOMEPAGE_FAQS:
        entries.append({"k": sorted(set(tokenize(q))), "a": a})

    # Complaints
    complaints_answer = ("If something isn't right: 1) " + COMPLAINTS_STEPS[0][1] + " 2) " +
                          COMPLAINTS_STEPS[1][1] + " 3) " + COMPLAINTS_STEPS[2][1] +
                          " Full details: /about-greenfix#complaints")
    entries.append({
        "k": ["complain", "complaint", "complaints", "unhappy", "problem", "issue",
              "dispute", "wrong", "fault", "faulty", "refund"],
        "a": complaints_answer,
    })

    # Areas covered
    entries.append({
        "k": ["area", "areas", "cover", "coverage", "location", "locations", "where",
              "preston", "lancashire", "wigan", "manchester", "greater",
              "penwortham", "fulwood", "leyland", "cottam", "ingol", "lea",
              "ashton", "hutton", "longton", "walton", "ribble"],
        "a": f"We cover {AREA_SERVED_TEXT}. Share your postcode to confirm availability.",
    })

    # Insurance / credentials
    entries.append({
        "k": ["insured", "insurance", "liability", "waste", "carrier", "licence",
              "license", "registered", "credentials", "qualified", "trained",
              "experienced", "experience", "skilled"],
        "a": f"Yes — we hold {INSURANCE} and are a {WASTE_CARRIER}. We're a {TRAINED.lower()}.",
    })

    # Contact
    entries.append({
        "k": ["contact", "phone", "number", "email", "call", "whatsapp", "reach", "quote"],
        "a": f"Call {PHONE_DISPLAY}, email {EMAIL}, or use the quote form on this page — we respond within 24 hours.",
    })

    # Booking a site visit
    entries.append({
        "k": ["book", "booking", "visit", "appointment", "schedule", "arrange", "come",
              "see", "date", "meeting", "slot", "when", "available"],
        "a": ('Yes — fill in the quote form on this page and add your preferred date and time of day. '
              'It\'s not a guaranteed slot until we confirm by phone, but we\'ll get back to you within 24 hours. '
              '<a href="/#quote-form" style="color:inherit;text-decoration:underline;font-weight:700;">Jump to the booking form &rarr;</a>'),
    })

    # What do you do (general)
    grounds = next(c for c in CLUSTERS if c["key"] == "grounds")
    repairs = next(c for c in CLUSTERS if c["key"] == "repairs")
    grounds_names = ", ".join(SERVICE_BY_SLUG[s]["h1"].split(" in ")[0] for s in grounds["slugs"])
    repairs_names = ", ".join(SERVICE_BY_SLUG[s]["h1"].split(" in ")[0] for s in repairs["slugs"])
    entries.append({
        "k": ["what", "do", "services", "offer", "work", "gardening", "construction", "repairs"],
        "a": f"We cover Grounds & Garden Care ({grounds_names}) and Repairs & Maintenance ({repairs_names}). Ask about a specific service or its price.",
    })

    return entries


BOT_NAME = "Basil"

FLOWER_POT_SVG = """<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">
  <path class="gf-stem" d="M32 36 L32 20" stroke="#2d7a52" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  <path class="gf-stem" d="M32 32 L20 22" stroke="#2d7a52" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  <path class="gf-stem" d="M32 32 L44 22" stroke="#2d7a52" stroke-width="2.5" stroke-linecap="round" fill="none"/>
  <ellipse cx="26" cy="29" rx="4.5" ry="2.2" fill="#2d7a52" transform="rotate(-35 26 29)"/>
  <ellipse cx="38" cy="29" rx="4.5" ry="2.2" fill="#2d7a52" transform="rotate(35 38 29)"/>
  <g class="gf-bloom" transform="translate(20,22)">
    <circle r="1" fill="none"/>
    <g>
      <ellipse rx="3.6" ry="2.3" fill="#f2a9d0" transform="rotate(0)"/>
      <ellipse rx="3.6" ry="2.3" fill="#f2a9d0" transform="rotate(72)"/>
      <ellipse rx="3.6" ry="2.3" fill="#f2a9d0" transform="rotate(144)"/>
      <ellipse rx="3.6" ry="2.3" fill="#f2a9d0" transform="rotate(216)"/>
      <ellipse rx="3.6" ry="2.3" fill="#f2a9d0" transform="rotate(288)"/>
      <circle r="2.2" fill="#ffd54f"/>
    </g>
  </g>
  <g class="gf-bloom" transform="translate(32,15)">
    <g>
      <ellipse rx="4.2" ry="2.7" fill="#ff8f6b" transform="rotate(0)"/>
      <ellipse rx="4.2" ry="2.7" fill="#ff8f6b" transform="rotate(72)"/>
      <ellipse rx="4.2" ry="2.7" fill="#ff8f6b" transform="rotate(144)"/>
      <ellipse rx="4.2" ry="2.7" fill="#ff8f6b" transform="rotate(216)"/>
      <ellipse rx="4.2" ry="2.7" fill="#ff8f6b" transform="rotate(288)"/>
      <circle r="2.6" fill="#ffd54f"/>
    </g>
  </g>
  <g class="gf-bloom" transform="translate(44,22)">
    <g>
      <ellipse rx="3.6" ry="2.3" fill="#b39ddb" transform="rotate(0)"/>
      <ellipse rx="3.6" ry="2.3" fill="#b39ddb" transform="rotate(72)"/>
      <ellipse rx="3.6" ry="2.3" fill="#b39ddb" transform="rotate(144)"/>
      <ellipse rx="3.6" ry="2.3" fill="#b39ddb" transform="rotate(216)"/>
      <ellipse rx="3.6" ry="2.3" fill="#b39ddb" transform="rotate(288)"/>
      <circle r="2.2" fill="#ffd54f"/>
    </g>
  </g>
  <rect x="17" y="33" width="30" height="6" rx="2.5" fill="#a85c30"/>
  <path d="M19 38 L45 38 L41 57 L23 57 Z" fill="#c2703d" stroke="#8a4a26" stroke-width="1"/>
  <path d="M24 44 L40 44" stroke="#a85c30" stroke-width="1.5" opacity="0.6"/>
</svg>"""


CHATBOT_JS_TEMPLATE = """// GreenFix FAQ chatbot — rule-based keyword matching only.
// Knowledge base generated by scripts/build_site.py from the same data
// used to build the site pages, so it can't drift from published prices/FAQs.
(function () {
  var KB = __KB_JSON__;
  var STOPWORDS = new Set(__STOPWORDS_JSON__);
  var WINTER_TOPICS = __WINTER_TOPICS_JSON__;
  var PHONE = __PHONE_JSON__;
  var BOT_NAME = __BOT_NAME_JSON__;
  var POT_SVG = __POT_SVG_JSON__;
  var GREETING = "Hello, I'm " + BOT_NAME + " \\uD83C\\uDF3B \\u2014 think of me as GreenFix's resident green thumb. Ask me about our services, prices, the areas we cover, or how to make a complaint.";
  var TEASER_TEXT = "Hi, I'm " + BOT_NAME + "! Need a price or have a question? Just ask.";

  function tokenize(text) {
    var words = text.toLowerCase().match(/[a-z0-9']+/g) || [];
    return words.filter(function (w) { return !STOPWORDS.has(w) && w.length > 1; });
  }

  function bestWinterMatch(input) {
    var normalized = " " + input.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim() + " ";
    var match = null;
    var longest = 0;
    WINTER_TOPICS.forEach(function (entry) {
      entry.phrases.forEach(function (phrase) {
        if (phrase.length > longest && normalized.indexOf(" " + phrase + " ") !== -1) {
          longest = phrase.length;
          match = entry;
        }
      });
    });
    return match;
  }

  function bestMatch(input) {
    var winterMatch = bestWinterMatch(input);
    if (winterMatch) return winterMatch;
    var tokens = tokenize(input);
    if (!tokens.length) return null;
    var best = null, bestScore = 0;
    for (var i = 0; i < KB.length; i++) {
      var entry = KB[i];
      var score = 0;
      for (var j = 0; j < tokens.length; j++) {
        if (entry.k.indexOf(tokens[j]) !== -1) score++;
      }
      // >= (not >) so that on a tie, the later entry wins. General-intent
      // entries (contact, booking, insurance, areas) are appended after the
      // per-service/per-post FAQ entries specifically so they win ties
      // against FAQs that coincidentally share a word (e.g. "visit").
      if (score >= bestScore && score > 0) { bestScore = score; best = entry; }
    }
    return bestScore >= 1 ? best : null;
  }

  var QUICK_REPLIES = [
    "Winter gritting",
    "Blocked outdoor drain",
    "Window and door resealing",
    "Book a site visit",
    "What services do you offer?",
    "How much does it cost?",
    "What areas do you cover?",
    "Are you insured?",
    "What's your complaints procedure?",
  ];

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }

  function init() {
    var toggle = el("button", "gf-chat-toggle");
    toggle.type = "button";
    toggle.setAttribute("aria-expanded", "false");
    toggle.setAttribute("aria-controls", "gf-chat-panel");
    toggle.setAttribute("aria-label", "Chat with " + BOT_NAME + ", the GreenFix property care assistant");
    var toggleIcon = el("span", "gf-pot-icon", POT_SVG);
    toggle.appendChild(toggleIcon);
    toggle.appendChild(el("span", "gf-chat-toggle-label", "Chat"));

    var teaser = el("div", "gf-chat-teaser");
    var teaserBubble = el("button", "gf-chat-teaser-bubble", TEASER_TEXT);
    teaserBubble.type = "button";
    var teaserClose = el("button", "gf-chat-teaser-close", "\\u00D7");
    teaserClose.type = "button";
    teaserClose.setAttribute("aria-label", "Dismiss");
    teaser.appendChild(teaserBubble);
    teaser.appendChild(teaserClose);

    var panel = el("div", "gf-chat-panel");
    panel.id = "gf-chat-panel";
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-label", BOT_NAME + ", the GreenFix property care assistant");
    panel.hidden = true;

    var header = el("div", "gf-chat-header");
    var headerIcon = el("span", "gf-pot-icon gf-pot-icon-sm", POT_SVG);
    var headerTitle = el("div", "gf-chat-header-title");
    headerTitle.appendChild(el("strong", null, BOT_NAME));
    headerTitle.appendChild(el("span", "gf-chat-header-sub", "GreenFix Property Care Assistant"));
    header.appendChild(headerIcon);
    header.appendChild(headerTitle);
    var closeBtn = el("button", "gf-chat-close", "\\u00D7");
    closeBtn.type = "button";
    closeBtn.setAttribute("aria-label", "Close chat");
    header.appendChild(closeBtn);
    panel.appendChild(header);

    var log = el("div", "gf-chat-log");
    panel.appendChild(log);

    var quick = el("div", "gf-chat-quick");
    panel.appendChild(quick);

    var form = el("form", "gf-chat-form");
    var input = el("input", "gf-chat-input");
    input.type = "text";
    input.placeholder = "Ask " + BOT_NAME + " a question...";
    input.setAttribute("aria-label", "Type your question");
    var send = el("button", "gf-chat-send", "Send");
    send.type = "submit";
    form.appendChild(input);
    form.appendChild(send);
    panel.appendChild(form);

    document.body.appendChild(toggle);
    document.body.appendChild(teaser);
    document.body.appendChild(panel);

    function addMessage(text, who) {
      var row = el("div", "gf-chat-row gf-chat-row-" + who);
      if (who === "bot") {
        row.appendChild(el("span", "gf-pot-icon gf-pot-icon-xs", POT_SVG));
      }
      var message = el("div", "gf-chat-msg gf-chat-" + who);
      if (who === "bot") message.innerHTML = text;
      else message.textContent = text;
      row.appendChild(message);
      log.appendChild(row);
      log.scrollTop = log.scrollHeight;
    }

    function renderQuickReplies() {
      quick.innerHTML = "";
      QUICK_REPLIES.forEach(function (q) {
        var b = el("button", "gf-chat-chip", q);
        b.type = "button";
        b.addEventListener("click", function () { handleQuestion(q); });
        quick.appendChild(b);
      });
    }

    function handleQuestion(text) {
      addMessage(text, "user");
      var match = bestMatch(text);
      if (match) {
        addMessage(match.a, "bot");
      } else {
        addMessage("I'm not quite sure about that one \\u2014 give the team a call on " + PHONE + ", or use the quote form, and they'll help directly.", "bot");
      }
    }

    function openPanel() {
      panel.hidden = false;
      toggle.setAttribute("aria-expanded", "true");
      teaser.hidden = true;
      input.focus();
      if (!log.childNodes.length) {
        addMessage(GREETING, "bot");
        renderQuickReplies();
      }
    }

    toggle.addEventListener("click", function () {
      if (panel.hidden) {
        openPanel();
      } else {
        panel.hidden = true;
        toggle.setAttribute("aria-expanded", "false");
      }
    });

    closeBtn.addEventListener("click", function () {
      panel.hidden = true;
      toggle.setAttribute("aria-expanded", "false");
      toggle.focus();
    });

    teaserBubble.addEventListener("click", openPanel);
    teaserClose.addEventListener("click", function (e) {
      e.stopPropagation();
      teaser.hidden = true;
      try { sessionStorage.setItem("gfChatTeaserSeen", "1"); } catch (err) {}
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var val = input.value.trim();
      if (!val) return;
      input.value = "";
      handleQuestion(val);
    });

    // Basil starts the conversation: a proactive teaser bubble appears
    // shortly after page load (once per browser session), rather than
    // waiting for the visitor to click first.
    var alreadySeen = false;
    try { alreadySeen = sessionStorage.getItem("gfChatTeaserSeen") === "1"; } catch (err) {}
    if (!alreadySeen) {
      teaser.hidden = true;
      setTimeout(function () {
        if (panel.hidden) {
          teaser.hidden = false;
          try { sessionStorage.setItem("gfChatTeaserSeen", "1"); } catch (err) {}
        }
      }, 1800);
    } else {
      teaser.hidden = true;
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
"""


def build_chatbot_assets():
    kb = build_chatbot_kb()
    winter_topics = [
        {"phrases": phrases, "a": f'{esc(answer)} <a href="{url}">{esc(label)}</a>.'}
        for phrases, answer, url, label in winter_chat_topics()
    ]
    js = (CHATBOT_JS_TEMPLATE
          .replace("__WINTER_TOPICS_JSON__", json.dumps(winter_topics, separators=(",", ":")))
          .replace("__KB_JSON__", json.dumps(kb, separators=(",", ":")))
          .replace("__STOPWORDS_JSON__", json.dumps(sorted(STOPWORDS)))
          .replace("__PHONE_JSON__", json.dumps(PHONE_DISPLAY))
          .replace("__BOT_NAME_JSON__", json.dumps(BOT_NAME))
          .replace("__POT_SVG_JSON__", json.dumps(FLOWER_POT_SVG)))
    path = os.path.join(ROOT, "assets", "chatbot.js")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(js)
    print(f"wrote assets/chatbot.js ({len(kb)} knowledge-base entries, {len(js)} bytes)")


def build_llms_txt():
    """Plaintext fact sheet. Prices here are the same guide prices as the pages."""
    town_lines = "\n".join(
        f"- {t['name']}: {DOMAIN}/{t['slug']}" for t in TOWN_PAGES
    )
    text = f"""# GreenFix — Property Maintenance & Exterior Care

> GreenFix Exterior Care (Greenfix Exterior Care Ltd, Companies House {COMPANY_NUMBER}) is a property maintenance and exterior repair contractor based in Preston, Lancashire. It provides painting and decorating, landlord property refreshes, grounds and garden care and exterior repairs for homeowners, landlords and businesses. New for {FOUNDED}. {INSURANCE}; Environment Agency registered waste carrier.

## Services and guide prices
- Commercial and domestic salt spreading and winter gritting: car parks, business entrances, communal paths, driveways, steps, ramps and entrances. One-off or planned visits by agreement. {DOMAIN}/salt-spreading
- Winter property maintenance in Preston: gritting, blocked drains, waterlogged garden and surface drainage, exterior window and door resealing, paving and storm repairs. {DOMAIN}{WINTER_PATH}
- Storm damage repairs: fencing, gates, roof tiles and suitable exterior repairs, subject to assessment, safe access and weather. Quotation required; contact us for availability. {DOMAIN}/storm-damage-repairs
- Painting and decorating: interior and exterior work, quotation required. {DOMAIN}/services/painting-decorating
- Landlord and letting agent property maintenance: rental refreshes and planned maintenance, quotation required. {DOMAIN}/services/landlord-property-maintenance
- PAT testing: planned service, coming soon. Bookings are not open; launch requires confirmed training, equipment and insurance. Portal reports and appliance registers are future work, not currently available. {DOMAIN}/services/pat-testing
Guide "from" prices, confirmed after a free assessment.
- Grounds & garden care: grounds maintenance (from £40), garden maintenance (from £40), lawn mowing and grass cutting (from £20 per cut; grass cutting is the same service), hedge trimming (from £40), garden tidy-ups and garden clearance (from £80; clearance is the same service as a tidy-up), window cleaning (free quote; external from £1.10 per pane).
- Weed control: weeds removed from beds, borders, paths and gravel. Free quote. Weeding is also part of garden maintenance (from £40 a visit) and the Gold monthly plan (£79 a month). {DOMAIN}/weed-control
- Exterior repairs: brick repointing (from £30/m²), brick repairs (from £50), garden wall repairs (from £50), fence repairs (from £85), fence panel replacement (from £85), gate repairs (from £65), patio repairs (from £95), paving repairs (from £65), slab relaying (from £95), roof tile repairs (from £250), drain and drainage repairs (from £95), window repairs (from £65), door repairs (from £65).
- Monthly garden maintenance plans, fortnightly visits, paid monthly by Direct Debit via GoCardless: Lawn Package £39/month, Silver Package £59/month (adds hedge trimming, up to 3 hedges), Gold Package £79/month (adds weeding of beds and borders). Details and sign-up: {DOMAIN}/garden-maintenance-subscription
- Free quote after a look, no published price: porch repairs, porch roof repairs, chimney repairs, stone repairs, lintel replacement, weed control, and lime mortar repointing (Lancashire).
- Lime repointing is offered across Lancashire and is quoted after a free assessment. It does not use the £30/m² brick repointing guide price. {DOMAIN}/lime-repointing
- Quotation only: exterior structural repairs, general repairs and maintenance, residential property maintenance, planned preventative maintenance, drone property inspections.

## Winter service catalogue
- Commercial and domestic gritting and salt spreading: {DOMAIN}/salt-spreading
- Blocked outside drains, gullies and downpipes: {DOMAIN}/drain-repairs
- Garden drainage, pooling and waterlogged lawns, channel drains, French drains and soakaways: {DOMAIN}/drainage-repairs
- General exterior repairs and maintenance: {DOMAIN}/repairs-and-maintenance
- Exterior window, door and porch resealing: {DOMAIN}/window-door-resealing-preston
- Storm damage to fencing, gates and roof tiles: {DOMAIN}/storm-damage-repairs
- Loose or sunken paths and paving: {DOMAIN}/paving-repairs
- Leaf and garden debris clearance: {DOMAIN}/garden-tidy-ups
- Frost-damaged brickwork and pointing: {DOMAIN}/brick-repointing
- Planned winter home checks: {DOMAIN}/planned-preventative-maintenance
- For a quote, share the site or home postcode, the areas to treat or repair and how to access them. For gritting, include whether it is one visit or planned cover.

## Who we work with
Homeowners, landlords, property managers, supermarkets, retail parks, business parks, nursing homes, council premises, warehouses, factories, schools, clinics, hospitality, churches and other privately managed premises.

## Service area
{AREA_SERVED_TEXT}.

## Contact
- Registered office (no customer visits): {DISPLAY_ADDRESS}
- Phone: 03330 411938
- Email: {EMAIL}
- Hours: Monday–Friday 9:00–17:00; Saturday 9:00–15:30 (closed 12:00–13:00); Sunday closed
- Google Maps: {GOOGLE_MAPS_SHARE_URL}

## Key pages
- Home: {DOMAIN}/
- Pricing guide: {DOMAIN}/pricing-guide
- Knowledge base (all facts in one place): {DOMAIN}/knowledge-base
- Garden maintenance: {DOMAIN}/garden-maintenance
- Lawn mowing and grass cutting: {DOMAIN}/lawn-mowing
- Hedge trimming: {DOMAIN}/hedge-trimming
- Weed control: {DOMAIN}/weed-control
- Garden tidy-ups and garden clearance: {DOMAIN}/garden-tidy-ups
- Monthly garden maintenance plans (Lawn £39, Silver £59, Gold £79 per month, fortnightly visits): {DOMAIN}/garden-maintenance-subscription
- Grounds maintenance: {DOMAIN}/grounds-maintenance
- Gate repairs: {DOMAIN}/gate-repairs
- Fence repairs: {DOMAIN}/fence-repairs
- Brick repointing: {DOMAIN}/brick-repointing
- Lime repointing (Lancashire): {DOMAIN}/lime-repointing
- Chimney repairs: {DOMAIN}/chimney-repairs
- Stone repairs: {DOMAIN}/stone-repairs
- Lintel replacement: {DOMAIN}/lintel-replacement
- Door repairs: {DOMAIN}/door-repairs
- Porch repairs: {DOMAIN}/porch-repairs
- Porch roof repairs: {DOMAIN}/porch-roof-repairs
{town_lines}
- Commercial property maintenance: {DOMAIN}/commercial-maintenance
- About & complaints procedure: {DOMAIN}/about-greenfix
- Blog (question-led advice): {DOMAIN}/blog

## Naming
Preferred name: "GreenFix Exterior Care". Previously referred to as "GreenFix Property Care". Not affiliated with other businesses called Greenfix.

## FAQ
Q: Is GreenFix a gardening company or a builder?
A: Both: regular grounds and garden care, plus one-off exterior repairs.

Q: Is GreenFix insured?
A: Yes: fully insured, and it is an Environment Agency registered waste carrier.

Q: How do I get a quote?
A: Call 03330 411938 or email {EMAIL}. Replies within 24 hours.

Q: Where does GreenFix work?
A: {AREA_SERVED_TEXT}.

Q: How much does garden clearance cost?
A: Garden clearance is the same service as a garden tidy-up, from £80 per visit as a guide price, confirmed after a free assessment.

Q: How much does lime repointing cost?
A: Lime repointing is a free quote after the wall has been seen. Standard brick repointing, where a cement mix is suitable, is from £30 per m² as a guide price.
"""
    path = os.path.join(ROOT, "llms.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"wrote llms.txt ({len(text)} bytes)")


def main():
    print(f"Loaded {len(SERVICES)} services across {len(CLUSTERS)} clusters.")
    for c in CLUSTERS:
        print(f"  {c['label']}: {len(c['slugs'])} services")
        missing = [s for s in c["slugs"] if s not in SERVICE_BY_SLUG]
        if missing:
            print(f"    !! MISSING FROM SERVICES: {missing}")
    build_chatbot_assets()
    build_service_pages()
    build_homepage()
    write_page(f"{WINTER_PATH.lstrip('/')}.html", render_winter_page())
    build_about()
    build_gallery()
    build_pricing_guide()
    build_knowledge_base()
    build_sector_pages()
    build_town_pages()
    build_blog()
    build_redirects()
    build_github_pages_redirects()
    build_sitemap()
    build_llms_txt()
    print("Done.")


if __name__ == "__main__":
    main()
