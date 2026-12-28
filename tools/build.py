#!/usr/bin/env python3
"""Builds projects.html, publications.html and sitemap.xml from data/*.json,
and refreshes the navigation bar on the other pages.

Run from anywhere:   python3 tools/build.py
Edit the data files, not the generated pages:
  data/publications.json   one entry per paper (authors, venue, links, abstract)
  data/projects.json       one entry per project (summary, figures, papers)
"""
import html, json, re, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://onimee58.github.io/"
OWN = "M. S. H. Onim"

NAV = [("index.html", "About me"), ("news.html", "News"), ("academics.html", "Academics"),
       ("experience.html", "Experience"), ("projects.html", "Projects"),
       ("publications.html", "Publications")]
STATIC_PAGES = ["index.html", "news.html", "academics.html", "experience.html"]
esc = lambda s: html.escape(s, quote=False)


def nav_html(active):
    items = []
    for h, t in NAV:
        cls = "nav active" if h == active else "nav"
        cur = ' aria-current="page"' if h == active else ""
        items.append('  <a class="%s"%s href="%s">%s</a>' % (cls, cur, h, t))
    links = "\n".join(items)
    return ('<header><nav>\n  <a class="brand" href="index.html">Md. Saif Hassan Onim</a>\n'
            '  <button class="menu-btn" aria-label="Toggle menu" aria-expanded="false" aria-controls="site-links">Menu</button>\n'
            + links + '\n</nav></header>')


def page(filename, title, desc, body):
    url = BASE + ("" if filename == "index.html" else filename)
    t = esc(title)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="theme-color" content="#354ca1">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Md. Saif Hassan Onim">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}images/og-card.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Md. Saif Hassan Onim, PhD. Postdoctoral Fellow, Southern Methodist University">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
{nav_html(filename)}

<main id="main" tabindex="-1">
{body}
</main>

