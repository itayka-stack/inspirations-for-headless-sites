#!/usr/bin/env python3
"""Standalone leak check for the public data: allowed keys, hosts and value shapes only."""
import json, re, sys
from pathlib import Path
from urllib.parse import urlparse

KEYS = {
    "groups": {"id", "name", "description"},
    "cells": {"id", "name", "business_type", "intent", "industries"},
    "templates": {"id", "name", "kind", "url", "demo_url", "thumbnail_url", "business_type", "industry",
                  "good_for", "description", "visual_styles", "wix_apps", "group", "hero", "facets", "fonts", "colors", "layout"},
    "benchmarks": {"url", "title", "cell", "group", "content", "facets", "fonts", "colors"},
}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
HOSTS = ("wix.com", "wixmp.com", "wixstatic.com")
URL = re.compile(r"[a-z][a-z0-9+.-]*://[^\s\"'<>)]+", re.I)
# Every key the public data may hold, by place. A key that is not listed here fails, at any depth.
TYPE_KEYS = {"color", "family", "italic", "letter_spacing", "line_height", "open_font", "size", "uppercase", "weight"}
BUTTON_KEYS = {"background", "border_color", "border_width", "color", "height", "radius", "text_size", "uppercase", "weight"}
NESTED = {
    "templates.facets": {"affect_quadrant", "color_palette_type", "color_saturation", "color_temperature", "color_tonality",
                         "corner_language", "density", "era", "grid_behavior", "hero_background", "hero_composition",
                         "hero_media_type", "hero_text_amount", "image_brightness", "image_contrast", "image_treatment",
                         "imagery_style", "mood", "ornamentation", "section_layout", "text_density", "type_classification",
                         "type_personality", "visual_density", "voice"},
    "templates.fonts": {"body", "body_google", "body_weight", "heading", "heading_google", "heading_weight"},
    "templates.hero": {"h1", "subtitle"},
    "templates.layout": {"buttons", "colors", "nav", "page_height", "sections", "spacing", "type", "viewport_width"},
    "templates.layout.buttons": {"primary", "secondary"},
    "templates.layout.buttons.primary": BUTTON_KEYS, "templates.layout.buttons.secondary": BUTTON_KEYS,
    "templates.layout.colors": {"accent", "backgrounds", "text"},
    "templates.layout.nav": {"background", "has_button", "height", "links", "logo_position", "sticky"},
    "templates.layout.sections": {"align", "background", "background_color", "buttons", "columns", "content_width", "heading",
                                  "height", "image_position", "image_share", "images", "items", "padding_bottom",
                                  "padding_top", "rows", "text_amount", "type", "video"},
    "templates.layout.sections.heading": TYPE_KEYS,
    "templates.layout.sections.images": {"height", "kind", "radius", "url", "width", "x", "y_in_section"},
    "templates.layout.spacing": {"gap", "max_width", "section_padding"},
    "templates.layout.type": {"body", "display", "h2", "h3", "label"},
    **{"templates.layout.type." + k: TYPE_KEYS for k in ("body", "display", "h2", "h3", "label")},
}
INDEX_KEYS = {"id", "name", "group", "business_type", "good_for", "style", "traits", "colors", "heading_font", "body_font",
              "wix_apps", "demo_url", "thumbnail_url", "has_blueprint", "pages"}

