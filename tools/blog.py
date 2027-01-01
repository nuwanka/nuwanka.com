#!/usr/bin/env python3
"""Builds the Insights section from content/insights/*.md.

Writes insights/index.html, one page per article, feed.xml and llms.txt, adds the
articles to sitemap.xml, and adds Insights to the menu and footer of every page.
Run from anywhere after tools/seo.py:  python3 tools/blog.py

Article file format: "key: value" lines, a line with ---, then the body in a small
Markdown subset (## and ### headings, paragraphs, - and 1. lists, **bold**,
[text](url)), plus :::faq (question line, answer line, ...) and
:::sources (Title | url per line) blocks.

Only articles listed in PUBLISHED are built. An article's date is the day it was
added to PUBLISHED.
"""
import html, json, math, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "insights"
OUT = ROOT / "insights"
BASE = "https://www.nuwanka.com"
OG = BASE + "/img/og.jpg"

# slug -> date published (YYYY-MM-DD). Newest first on the index page.
PUBLISHED = {
    "commodity-deal-red-flags": "2027-01-01",
    "ncnda-imfpa-explained": "2027-01-01",
    "oman-company-setup-foreign-investor": "2027-01-01",
    "raising-capital-gcc-investors": "2027-01-01",
}

CTAS = {
    "playbook": ("The Commodity Scam Playbook",
                 "The filter I use on every offer: the playbook, a Deal Red-Flag Scorecard that gives a Green, Amber or Red verdict in two minutes, and templates to verify documents and protect your commission.",
                 "../writing.html#playbook", "See the playbook"),
    "oman": ("Doing Business in Oman and the GCC",
             "My guide to entering and winning in the Oman and GCC market. Every copy includes a free 30-minute call with me.",
             "../writing.html#oman-gcc", "See the book"),
    "network": ("Looking for the right introduction?",
                "Tell me what you are building or where you want to invest, and if there is a real fit in my network, I will make the introduction.",
                "../contact.html", "Start a conversation"),
}

e = html.escape
GO = '<svg viewBox="0 0 18 10" aria-hidden="true"><path d="M0 5h16M12 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'
ARROW = '<svg class="arr" viewBox="0 0 18 10" aria-hidden="true"><path d="M0 5h16M12 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'


