#!/usr/bin/env python3
"""Build the Polyglotarium knowledge library — a static site from the language packs.

    python3 tools/build_library_site.py

Reads   data/*.json, packs/<code>/**/index.json, docs/*.md, skills/*/SKILL.md
Writes  dist/  (one folder, no build step, no network calls at runtime)

The builder is defensive on purpose: a missing or malformed file renders as an
empty state on the page instead of breaking the build, so editing one pack can
never take the site down.
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "dist")
SITE_NAME = "Polyglotarium"
TAGLINE = "A multilingual knowledge library"
VERSION = open(os.path.join(ROOT, "VERSION"), encoding="utf-8").read().strip() if os.path.exists(os.path.join(ROOT, "VERSION")) else "6.0.0"

STATUS_LABEL = {
    "curated": "Curated",
    "partial_curated": "Partially curated",
    "research_seeded": "Research seeded",
    "profile_seeded": "Profile seeded",
    "not_curated": "Not curated",
    "scaffold": "Scaffold",
    "complete": "Complete",
}
STATUS_TONE = {
    "curated": "good",
    "complete": "good",
    "partial_curated": "mid",
    "research_seeded": "mid",
    "profile_seeded": "low",
    "not_curated": "low",
    "scaffold": "low",
}


# --------------------------------------------------------------------------- io

def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def read_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return default


def read_text(path) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except Exception:
        return ""


def write(rel: str, body: str) -> None:
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body)


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")



def strip_lead_heading(text: str) -> str:
    """Drop the YAML front matter and the leading H1 — the page header already shows it."""
    text = text.replace("\r\n", "\n")
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4:]
    lines = text.split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and lines[0].startswith("# "):
        lines.pop(0)
    return "\n".join(lines).lstrip("\n")


# ------------------------------------------------------------------- markdown

def _inline(text: str) -> str:
    text = esc(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    return text


def markdown(text: str) -> str:
    """A small, dependency-free markdown subset: headings, lists, tables,
    fenced code, quotes, rules and paragraphs."""
    out, lines, i = [], text.replace("\r\n", "\n").split("\n"), 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            i += 1
            block = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>" + esc("\n".join(block)) + "</code></pre>")
            continue
        if not stripped:
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            out.append(f"<h{level}>{_inline(m.group(2))}</h{level}>")
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,})$", stripped):
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            if len(cells) >= 2 and all(re.match(r"^:?-{2,}:?$", c or "--") for c in cells[1]):
                head, body = cells[0], cells[2:]
            else:
                head, body = None, cells
            table = ["<div class=\"table-wrap\"><table>"]
            if head:
                table.append("<thead><tr>" + "".join(f"<th>{_inline(c)}</th>" for c in head) + "</tr></thead>")
            table.append("<tbody>")
            for r in body:
                table.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>")
            table.append("</tbody></table></div>")
            out.append("".join(table))
            continue
        if stripped.startswith(">"):
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>" + _inline(" ".join(block)) + "</blockquote>")
            continue
        if re.match(r"^([-*+]|\d+\.)\s+", stripped):
            ordered = bool(re.match(r"^\d+\.", stripped))
            items = []
            while i < len(lines) and re.match(r"^([-*+]|\d+\.)\s+", lines[i].strip()):
                items.append(re.sub(r"^([-*+]|\d+\.)\s+", "", lines[i].strip()))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        block = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,6}\s|\||>|```|[-*+]\s|\d+\.\s|-{3,}$)", lines[i].strip()):
            block.append(lines[i].strip())
            i += 1
        if block:
            out.append("<p>" + _inline(" ".join(block)) + "</p>")
        else:
            i += 1
    return "\n".join(out)


# -------------------------------------------------------------------- layout

NAV = [
    ("/", "Home"),
    ("/languages/", "Languages"),
    ("/modules/", "Modules"),
    ("/skills/", "Skills"),
    ("/docs/", "Docs"),
    ("/about.html", "About"),
]


def layout(title: str, body: str, root: str = ".", description: str = "", section: str = "") -> str:
    nav = "".join(
        f'<a href="{root}{href}"{" class=\"on\"" if href == section else ""}>{esc(label)}</a>'
        for href, label in NAV
    )
    desc = esc(description or f"{SITE_NAME} — {TAGLINE}. Language packs, grammar knowledge and sourced research notes.")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · {SITE_NAME}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="{root}/assets/style.css">
<link rel="icon" href="{root}/assets/mark.svg" type="image/svg+xml">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-inner">
    <a class="brand" href="{root}/">
      <img src="{root}/assets/mark.svg" alt="" width="28" height="28">
      <span>{SITE_NAME}<em>{TAGLINE}</em></span>
    </a>
    <nav class="site-nav">{nav}</nav>
    <div class="head-tools">
      <button class="search-open" type="button" aria-label="Search">Search <kbd>/</kbd></button>
      <button class="theme-toggle" type="button" aria-label="Switch theme">Theme</button>
    </div>
  </div>
</header>
<main id="main">{body}</main>
<footer class="site-foot">
  <div class="wrap foot-inner">
    <p><strong>{SITE_NAME}</strong> v{VERSION} · {esc(TAGLINE)}. Language knowledge is research-seeded from cited public sources and is not a finished grammar of any language.</p>
    <p class="foot-links"><a href="{root}/docs/">Documentation</a> · <a href="{root}/about.html">About</a> · <a href="{root}/languages/">All languages</a></p>
  </div>
</footer>
<div class="search-panel" id="searchPanel" hidden>
  <div class="search-box">
    <input id="searchInput" type="search" placeholder="Search languages, modules, docs…" autocomplete="off">
    <button type="button" class="search-close" aria-label="Close search">Esc</button>
  </div>
  <ul id="searchResults" class="search-results"></ul>
</div>
<script src="{root}/assets/app.js" defer></script>
</body>
</html>
"""


