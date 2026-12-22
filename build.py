#!/usr/bin/env python3
"""Builds the public site into site/ from data/catalog.json. Static files only: no server, no
tracking, no third-party scripts. Every value is HTML-escaped; links are http(s) only.
Refuses to build when check.py fails, and scans what it wrote before finishing.

    python3 build.py        # writes site/
"""
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
# What was written may link only to these hosts; anything else (and any e-mail address) stops the build.
HOSTS = ("wix.com", "wixmp.com", "wixstatic.com")
URL = re.compile(r"[a-z][a-z0-9+.-]*://[^\s\"'<>);]+", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I)
CSP = ("default-src 'none'; img-src https://*.wixmp.com https://*.wixstatic.com; style-src 'self'; "
       "script-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'")

FACET_LABELS = [
    ("mood", "Mood"), ("voice", "Voice"), ("era", "Era"), ("color_tonality", "Tone"),
    ("color_palette_type", "Palette"), ("color_temperature", "Temperature"), ("color_saturation", "Saturation"),
    ("type_classification", "Type"), ("type_personality", "Type feel"), ("section_layout", "Layout"),
    ("hero_composition", "Hero"), ("hero_media_type", "Hero media"), ("hero_text_amount", "Hero text"),
    ("density", "Density"), ("imagery_style", "Imagery"), ("image_treatment", "Image treatment"),
    ("corner_language", "Corners"), ("grid_behavior", "Grid"), ("ornamentation", "Ornament"),
]
CONTENT_LABELS = {"blog": "Blog", "lead": "Contact / lead form", "shop": "Shop", "team": "Team",
                  "booking": "Booking", "menu": "Menu", "events": "Events", "portfolio": "Portfolio",
                  "testimonials": "Testimonials", "pricing": "Pricing"}


def e(v):
    return html.escape(str(v), quote=True)


def safe_url(u):
    p = urlparse(u or "")
    return u if p.scheme in ("http", "https") and p.hostname else ""


def words(v):
    return ", ".join(v) if isinstance(v, list) else str(v)