def main():
    d = json.loads(Path(__file__).with_name("data").joinpath("catalog.json").read_text())
    bad = []
    if set(d) != {"schema", "about"} | set(KEYS):
        bad.append("top-level keys")
    for name, keys in KEYS.items():
        for rec in d.get(name, []):
            if set(rec) != keys:
                bad.append("%s keys: %s" % (name, sorted(set(rec) ^ keys))); break
    for t in d.get("templates", []):
        for k in ("url", "demo_url", "thumbnail_url"):
            h = (urlparse(t[k]).hostname or "") if t[k] else "wix.com"
            if not any(h == x or h.endswith("." + x) for x in HOSTS):
                bad.append("template %s %s host" % (t["id"], k))
    img = re.compile(r"^https://static\.wixstatic\.com/media/[A-Za-z0-9_~.\-]+$")
    for t in d.get("templates", []):
        for sec in (t.get("layout") or {}).get("sections", []):
            for im in sec.get("images", []):
                if not img.match(im.get("url", "")): bad.append("template %s image host" % t["id"])
    for b in d.get("benchmarks", []):
        if "layout" in b or "images" in b: bad.append("reference site carries layout or images")
    # blueprints: rows of plain measures only; a row that could hold words fails
    c8 = re.compile(r"^(#[0-9a-f]{6}([0-9a-f]{2})?)?$"); tag = re.compile(r"^[a-z][a-z0-9]{0,9}$")
    font = re.compile(r"^[A-Za-z0-9 _\-]{0,60}$"); flags = re.compile(r"^[iul]{0,3}$")
    ints = lambda r, idx: all(type(r[i]) is int and -20000 < r[i] < 40000 for i in idx)
    ok_t = lambda r: (type(r) is list and len(r) == 14 and ints(r, (0, 1, 2, 3, 4, 7, 8, 9, 10)) and all(type(r[i]) is str for i in (5, 6, 11, 12, 13))
                      and tag.match(r[5]) and font.match(r[6]) and c8.match(r[11]) and r[12] in ("left", "center", "right", "justify", "end") and flags.match(r[13]))
    ok_b = lambda r: (type(r) is list and len(r) == 10 and ints(r, (0, 1, 2, 3, 5, 7)) and all(type(r[i]) is str for i in (4, 6, 8, 9))
                      and c8.match(r[4]) and c8.match(r[6]) and r[8] in ("", "img", "background", "video") and (r[9] == "" or img.match(r[9])))
    ids = {t["id"] for t in d.get("templates", [])}
    types = {"home", "about", "contact", "services", "shop", "product", "cart", "booking", "service", "events",
             "event", "blog", "post", "portfolio", "project", "pricing", "menu", "reservations", "other"}
    path_ok = re.compile(r"^/[a-z0-9\-/]{0,80}$")
    cols = lambda b: b["text_columns"] and b["box_columns"]
    def view_ok(v):
        assert set(v) == {"width", "height", "page_background", "texts", "boxes"}
        assert all(ok_t(r) for r in v["texts"]) and all(ok_b(r) for r in v["boxes"])
    def page_head(p, keys):
        assert set(p) == keys and p["type"] in types and path_ok.match(p["path"])
    nbp, npages, root = 0, 0, Path(__file__).with_name("data").joinpath("blueprints")
    for f in sorted(root.glob("*.json")):
        nbp += 1
        try:
            b = json.loads(f.read_text())
            assert f.stem in ids and b["template"] == f.stem
            assert set(b) == {"template", "text_columns", "box_columns", "desktop", "phone", "pages"}
            view_ok(b["desktop"]); view_ok(b["phone"])
            for p in b["pages"]:
                npages += 1
                if "file" in p:
                    page_head(p, {"type", "path", "file"})
                    assert re.fullmatch(r"[a-z]+-\d{1,2}\.json", p["file"])
                    pf = json.loads(root.joinpath(f.stem, p["file"]).read_text())
                    assert set(pf) == {"template", "type", "path", "text_columns", "box_columns", "desktop", "phone"}
                    assert pf["template"] == f.stem and pf["type"] == p["type"] and pf["path"] == p["path"]
                    view_ok(pf["desktop"]); view_ok(pf["phone"])
                else:
                    page_head(p, {"type", "path", "desktop", "phone"}); view_ok(p["desktop"]); view_ok(p["phone"])
        except Exception:
            bad.append("blueprint %s" % f.name)
    for sub in root.iterdir():  # every per-page file must be listed by its template's index
        if sub.is_dir():
            try:
                listed = {p["file"] for p in json.loads(root.joinpath(sub.name + ".json").read_text())["pages"]}
                assert {x.name for x in sub.iterdir()} == listed
            except Exception:
                bad.append("blueprint folder %s" % sub.name)
        elif sub.suffix != ".json":
            bad.append("stray file in blueprints: %s" % sub.name)
    def host_ok(u):
        h = urlparse(u).hostname or ""
        return u.lower().startswith("https://") and any(h == x or h.endswith("." + x) for x in HOSTS)
    def walk(n, path):  # path: dotted place of the value, lists not counted
        if isinstance(n, dict):
            if path in NESTED and not set(n) <= NESTED[path]:
                bad.append("keys at %s: %s" % (path, sorted(set(n) - NESTED[path])))
            elif path not in NESTED and path.count(".") > 0:
                bad.append("unexpected object at %s" % path)
            for k, v in n.items():
                walk(v, path + "." + k)
        elif isinstance(n, list):
            for v in n: walk(v, path)
        elif isinstance(n, str):
            if EMAIL.search(n): bad.append("e-mail address at %s" % path)
            for u in URL.findall(n):
                if not host_ok(u): bad.append("link host at %s: %s" % (path, urlparse(u).hostname))
        elif isinstance(n, float):
            bad.append("decimal number at %s" % path)
    for name in KEYS:
        for rec in d.get(name, []):
            walk(rec, name)
    for k in ("schema", "about"):
        walk(d.get(k), "")
    try:
        ix = json.loads(Path(__file__).with_name("data").joinpath("index.json").read_text())
        if set(ix) != {"about", "templates"}: bad.append("index top-level keys")
        walk(ix.get("about"), "")
        for r in ix.get("templates", []):
            if set(r) != INDEX_KEYS: bad.append("index keys: %s" % sorted(set(r) ^ INDEX_KEYS)); break
            if not all(type(r[k]) is list and all(type(x) is str for x in r[k]) for k in ("style", "colors", "wix_apps", "pages")):
                bad.append("index %s lists" % r.get("id")); break
            if r["id"] not in ids: bad.append("index id %s not in catalog" % r["id"])
            for v in r.values(): walk(v, "")
    except OSError:
        pass
    troot = Path(__file__).with_name("data").joinpath("thumbs")
    if troot.is_dir():  # tiny thumbnails: one JPEG data URI per template, nothing else
        for f in sorted(troot.iterdir()):
            try:
                assert f.suffix == ".txt" and f.stem in ids
                txt = f.read_text()
                assert len(txt) <= 30000 and re.fullmatch(r"data:image/jpeg;base64,/9j/[A-Za-z0-9+/=]+", txt)
            except Exception:
                bad.append("thumb %s" % f.name)
    if bad:
        print("LEAK CHECK FAILED\n  " + "\n  ".join(bad[:40])); return 1
    print("ok: %d templates, %d reference sites, %d blueprints, %d inner pages" % (len(d["templates"]), len(d["benchmarks"]), nbp, npages)); return 0

sys.exit(main())