def chip(status: str) -> str:
    label = STATUS_LABEL.get(status, (status or "unknown").replace("_", " ").title())
    tone = STATUS_TONE.get(status, "low")
    return f'<span class="chip chip-{tone}">{esc(label)}</span>'


def stat(value, label: str) -> str:
    return f'<div class="stat"><strong>{esc(value)}</strong><span>{esc(label)}</span></div>'


MODULE_LABELS = {
    "identity": "Language Profile",
    "script": "Alphabet System",
    "phonology": "Phoneme Inventory",
    "prosody": "Prosody",
    "pronunciation": "Pronunciation Rules",
    "orthography": "Orthography & Normalization",
    "lexicon": "Headwords",
    "senses": "Senses",
    "multiword": "Multiword Units",
    "idioms": "Idioms",
    "noun_morphology": "Noun Morphology",
    "verb_morphology": "Verb Morphology",
    "derivation": "Derivation",
    "parts_of_speech": "Parts of Speech",
    "pronouns": "Pronouns",
    "function_words": "Function Words",
    "word_order": "Word Order",
    "clauses": "Clauses",
    "concepts": "Concepts",
    "pragmatics": "Registers & Pragmatics",
    "named_entities": "Named Entities",
    "numerals": "Numerals & Dates",
    "dialects": "Dialect Varieties",
    "generation": "Sentence Generation",
    "exceptions": "Irregular Forms",
    "sources": "Sources & References",
    "coverage": "Completeness Ledger",
}


def module_label(mod) -> str:
    key = mod.get("key") if isinstance(mod, dict) else None
    if key in MODULE_LABELS:
        return MODULE_LABELS[key]
    return (mod.get("name") or key or "").replace("-", " ").title()


# ---------------------------------------------------------------------- data

def load_library() -> dict:
    registry = read_json(os.path.join(ROOT, "data", "language-registry.json"), {}) or {}
    index = read_json(os.path.join(ROOT, "data", "language-packs.index.json"), {}) or {}
    architecture = read_json(os.path.join(ROOT, "data", "language-pack-architecture.json"), {}) or {}
    concepts = read_json(os.path.join(ROOT, "data", "concepts.json"), {}) or {}
    relations = read_json(os.path.join(ROOT, "data", "graph-relations.json"), {}) or {}

    modules = architecture.get("modules") or []
    by_code = {}
    for lang in registry.get("languages") or []:
        if isinstance(lang, dict) and lang.get("code"):
            by_code[lang["code"]] = dict(lang)
    for pack in index.get("packs") or []:
        if isinstance(pack, dict) and pack.get("code") and pack["code"] not in by_code:
            by_code[pack["code"]] = dict(pack)

    languages = []
    for code, lang in sorted(by_code.items(), key=lambda kv: kv[1].get("name") or kv[0]):
        pack_dir = os.path.join(ROOT, "packs", code)
        coverage = read_json(os.path.join(pack_dir, "coverage.json"), {}) or {}
        profile = read_json(os.path.join(pack_dir, "language-profile.json"), {}) or {}
        wiki = read_json(os.path.join(pack_dir, "sources", "wikipedia-grammar.json"), {}) or {}
        status_by_key = {}
        for entry in coverage.get("modules") or []:
            if isinstance(entry, dict) and entry.get("key"):
                status_by_key[entry["key"]] = entry.get("status") or "not_curated"

        module_pages = []
        for mod in modules:
            if not isinstance(mod, dict):
                continue
            key = mod.get("key")
            path = os.path.join(pack_dir, mod.get("category") or "", mod.get("name") or "", "index.json")
            record = read_json(path, None)
            module_pages.append({
                "key": key,
                "name": mod.get("name"),
                "label": module_label(mod),
                "category": mod.get("category"),
                "purpose": mod.get("purpose") or "",
                "status": status_by_key.get(key) or ((record or {}).get("status") if isinstance(record, dict) else None) or "not_curated",
                "records": (record or {}).get("records") if isinstance(record, dict) else None,
                "provenance": (record or {}).get("provenance") if isinstance(record, dict) else None,
                "review_required": (record or {}).get("review_required") if isinstance(record, dict) else None,
            })

        languages.append({
            "code": code,
            "name": lang.get("name") or code,
            "native": lang.get("nativeName") or lang.get("native_name") or "",
            "script": lang.get("script") or "",
            "scriptCode": lang.get("scriptCode") or "",
            "family": lang.get("family") or (profile.get("identity") or {}).get("language_family") or "",
            "direction": lang.get("direction") or "",
            "wordOrder": lang.get("wordOrder") or "",
            "status": lang.get("status") or coverage.get("overall_status") or "scaffold",
            "summary": lang.get("summary") or wiki.get("wikipedia_summary") or "",
            "grammar": lang.get("grammar") or wiki.get("grammar_features") or {},
            "wikipediaUrl": lang.get("wikipediaUrl") or "",
            "localWikipediaUrl": lang.get("localWikipediaUrl") or "",
            "sourceQuality": lang.get("sourceQuality") or wiki.get("source_status") or "",
            "audit": lang.get("nativeArticleAudit") or wiki.get("native_article_audit") or {},
            "sources": wiki.get("sources") or [],
            "retrieved": wiki.get("retrieved") or "",
            "limits": coverage.get("limits") or [],
            "modules": module_pages,
            "records": sum(len(m["records"]) for m in module_pages if isinstance(m["records"], list)),
            "curated": sum(1 for m in module_pages if m["status"] in ("curated", "complete")),
        })

    return {
        "languages": languages,
        "modules": modules,
        "concepts": concepts.get("concepts") or [],
        "relations": relations.get("relations") or [],
        "generated": index.get("updated") or registry.get("generated") or "",
    }


# -------------------------------------------------------------------- pages