# ---------- content ----------
def parse(path):
    head, body = path.read_text().split("\n---\n", 1)
    meta = {}
    for line in head.strip().splitlines():
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    meta["related"] = [s.strip() for s in meta.get("related", "").split(",") if s.strip()]
    meta["body"] = body
    return meta


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def inline(t):
    t = e(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[(.+?)\]\((.+?)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', t)
    return t


def render(body):
    """Returns (html, toc, faq, sources, words)."""
    out, toc, faq, sources = [], [], [], []
    lines = body.strip().split("\n")
    i, words = 0, 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln:
            i += 1; continue
        if ln.startswith(":::"):
            kind = ln[3:].strip()
            block = []
            i += 1
            while not lines[i].startswith(":::"):
                if lines[i].strip():
                    block.append(lines[i].strip())
                i += 1
            i += 1
            if kind == "faq":
                faq = list(zip(block[0::2], block[1::2]))
            elif kind == "sources":
                sources = [tuple(x.strip() for x in b.split("|", 1)) for b in block]
            continue
        words += len(re.findall(r"\w+", ln))
        if ln.startswith("### "):
            out.append(f"<h3>{inline(ln[4:])}</h3>")
        elif ln.startswith("## "):
            t = ln[3:]
            sid = slugify(t)
            toc.append((sid, t))
            out.append(f'<h2 id="{sid}">{inline(t)}</h2>')
        elif re.match(r"^(- |\d+\. )", ln):
            ordered = not ln.startswith("- ")
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                words += len(re.findall(r"\w+", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        else:
            out.append(f"<p>{inline(ln)}</p>")
        i += 1
    for q, a in faq:
        words += len(re.findall(r"\w+", q + " " + a))
    return "\n".join(out), toc, faq, sources, words


# ---------- page shell, taken from a live page so the design stays identical ----------
TEMPLATE = (ROOT / "commodities.html").read_text()


def nav_html(s, prefix, current=None):
    """Adds Insights to the menu (before Contact) and to the footer's More column."""
    if ">Insights</a></li>" not in s:
        cur = ' aria-current="page"' if current == "insights" else ""
        s = re.sub(r'<li><a href="' + re.escape(prefix) + r'contact\.html"( aria-current="page")?><small>07</small>Contact</a></li>',
                   lambda m: f'<li><a href="{prefix}insights/index.html"{cur}><small>07</small>Insights</a></li>'
                             f'<li><a href="{prefix}contact.html"{m.group(1) or ""}><small>08</small>Contact</a></li>', s)
        s = s.replace(f'<img src="{prefix}img/door.jpg" alt="" loading="lazy"></div>',
                      f'<img src="{prefix}img/door.jpg" alt="" loading="lazy"><img src="{prefix}img/desk.jpg" alt="" loading="lazy"></div>', 1)
        # Contact stays last, so the peek order follows: ...Kottech, Insights (desk), Contact (door)
        s = s.replace(f'<img src="{prefix}img/monoliths.jpg" alt="" loading="lazy"><img src="{prefix}img/door.jpg" alt="" loading="lazy"><img src="{prefix}img/desk.jpg" alt="" loading="lazy">',
                      f'<img src="{prefix}img/monoliths.jpg" alt="" loading="lazy"><img src="{prefix}img/desk.jpg" alt="" loading="lazy"><img src="{prefix}img/door.jpg" alt="" loading="lazy">')
    if f'<a href="{prefix}insights/index.html">Insights</a><a href="{prefix}contact.html">Contact</a>' not in s:
        s = s.replace(f'<a href="{prefix}kottech.html">Kottech</a><a href="{prefix}contact.html">Contact</a></div>',
                      f'<a href="{prefix}kottech.html">Kottech</a><a href="{prefix}insights/index.html">Insights</a><a href="{prefix}contact.html">Contact</a></div>')
    return s


def shell():
    t = TEMPLATE
    head_tail = t[t.index("<!-- /seo -->") + len("<!-- /seo -->"):t.index("</head>")]
    body_open = t[t.index("<body>"):t.index("<main>")]
    body_close = t[t.index("</main>") + len("</main>"):]
    def rel(x):
        x = re.sub(r'(href|src)="(?!https?:|#|mailto:|\.\./)([^"]+)"', r'\1="../\2"', x)
        return x
    body_open = rel(body_open).replace(' aria-current="page"', "")
    body_close = rel(body_close)
    head_tail = rel(head_tail)
    body_open = nav_html(body_open, "../")
    body_close = nav_html(body_close, "../")
    return head_tail, body_open, body_close


def head(title, desc, url, og_type, ld, extra=""):
    return "\n".join([
        "<!doctype html>", '<html lang="en">', "<head>", '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
        "<!-- seo -->",
        f"<title>{e(title)}</title>",
        f'<meta name="description" content="{e(desc)}">',
        f'<link rel="canonical" href="{url}">',
        '<meta name="robots" content="index,follow,max-image-preview:large">',
        '<meta name="author" content="Nuwanka Kottegoda">',
        '<link rel="icon" href="../img/favicon.svg" type="image/svg+xml">',
        '<link rel="icon" href="../img/icon-32.png" sizes="32x32" type="image/png">',
        '<link rel="apple-touch-icon" href="../img/apple-touch-icon.png">',
        f'<link rel="alternate" type="application/rss+xml" title="Insights by Nuwanka Kottegoda" href="{BASE}/feed.xml">',
        f'<meta property="og:type" content="{og_type}">',
        '<meta property="og:site_name" content="Nuwanka Kottegoda">',
        '<meta property="og:locale" content="en_US">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:image" content="{OG}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{e(title)}">',
        f'<meta name="twitter:description" content="{e(desc)}">',
        f'<meta name="twitter:image" content="{OG}">',
        extra,
        f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}</script>',
        "<!-- /seo -->"])


def fmt_date(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {['January','February','March','April','May','June','July','August','September','October','November','December'][int(m)-1]} {y}"


PERSON_REF = {"@id": BASE + "/#person"}
PERSON = {"@type": "Person", "@id": BASE + "/#person", "name": "Nuwanka Kottegoda", "url": BASE + "/",
          "sameAs": ["https://www.linkedin.com/in/nuwanka"]}
BLOG_ID = BASE + "/insights#blog"


def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def build():
    head_tail, body_open, body_close = shell()
    arts = {}
    for slug in PUBLISHED:
        a = parse(SRC / f"{slug}.md")
        a["date"] = PUBLISHED[slug]
        a["html"], a["toc"], a["faq"], a["sources"], w = render(a["body"])
        a["mins"] = max(3, math.ceil(w / 220))
        a["url"] = f"{BASE}/insights/{slug}.html"
        arts[slug] = a
    order = sorted(arts.values(), key=lambda a: a["date"], reverse=True)
    OUT.mkdir(exist_ok=True)

    # ----- article pages -----
    for a in order:
        ld_graph = [PERSON, {
            "@type": "BlogPosting", "@id": a["url"] + "#article", "mainEntityOfPage": a["url"],
            "headline": a["title"], "description": a["description"], "image": BASE + "/img/" + a["image"],
            "datePublished": a["date"], "dateModified": a["date"], "inLanguage": "en",
            "author": PERSON_REF, "publisher": PERSON_REF, "isPartOf": {"@id": BLOG_ID},
            "articleSection": a["category"], "keywords": a["keywords"],
            "wordCount": None}, crumbs([("Home", BASE + "/"), ("Insights", BASE + "/insights"), (a["title"], a["url"])])]
        del ld_graph[1]["wordCount"]
        if a["faq"]:
            ld_graph.append({"@type": "FAQPage", "@id": a["url"] + "#faq", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a["faq"]]})
        ld = {"@context": "https://schema.org", "@graph": ld_graph}
        extra = "\n".join([
            f'<meta property="article:published_time" content="{a["date"]}">',
            '<meta property="article:author" content="https://www.linkedin.com/in/nuwanka">',
            f'<meta property="article:section" content="{e(a["category"])}">'])
        h = head(a["seo_title"] + " · Nuwanka Kottegoda", a["description"], a["url"], "article", ld, extra)

        toc = "".join(f'<li><a href="#{sid}">{e(t)}</a></li>' for sid, t in a["toc"])
        faq = ""
        if a["faq"]:
            items = "".join(f'<details><summary>{e(q)}</summary><p>{e(ans)}</p></details>' for q, ans in a["faq"])
            faq = f'<section class="faq" id="questions"><h2>Questions people ask</h2>{items}</section>'
        src = ""
        if a["sources"]:
            li = "".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in a["sources"])
            src = f'<section class="srcs"><h2>Sources</h2><ol>{li}</ol></section>'
        ct, cd, cu, cb = CTAS[a["cta"]]
        cta = f'<aside class="art-cta"><span class="eyebrow">From Nuwanka</span><h3>{e(ct)}</h3><p>{e(cd)}</p><a class="btn solid" href="{cu}">{e(cb)} {ARROW}</a></aside>'
        rel = ""
        rs = [arts[s] for s in a["related"] if s in arts]
        if rs:
            cards = "".join(
                f'<a class="post-card" href="{r["slug"]}.html"><span class="k">{e(r["category"])} · {r["mins"]} min read</span><b>{e(r["title"])}</b><span class="d">{e(r["description"])}</span><span class="go">Read {ARROW}</span></a>'
                for r in rs)
            rel = f'<section class="sec tight on-dark" data-theme="dark"><div class="wrap"><div class="hrow"><h2 data-lines><span class="line"><span>Keep <em>reading</em></span></span></h2><a class="link-u" href="index.html" data-reveal style="justify-self:start">All insights</a></div><div class="post-grid">{cards}</div></div></section>'
        page = f"""{h}{head_tail}</head>
{body_open}<main>
<section class="phero short" data-theme="dark">
  <div class="bg" data-speed=".18" data-scale="1.06"><img src="../img/{a['image']}" alt="{e(a['image_alt'])}"></div>
  <div class="in-w"><div class="wrap">
    <div class="num" data-reveal><a href="index.html">Insights</a> · {e(a['category'])}</div>
    <h1 class="art-h1" data-reveal>{e(a['title'])}</h1>
    <div class="sub" data-reveal="2"><p>{e(a['dek'])}</p><span class="meta">By Nuwanka Kottegoda · <time datetime="{a['date']}">{fmt_date(a['date'])}</time> · {a['mins']} min read</span></div>
  </div></div>
</section>
<section class="sec tight art-sec" data-theme="light">
  <div class="wrap art-grid">
    <aside class="art-side" aria-label="On this page"><div class="stick"><span class="eyebrow">On this page</span><ol>{toc}{'<li><a href="#questions">Questions people ask</a></li>' if a['faq'] else ''}</ol><div class="byline"><svg viewBox="0 0 590 500" aria-hidden="true"><use href="#k-mark" width="590" height="500"/></svg><span><b>Nuwanka Kottegoda</b>Connector, builder, founder of Kottech. Muscat, Oman.</span></div></div></aside>
    <article class="prose">
{a['html']}
{cta}
{faq}
{src}
    </article>
  </div>
</section>
{rel}
</main>{body_close}"""
        (OUT / f"{a['slug']}.html").write_text(page)

    # ----- index page -----
    rows = "".join(
        f'<li><a href="/insights/{a["slug"]}.html"><span class="n">{a["category"]}</span><span class="t">{e(a["title"])}</span><span class="d">{e(a["description"])}<small>{fmt_date(a["date"])} · {a["mins"]} min read</small></span><span class="go">{GO}</span></a></li>'
        for a in order)
    url = BASE + "/insights"
    ld = {"@context": "https://schema.org", "@graph": [PERSON, {
        "@type": "Blog", "@id": BLOG_ID, "url": url, "name": "Insights by Nuwanka Kottegoda",
        "description": "Notes on commodity trade, raising capital and doing business in Oman and the Gulf.",
        "author": PERSON_REF, "publisher": PERSON_REF, "inLanguage": "en",
        "blogPost": [{"@type": "BlogPosting", "@id": a["url"] + "#article", "headline": a["title"], "url": a["url"], "datePublished": a["date"]} for a in order]},
        crumbs([("Home", BASE + "/"), ("Insights", url)])]}
    h = head("Insights on Commodities, Capital and Oman · Nuwanka Kottegoda",
             "Practical notes from Nuwanka Kottegoda on commodity trade and scam-proofing deals, raising capital from Gulf investors, and doing business in Oman and the GCC.",
             url, "website", ld)
    page = f"""{h}{head_tail}</head>
{body_open}<main>
<section class="phero short" data-theme="dark">
  <div class="bg" data-speed=".18" data-scale="1.06"><img src="../img/desk.jpg" alt="A writing desk with open notebooks under a brass lamp"></div>
  <div class="in-w"><div class="wrap">
    <div class="num" data-reveal>Insights</div>
    <h1 data-lines><span class="line"><span>Notes from</span></span> <span class="line"><span><em>the work</em></span></span></h1>
    <div class="sub" data-reveal="2"><p>Practical writing on commodity trade, raising capital and doing business in Oman and the Gulf.</p><span class="scrolly"><i></i>Scroll</span></div>
  </div></div>
</section>
<section class="sec tight" data-theme="light">
  <div class="wrap">
    <div class="hrow"><h2 data-lines><span class="line"><span>Latest <em>writing</em></span></span></h2><p class="body-l" data-reveal>New pieces arrive regularly. Each one is written to be useful on its own, with sources you can check.</p></div>
    <ul class="chapters posts">{rows}</ul>
  </div>
</section>
</main>{body_close}"""
    (OUT / "index.html").write_text(page)

    # ----- menu and footer on the main pages -----
    for p in ROOT.glob("*.html"):
        s = p.read_text()
        s2 = nav_html(s, "")
        if s2 != s:
            p.write_text(s2)

    # ----- sitemap -----
    sm = (ROOT / "sitemap.xml").read_text()
    sm = re.sub(r"\s*<url><loc>https://www\.nuwanka\.com/insights[^<]*</loc>.*?</url>", "", sm)
    add = [f'  <url><loc>{BASE}/insights</loc><lastmod>{order[0]["date"]}</lastmod><priority>0.8</priority></url>']
    add += [f'  <url><loc>{a["url"]}</loc><lastmod>{a["date"]}</lastmod><priority>0.7</priority></url>' for a in order]
    sm = sm.replace("</urlset>", "\n".join(add) + "\n</urlset>")
    (ROOT / "sitemap.xml").write_text(sm)

    # ----- RSS feed -----
    def rfc(d):
        import datetime
        return datetime.date.fromisoformat(d).strftime("%a, %d %b %Y 08:00:00 +0400")
    items = "".join(
        f"<item><title>{e(a['title'])}</title><link>{a['url']}</link><guid>{a['url']}</guid><pubDate>{rfc(a['date'])}</pubDate><description>{e(a['description'])}</description><category>{e(a['category'])}</category></item>"
        for a in order)
    (ROOT / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Insights by Nuwanka Kottegoda</title><link>{url}</link><atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/><description>Notes on commodity trade, raising capital and doing business in Oman and the Gulf.</description><language>en</language>{items}</channel></rss>\n')

    # ----- llms.txt, a plain summary for AI search tools -----
    lines = ["# Nuwanka Kottegoda", "",
             "> Connector, builder and founder of Kottech Inc., based in Muscat, Oman. Connects investors, project holders, founders and service companies, trades physical commodities, and writes practical guides.", "",
             "## Pages", "",
             f"- [Home]({BASE}/): who Nuwanka is and how he works",
             f"- [Network]({BASE}/network.html): investor, founder and service-company introductions",
             f"- [Ventures]({BASE}/ventures.html): his own projects",
             f"- [Commodities]({BASE}/commodities.html): physical commodity trade and deal reviews",
             f"- [Writing]({BASE}/writing.html): The Commodity Scam Playbook, Doing Business in Oman and the GCC, The 3 Ways to Live",
             f"- [Kottech]({BASE}/kottech.html): the company and its idea",
             f"- [Contact]({BASE}/contact.html)", "",
             "## Insights", ""]
    lines += [f"- [{a['title']}]({a['url']}): {a['description']}" for a in order]
    (ROOT / "llms.txt").write_text("\n".join(lines) + "\n")
    print("built", len(order), "articles")


if __name__ == "__main__":
    build()