<footer>&copy; {datetime.date.today().year} Md. Saif Hassan Onim</footer>
<script src="site.js"></script>
</body>
</html>
'''


def authors_html(names):
    names = list(names)
    if len(names) > 6:
        s = names[0] + " et al."
    elif len(names) == 1:
        s = names[0]
    elif len(names) == 2:
        s = " and ".join(names)
    else:
        s = ", ".join(names[:-1]) + ", and " + names[-1]
    return s.replace(OWN, f"<strong>{OWN}</strong>")


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- publications
def pub_entry(p, n, project_of):
    poster = p["type"] == "poster"
    links = "" if poster else "".join(f'<a class="pill" href="{html.escape(l["url"])}">{esc(l["label"])}</a>' for l in p["links"])
    badge = f' <span class="badge">{esc(p["badge"])}</span>' if p.get("badge") else ""
    proj = None if poster else project_of.get(p["id"])
    proj_html = f'<a class="pill pill-project" href="projects.html#{proj[0]}">{esc(proj[1])}</a>' if proj else ""
    abstract = ""
    if not poster and p.get("abstract", "").strip():
        paras = "".join(f"<p>{esc(x)}</p>" for x in p["abstract"].strip().split("\n\n"))
        abstract = f'<details class="abstract"><summary>Abstract</summary><div class="abstract-text">{paras}</div></details>'
    year = p["short"][-4:] if p["short"][-4:].isdigit() else (p["short"].split(", ")[0][-4:])
    pj = project_of.get(p["id"])
    pid = pj[0] if pj else ""
    return (f'<li id="{p["id"]}" data-year="{year}" data-type="{p["type"]}" data-project="{pid}"><span class="n">[{n}]</span><div class="body">'
            f'<div class="cite">{authors_html(p["authors"])}, &ldquo;{esc(p["title"])},&rdquo; {p["venue"]}{badge}</div>' +
            (f'<div class="pub-actions">{links}{proj_html}</div>' if (links or proj_html) else "") + f'{abstract}</div></li>')


def build_publications(pubs, projects):
    project_of = {}
    for pr in projects:
        for item in pr["papers"]:
            pid = item if isinstance(item, str) else item[0]
            project_of[pid] = (pr["id"], pr["title"])
    sections = [("journal", "Journal Articles"), ("conference", "Conference Papers"), ("preprint", "Preprints"), ("poster", "Poster Presentations")]
    out = ["  <h1>Publications</h1>"]
    has_abs = any(p.get("abstract", "").strip() for p in pubs)
    if has_abs:
        out.append('  <p><button class="button button-small" id="expand-all" type="button" aria-pressed="false">Expand all abstracts</button></p>')
    out.append('  <section class="scholar" id="citations" aria-labelledby="cit-h">\n'
               '    <h2 id="cit-h">Citations</h2>\n'
               '    <div class="cit-stats" id="cit-stats"></div>\n'
               '    <div id="cit-chart" class="cit-chart" role="img" aria-label="Bar chart of citations per year from Google Scholar"></div>\n'
               '    <p class="meta" id="cit-note">Source: <a href="https://scholar.google.com/citations?user=BhVJmUcAAAAJ&amp;hl=en">Google Scholar</a>'
               '<span id="cit-updated"></span></p>\n  </section>')
    years = sorted({(p["short"][-4:] if p["short"][-4:].isdigit() else p["short"].split(", ")[0][-4:]) for p in pubs}, reverse=True)
    yopts = "".join(f'<option value="{y}">{y}</option>' for y in years)
    popts = "".join(f'<option value="{pr["id"]}">{esc(pr["title"])}</option>' for pr in projects)
    out.append('  <form class="filters" role="search" aria-label="Filter publications" onsubmit="return false">\n'
               '    <label class="f-q">Search<input type="search" id="f-q" placeholder="Title, author, venue or keyword" autocomplete="off"></label>\n'
               f'    <label>Year<select id="f-year"><option value="">All</option>{yopts}</select></label>\n'
               '    <label>Type<select id="f-type"><option value="">All</option><option value="journal">Journal</option>'
               '<option value="conference">Conference</option><option value="preprint">Preprint</option><option value="poster">Poster</option></select></label>\n'
               f'    <label>Project<select id="f-proj"><option value="">All</option>{popts}</select></label>\n'
               '    <button type="button" class="button button-small" id="f-reset">Reset</button>\n'
               '    <p class="meta" id="f-count" aria-live="polite"></p>\n  </form>')
    for typ, heading in sections:
        items = [p for p in pubs if p["type"] == typ]
        out.append(f"\n  <h2>{heading}</h2>\n  <ol class=\"pubs\">")
        for i, p in enumerate(items):
            out.append("  " + pub_entry(p, i + 1, project_of))
        out.append("  </ol>")
    out.append('\n  <h2>Paper Presentation Videos</h2>\n  <div class="videos">')
    for i, v in enumerate(["ekZh7i6Qies", "7rpwh_0b8y0", "PPycQsRAIk8", "9j9ERmzA7_k", "YD3Q5JSs-Vo", "rWxaiOhx8mQ"], 1):
        out.append(f'    <iframe src="https://www.youtube-nocookie.com/embed/{v}" title="Paper presentation video {i}" loading="lazy" allowfullscreen></iframe>')
    out.append("  </div>")
    desc = ("Journal articles, conference papers and posters by Md. Saif Hassan Onim on quantum machine learning, "
            "stress and emotion detection, dementia sensing and cyber-physical security.")
    return page("publications.html", "Publications | Md. Saif Hassan Onim", desc, "\n".join(out))


# -------------------------------------------------------------------- projects
def figure_html(f):
    credit = f' <span class="credit">{esc(f["credit"])}</span>' if f.get("credit") else ""
    return (f'<figure class="fig"><a class="zoom" href="{html.escape(f["file"])}" title="Open full size"><img src="{html.escape(f["file"])}" alt="{html.escape(f.get("alt") or f["caption"])}" loading="lazy"></a>'
            f'<figcaption>{esc(f["caption"])}{credit}</figcaption></figure>')


def build_projects(pubs, projects):
    by_id = {p["id"]: p for p in pubs}
    toc = "".join(f'<li><a href="#{pr["id"]}">{esc(pr["title"])}</a></li>' for pr in projects)
    out = ['  <h1>Projects</h1>',
           f'  <ul class="toc">{toc}</ul>']
    for pr in projects:
        out.append(f'\n  <section class="project" id="{pr["id"]}">\n    <h2>{esc(pr["title"])}</h2>')
        out.append('    <ul class="tags">' + "".join(f"<li>{esc(t)}</li>" for t in pr["tags"]) + "</ul>")
        if pr.get("figures"):
            side = pr.get("figure_side")
            side_html = ""
            if side:
                side_html = (f'<a class="fig-side" href="{html.escape(side["url"])}" target="_blank" rel="noopener noreferrer" aria-label="{html.escape(side["label"])} on GitHub (opens in a new tab)">'
                             f'<img src="{html.escape(side["file"])}" alt="" width="200" height="200" loading="lazy"><span class="fig-side-name">{esc(side["label"])}</span></a>')
            cls = "figs figs-n%d%s" % (min(len(pr["figures"]), 4), " has-side" if side else "")
            out.append('    <div class="%s">' % cls + "".join(figure_html(f) for f in pr["figures"]) + side_html + "</div>")
        out.append("    " + "\n    ".join(f"<p>{esc(s)}</p>" for s in pr["summary"]))
        if pr.get("code"):
            out.append('    <p class="code-links">' + " ".join(
                (f'<a class="pill pill-brand" href="{html.escape(c["url"])}"><img src="{html.escape(c["icon"])}" alt="" width="28" height="28">{esc(c["label"])}</a>' if c.get("icon") else f'<a class="pill" href="{html.escape(c["url"])}">{esc(c["label"])}</a>') for c in pr["code"]) + "</p>")
        out.append("    <h3>Publications</h3>")
        groups = {}
        for item in pr["papers"]:
            pid, grp = (item, None) if isinstance(item, str) else item
            groups.setdefault(grp, []).append(by_id[pid])
        for grp, plist in groups.items():
            if grp:
                out.append(f'    <h4>{esc(grp)}</h4>')
            out.append('    <ul class="pubmini">')
            for p in plist:
                badge = f' <span class="badge">{esc(p["badge"])}</span>' if p.get("badge") else ""
                out.append(f'      <li><a href="publications.html#{p["id"]}">{esc(p["title"])}</a>'
                           f' <span class="meta">{esc(p["short"])}</span>{badge}</li>')
            out.append("    </ul>")
        out.append("  </section>")
    desc = ("Research projects of Md. Saif Hassan Onim: stress and emotion detection in older adults, dementia sensing, "
            "quantum machine learning for security, quantum education, and applied computer vision.")
    return page("projects.html", "Projects | Md. Saif Hassan Onim", desc, "\n".join(out))


# ------------------------------------------------------------------------ main
def refresh_nav(name):
    f = ROOT / name
    s = f.read_text(encoding="utf-8")
    s2 = re.sub(r"<header><nav>.*?</nav></header>", lambda m: nav_html(name), s, count=1, flags=re.S)
    if s2 != s:
        f.write_text(s2, encoding="utf-8")


def main():
    pubs, projects = load("publications.json"), load("projects.json")
    (ROOT / "projects.html").write_text(build_projects(pubs, projects), encoding="utf-8")
    (ROOT / "publications.html").write_text(build_publications(pubs, projects), encoding="utf-8")
    for name in STATIC_PAGES:
        refresh_nav(name)
    today = datetime.date.today().isoformat()
    urls = "".join(f"  <url><loc>{BASE}{'' if h == 'index.html' else h}</loc><lastmod>{today}</lastmod></url>\n" for h, _ in NAV)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + urls + "</urlset>\n", encoding="utf-8")
    n_abs = sum(1 for p in pubs if p.get("abstract", "").strip())
    n_fig = sum(len(p.get("figures", [])) for p in projects)
    print(f"built {len(projects)} projects, {len(pubs)} papers ({n_abs} with abstracts), {n_fig} figures")


if __name__ == "__main__":
    main()