def grammar_table(grammar) -> str:
    if not isinstance(grammar, dict) or not grammar:
        return '<p class="muted">No grammar features recorded for this language yet.</p>'
    rows = []
    notes = grammar.get("notes")
    for key, value in grammar.items():
        if key == "notes":
            continue
        rows.append(f"<tr><th>{esc(key.replace('_', ' ').title())}</th><td>{render_value(value)}</td></tr>")
    body = "".join(rows)
    out = f'<div class="table-wrap"><table class="kv"><tbody>{body}</tbody></table></div>'
    if isinstance(notes, list) and notes:
        out += '<ul class="notes">' + "".join(f"<li>{esc(n)}</li>" for n in notes) + "</ul>"
    return out


def render_value(value, depth: int = 0) -> str:
    """Render any JSON value without ever showing a Python repr."""
    if value is None or value == "":
        return '<span class="muted">—</span>'
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (int, float)):
        return esc(value)
    if isinstance(value, str):
        return esc(value)
    if isinstance(value, list):
        if not value:
            return '<span class="muted">—</span>'
        if all(not isinstance(x, (dict, list)) for x in value):
            return "<ul class=\"inline-list\">" + "".join(f"<li>{render_value(x, depth)}</li>" for x in value) + "</ul>"
        if depth >= 3:
            return '<span class="muted">—</span>'
        return "<ul class=\"inline-list\">" + "".join(f"<li>{render_value(x, depth + 1)}</li>" for x in value) + "</ul>"
    if isinstance(value, dict):
        if depth >= 3:
            return '<span class="muted">—</span>'
        items = "".join(
            f"<li><b>{esc(str(k).replace('_', ' ').title())}:</b> {render_value(v, depth + 1)}</li>"
            for k, v in value.items()
        )
        return f"<ul class=\"inline-list mini\">{items}</ul>"
    return esc(value)


def records_block(records) -> str:
    if not isinstance(records, list) or not records:
        return '<p class="muted">No records in this module yet.</p>'
    out = []
    for rec in records:
        if isinstance(rec, dict):
            rows = "".join(
                f"<tr><th>{esc(str(k).replace('_', ' ').title())}</th><td>{render_value(v)}</td></tr>"
                for k, v in rec.items()
            )
            out.append(f'<div class="table-wrap"><table class="kv"><tbody>{rows}</tbody></table></div>')
        else:
            out.append(f"<p>{render_value(rec)}</p>")
    return "".join(out)


def page_home(lib) -> str:
    langs = lib["languages"]
    total_records = sum(l["records"] for l in langs)
    docs = list_docs()
    body = f"""
<section class="hero">
  <div class="wrap">
    <p class="eyebrow">Open language knowledge · v{VERSION}</p>
    <h1>Every language, one pack,<br>sourced and inspectable.</h1>
    <p class="lede">{SITE_NAME} is a multilingual knowledge library. Each of the {len(langs)} languages is an independent pack: script, phonology, morphology, grammar, syntax, semantics, pragmatics, numerals and sourced research notes. Nothing here is a black box — every module says what it knows, where it came from and how far it can be trusted.</p>
    <div class="hero-actions">
      <a class="btn primary" href="languages/">Browse the languages</a>
      <a class="btn" href="modules/">See the module model</a>
    </div>
    <div class="stats">
      {stat(len(langs), "languages")}
      {stat(len(lib["modules"]), "modules per pack")}
      {stat(f"{total_records:,}", "knowledge records")}
      {stat(len(docs), "documents")}
    </div>
  </div>
</section>

<section class="wrap block">
  <div class="block-head">
    <h2>Languages</h2>
    <a class="more" href="languages/">All {len(langs)} →</a>
  </div>
  <div class="lang-grid">
    {''.join(lang_card(l) for l in langs)}
  </div>
</section>

<section class="wrap block">
  <div class="block-head">
    <h2>The module model</h2>
    <a class="more" href="modules/">Open →</a>
  </div>
  <p class="block-lede">Every pack is built from the same {len(lib["modules"])} modules, so two languages can be compared line by line instead of ad hoc.</p>
  <div class="chips">
    {''.join(f'<a class="chip chip-link" href="modules/{esc(slug(m.get("key") or m.get("name")))}.html">{esc(module_label(m))}</a>' for m in lib["modules"] if isinstance(m, dict))}
  </div>
</section>

<section class="wrap block">
  <div class="block-head">
    <h2>How the library is kept safe</h2>
  </div>
  <div class="cols">
    <article class="card"><h3>Static by design</h3><p>The site is plain HTML built from the pack JSON. There is no runtime engine, no API key and no network call, so a page can never fail because a service is down.</p></article>
    <article class="card"><h3>One pack, one edit</h3><p>Editing a single language means editing that pack's folder. The builder renders missing or malformed data as an empty state instead of failing the whole site.</p></article>
    <article class="card"><h3>Sources on the page</h3><p>Each language carries its Wikipedia research notes, retrieval date, source quality and the caveats that limit it. Verification status sits next to every record.</p></article>
  </div>
</section>
"""
    return layout("Home", body, root=".", section="/")


def lang_card(lang) -> str:
    return f"""<a class="lang-card" href="languages/{esc(lang['code'])}.html">
  <span class="lang-code">{esc(lang['code'])}</span>
  <strong>{esc(lang['name'])}</strong>
  <span class="lang-native" lang="{esc(lang['code'])}">{esc(lang['native'])}</span>
  <span class="lang-meta">{esc(lang['script'] or 'Script not recorded')} · {esc(lang['family'] or 'Family not recorded')}</span>
  {chip(lang['status'])}
</a>"""


def page_languages(lib) -> str:
    cards = "".join(lang_card(l) for l in lib["languages"])
    body = f"""
<section class="wrap page-head">
  <p class="eyebrow">Index</p>
  <h1>Languages</h1>
  <p class="lede">{len(lib['languages'])} registered packs. Each one is a folder of JSON in the repository, not a row in a database.</p>
  <input class="filter" id="langFilter" type="search" placeholder="Filter by name, script, family or code…" autocomplete="off">
</section>
<section class="wrap block">
  <div class="lang-grid" id="langGrid">{cards}</div>
  <p class="empty" id="langEmpty" hidden>No language matches that filter.</p>
</section>
"""
    return layout("Languages", body, root="..", section="/languages/")