def page(title, desc, body, depth):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{e(CSP)}">
<meta name="referrer" content="no-referrer">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="stylesheet" href="{up}site.css">
</head>
<body>
<header class="top"><a class="brand" href="{up}index.html">Inspirations for Headless Sites</a>
<nav><a href="{up}index.html#industries">Industries</a><a href="{up}for-ai.html">For AI models</a></nav></header>
<main>
{body}
</main>
<footer class="foot"><p>Design traits only. This catalog holds no usage, performance or business data.
Wix Harmony templates are designed by Wix.</p></footer>
<script src="{up}app.js" defer></script>
</body>
</html>
"""


def swatches(colors):
    if not colors:
        return ""
    return '<ul class="sw" aria-label="Colors">' + "".join(
        f'<li><span class="chip c{i}" data-c="{e(c)}"></span><code>{e(c)}</code></li>' for i, c in enumerate(colors[:8])) + "</ul>"


def fonts_line(f):
    parts = []
    for role in ("heading", "body"):
        name, google = f.get(role), f.get(role + "_google")
        if name or google:
            txt = f"{role.capitalize()}: {name or google}"
            if google and google != name:
                txt += f" (open alternative: {google})"
            parts.append(txt)
    return " · ".join(parts)


def traits(facets):
    rows = [(label, words(facets[k])) for k, label in FACET_LABELS if facets.get(k)]
    if not rows:
        return ""
    return '<dl class="traits">' + "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in rows) + "</dl>"


def short_traits(facets):
    bits = []
    for k in ("mood", "color_tonality", "type_classification", "era"):
        if facets.get(k):
            bits.append(words(facets[k]))
    return " · ".join(bits)


def template_card(t, up):
    img = safe_url(t["thumbnail_url"])
    pic = f'<img src="{e(img)}" alt="" loading="lazy" width="400" height="250">' if img else '<div class="noimg"></div>'
    return (f'<li class="card" data-q="{e((t["name"] + " " + t["good_for"] + " " + words(t["industry"]) + " " + short_traits(t["facets"])).lower())}">'
            f'<a href="{up}template/{e(t["id"])}.html">{pic}<h3>{e(t["name"])}</h3></a>'
            f'<p class="meta">{e(t["id"])} · {e(short_traits(t["facets"]))}</p></li>')


def site_row(b):
    u = safe_url(b["url"])
    host = (urlparse(u).hostname or "").replace("www.", "")
    content = ", ".join(CONTENT_LABELS.get(c, c) for c in b["content"])
    q = (b["title"] + " " + host + " " + short_traits(b["facets"]) + " " + content).lower()
    return (f'<li class="site" data-q="{e(q)}"><div><h3><a href="{e(u)}" rel="noopener noreferrer nofollow">{e(b["title"] or host)}</a></h3>'
            f'<p class="meta">{e(host)}</p></div>'
            f'<p class="meta">{e(short_traits(b["facets"]))}</p>'
            f'<p class="meta">{e(fonts_line(b["fonts"]))}</p>{swatches(b["colors"])}'
            + (f'<p class="meta">Has: {e(content)}</p>' if content else "") + "</li>")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def dump(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")


def main():
    if subprocess.run([sys.executable, str(ROOT / "check.py")]).returncode:
        print("build stopped: data/catalog.json failed the leak check", file=sys.stderr)
        return 2
    d = json.loads((ROOT / "data" / "catalog.json").read_text())
    if SITE.exists():
        shutil.rmtree(SITE)
    groups = {g["id"]: g for g in d["groups"]}
    cells = {c["id"]: c for c in d["cells"]}
    t_by, b_by = {}, {}
    for t in d["templates"]:
        t_by.setdefault(t["group"], []).append(t)
    for b in d["benchmarks"]:
        if b["group"] in groups:
            b_by.setdefault(b["group"], []).append(b)

    # home
    items = "".join(
        f'<li><a href="industry/{e(g["id"])}.html"><h3>{e(g["name"])}</h3><p>{e(g["description"])}</p>'
        f'<p class="meta">{len(t_by.get(g["id"], []))} templates</p></a></li>'
        for g in d["groups"])
    write(SITE / "index.html", page(
        "Inspirations for Headless Sites", "Wix Harmony templates, described by their design.",
        f"""<section class="hero"><h1>Design references for building a website</h1>
<p class="lead">{len(d["templates"])} Wix Harmony templates, each described by its
colors, fonts, layout, mood and voice. Pick an industry, choose one reference, and build from it.</p>
<p><a class="btn" href="for-ai.html">How an AI model reads this</a></p></section>
<section id="industries"><h2>Industries</h2><ul class="groups">{items}</ul></section>""", 0))

    # industries
    for gid, g in groups.items():
        ts, bs = t_by.get(gid, []), b_by.get(gid, [])
        by_cell = {}
        for b in bs:
            by_cell.setdefault(b["cell"], []).append(b)
        blocks = "".join(
            f'<h3 class="cell">{e(cells.get(cid, {}).get("name", "Other"))}</h3><ul class="sites">{"".join(site_row(b) for b in rows)}</ul>'
            for cid, rows in sorted(by_cell.items()))
        write(SITE / "industry" / f"{gid}.html", page(
            f"{g['name']}: templates", g["description"],
            f"""<p class="crumb"><a href="../index.html">All industries</a></p>
