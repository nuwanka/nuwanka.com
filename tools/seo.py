#!/usr/bin/env python3
"""Writes the search and sharing tags into every page's <head>, plus sitemap.xml and robots.txt.
Run from the repo root after any page rebuild: python3 tools/seo.py"""
import json, re, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://www.nuwanka.com"
DATE = "2027-01-01"
OG = BASE + "/img/og.jpg"
LINKEDIN = "https://www.linkedin.com/in/nuwanka"

PERSON = {"@type": "Person", "@id": BASE + "/#person", "name": "Nuwanka Kottegoda",
          "url": BASE + "/", "image": OG, "jobTitle": "Founder, Kottech Inc.",
          "worksFor": {"@id": BASE + "/#kottech"},
          "address": {"@type": "PostalAddress", "addressLocality": "Muscat", "addressCountry": "OM"},
          "sameAs": [LINKEDIN],
          "knowsAbout": ["Investor introductions", "Business development", "Commodity trading",
                         "Artificial intelligence", "Robotics", "Real estate", "Doing business in Oman and the GCC"]}
KOTTECH = {"@type": "Organization", "@id": BASE + "/#kottech", "name": "Kottech Inc.",
           "alternateName": "Kottech", "url": BASE + "/kottech.html",
           "logo": BASE + "/img/icon-512.png", "founder": {"@id": BASE + "/#person"},
           "slogan": "Passion · Logic · Temperance"}
WEBSITE = {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": "Nuwanka Kottegoda",
           "publisher": {"@id": BASE + "/#person"}, "inLanguage": "en"}

def book(anchor, name, desc, offers):
    return {"@type": "Book", "@id": f"{BASE}/writing.html#{anchor}", "name": name,
            "url": f"{BASE}/writing.html#{anchor}", "author": {"@id": BASE + "/#person"},
            "publisher": {"@id": BASE + "/#kottech"}, "bookFormat": "https://schema.org/EBook",
            "inLanguage": "en", "description": desc,
            "offers": [{"@type": "Offer", "name": n, "price": p, "priceCurrency": "USD",
                        "url": f"{BASE}/writing.html#{anchor}"} for n, p in offers]}

BOOKS = [
    book("playbook", "The Commodity Scam Playbook",
         "A guide to spotting commodity-deal scams, with a Deal Red-Flag Scorecard and templates to verify documents and protect your commission.",
         [("Playbook + Toolkit + Templates", "69.99"), ("The Playbook", "27.99")]),
    book("oman-gcc", "Doing Business in Oman and the GCC",
         "How to enter and win in the Oman and GCC market. Includes a free 30-minute call with the author.",
         [("The book", "75.00")]),
    book("three-ways", "The 3 Ways to Live",
         "Every person is governed by three structures, logic, passion and temperance. Learn to bring them into balance.",
         [("The book", "9.63")]),
]

PAGES = {
    "index.html": ("/", "Nuwanka Kottegoda · Connector, builder, founder of Kottech",
        "Nuwanka Kottegoda connects investors, founders, project holders and service companies, and builds ventures through Kottech Inc. Based in Muscat, Oman.",
        None, 1.0),
    "network.html": ("/network.html", "Investor and Founder Network · Nuwanka Kottegoda",
        "Global networks of investors, project holders, founders and service companies. Tell Nuwanka Kottegoda what you need and get the right introduction.",
        "Network", 0.9),
    "ventures.html": ("/ventures.html", "Ventures in AI, Robotics and Real Estate · Nuwanka Kottegoda",
        "Nuwanka Kottegoda's own projects across AI, technology, hardware, robotics, furniture and design, and real estate, built from Muscat, Oman.",
        "Ventures", 0.8),
    "commodities.html": ("/commodities.html", "Commodity Trading and Deal Reviews · Nuwanka Kottegoda",
        "Physical commodity trade across the Gulf and beyond: sourcing and supply, matching buyers and partners, and checking counterparties before money moves.",
        "Commodities", 0.8),
    "writing.html": ("/writing.html", "Books by Nuwanka Kottegoda · The Commodity Scam Playbook",
        "The Commodity Scam Playbook and Toolkit, Doing Business in Oman and the GCC, and The 3 Ways to Live. Books by Nuwanka Kottegoda. Order by invoice.",
        "Writing", 0.9),
    "kottech.html": ("/kottech.html", "Kottech Inc. · Founded by Nuwanka Kottegoda",
        "Kottech Inc. is the company founded by Nuwanka Kottegoda, built on three forces in balance: passion, logic and temperance.",
        "Kottech", 0.7),
    "contact.html": ("/contact.html", "Contact Nuwanka Kottegoda",
        "Write to Nuwanka Kottegoda about an introduction, an investment, a venture, a commodity deal or a book order. Your message goes straight to him.",
        "Contact", 0.7),
}