def page_language(lang) -> str:
    mods = lang["modules"]
    seeded = sum(1 for m in mods if m["status"] in ("research_seeded", "profile_seeded"))
    toc = "".join(
        f'<a href="#m-{esc(slug(m["key"] or m["name"]))}">{esc(m.get("label") or m["name"])}</a>' for m in mods
    )
    sections = []
    for m in mods:
        anchor = f"m-{slug(m['key'] or m['name'])}"
        prov = m.get("provenance")
        prov_html = ""
        if isinstance(prov, list) and prov:
            links = "".join(
                f'<a href="{esc(p)}" rel="nofollow noopener">{esc(p)}</a>' if str(p).startswith("http") else f"<span>{esc(p)}</span>"
                for p in prov
            )
            prov_html = f'<p class="prov"><span>Sources</span> {links}</p>'
        review = ""
        if m.get("review_required"):
            review = '<p class="flag">Review required before this module is treated as settled.</p>'
        sections.append(f"""
<article class="module" id="{anchor}">
  <header class="module-head">
    <h3>{esc(m.get('label') or m['name'])}</h3>
    <span class="module-cat">{esc(m['category'])}</span>
    {chip(m['status'])}
  </header>
  <p class="module-purpose">{esc(m['purpose'])}</p>
  {records_block(m['records'])}
  {prov_html}
  {review}
</article>""")

    sources = ""
    if isinstance(lang["sources"], list) and lang["sources"]:
        items = []
        for s in lang["sources"]:
            if isinstance(s, dict):
                url = s.get("url") or s.get("link") or ""
                title = s.get("title") or s.get("name") or url
                note = s.get("note") or s.get("status") or ""
                items.append(
                    f'<li><a href="{esc(url)}" rel="nofollow noopener">{esc(title)}</a>'
                    + (f' <span class="muted">{esc(note)}</span>' if note else "")
                    + "</li>"
                )
            else:
                items.append(f"<li>{esc(s)}</li>")
        sources = '<ul class="sources">' + "".join(items) + "</ul>"
    else:
        sources = '<p class="muted">No sources recorded for this pack yet.</p>'

    audit = lang.get("audit") or {}
    audit_html = ""
    if isinstance(audit, dict) and audit:
        audit_html = (
            '<div class="callout"><strong>Native article audit</strong>'
            f'<p>{esc(audit.get("note") or audit.get("status") or "")}</p></div>'
        )

    limits = ""
    if lang["limits"]:
        limits = '<ul class="notes">' + "".join(f"<li>{esc(x)}</li>" for x in lang["limits"]) + "</ul>"

    body = f"""
<section class="wrap page-head lang-head">
  <nav class="crumbs"><a href="../languages/">Languages</a> / <span>{esc(lang['name'])}</span></nav>
  <div class="lang-title">
    <div>
      <h1>{esc(lang['name'])} <span class="native" lang="{esc(lang['code'])}">{esc(lang['native'])}</span></h1>
      <p class="lede">{esc(lang['script'] or 'Script not recorded')} · {esc(lang['family'] or 'Family not recorded')} · {esc(lang['direction'] or 'direction not recorded')}{(' · ' + esc(lang['wordOrder'])) if lang['wordOrder'] else ''}</p>
    </div>
    <div class="lang-badges">{chip(lang['status'])}<span class="chip chip-low">pack {esc(lang['code'])}</span></div>
  </div>
  <div class="stats stats-tight">
    {stat(len(mods), "modules")}
    {stat(lang['records'], "records")}
    {stat(lang['curated'], "curated")}
    {stat(seeded, "research seeded")}
  </div>
</section>

<section class="wrap block two-col">
  <div>
    <h2>Summary</h2>
    <p class="prose">{esc(lang['summary']) or 'No summary recorded for this pack yet.'}</p>
    {audit_html}
    <h2>Grammar features</h2>
    {grammar_table(lang['grammar'])}
    <h2>Sources</h2>
    <p class="muted">{('Retrieved ' + esc(lang['retrieved']) + '. ') if lang['retrieved'] else ''}{esc(lang['sourceQuality'])}</p>
    {sources}
    <p class="prov-links">
      {f'<a href="{esc(lang["wikipediaUrl"])}" rel="nofollow noopener">Wikipedia article</a>' if lang['wikipediaUrl'] else ''}
      {f' · <a href="{esc(lang["localWikipediaUrl"])}" rel="nofollow noopener">Local Wikipedia</a>' if lang['localWikipediaUrl'] else ''}
    </p>
    <h2>Limits</h2>
    {limits or '<p class="muted">No limits recorded.</p>'}
  </div>
  <aside class="toc">
    <p class="toc-title">Modules</p>
    {toc}
  </aside>
</section>

<section class="wrap block">
  <h2>Module detail</h2>
  <div class="modules">{''.join(sections)}</div>
</section>
"""
    return layout(f"{lang['name']}", body, root="..", section="/languages/",
                  description=f"{lang['name']} ({lang['native']}) language pack: grammar, modules, sources and limits.")