<h1>{e(g["name"])}</h1><p class="lead">{e(g["description"])}</p>
<p><label for="q">Filter this page</label> <input id="q" type="search" placeholder="bakery, dark, serif…" autocomplete="off">
<span id="count" class="meta" role="status"></span></p>
<p class="meta">Data: <a href="../api/industry/{e(gid)}.json">industry/{e(gid)}.json</a></p>
<section><h2>Wix Harmony templates ({len(ts)})</h2><ul class="cards">{"".join(template_card(t, "../") for t in ts)}</ul></section>
""", 1))
        # Light file for models: short template rows, reference sites split by business kind.
        light = [{"id": t["id"], "name": t["name"], "good_for": t["good_for"], "style": t["visual_styles"],
                  "traits": short_traits(t["facets"]), "colors": t["colors"][:5],
                  "heading_font": t["fonts"].get("heading_google", ""), "body_font": t["fonts"].get("body_google", ""),
                  "demo_url": t["demo_url"], "has_blueprint": (ROOT / "data" / "blueprints" / f"{t['id']}.json").exists(),
                  "inner_pages": sorted({p["type"] for p in json.loads((ROOT / "data" / "blueprints" / f"{t['id']}.json").read_text()).get("pages", [])})
                  if (ROOT / "data" / "blueprints" / f"{t['id']}.json").exists() else [],
                  "data": f"api/template/{t['id']}.json"} for t in ts]
        kinds = [{"id": cid, "name": cells.get(cid, {}).get("name", "Other"), "reference_sites": len(rows),
                  "data": f"api/cell/{cid}.json"} for cid, rows in sorted(by_cell.items()) if cid]
        dump(SITE / "api" / "industry" / f"{gid}.json", {"group": g, "templates": light, "business_kinds": kinds})
        for cid, rows in by_cell.items():
            if cid:
                dump(SITE / "api" / "cell" / f"{cid}.json", {"business_kind": cells.get(cid, {"id": cid}), "reference_sites": [
                    {"title": b["title"], "url": b["url"], "traits": short_traits(b["facets"]), "colors": b["colors"][:5],
                     "heading_font": b["fonts"].get("heading_google", ""), "body_font": b["fonts"].get("body_google", ""),
                     "has": b["content"]} for b in rows]})

    # templates
    for t in d["templates"]:
        g = groups.get(t["group"], {"id": "", "name": ""})
        img = safe_url(t["thumbnail_url"])
        links = "".join(f'<a class="btn" href="{e(u)}" rel="noopener noreferrer">{label}</a>'
                        for u, label in ((safe_url(t["demo_url"]), "Open the live demo"), (safe_url(t["url"]), "View on wix.com")) if u)
        hero = t["hero"]
        write(SITE / "template" / f"{t['id']}.html", page(
            f"{t['name']} ({t['id']})", t["description"][:150],
            f"""<p class="crumb"><a href="../index.html">All industries</a> / <a href="../industry/{e(g["id"])}.html">{e(g["name"])}</a></p>