def graph(fname, path, title, desc, crumb):
    url = BASE + path
    page = {"@type": "ProfilePage" if fname == "index.html" else "WebPage", "@id": url + "#page", "url": url,
            "name": title, "description": desc, "isPartOf": {"@id": BASE + "/#website"},
            "about": {"@id": BASE + "/#person"}, "inLanguage": "en", "primaryImageOfPage": OG}
    items = [PERSON, KOTTECH, WEBSITE, page]
    if fname == "index.html":
        page["mainEntity"] = {"@id": BASE + "/#person"}
    if crumb:
        page["breadcrumb"] = {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}
    if fname == "writing.html":
        items += BOOKS
        page["mainEntity"] = [{"@id": b["@id"]} for b in BOOKS]
    if fname == "kottech.html":
        page["about"] = {"@id": BASE + "/#kottech"}
    if fname == "contact.html":
        page["@type"] = "ContactPage"
    return json.dumps({"@context": "https://schema.org", "@graph": items}, ensure_ascii=False, separators=(",", ":"))

def block(fname, path, title, desc, crumb):
    e = html.escape
    url = BASE + path
    return "\n".join([
        "<!-- seo -->",
        f"<title>{e(title)}</title>",
        f'<meta name="description" content="{e(desc)}">',
        f'<link rel="canonical" href="{url}">',
        '<meta name="robots" content="index,follow,max-image-preview:large">',
        '<meta name="author" content="Nuwanka Kottegoda">',
        '<link rel="icon" href="img/favicon.svg" type="image/svg+xml">',
        '<link rel="icon" href="img/icon-32.png" sizes="32x32" type="image/png">',
        '<link rel="apple-touch-icon" href="img/apple-touch-icon.png">',
        '<meta property="og:type" content="' + ("profile" if fname == "index.html" else "website") + '">',
        '<meta property="og:site_name" content="Nuwanka Kottegoda">',
        '<meta property="og:locale" content="en_US">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:image" content="{OG}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="Nuwanka Kottegoda, Muscat, Sultanate of Oman">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{e(title)}">',
        f'<meta name="twitter:description" content="{e(desc)}">',
        f'<meta name="twitter:image" content="{OG}">',
        f'<script type="application/ld+json">{graph(fname, path, title, desc, crumb)}</script>',
        "<!-- /seo -->"])

ALTS = {  # content photos that carry meaning (menu previews and backdrops stay decorative)
    "commodities.html": ["A container port on the Omani coast below the mountains",
                         "Muscat's coastline and harbour lit up at night",
                         "A writing desk with open notebooks under a brass lamp"],
    "ventures.html": ["A design studio with a robotic arm and architectural models",
                      "Muscat's coastline lit up at night",
                      "A workshop studio with a robotic arm",
                      "A container port with ships at the dock",
                      "A carved Omani wooden door with brass studs",
                      "Muscat bay at blue hour, with the mountains behind the city"],
}

for fname, (path, title, desc, crumb, _) in PAGES.items():
    p = ROOT / fname
    s = p.read_text()
    new = block(fname, path, title, desc, crumb)
    if "<!-- seo -->" in s:
        s = re.sub(r"<!-- seo -->.*?<!-- /seo -->", lambda m: new, s, flags=re.S)
    else:
        s = re.sub(r"<title>.*?</title>\n(?:<meta (?:name=\"description\"|property=\"og:[a-z]+\")[^>]*>\n)*", lambda m: new + "\n", s, count=1, flags=re.S)
    # a space between the stacked heading lines, so the words don't run together in search snippets
    s = s.replace('</span></span><span class="line">', '</span></span> <span class="line">')
    # anchors for each book, so search results and the book data can point at them
    if fname == "writing.html":
        for aid, marker in [("playbook", '<article class="bk duo"'), ("oman-gcc", '<article class="bk" data-reveal="2"'), ("three-ways", '<article class="bk" data-reveal="3"')]:
            if f'id="{aid}"' not in s:
                s = s.replace(marker, marker.replace("<article ", f'<article id="{aid}" '), 1)
    # alt text for content photos
    if fname in ALTS:
        if fname == "commodities.html":
            pat = r'(<div class="ph"><img [^>]*?)alt=""'
        else:
            pat = r'(<div class="face front">.{0,80}?<img [^>]*?)alt=""'
        alts = iter(ALTS[fname])
        s = re.sub(pat, lambda m: m.group(1) + f'alt="{html.escape(next(alts, ""))}"', s, flags=re.S)
    p.write_text(s)

(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{BASE}{v[0]}</loc><lastmod>{DATE}</lastmod><priority>{v[4]}</priority></url>\n" for v in PAGES.values()) +
    "</urlset>\n")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print("ok")