def page_modules(lib) -> str:
    rows = []
    for m in lib["modules"]:
        if not isinstance(m, dict):
            continue
        key = m.get("key") or m.get("name")
        covered = sum(1 for l in lib["languages"] for mm in l["modules"] if mm["key"] == m.get("key"))
        curated = sum(1 for l in lib["languages"] for mm in l["modules"] if mm["key"] == m.get("key") and mm["status"] in ("curated", "complete"))
        rows.append(
            f'<tr><td><a href="{esc(slug(key))}.html">{esc(module_label(m))}</a></td>'
            f'<td><span class="module-cat">{esc(m.get("category"))}</span></td>'
            f'<td>{esc(m.get("purpose"))}</td>'
            f'<td class="num">{covered}</td><td class="num">{curated}</td></tr>'
        )
    body = f"""
<section class="wrap page-head">
  <p class="eyebrow">Architecture</p>
  <h1>Modules</h1>
  <p class="lede">Every pack is built from the same {len(lib['modules'])} modules. A module is a folder with an <code>index.json</code> that states its purpose, its records, the verification status of each record and the sources behind it.</p>
</section>
<section class="wrap block">
  <div class="table-wrap"><table class="grid">
    <thead><tr><th>Module</th><th>Category</th><th>Purpose</th><th>Packs</th><th>Curated</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table></div>
</section>
"""
    return layout("Modules", body, root="..", section="/modules/")


def page_module(lib, module) -> str:
    key = module.get("key")
    rows = []
    for lang in lib["languages"]:
        for mm in lang["modules"]:
            if mm["key"] == key:
                count = len(mm["records"]) if isinstance(mm["records"], list) else 0
                rows.append(
                    f'<tr><td><a href="../languages/{esc(lang["code"])}.html">{esc(lang["name"])}</a></td>'
                    f'<td>{chip(mm["status"])}</td><td class="num">{count}</td></tr>'
                )
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../modules/">Modules</a> / <span>{esc(module_label(module))}</span></nav>
  <h1>{esc(module_label(module))}</h1>
  <p class="lede">{esc(module.get('purpose'))}</p>
  <p class="muted">Category: {esc(module.get('category'))} · key: <code>{esc(key)}</code></p>
</section>
<section class="wrap block">
  <div class="table-wrap"><table class="grid">
    <thead><tr><th>Language</th><th>Status</th><th>Records</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table></div>
</section>
"""
    return layout(module_label(module), body, root="..", section="/modules/")


def list_docs():
    docs_dir = os.path.join(ROOT, "docs")
    out = []
    if not os.path.isdir(docs_dir):
        return out
    for name in sorted(os.listdir(docs_dir)):
        if not name.endswith(".md"):
            continue
        text = read_text(os.path.join(docs_dir, name))
        title = next((l.lstrip("# ").strip() for l in text.splitlines() if l.startswith("# ")), name[:-3].replace("-", " ").title())
        out.append({"slug": name[:-3], "title": title, "text": strip_lead_heading(text)})
    return out


def page_docs(docs) -> str:
    cards = "".join(
        f'<a class="doc-card" href="{esc(d["slug"])}.html"><strong>{esc(d["title"])}</strong>'
        f'<span>{esc(d["slug"].replace("-", " "))}</span></a>'
        for d in docs
    )
    body = f"""
<section class="wrap page-head">
  <p class="eyebrow">Documentation</p>
  <h1>Docs</h1>
  <p class="lede">How the packs are structured, where the knowledge comes from and how to add a language.</p>
</section>
<section class="wrap block"><div class="doc-grid">{cards}</div></section>
"""
    return layout("Docs", body, root="..", section="/docs/")


def page_doc(doc) -> str:
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../docs/">Docs</a> / <span>{esc(doc['title'])}</span></nav>
  <h1>{esc(doc['title'])}</h1>
</section>
<section class="wrap block doc-body">{markdown(doc['text'])}</section>
"""
    return layout(doc["title"], body, root="..", section="/docs/")


def list_skills():
    base = os.path.join(ROOT, "skills")
    out = []
    if not os.path.isdir(base):
        return out
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name, "SKILL.md")
        if not os.path.exists(path):
            continue
        text = read_text(path)
        desc = ""
        m = re.search(r"^description:\s*(.+)$", text, re.M)
        if m:
            desc = m.group(1).strip().strip('"')
        title = next((l.lstrip("# ").strip() for l in text.splitlines() if l.startswith("# ")), name)
        files = sum(len(f) for _, _, f in os.walk(os.path.join(base, name)))
        out.append({"slug": name, "title": title, "description": desc, "text": strip_lead_heading(text), "files": files})
    return out


def page_skills(skills) -> str:
    cards = "".join(
        f'<a class="doc-card" href="{esc(s["slug"])}.html"><strong>{esc(s["title"])}</strong>'
        f'<span>{esc(s["files"])} files</span>'
        f'<p>{esc(s["description"][:180])}{"…" if len(s["description"]) > 180 else ""}</p></a>'
        for s in skills
    ) or '<p class="muted">No skills in the repository yet.</p>'
    body = f"""
<section class="wrap page-head">
  <p class="eyebrow">Repository skills</p>
  <h1>Skills</h1>
  <p class="lede">Reusable skill packs that live in this repository and are free to copy into any agent that reads <code>SKILL.md</code>.</p>
</section>
<section class="wrap block"><div class="doc-grid">{cards}</div></section>
"""
    return layout("Skills", body, root="..", section="/skills/")


def page_skill(skill) -> str:
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../skills/">Skills</a> / <span>{esc(skill['title'])}</span></nav>
  <h1>{esc(skill['title'])}</h1>
  <p class="lede">{esc(skill['description'])}</p>
  <p class="muted">{esc(skill['files'])} files · <code>skills/{esc(skill['slug'])}/</code></p>
</section>
<section class="wrap block doc-body">{markdown(skill['text'])}</section>
"""
    return layout(skill["title"], body, root="..", section="/skills/")


def page_about(lib) -> str:
    body = f"""
<section class="wrap page-head">
  <p class="eyebrow">About</p>
  <h1>What {SITE_NAME} is</h1>
  <p class="lede">An independent multilingual knowledge library. Every language is a self-contained pack of sourced research, kept in plain JSON in a public repository.</p>