<h1>{e(t["name"])}</h1><p class="meta">{e(t["id"])} · {e(t["business_type"])} · {e(words(t["industry"]))}</p>
<div class="detail">{f'<img src="{e(img)}" alt="Screenshot of the template" width="800" height="500">' if img else ""}
<div><p>{e(t["description"])}</p><p><strong>Good for:</strong> {e(t["good_for"])}</p>
{f'<p><strong>Style:</strong> {e(words(t["visual_styles"]))}</p>' if t["visual_styles"] else ""}
{f'<p><strong>Wix features:</strong> {e(words(t["wix_apps"]))}</p>' if t["wix_apps"] else ""}
<p class="links">{links}</p></div></div>
<section><h2>Design</h2>{traits(t["facets"])}<p>{e(fonts_line(t["fonts"]))}</p>{swatches(t["colors"])}</section>
{f'<section><h2>Demo hero text</h2><p class="meta">The demo&rsquo;s own words, shown for length and tone. Write your own.</p><blockquote><p>{e(hero.get("h1", ""))}</p><p>{e(hero.get("subtitle", ""))}</p></blockquote></section>' if hero.get("h1") else ""}
<p class="meta">Data: <a href="../api/template/{e(t["id"])}.json">template/{e(t["id"])}.json</a></p>""", 1))
        bp = ROOT / "data" / "blueprints" / f"{t['id']}.json"
        if bp.exists():
            bpj = json.loads(bp.read_text())
            folder = ROOT / "data" / "blueprints" / t["id"]
            for pg in bpj.get("pages", []):  # one file per page when the template's blueprint is large
                if "file" in pg:
                    write(SITE / "api" / "blueprint" / t["id"] / pg["file"], (folder / pg["file"]).read_text())
                    pg["file"] = f"api/blueprint/{t['id']}/{pg['file']}"
            write(SITE / "api" / "blueprint" / bp.name, json.dumps(bpj, separators=(",", ":")) + "\n")
        dump(SITE / "api" / "template" / f"{t['id']}.json",
             {**t, "blueprint": f"api/blueprint/{t['id']}.json" if bp.exists() else ""})

    # one small file for skills and models: every template in a line (fetched first, then one blueprint)
    def _pages(i):
        f = ROOT / "data" / "blueprints" / f"{i}.json"
        return sorted({p["type"] for p in json.loads(f.read_text()).get("pages", [])}) if f.exists() else []
    index = {"about": "Wix Harmony templates, one row each. Fetch data/blueprints/<id>.json for the design; "
                      "inner pages are listed in `pages` (data/blueprints/<id>/<type>-<n>.json when split).",
             "templates": [{"id": t["id"], "name": t["name"], "group": t["group"], "business_type": t["business_type"],
                            "good_for": t["good_for"], "style": t["visual_styles"], "traits": short_traits(t["facets"]),
                            "colors": t["colors"][:5], "heading_font": t["fonts"].get("heading_google", ""),
                            "body_font": t["fonts"].get("body_google", ""), "wix_apps": t["wix_apps"],
                            "demo_url": t["demo_url"], "thumbnail_url": t.get("thumbnail_url", ""),
                            "has_blueprint": (ROOT / "data" / "blueprints" / f"{t['id']}.json").exists(),
                            "pages": _pages(t["id"])} for t in d["templates"]]}
    (ROOT / "data" / "index.json").write_text(json.dumps(index, separators=(",", ":"), ensure_ascii=False) + "\n")
    dump(SITE / "api" / "catalog.json", d)
    dump(SITE / "api" / "index.json", {
        "about": d["about"],
        "industries": [{"id": g["id"], "name": g["name"], "description": g["description"],
                        "templates": len(t_by.get(g["id"], [])), "reference_sites": len(b_by.get(g["id"], [])),
                        "data": f"api/industry/{g['id']}.json", "page": f"industry/{g['id']}.html"} for g in d["groups"]],
        "template": "api/template/{id}.json", "reference_sites_of_a_business_kind": "api/cell/{id}.json", "everything": "api/catalog.json"})

    guide = f"""# Inspirations for Headless Sites

> {len(d["templates"])} Wix Harmony templates, described by design traits
> (colors, fonts, layout, mood, voice, content blocks). No usage, performance or business data.

## How to use it to design a website

1. Read `api/index.json` and pick the industry that fits the business.
2. Read `api/industry/<id>.json`: that industry's templates in short form.
   Each file is small; never
   download `api/catalog.json` to choose.
3. Offer the person two directions, each based on ONE template. Never blend several.
4. Always show the person the reference. For each direction, and again with the finished site, name it and
   link it: a template by name, id and `demo_url`.
