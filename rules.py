"""Builds the Dutch grammar pages for the info site from the app's own hand-written rule data.

Source: C:\\dev\\bilingua-tutor\\app\\src\\main\\assets\\grammar\\nl.json (same text and examples as the app, English fields only).
Output: /dutch-grammar/index.html (pillar) and /dutch-grammar/<cluster-id>.html (one page per topic cluster).
Called from build.py. Plain hyphens only.
"""
import html
import os

SRC = r"C:\dev\bilingua-tutor\app\src\main\assets\grammar\nl.json"
BASE = "/dutch-grammar/"


def _e(s):
    s = s.replace("—", " - ").replace("–", "-")
    return html.escape(s, quote=True)


def _load():
    import json
    with open(SRC, encoding="utf-8") as f:
        return json.load(f)["clusters"]


def _example(ex):
    nl = " ".join(t[0] for t in ex["tokens"])
    return '<li><span class="nl" lang="nl">%s</span> <span class="gloss">- %s</span></li>' % (_e(nl), _e(ex["en"]))


def _node(nd):
    parts = ['<article class="rule" id="%s">' % _e(nd["id"]),
             '<h3>%s <span class="lvl">%s</span></h3>' % (_e(nd["label_en"]), _e(nd.get("level", ""))),
             "<p><strong>The rule.</strong> %s</p>" % _e(nd["rule_en"])]
    if nd.get("reason_en"):
        parts.append("<p><strong>Why it works this way.</strong> %s</p>" % _e(nd["reason_en"]))
    if nd.get("examples"):
        parts.append('<ul class="examples">%s</ul>' % "".join(_example(x) for x in nd["examples"]))
    parts.append("</article>")
    return "\n".join(parts)


def _exception(ex):
    out = ['<article class="rule exc">', "<h3>Watch out: %s</h3>" % _e(ex["title_en"]), "<p>%s</p>" % _e(ex["body_en"])]
    if ex.get("examples"):
        out.append('<ul class="examples">%s</ul>' % "".join(_example(x) for x in ex["examples"]))
    out.append("</article>")
    return "\n".join(out)


CTA = ('<aside class="cta"><p>These rules are part of the <strong>Bilingua Tutor</strong> grammar map: 343 hand-written rules '
       'for Dutch, German, Finnish, Hungarian and English, with a tutor that points every correction at the rule behind it. '
       'No account, no ads. <a href="/#get">Get the app</a></p></aside>')


def build(head, foot, write, site):
    """Writes the pages and returns the list of site paths for the sitemap."""
    clusters = _load()
    paths = [BASE]
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dutch-grammar"), exist_ok=True)

    # cluster pages
    for i, c in enumerate(clusters):
        nodes = c["nodes"]
        title = "Dutch %s: rules and examples | Bilingua Tutor" % c["title_en"].lower()
        first = nodes[0]["rule_en"].rstrip(".")
        desc = ("Dutch %s explained with the reason behind each rule and examples. %s." % (c["title_en"].lower(), first))[:158]
        crumbs = ('{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
                  '{"@type":"ListItem","position":1,"name":"Bilingua Tutor","item":"%s/"},'
                  '{"@type":"ListItem","position":2,"name":"Dutch grammar","item":"%s%s"},'
                  '{"@type":"ListItem","position":3,"name":"%s","item":"%s%s%s.html"}]}'
                  % (site, site, BASE, _e(c["title_en"]), site, BASE, c["id"]))
        extra = '<script type="application/ld+json">%s</script>\n' % crumbs
        prev_next = []
        if i > 0:
            prev_next.append('<a href="%s%s.html">Previous: %s</a>' % (BASE, clusters[i - 1]["id"], _e(clusters[i - 1]["title_en"])))
        if i + 1 < len(clusters):
            prev_next.append('<a href="%s%s.html">Next: %s</a>' % (BASE, clusters[i + 1]["id"], _e(clusters[i + 1]["title_en"])))
        body = ['<main id="main" class="wrap doc rules">',
                '<p class="crumbs"><a href="/">Bilingua Tutor</a> / <a href="%s">Dutch grammar</a> / %s</p>' % (BASE, _e(c["title_en"])),
                "<h1>Dutch %s</h1>" % _e(c["title_en"].lower()),
                '<p class="lead">%s. %d rules, each with the reason it exists and examples you can read aloud.</p>'
                % (_e(c.get("blurb_en", "")), len(nodes))]
        body += [_node(n) for n in nodes]
        body += [_exception(x) for x in c.get("exceptions", [])]
        body += [CTA, '<p class="pn">%s</p>' % " | ".join(prev_next), "</main>"]
        page = head(title, desc, BASE + c["id"] + ".html", extra) + "\n".join(body) + "\n" + foot()
        write("dutch-grammar/%s.html" % c["id"], page)
        paths.append(BASE + c["id"] + ".html")

    # pillar page
    items = []
    for c in clusters:
        items.append('<li><a href="%s%s.html">%s</a> <span class="gloss">- %s (%d rules)</span></li>'
                     % (BASE, c["id"], _e(c["title_en"]), _e(c.get("blurb_en", "")), len(c["nodes"])))
    total = sum(len(c["nodes"]) for c in clusters)
    title = "Dutch grammar map: %d rules explained | Bilingua Tutor" % total
    desc = ("A Dutch grammar map with %d hand-written rules in %d topics: de and het, word order, separable verbs, er and more, "
            "each with the reason behind the rule." % (total, len(clusters)))[:158]
    body = ['<main id="main" class="wrap doc rules">',
            '<p class="crumbs"><a href="/">Bilingua Tutor</a> / Dutch grammar</p>',
            "<h1>Dutch grammar map</h1>",
            '<p class="lead">%d hand-written rules in %d topics, from A1 to B2. Every rule says what to do and why Dutch works that way, '
            "so you can reason about new sentences instead of memorising lists.</p>" % (total, len(clusters)),
            '<ul class="topics">%s</ul>' % "\n".join(items), CTA, "</main>"]
    write("dutch-grammar/index.html", head(title, desc, BASE) + "\n".join(body) + "\n" + foot())
    return paths