</section>
<section class="wrap block doc-body">
  <h2>What is in a pack</h2>
  <p>Each of the {len(lib['languages'])} packs carries the same {len(lib['modules'])} modules: identity and locale, script, phonology and prosody, pronunciation, orthography, lexicon, senses, multiword units, idioms, noun and verb morphology, derivation, parts of speech, pronouns, function words, word order, clauses, concepts, registers, named entities, numerals and dates, dialect varieties, sentence generation, irregular forms, sources and a completeness ledger.</p>
  <h2>How to read a status</h2>
  <div class="table-wrap"><table class="kv"><tbody>
    <tr><th>Curated</th><td>The module has been reviewed against a grammar reference and, where possible, a native speaker.</td></tr>
    <tr><th>Partially curated</th><td>Some records are reviewed, others are still source-derived placeholders.</td></tr>
    <tr><th>Research seeded</th><td>Records are paraphrased from cited public sources. They are a starting point, not a complete description.</td></tr>
    <tr><th>Profile seeded</th><td>Only identity metadata is present.</td></tr>
    <tr><th>Not curated</th><td>Nothing recorded yet.</td></tr>
  </tbody></table></div>
  <h2>What this is not</h2>
  <p>It is not a translation service and it is not a finished grammar. There is no machine-translation engine in this project: the site is a library you read, and the data is what other tools can build on. Wikipedia is used as a discovery source with paraphrased notes and links; every operational rule still needs a grammar reference and review.</p>
  <h2>Using the data</h2>
  <p>The packs are plain JSON under <code>packs/&lt;language-code&gt;/</code> and the machine-readable index is <code>data/language-registry.json</code>. Anything you build can read them directly, and the site is regenerated with <code>python3 tools/build_library_site.py</code>.</p>
</section>
"""
    return layout("About", body, root=".", section="/about.html")


def page_404() -> str:
    body = """
<section class="wrap page-head">
  <h1>Page not found</h1>
  <p class="lede">That page is not in the library. Try the language index instead.</p>
  <p><a class="btn primary" href="/languages/">Browse languages</a></p>