5. For a template, read `api/template/<id>.json`, then its `blueprint` file (`api/blueprint/<id>.json`).
   The blueprint is the real design of the template's page, measured at 1440 px (`desktop`) and 390 px
   (`phone`): every panel (`boxes`) and every text block (`texts`) with its position, size and style, in
   page pixels from the top-left. `text_columns` and `box_columns` name the values in each row. A text row
   gives a character count, not words: write your own copy of about that length. `flags`: i italic,
   u uppercase, l underline. Build the page from the blueprint 1:1: same panels, colors, positions, type
   sizes and image places, on both widths. The `layout` in the template file is only a summary of it.
   You do not need to download the demo page. Prefer a template with `has_blueprint` true.
   Inner pages and app pages: the same blueprint file has `pages`, a list of `{{type, path}}` plus either the
   measured `desktop` and `phone` views inline, or a `file` to fetch (one small file per page). `type` is
   one of about, contact, services, shop, product, cart, booking, service, events, event, blog, post,
   portfolio, project, pricing, menu, reservations, other; the home page is the top-level `desktop` /
   `phone`. The industry file lists each template's `inner_pages`. For a site with several pages, build
   every page the template has from its own blueprint, with the same menu and footer. `path` is the page's
   place in the template (a detail page ends in `/item`). If the template has no blueprint for a page the
   person needs, reuse the closest page's panels and type.
   App pages (shop, product, cart, booking, service, events, event, blog, post, menu, reservations,
   pricing) only work when the built site has the matching Wix business app (Stores, Bookings, Events,
   Blog, Restaurants Menus / Table Reservations, Pricing Plans) added; the template's `wix_apps` says which.
   Without the app, build the page as plain content with the same design, or leave it out.
6. Images. Use the template's own images (blueprint boxes with an `image`) only when the template is for the
   exact kind of business the person asked for (a bakery template for a bakery, not for a butcher or a
   cafe). Otherwise use none of them: offer to generate images, and use plain placeholders until the
   person answers. To size a Wix image add `/v1/fill/w_<width>,h_<height>,al_c,q_85/img.jpg` to its URL.
7. Words. Write new copy. `hero` is the demo's own text, given for length and tone only: never reuse the
   demo's text, brand name or logo.
8. `open_font`, `fonts.heading_google` and `fonts.body_google` name a free Google font close to the original.

## Files

- [Industries](api/index.json): the list, with counts and paths
- [One industry](api/industry/restaurants_food.json): example; replace the id
- [One template](api/template/wh-1034.json): example; replace the id
- [Everything](api/catalog.json): the full catalog, about 4 MB

## Pages

""" + "".join(f"- [{g['name']}](industry/{g['id']}.html): {g['description']}\n" for g in d["groups"])
    write(SITE / "llms.txt", guide)
    steps = "".join(f"<li>{e(line)}</li>" for line in re.findall(r"^\d+\. (.+(?:\n   .+)*)", guide, re.M))
    write(SITE / "for-ai.html", page(
        "For AI models", "How an AI model reads Inspirations for Headless Sites.",
        f"""<h1>For AI models</h1><p class="lead">Every page here is plain HTML, and the same data is available as JSON.
No sign-in, no script needed to read it.</p>
<h2>Steps</h2><ol class="steps">{steps}</ol>
<h2>Files</h2><ul class="files"><li><a href="llms.txt">llms.txt</a>: this guide as text</li>
<li><a href="api/index.json">api/index.json</a>: industries, counts and paths</li>
<li><a href="api/industry/restaurants_food.json">api/industry/&lt;id&gt;.json</a>: one industry</li>
<li><a href="api/template/wh-1034.json">api/template/&lt;id&gt;.json</a>: one template</li>
<li><a href="api/catalog.json">api/catalog.json</a>: everything (about 4 MB)</li></ul>""", 0))

    for name in ("site.css", "app.js"):
        shutil.copy(ROOT / "assets" / name, SITE / name)

    # scan what was written
    bad = []
    for f in SITE.rglob("*"):
        if f.is_file() and f.suffix in (".html", ".json", ".txt", ".js", ".css"):
            text = f.read_text()
            m = EMAIL.search(text)
            if m:
                bad.append(f"{f.relative_to(SITE)}: e-mail address")
            for u in URL.findall(text):
                h = (urlparse(u).hostname or "").lstrip("*.")
                if not any(h == x or h.endswith("." + x) for x in HOSTS):
                    bad.append(f"{f.relative_to(SITE)}: link to {h or u[:40]}")
    if bad:
        shutil.rmtree(SITE)
        print("site REMOVED, leak scan failed:\n  " + "\n  ".join(bad[:30]), file=sys.stderr)
        return 2
    files = [f for f in SITE.rglob("*") if f.is_file()]
    print(f"site/: {len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.1f} MB, leak scan clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