</section>
"""
    return layout("Not found", body, root="")


# ------------------------------------------------------------------- assets

CSS = """
:root{--bg:#fbfbfd;--panel:#fff;--ink:#151726;--muted:#5f6478;--line:#e4e6ef;--indigo:#4f46e5;--teal:#0d9488;--coral:#f97316;--good:#0f766e;--mid:#b45309;--low:#5f6478;--radius:14px}
@media (prefers-color-scheme:dark){:root{--bg:#0d0f1a;--panel:#141728;--ink:#eef0f8;--muted:#9aa1bb;--line:#262a40;--indigo:#8b87ff;--teal:#2dd4bf;--coral:#fb923c;--good:#2dd4bf;--mid:#fbbf24;--low:#9aa1bb}}
:root[data-theme="dark"]{--bg:#0d0f1a;--panel:#141728;--ink:#eef0f8;--muted:#9aa1bb;--line:#262a40;--indigo:#8b87ff;--teal:#2dd4bf;--coral:#fb923c;--good:#2dd4bf;--mid:#fbbf24;--low:#9aa1bb}
:root[data-theme="light"]{--bg:#fbfbfd;--panel:#fff;--ink:#151726;--muted:#5f6478;--line:#e4e6ef;--indigo:#4f46e5;--teal:#0d9488;--coral:#f97316;--good:#0f766e;--mid:#b45309;--low:#5f6478}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif}
a{color:var(--indigo);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1120px;margin:0 auto;padding:0 24px}
.skip{position:absolute;left:-999px}
.skip:focus{left:12px;top:12px;background:var(--panel);padding:8px 12px;z-index:9}
.site-head{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.head-inner{display:flex;align-items:center;gap:24px;height:64px}
.brand{display:flex;align-items:center;gap:10px;color:var(--ink);font-weight:700;letter-spacing:-.01em}
.brand em{display:block;font:400 11px/1.2 ui-sans-serif,system-ui;color:var(--muted);font-style:normal;letter-spacing:.02em}
.site-nav{display:flex;gap:18px;margin-left:auto;font-size:14px}
.site-nav a{color:var(--muted)}
.site-nav a.on,.site-nav a:hover{color:var(--ink)}
.head-tools{display:flex;gap:8px;align-items:center}
button{font:inherit;cursor:pointer;border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:9px;padding:6px 10px;font-size:13px}
kbd{border:1px solid var(--line);border-radius:4px;padding:0 4px;font-size:11px;color:var(--muted)}
.hero{padding:72px 0 40px;border-bottom:1px solid var(--line);background:radial-gradient(900px 320px at 12% -10%,color-mix(in srgb,var(--indigo) 16%,transparent),transparent),radial-gradient(700px 300px at 88% 0%,color-mix(in srgb,var(--teal) 14%,transparent),transparent)}
.eyebrow{margin:0 0 10px;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--coral);font-weight:700}
h1{font-size:clamp(30px,4.4vw,50px);line-height:1.08;letter-spacing:-.025em;margin:0 0 16px}
h2{font-size:22px;letter-spacing:-.015em;margin:36px 0 12px}
h3{font-size:17px;margin:0 0 8px}
.lede{font-size:17px;color:var(--muted);max-width:70ch;margin:0 0 22px}
.hero-actions{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 30px}
.btn{display:inline-block;border:1px solid var(--line);border-radius:10px;padding:10px 16px;background:var(--panel);color:var(--ink);font-weight:600;font-size:14px}
.btn.primary{background:var(--indigo);border-color:var(--indigo);color:#fff}
.btn:hover{text-decoration:none;transform:translateY(-1px)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:8px 0 0}
.stats-tight{grid-template-columns:repeat(auto-fit,minmax(120px,1fr));margin-top:20px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:14px 16px}
.stat strong{display:block;font-size:24px;letter-spacing:-.02em}
.stat span{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}
.block{padding:44px 0}
.block-head{display:flex;align-items:baseline;justify-content:space-between;gap:16px}
.block-head h2{margin:0 0 16px}
.block-lede{color:var(--muted);margin:0 0 18px;max-width:70ch}
.more{font-size:14px}
.lang-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
.lang-card{display:flex;flex-direction:column;gap:4px;background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px;color:var(--ink);transition:.15s}
.lang-card .chip{align-self:flex-start}
.lang-card:hover{text-decoration:none;border-color:color-mix(in srgb,var(--indigo) 45%,var(--line));transform:translateY(-2px)}
.lang-card strong{font-size:17px}
.lang-code{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--coral);font-weight:700}
.lang-native{font-size:15px;color:var(--muted)}
.lang-meta{font-size:12px;color:var(--muted);margin-bottom:8px}
.chip{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;border-radius:999px;padding:3px 9px;border:1px solid var(--line);color:var(--low);background:color-mix(in srgb,var(--low) 8%,transparent)}
.chip-good{color:var(--good);border-color:color-mix(in srgb,var(--good) 35%,var(--line));background:color-mix(in srgb,var(--good) 10%,transparent)}
.chip-mid{color:var(--mid);border-color:color-mix(in srgb,var(--mid) 35%,var(--line));background:color-mix(in srgb,var(--mid) 10%,transparent)}
.chip-link{text-transform:none;letter-spacing:0;font-weight:600;font-size:13px;color:var(--ink);margin:0 6px 6px 0}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:18px}
.card p{margin:0;color:var(--muted);font-size:14px}
.page-head{padding:44px 0 10px}
.crumbs{font-size:13px;color:var(--muted);margin-bottom:14px}
.lang-title{display:flex;justify-content:space-between;gap:20px;align-items:flex-start;flex-wrap:wrap}
.lang-title h1{margin:0 0 6px}
.native{font-weight:400;color:var(--muted);font-size:.62em}
.lang-badges{display:flex;gap:8px;padding-top:8px}
.two-col{display:grid;grid-template-columns:minmax(0,1fr) 240px;gap:40px;align-items:start}
.toc{position:sticky;top:88px;border-left:1px solid var(--line);padding-left:16px;font-size:13px;max-height:70vh;overflow:auto}
.toc-title{font-size:11px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);margin:0 0 8px}
.toc a{display:block;padding:3px 0;color:var(--muted)}
.toc a:hover{color:var(--ink)}
.prose{max-width:72ch}
.table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--panel);margin:0 0 14px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:9px 13px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child th,tr:last-child td{border-bottom:0}
table.kv th{width:210px;color:var(--muted);font-weight:600;background:color-mix(in srgb,var(--line) 30%,transparent)}
table.grid thead th{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
td.num{text-align:right;font-variant-numeric:tabular-nums}
table.nested{border:1px solid var(--line);border-radius:8px;font-size:13px}
table.nested th{width:auto;background:none;color:var(--muted);font-weight:600}
ul.inline-list{margin:0;padding-left:16px}
ul.mini{list-style:none;padding:0}
ul.mini li{margin:2px 0}
ul.mini ul.mini{margin-left:12px}
.modules{display:grid;gap:14px}
.module{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:18px}
.module-head{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:6px}
.module-head h3{margin:0}
.module-cat{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.module-purpose{color:var(--muted);margin:0 0 12px;font-size:14px}
.prov{font-size:12px;color:var(--muted);margin:10px 0 0;display:flex;gap:8px;flex-wrap:wrap;word-break:break-all}
.prov span{text-transform:uppercase;letter-spacing:.1em;font-size:10px}
.flag{font-size:13px;color:var(--mid);margin:8px 0 0}
.notes{margin:0;padding-left:18px;color:var(--muted);font-size:14px}
.notes li{margin:4px 0}
.sources{padding-left:18px;font-size:14px}
.callout{border-left:3px solid var(--teal);background:color-mix(in srgb,var(--teal) 8%,transparent);padding:12px 16px;border-radius:0 10px 10px 0;margin:14px 0}
.callout p{margin:4px 0 0;color:var(--muted);font-size:14px}
.muted{color:var(--muted)}
.filter{width:100%;max-width:460px;padding:10px 14px;border-radius:10px;border:1px solid var(--line);background:var(--panel);color:var(--ink);font:inherit}
.empty{color:var(--muted);padding:20px 0}
.doc-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.doc-card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px;color:var(--ink);display:flex;flex-direction:column;gap:4px}
.doc-card:hover{text-decoration:none;border-color:color-mix(in srgb,var(--indigo) 45%,var(--line))}
.doc-card span{font-size:12px;color:var(--muted)}
.doc-card p{font-size:13px;color:var(--muted);margin:6px 0 0}
.doc-body > *{max-width:78ch}
.doc-body h1,.doc-body h2,.doc-body h3{letter-spacing:-.015em}
.doc-body pre{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px;overflow:auto;font-size:13px}
.doc-body code{background:color-mix(in srgb,var(--line) 45%,transparent);padding:1px 5px;border-radius:4px;font-size:.92em}
.doc-body pre code{background:none;padding:0}
.doc-body blockquote{border-left:3px solid var(--indigo);margin:14px 0;padding:2px 16px;color:var(--muted)}
.site-foot{border-top:1px solid var(--line);margin-top:40px;padding:28px 0;font-size:13px;color:var(--muted)}
.foot-inner{display:flex;justify-content:space-between;gap:24px;flex-wrap:wrap}
.foot-inner p{max-width:60ch;margin:0}
.search-panel{position:fixed;inset:0;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(6px);z-index:50;padding:10vh 24px}
.search-box{display:flex;gap:8px;max-width:640px;margin:0 auto}
.search-box input{flex:1;padding:14px 16px;border-radius:12px;border:1px solid var(--line);background:var(--panel);color:var(--ink);font:inherit}
.search-results{list-style:none;max-width:640px;margin:12px auto;padding:0}
.search-results li a{display:block;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:11px 14px;margin-bottom:6px;color:var(--ink)}
.search-results small{color:var(--muted);display:block}
@media (max-width:820px){.two-col{grid-template-columns:1fr}.toc{display:none}.site-nav{display:none}.head-inner{gap:12px}}
"""

JS = """
(function(){
  var root=document.documentElement;
  var saved=localStorage.getItem('pg-theme');
  if(saved){root.setAttribute('data-theme',saved);}
  document.querySelectorAll('.theme-toggle').forEach(function(b){
    b.addEventListener('click',function(){
      var now=root.getAttribute('data-theme');
      var next=now==='dark'?'light':(now==='light'?'dark':(window.matchMedia('(prefers-color-scheme: dark)').matches?'light':'dark'));
      root.setAttribute('data-theme',next);
      localStorage.setItem('pg-theme',next);
    });
  });
  var filter=document.getElementById('langFilter');
  if(filter){
    var cards=[].slice.call(document.querySelectorAll('#langGrid .lang-card'));
    var empty=document.getElementById('langEmpty');
    filter.addEventListener('input',function(){
      var q=filter.value.trim().toLowerCase(),shown=0;
      cards.forEach(function(c){
        var hit=c.textContent.toLowerCase().indexOf(q)>-1;
        c.style.display=hit?'':'none'; if(hit)shown++;
      });
      if(empty)empty.hidden=shown>0;
    });
  }
  var panel=document.getElementById('searchPanel'),input=document.getElementById('searchInput'),list=document.getElementById('searchResults');
  var index=null;
  function open(){ if(!panel)return; panel.hidden=false; input.focus(); load(); }
  function close(){ if(panel)panel.hidden=true; }
  function load(){
    if(index)return;
    fetch((location.pathname.indexOf('/languages/')>-1||location.pathname.indexOf('/modules/')>-1||location.pathname.indexOf('/docs/')>-1||location.pathname.indexOf('/skills/')>-1?'../':'')+'data/library.json')
      .then(function(r){return r.json()}).then(function(d){index=d.items||[]}).catch(function(){index=[]});
  }
  document.querySelectorAll('.search-open').forEach(function(b){b.addEventListener('click',open)});
  document.querySelectorAll('.search-close').forEach(function(b){b.addEventListener('click',close)});
  document.addEventListener('keydown',function(e){
    if(e.key==='/'&&document.activeElement.tagName!=='INPUT'){e.preventDefault();open();}
    if(e.key==='Escape')close();
  });
  if(input){
    input.addEventListener('input',function(){
      if(!index)return;
      var q=input.value.trim().toLowerCase();
      list.innerHTML='';
      if(!q)return;
      index.filter(function(it){return (it.t+' '+it.d).toLowerCase().indexOf(q)>-1}).slice(0,12).forEach(function(it){
        var li=document.createElement('li');
        var a=document.createElement('a');
        a.href=(it.href.indexOf('/')===0?'..'+it.href:it.href);
        a.innerHTML='<strong>'+it.t+'</strong><small>'+it.d+'</small>';
        li.appendChild(a);list.appendChild(li);
      });
    });
  }
})();
"""

MARK = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32">
<rect width="32" height="32" rx="8" fill="#4f46e5"/>
<path d="M8 22V10h3l3 6 3-6h3v12h-2.6v-7.4L14.4 21h-1.8L9.6 14.6V22z" fill="#fff"/>
<circle cx="23" cy="21.4" r="2.2" fill="#f97316"/>
</svg>"""


def main() -> None:
    lib = load_library()
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)

    write("index.html", page_home(lib))
    write("languages/index.html", page_languages(lib))
    for lang in lib["languages"]:
        write(f"languages/{lang['code']}.html", page_language(lang))
    write("modules/index.html", page_modules(lib))
    for m in lib["modules"]:
        if isinstance(m, dict):
            write(f"modules/{slug(m.get('key') or m.get('name'))}.html", page_module(lib, m))

    docs = list_docs()
    write("docs/index.html", page_docs(docs))
    for doc in docs:
        write(f"docs/{doc['slug']}.html", page_doc(doc))

    skills = list_skills()
    write("skills/index.html", page_skills(skills))
    for s in skills:
        write(f"skills/{s['slug']}.html", page_skill(s))

    write("about.html", page_about(lib))
    write("404.html", page_404())

    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    write("assets/style.css", CSS)
    write("assets/app.js", JS)
    write("assets/mark.svg", MARK)

    items = []
    for lang in lib["languages"]:
        items.append({"t": f"{lang['name']} — {lang['native']}", "d": f"Language pack · {lang['script']} · {lang['status']}", "href": f"/languages/{lang['code']}.html"})
    for m in lib["modules"]:
        if isinstance(m, dict):
            items.append({"t": module_label(m), "d": f"Module · {m.get('category')}", "href": f"/modules/{slug(m.get('key') or m.get('name'))}.html"})
    for doc in docs:
        items.append({"t": doc["title"], "d": "Document", "href": f"/docs/{doc['slug']}.html"})
    for s in skills:
        items.append({"t": s["title"], "d": "Skill", "href": f"/skills/{s['slug']}.html"})
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    write("data/library.json", json.dumps({"items": items}, ensure_ascii=False))

    urls = ["/", "/languages/", "/modules/", "/docs/", "/skills/", "/about.html"]
    urls += [f"/languages/{l['code']}.html" for l in lib["languages"]]
    urls += [f"/modules/{slug(m.get('key') or m.get('name'))}.html" for m in lib["modules"] if isinstance(m, dict)]
    urls += [f"/docs/{d['slug']}.html" for d in docs]
    urls += [f"/skills/{s['slug']}.html" for s in skills]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>https://polyglotarium.pages.dev{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: https://polyglotarium.pages.dev/sitemap.xml\n")

    pages = sum(len(files) for _, _, files in os.walk(OUT))
    print(f"built {pages} files into dist/ · {len(lib['languages'])} languages · {len(lib['modules'])} modules · {len(docs)} docs · {len(skills)} skills")


if __name__ == "__main__":
    main()
