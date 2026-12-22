#!/usr/bin/env python3
"""Build the Polyglotarium site — a static coding library rendered from the skill folder.

    python3 tools/build_site.py

Reads   skills/coding-master/**  (SKILL.md, README.md, manifest.json, references,
                                 language/sutra, scripts, tools, tests, evals)
Writes  dist/

The builder is defensive: a missing or malformed file renders as an empty state on
that page instead of failing the build, so editing one reference can never take the
site down.
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mdrender  # noqa: E402
import search_index  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "coding-master")
OUT = os.path.join(ROOT, "dist")
SITE = "Polyglotarium"
TAGLINE = "The coding knowledge library"
REPO = "https://github.com/galeoindus/polyglotarium"
VERSION = Path(ROOT, "VERSION").read_text(encoding="utf-8").strip() if os.path.exists(os.path.join(ROOT, "VERSION")) else "0.0.0"
SKILL_VERSION = VERSION


# --------------------------------------------------------------------------- io

def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def read_text(path) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeError):
        return ""


def read_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return default


SITE_URL = "https://polyglotarium.pages.dev"


def page_url(rel: str) -> str:
    """The public URL of a written file: index.html is the directory URL."""
    rel = rel.replace(os.sep, "/")
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    if rel == "index.html":
        return "/"
    return "/" + rel


def write(rel: str, body: str) -> None:
    if rel.endswith(".html") and "</head>" in body:
        # One canonical URL and one share URL per page, added here so every
        # template (site layout, app layout and any future one) gets them.
        url = SITE_URL + page_url(rel)
        tags = (f'<link rel="canonical" href="{url}">\n'
                f'<meta property="og:url" content="{url}">\n')
        if 'name="robots"' not in body:
            pass
        body = body.replace("</head>", tags + "</head>", 1)
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body)


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")


def rel_files(base: str, pattern=None):
    found = []
    if not os.path.isdir(base):
        return found
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name)
        if not os.path.isfile(path):
            continue
        if pattern and not name.endswith(pattern):
            continue
        found.append(name)
    return found



def strip_lead_heading(text: str) -> str:
    lines = strip_front_matter(text).split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and lines[0].startswith("# "):
        lines.pop(0)
    return "\n".join(lines).lstrip("\n")


# ------------------------------------------------------------------- markdown

def strip_front_matter(text: str) -> str:
    text = text.replace("\r\n", "\n")
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4:]
    return text.lstrip("\n")


def title_of(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback.replace("-", " ").title()


def h2s(text: str):
    """Return real level-two headings, excluding examples inside fenced code."""
    lines = []
    in_fence = False
    fence_char = None
    fence_len = 0
    for line in text.replace("\r\n", "\n").splitlines():
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)
            if not in_fence:
                in_fence, fence_char, fence_len = True, marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence, fence_char, fence_len = False, None, 0
            continue
        if not in_fence:
            lines.append(line)
    clean = "\n".join(lines)
    return [m.group(1).strip() for m in re.finditer(r"^##\s+(.+)$", clean, re.M)]


def split_poster(text: str):
    """Pull the `## Poster` table out of a reference so it can render as a card strip."""
    m = re.search(r"^##\s+Poster\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if not m:
        return [], text
    rows = []
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line.startswith("|") or re.match(r"^\|[\s:|-]+\|$", line):
            continue
        cells = mdrender.split_cells(line)
        if len(cells) < 2 or not cells[0] or cells[0].lower() == "fact":
            continue
        rows.append((cells[0], cells[1]))
    return rows, text[:m.start()] + text[m.end():]


def markdown(text: str, heading_ids: bool = True) -> str:
    return mdrender.render(text, heading_ids=heading_ids)


# -------------------------------------------------------------------- layout

NAV = [
    ("/", "Home"),
    ("/languages/", "Languages"),
    ("/frameworks/", "Frameworks"),
    ("/playbooks/", "Playbooks"),
    ("/sutra/", "Sutra"),
    ("/tools/", "Tools"),
    ("/doom/", "Doom"),
    ("/evals/", "Evals"),
    ("/docs/", "Docs"),
]

ICON_PATHS = {
    "home": '<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    "languages": '<path d="m8 6-5 6 5 6M16 6l5 6-5 6M14 4l-4 16"/>',
    "frameworks": '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5M3 16l9 5 9-5"/>',
    "playbooks": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21z"/><path d="M4 5v16M8 7h8M8 11h8"/>',
    "sutra": '<path d="M12 3 20 6v5c0 5-3.4 8-8 10-4.6-2-8-5-8-10V6z"/><path d="m8.5 12 2.3 2.3 4.8-5"/>',
    "tools": '<path d="M14.5 6.5a5 5 0 0 0-6.8 6.8L3 18l3 3 4.7-4.7a5 5 0 0 0 6.8-6.8L14 13l-3-3z"/><path d="m15 5 4-2 2 2-2 4"/>',
    "doom": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H18a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H9l-5 3z"/><path d="M8 9h8M8 13h5"/>',
    "docs": '<path d="M6 3h8l5 5v13H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>',
    "search": '<circle cx="10.8" cy="10.8" r="6.6"/><path d="m16 16 4.5 4.5"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"/>',
    "arrow-up-right": '<path d="M7 17 17 7M7 7h10v10"/>',
    "spark": '<path d="m12 3 1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7z"/><path d="m19 16 .8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>',
    "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v7c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12v7c0 1.7 3.6 3 8 3s8-1.3 8-3v-7"/>',
    "send": '<path d="m22 2-7 20-4-9-9-4z"/><path d="M22 2 11 13"/>',
    "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
}

def icon_svg(name: str, css_class: str = "") -> str:
    path = ICON_PATHS.get(name, ICON_PATHS["spark"])
    klass = f' class="{esc(css_class)}"' if css_class else ""
    return f'<svg{klass} width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{path}</svg>'


def layout(title: str, body: str, root: str = ".", description: str = "", section: str = "",
           noindex: bool = False) -> str:
    nav = "".join(
        f'<a href="{root}{href}"{" class=\"on\" aria-current=\"page\"" if href == section else ""}>{icon_svg(label.lower())}<span>{esc(label)}</span></a>'
        for href, label in NAV
    )
    desc = esc(description or f"{SITE} — {TAGLINE}. Language references, playbooks, defect rules and tooling for people who write and fix software.")
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · {SITE}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{esc(title)} · {SITE}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE_URL}/assets/icon-512.png">
<meta name="twitter:card" content="summary">
{f'<meta name="robots" content="noindex">' if noindex else ''}
<meta name="color-scheme" content="light dark">
<link rel="stylesheet" href="{root}/assets/style.css?v={VERSION}">
<link rel="icon" href="{root}/assets/mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}/assets/icon-192.png">
<link rel="manifest" href="{root}/manifest.webmanifest">
<meta name="theme-color" content="#070b14">
</head>
<body class="site-shell">
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-inner">
    <a class="brand" href="{root}/" aria-label="Polyglotarium home">
      <img src="{root}/assets/mark.svg" alt="" width="26" height="26">
      <span class="brand-name"><b>Polyglotarium</b><em>Engineering reference</em></span>
    </a>
    <nav class="site-nav" aria-label="Primary navigation">{nav}</nav>
    <div class="head-tools">
      <button class="search-open search-head" type="button" aria-label="Search Polyglotarium" aria-haspopup="dialog" aria-expanded="false" aria-controls="searchPanel">{icon_svg("search")}<span>Search</span><kbd>⌘K</kbd></button>
      <button class="theme-toggle" type="button" aria-label="Toggle light and dark theme" aria-pressed="false">{icon_svg("sun")}<span class="sr-only">Toggle theme</span></button>
    </div>
  </div>
</header>
<main id="main" tabindex="-1">{body}</main>
<footer class="site-foot">
  <div class="wrap foot-inner">
    <div><a class="foot-brand" href="{root}/">Polyglotarium <span>v{VERSION}</span></a><p>{esc(TAGLINE)}. Built for careful, verifiable engineering work.</p></div>
    <p class="foot-links"><a href="{root}/languages/">Languages</a><a href="{root}/frameworks/">Frameworks</a><a href="{root}/playbooks/">Playbooks</a><a href="{root}/sutra/">Sutra</a><a href="{root}/tools/">Tools</a><a href="{root}/doom/">Doom</a><a href="{root}/evals/">Evals</a><a href="{root}/docs/">Docs</a><a href="{root}/about.html">About</a><a href="{REPO}">Source</a></p>
  </div>
</footer>
<div class="palette" id="searchPanel" hidden>
  <div class="palette-box" role="dialog" aria-modal="true" aria-labelledby="paletteTitle" aria-describedby="paletteDescription">
    <div class="palette-top"><div><p class="section-kicker">LOCAL REFERENCE SEARCH</p><h2 id="paletteTitle">Find something specific.</h2></div><button class="palette-close search-close" type="button" aria-label="Close search">Esc</button></div>
    <label class="sr-only" for="searchInput">Search all references and tools</label>
    <div class="palette-input-wrap">{icon_svg("search")}<input id="searchInput" type="text" role="combobox" aria-expanded="true" aria-haspopup="listbox" aria-label="Search references, playbooks and tools" aria-controls="searchResults" aria-autocomplete="list" placeholder="Try ownership, credential leakage, EADDRINUSE…" autocomplete="off" spellcheck="false"></div>
    <p class="palette-description" id="paletteDescription">Searches document text in your browser. Use lang:, pb:, rule:, tool: or doc: to narrow results.</p>
    <ul id="searchResults" class="palette-results" role="listbox" aria-labelledby="paletteTitle"></ul>
    <p class="sr-only" id="searchStatus" role="status" aria-live="polite"></p>
    <div class="palette-hint"><span>↑↓ Navigate</span><span>↵ Open result</span><span>Esc Close</span></div>
  </div>
</div>
<script src="{root}/assets/app.js?v={VERSION}" defer></script>
</body>
</html>
"""


def stat(value, label: str) -> str:
    return f'<div class="stat"><strong>{esc(value)}</strong><span>{esc(label)}</span></div>'


SEV_TONE = {"high": "high", "med": "mid", "medium": "mid", "low": "low"}


def sev_chip(sev: str) -> str:
    tone = SEV_TONE.get((sev or "").lower(), "low")
    return f'<span class="chip chip-{tone}">{esc((sev or "—").upper())}</span>'


# ---------------------------------------------------------------------- data

def load_languages():
    base = os.path.join(SKILL, "references", "languages")
    out = []
    for name in rel_files(base, ".md"):
        if name.startswith("00-") or name == "ALL-LANGUAGES.md":
            continue
        text = read_text(os.path.join(base, name))
        key = name[:-3]
        out.append({
            "key": key,
            "title": title_of(text, key),
            "sections": h2s(text),
            "text": text,
            "size": len(text),
        })
    return sorted(out, key=lambda x: x["title"].lower())


def load_playbooks():
    base = os.path.join(SKILL, "references", "core")
    out = []
    for name in rel_files(base, ".md"):
        text = read_text(os.path.join(base, name))
        key = name[:-3]
        first = ""
        for line in strip_front_matter(text).splitlines():
            if line.strip() and not line.startswith("#") and not line.startswith("|"):
                first = line.strip()
                break
        out.append({
            "key": key,
            "title": title_of(text, key),
            "lede": re.sub(r"[*`]", "", first).replace("[", "").replace("]", ""),
            "sections": h2s(text),
            "text": text,
        })
    return sorted(out, key=lambda x: x["key"])


def parse_sutra(path: str):
    text = read_text(path)
    file_lang = ""
    m = re.search(r'^language\s+"?([^"\n]+)"?', text, re.M)
    if m:
        file_lang = m.group(1).strip()
    rules = []
    for block in re.finditer(r"rule\s+([A-Za-z0-9_]+)\s*\{(.*?)\n\}", text, re.S):
        name, body = block.group(1), block.group(2)
        sev = re.search(r"severity\s+([A-Za-z]+)", body)
        msg = re.search(r'message\s+"([^"]*)"', body)
        fix = re.search(r'fix\s+"([^"]*)"', body)
        cond = [l.strip() for l in body.splitlines() if re.match(r"^\s*(when|and|unless|any|all)\b", l)]
        rules.append({
            "name": name,
            "severity": (sev.group(1) if sev else "med").lower(),
            "message": msg.group(1) if msg else "",
            "fix": fix.group(1) if fix else "",
            "condition": " ".join(cond),
        })
    return {"file": os.path.basename(path), "language": file_lang, "rules": rules}


def load_sutra():
    base = os.path.join(SKILL, "language", "sutra")
    groups = [parse_sutra(os.path.join(base, "rules", n)) for n in rel_files(os.path.join(base, "rules"), ".sutra")]
    spec = read_text(os.path.join(base, "SPEC.md"))
    readme = read_text(os.path.join(base, "README.md"))
    return {"groups": groups, "spec": spec, "readme": readme,
            "total": sum(len(g["rules"]) for g in groups)}


def load_tools():
    py = []
    for name in rel_files(os.path.join(SKILL, "scripts", "py"), ".py"):
        text = read_text(os.path.join(SKILL, "scripts", "py", name))
        doc = ""
        m = re.search(r'"""(.+?)"""', text, re.S)
        if m:
            doc = " ".join(m.group(1).split())
        elif text.startswith("#!"):
            for line in text.splitlines()[1:]:
                if line.startswith("#"):
                    doc = line.lstrip("# ").strip()
                    break
        py.append({"name": name, "doc": doc, "lines": len(text.splitlines())})
    rust = []
    for name in rel_files(os.path.join(SKILL, "tools", "rust", "src", "bin"), ".rs"):
        text = read_text(os.path.join(SKILL, "tools", "rust", "src", "bin", name))
        doc = ""
        for line in text.splitlines():
            if line.strip().startswith("//!"):
                doc = line.strip()[3:].strip()
                break
        rust.append({"name": name[:-3], "doc": doc, "lines": len(text.splitlines())})
    tsv = read_text(os.path.join(SKILL, "tools", "rust", "rules", "defects.tsv"))
    tsv_rows = len([l for l in tsv.splitlines() if l.strip() and not l.startswith("#")])
    return {"py": py, "rust": rust, "rust_readme": read_text(os.path.join(SKILL, "tools", "rust", "README.md")),
            "defect_rules": tsv_rows}


def load_evals():
    data = read_json(os.path.join(SKILL, "evals", "evals.json"), {}) or {}
    return data.get("evals") or [], data.get("notes") or ""


def load_rule_blocks():
    """Each rule as its own editable text block, for the playground."""
    base = os.path.join(SKILL, "language", "sutra", "rules")
    out = []
    if not os.path.isdir(base):
        return out
    for name in sorted(n for n in os.listdir(base) if n.endswith(".sutra")):
        text = read_text(os.path.join(base, name))
        parts = re.split(r"(?m)^(?=rule\s+\w+\s*\{)", text)
        for part in parts:
            m = re.match(r"rule\s+(\w+)\s*\{", part.strip())
            if not m:
                continue
            block = part.strip()
            sev = re.search(r"^\s*severity\s+(\w+)", block, re.M)
            lang = re.search(r"^\s*language\s+(\S+)", block, re.M)
            msg = re.search(r'^\s*message\s+"([^"]*)"', block, re.M)
            out.append({
                "id": m.group(1),
                "severity": (sev.group(1) if sev else "med"),
                "language": (lang.group(1).strip('"') if lang else "*"),
                "message": (msg.group(1) if msg else ""),
                "file": name,
                "text": block,
            })
    return out


def load_diffs():
    return read_json(os.path.join(SKILL, "language", "sutra", "diffs.json"), []) or []


def load_manifest():
    return read_json(os.path.join(SKILL, "manifest.json"), {}) or {}


def inventory():
    counts = {}
    for root, dirs, files in os.walk(SKILL):
        rel = os.path.relpath(root, SKILL)
        rel = "." if rel == "." else rel
        counts[rel] = len([f for f in files])
    return counts


# -------------------------------------------------------------------- pages

def page_home(langs, playbooks, sutra, tools, evals) -> str:
    lang_cards = "".join(
        f'<a class="lang-card" href="languages/{esc(l["key"])}.html">'
        f'<strong>{esc(l["title"])}</strong>'
        f'<span class="lang-meta">{esc(len(l["sections"]))} sections</span></a>'
        for l in langs[:12]
    )
    play_cards = "".join(
        f'<a class="doc-card" href="playbooks/{esc(p["key"])}.html">'
        f'<strong>{esc(p["title"])}</strong>'
        f'<span>{esc(len(p["sections"]))} sections</span>'
        f'<p>{esc(clip(p["lede"], 130))}</p></a>'
        for p in playbooks[:6]
    )
    body = f"""
<section class="hero hero-home">
  <div class="wrap hero-layout">
    <div class="hero-main">
      <p class="eyebrow">The independent engineering knowledge system</p>
      <h1>Engineering knowledge.<br><span class="gradient-text">Ready when you need it.</span></h1>
      <p class="lede">A structured reference for people who build, debug and secure software. Explore 60 language guides, 14 practical playbooks and 91 defect rules — with source trails that keep the work verifiable.</p>
      <div class="hero-actions">
        <a class="btn primary" href="languages/">{icon_svg("code")}Explore the library</a>
        <a class="btn secondary" href="doom/">{icon_svg("spark")}Ask Doom</a>
      </div>
      <button class="hero-search search-open" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="searchPanel">
        <span class="search-symbol">{icon_svg("search")}</span>
        <span class="hero-search-copy"><strong>Search the entire library</strong><small>Find languages, patterns, defects, tools and documentation</small></span>
        <kbd>⌘ K</kbd>
      </button>
      <div class="hero-assurance"><span class="assurance-check">✓</span> Local-first reference <i></i> No account required <i></i> Source-linked knowledge</div>
    </div>
    <div class="hero-visual" aria-label="Preview of the Polyglotarium knowledge search interface">
      <div class="visual-top">
        <div class="visual-brand"><span class="visual-brand-mark">{icon_svg("spark")}</span> Knowledge workspace</div>
        <span class="visual-status">Library indexed</span>
      </div>
      <div class="visual-query">{icon_svg("search")}<span>How do I diagnose a memory leak in a service?</span></div>
      <div class="visual-result">
        <span class="visual-result-icon">{icon_svg("languages")}</span>
        <div><strong>Language reference · Rust</strong><p>Ownership, lifetimes, allocation patterns and profiling guidance in one structured guide.</p><div class="visual-result-meta"><span>Reference guide</span><span>Source-linked</span></div></div>
      </div>
      <div class="visual-result">
        <span class="visual-result-icon">{icon_svg("playbooks")}</span>
        <div><strong>Engineering playbook · Debugging</strong><p>A repeatable investigation path: reproduce, isolate, measure, verify and document.</p><div class="visual-result-meta"><span>Playbook</span><span>Practical steps</span></div></div>
      </div>
      <div class="visual-result">
        <span class="visual-result-icon">{icon_svg("sutra")}</span>
        <div><strong>Defect rule · Resource lifecycle</strong><p>Signals and checks for resources that remain alive beyond their useful scope.</p><div class="visual-result-meta"><span>Quality rule</span><span>Severity mapped</span></div></div>
      </div>
      <div class="visual-bottom"><span>One question. Multiple relevant paths.</span><strong>Explore evidence →</strong></div>
    </div>
  </div>
</section>

<div class="wrap"><div class="stats-band" aria-label="Library statistics">
  {stat(len(langs), "language references")}
  {stat(len(playbooks), "engineering playbooks")}
  {stat(sutra["total"], "defect and quality rules")}
  {stat("Local", "Doom knowledge search")}
</div></div>

<section class="wrap block">
  <div class="block-head"><h2>Where to start</h2><a class="more" href="docs/">How the library works</a></div>
  <p class="block-lede">Four ways in, depending on what you already know about the problem.</p>
  <div class="feature-grid">
    <a class="feature-card" href="languages/">
      <span class="feature-icon">{icon_svg("languages")}</span>
      <span class="feature-count">{len(langs)} references</span>
      <h3>Language guides</h3>
      <p>Toolchain, idioms, the defects that language keeps producing, a debugging session and a review checklist.</p>
      <span class="feature-link">Browse languages</span>
    </a>
    <a class="feature-card" href="playbooks/">
      <span class="feature-icon">{icon_svg("frameworks")}</span>
      <span class="feature-count">{len(playbooks)} playbooks</span>
      <h3>Engineering playbooks</h3>
      <p>The failures that are not about one language: debugging method, testing, profiling, concurrency, secrets, review.</p>
      <span class="feature-link">Open playbooks</span>
    </a>
    <a class="feature-card" href="sutra/">
      <span class="feature-icon">{icon_svg("sutra")}</span>
      <span class="feature-count">{sutra["total"]} rules</span>
      <h3>Defect rules</h3>
      <p>A declarative rule language: the shape of the defect, how bad it is, and the change that removes it.</p>
      <span class="feature-link">Read the rules</span>
    </a>
    <a class="feature-card" href="agent/">
      <span class="feature-icon">{icon_svg("doom")}</span>
      <span class="feature-count">Local knowledge search</span>
      <h3>Doom assistant</h3>
      <p>Search the complete library, extract relevant passages and follow every answer back to its source.</p>
      <span class="feature-link">Open Doom</span>
    </a>
  </div>
</section>

<section class="wrap router-section">
  <div class="block-head"><h2>Describe the problem</h2></div>
  <p class="block-lede">Paste the error or the task. The router names the playbook and the language reference to open. It runs in this page.</p>
  <div class="router router-modern">
    <label for="routerInput">What went wrong?</label>
    <textarea id="routerInput" aria-label="Describe the problem or coding task" placeholder="e.g. Segmentation fault in a C++ worker thread — or: audit this third-party APK — or: the test suite got slow after the cache change"></textarea>
    <div class="router-controls">
      <button class="btn primary" id="routerGo" type="button">Find the route</button>
      <span class="muted" style="font-size:var(--t1)">Ctrl / ⌘ + Enter</span>
    </div>
    <div class="router-symptoms">
      <span class="muted">Symptom</span>
      <button class="pill" type="button" data-symptom="error" aria-pressed="false">An error</button>
      <button class="pill" type="button" data-symptom="test" aria-pressed="false">A failing test</button>
      <button class="pill" type="button" data-symptom="slow" aria-pressed="false">Slow</button>
      <button class="pill" type="button" data-symptom="security" aria-pressed="false">Security</button>
      <button class="pill" type="button" data-symptom="review" aria-pressed="false">Review</button>
      <button class="pill" type="button" data-symptom="apk" aria-pressed="false">An APK</button>
    </div>
    <div class="router-out" id="routerOut"><p>Paste an error, a task or a file name above, or pick a symptom.</p></div>
  </div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Languages</h2><a class="more" href="languages/">All {len(langs)}</a></div>
  <p class="block-lede">Every reference carries the same parts in the same order, so you can jump to the one you need.</p>
  <div class="lang-grid">{lang_cards}</div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Playbooks</h2><a class="more" href="playbooks/">All {len(playbooks)}</a></div>
  <p class="block-lede">When the problem is not the language, it is usually one of these.</p>
  <div class="doc-grid">{play_cards}</div>
</section>

<section class="wrap">
  <div class="closing-panel">
    <div>
      <p class="section-kicker">DOOM · LOCAL KNOWLEDGE</p>
      <h2>Ask Doom. See the evidence.</h2>
      <p>Doom searches Polyglotarium’s own local reference library and shows the passages behind each result. No external AI API is required.</p>
    </div>
    <a class="btn primary" href="doom/">Open Doom</a>
  </div>
</section>
"""
    return layout("Home", body, root=".", section="/",
                  description=f"A working reference for people who fix software: {len(langs)} language references, {len(playbooks)} playbooks, {sutra['total']} defect rules and the tooling that checks them.")


def app_layout(title: str, body: str, description: str = "") -> str:
    """A minimal shell for the agent workspace: header only, no site footer."""
    nav = "".join(
        f'<a href="../{href.lstrip("/")}"{" class=\"on\" aria-current=\"page\"" if href == "/doom/" else ""}>{icon_svg(label.lower())}<span>{esc(label)}</span></a>'
        for href, label in NAV
    )
    desc = esc(description or "Ask the Polyglotarium library a question and see the passages the answer came from.")
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · {SITE}</title>
<meta name="description" content="{desc}">
<meta name="color-scheme" content="light dark">
<meta property="og:title" content="{esc(title)} · {SITE}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="../assets/style.css?v={VERSION}">
<link rel="icon" href="../assets/mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../assets/icon-192.png">
<link rel="manifest" href="../manifest.webmanifest">
<meta name="theme-color" content="#070b14">
</head>
<body>
<a class="skip" href="#thread">Skip to the conversation</a>
<header class="site-head">
  <div class="wrap head-inner">
    <a class="brand" href="../" aria-label="Polyglotarium home">
      <img src="../assets/mark.svg" alt="" width="26" height="26">
      <span class="brand-name"><b>Polyglotarium</b><em>Engineering reference</em></span>
    </a>
    <nav class="site-nav" aria-label="Primary navigation">{nav}</nav>
    <div class="head-tools">
      <button class="search-open search-head" type="button" aria-label="Search Polyglotarium" aria-haspopup="dialog" aria-expanded="false" aria-controls="searchPanel">{icon_svg("search")}<span>Search</span><kbd>⌘K</kbd></button>
      <button class="theme-toggle" type="button" aria-label="Toggle light and dark theme" aria-pressed="false">{icon_svg("sun")}<span class="sr-only">Toggle theme</span></button>
    </div>
  </div>
</header>
{body}
<div class="palette" id="searchPanel" hidden>
  <div class="palette-box" role="dialog" aria-modal="true" aria-labelledby="paletteTitle">
    <div class="palette-top"><div><p class="section-kicker">Search</p><h2 id="paletteTitle">Find something specific.</h2></div><button class="palette-close search-close" type="button" aria-label="Close search">Esc</button></div>
    <label class="sr-only" for="searchInput">Search all references and tools</label>
    <div class="palette-input-wrap">{icon_svg("search")}<input id="searchInput" type="text" role="combobox" aria-expanded="true" aria-haspopup="listbox" aria-label="Search references, playbooks and tools" aria-controls="searchResults" aria-autocomplete="list" placeholder="Try ownership, credential leakage, EADDRINUSE…" autocomplete="off" spellcheck="false"></div>
    <ul id="searchResults" class="palette-results" role="listbox" aria-labelledby="paletteTitle"></ul>
    <p class="sr-only" id="searchStatus" role="status" aria-live="polite"></p>
    <div class="palette-hint"><span>↑↓ Navigate</span><span>↵ Open</span><span>Esc Close</span></div>
  </div>
</div>
<script src="../assets/app.js?v={VERSION}" defer></script>
</body>
</html>
"""


def page_agent(langs, playbooks, sutra) -> str:
    """The document workspace: a rail of sources, a thread, a sources panel."""
    rail_langs = "".join(
        f'<a class="rail-item" href="../languages/{esc(l["key"])}.html"><i></i><span>{esc(l["title"])}</span></a>'
        for l in langs[:8]
    )
    rail_plays = "".join(
        f'<a class="rail-item" href="../playbooks/{esc(p["key"])}.html"><i></i><span>{esc(p["title"])}</span></a>'
        for p in playbooks[:5]
    )
    body = f"""
<main id="main" class="app" tabindex="-1">

  <div class="app-head">
    <div>
      <h1>Ask the library</h1>
      <p>Grounded in the reference documents. Every claim carries the passage it came from.</p>
    </div>
    <div class="app-head-actions">
      <button type="button" id="agentNew">New question</button>
      <button type="button" id="agentSources" aria-pressed="true">Sources</button>
    </div>
  </div>

  <aside class="app-rail" aria-label="Documents in this workspace">
    <div class="rail-head">
      <h2>Workspace</h2>
      <p>{len(langs)} references · {len(playbooks)} playbooks · {sutra["total"]} rules</p>
    </div>
    <div class="rail-search">
      <label class="sr-only" for="railFilter">Filter documents</label>
      <input id="railFilter" type="search" placeholder="Filter documents…" autocomplete="off">
    </div>
    <div class="rail-group">
      <h3>Languages</h3>
      {rail_langs}
    </div>
    <div class="rail-group">
      <h3>Playbooks</h3>
      {rail_plays}
    </div>
    <p class="rail-foot">Polyglotarium v{VERSION}. All {len(langs)} languages and {len(playbooks)} playbooks are indexed. The full list is in <a href="../languages/">the library</a>. Before enabling command execution, read the <a href="../docs/trust-model.html">trust model</a>.</p>
  </aside>

  <section class="thread" id="thread" aria-label="Conversation">
    <div class="thread-inner">

      <div class="turn turn-user">
        <p>Why does Rust reject a borrow here, and what is the smallest change that fixes it?</p>
      </div>

      <div class="turn">
        <div class="answer">
          <p>The compiler is rejecting the program because one value is borrowed immutably and then borrowed mutably while the first borrow is still alive. Rust allows any number of shared references (<code>&amp;T</code>) <em>or</em> exactly one mutable reference (<code>&amp;mut T</code>) to the same data at a time, never both.<a class="cite" href="#s1" aria-label="Citation 1: Rust, Ownership and borrowing">1</a></p>
          <h3>The smallest fix</h3>
          <p>End the shared borrow before you take the mutable one. Usually that means moving the read into its own statement, or taking the value you need out of the shared borrow first.</p>
          <pre><code>let mut v = vec![1, 2, 3];
let first = v[0];        // Copy out the value, borrow ends here
v.push(4);               // Now the mutable borrow is legal</code></pre>
          <p>If the value cannot be copied, restructure so the two borrows do not overlap, or use interior mutability (<code>Cell</code>, <code>RefCell</code>, or a lock) when the shared-reference shape is the one you actually need.<a class="cite" href="#s2" aria-label="Citation 2: Rust, Debugging">2</a></p>
          <h3>How to read the error</h3>
          <p><code>E0502</code> is this exact case: cannot borrow as mutable because it is also borrowed as immutable. The note under the error names the line where the first borrow started and the line where it is last used — the fix is to shorten that span.<a class="cite" href="#s3" aria-label="Citation 3: Rust, Error decoder">3</a></p>
          <div class="answer-meta">
            <button type="button" class="source-chip" id="sourceChip">3 sources</button>
            <span>Read from the reference library · no model call</span>
          </div>
        </div>
      </div>

      <div class="turn turn-user">
        <p>And if it is a <code>RefCell</code> panic instead?</p>
      </div>

      <div class="turn">
        <div class="answer">
          <p>Then the failure moved from compile time to run time. <code>RefCell</code> checks the same rule dynamically and panics with <code>already borrowed: BorrowMutError</code> when a mutable borrow is requested while a shared one is alive.<a class="cite" href="#s4" aria-label="Citation 4: Rust, Common tasks">4</a></p>
          <p>The panic message does not name the first borrow, so the fastest route is a backtrace: <code>RUST_BACKTRACE=1</code> on the failing test, then look for the frame that holds the outstanding <code>Ref</code>.<a class="cite" href="#s5" aria-label="Citation 5: Rust, Debugging">5</a></p>
          <div class="answer-meta">
            <button type="button" class="source-chip" id="sourceChip2">2 sources</button>
            <span>Read from the reference library · no model call</span>
          </div>
        </div>
      </div>

    </div>
  </section>

  <aside class="sources" aria-label="Sources used in this answer">
    <h2>Sources</h2>
    <a class="source-row" id="s1" href="../languages/rust.html"><span class="cite">1</span><b>Rust — Ownership and borrowing</b><small>references/languages/rust.md</small><p>“Multiple shared references or one mutable reference to the same data at a time; never both.”</p></a>
    <a class="source-row" id="s2" href="../languages/rust.html"><span class="cite">2</span><b>Rust — Interior mutability</b><small>references/languages/rust.md</small><p>“Cell, RefCell and the lock types move the borrow check to run time.”</p></a>
    <a class="source-row" id="s3" href="../languages/rust.html"><span class="cite">3</span><b>Rust — Error decoder</b><small>references/languages/rust.md</small><p>“E0502: cannot borrow as mutable because it is also borrowed as immutable.”</p></a>
    <a class="source-row" id="s4" href="../languages/rust.html"><span class="cite">4</span><b>Rust — Common tasks</b><small>references/languages/rust.md</small><p>“A RefCell panic reads already borrowed: BorrowMutError.”</p></a>
    <a class="source-row" id="s5" href="../playbooks/debugging-playbook.html"><span class="cite">5</span><b>Debugging playbook</b><small>references/core/debugging-playbook.md</small><p>“Turn the panic into a backtrace before you theorise about the cause.”</p></a>
  </aside>

  <div class="composer">
    <div class="composer-inner">
      <form class="composer-box" id="agentForm">
        <label class="sr-only" for="agentInput">Ask a question about the library</label>
        <textarea id="agentInput" rows="1" placeholder="Ask about a language, an error, or a rule…"></textarea>
        <button class="composer-send" type="submit" aria-label="Send">↵</button>
      </form>
      <p class="composer-note">This page is the interface, with a worked example. It answers from the library files and shows the passage behind each claim.</p>
    </div>
  </div>

</main>
<script>
(function () {{
  var form = document.getElementById('agentForm');
  var input = document.getElementById('agentInput');
  var thread = document.querySelector('.thread-inner');
  if (form && input && thread) {{
    form.addEventListener('submit', function (e) {{
      e.preventDefault();
      var text = input.value.trim();
      if (!text) return;
      var turn = document.createElement('div');
      turn.className = 'turn turn-user';
      var p = document.createElement('p');
      p.textContent = text;
      turn.appendChild(p);
      thread.appendChild(turn);
      input.value = '';
      var note = document.createElement('div');
      note.className = 'turn';
      note.innerHTML = '<div class="answer"><p>This build ships the interface and one worked example. Connect it to the library index to answer new questions, or open <a href="../languages/">the reference</a> for this topic.</p></div>';
      thread.appendChild(note);
      note.scrollIntoView({{ behavior: 'smooth', block: 'end' }});
    }});
  }}
  var filter = document.getElementById('railFilter');
  if (filter) {{
    filter.addEventListener('input', function () {{
      var q = filter.value.toLowerCase();
      document.querySelectorAll('.rail-item').forEach(function (a) {{
        a.style.display = a.textContent.toLowerCase().indexOf(q) === -1 ? 'none' : '';
      }});
    }});
  }}
  var sources = document.querySelector('.sources');
  var toggle = document.getElementById('agentSources');
  if (toggle && sources) {{
    toggle.addEventListener('click', function () {{
      var hidden = sources.style.display === 'none';
      sources.style.display = hidden ? '' : 'none';
      toggle.setAttribute('aria-pressed', hidden ? 'true' : 'false');
    }});
  }}
  document.querySelectorAll('.source-chip').forEach(function (b) {{
    b.addEventListener('click', function () {{
      if (sources && getComputedStyle(sources).display === 'none') {{
        sources.style.display = '';
        if (toggle) toggle.setAttribute('aria-pressed', 'true');
      }}
      var first = sources && sources.querySelector('.source-row');
      if (first) first.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
    }});
  }});
}})();
</script>
"""
    return app_layout("Ask the library", body,
                      description="Ask the Polyglotarium library a question and see the passages the answer came from.")


def page_language_inventory(langs) -> str:
    """A compact, source-derived inventory of every language pack."""
    rows = []
    total_chars = 0
    total_sections = 0
    total_links = 0
    for lang in langs:
        text = lang.get("text", "")
        sections = h2s(text)
        chars = len(text)
        links = len(re.findall(r"https?://", text))
        total_chars += chars
        total_sections += len(sections)
        total_links += links
        rows.append(
            f'<tr><td><a href="../languages/{esc(lang["key"])}.html">{esc(lang["title"])}</a></td>'
            f'<td class="num">{len(sections)}</td><td class="num">{chars:,}</td>'
            f'<td class="num">{links}</td><td>{esc(", ".join(sections[1:]))}</td></tr>'
        )
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="index.html">Docs</a> / <span>Language pack inventory</span></nav>
  <h1>Language pack inventory</h1>
  <p class="lede">A source-derived navigation and size report for all {len(langs)} language references. It records the actual section headings and document size; it is not a claim-level factual verification.</p>
  <p class="lede">{total_sections:,} sections · {total_chars:,} source characters · {total_links:,} URL occurrences</p>
</section>
<section class="wrap block doc-body">
  <div class="table-wrap"><table><thead><tr><th>Language</th><th>Sections</th><th>Characters</th><th>URL occurrences</th><th>Section map</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
  <p>URL occurrences are counted from source text, not independently checked for reachability or authority. The structural audit checks required sections, manifest coverage and primary-source link presence. Version-sensitive claims and code examples still need individual review against official documentation and supported toolchains.</p>
</section>
"""
    return layout("Language pack inventory", body, root="..", section="/docs/")


def page_languages(langs) -> str:
    cards = "".join(
        f'<a class="lang-card" href="{esc(l["key"])}.html">'
        f'<strong>{esc(l["title"])}</strong>'
        f'<span class="lang-meta">{esc(", ".join(l["sections"][1:4]))}</span></a>'
        for l in langs
    )
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../">Home</a> / <span>Languages</span></nav>
  <h1>Language references</h1>
  <p class="lede">{len(langs)} languages, each with the same parts in the same order: the toolchain commands, the idioms that matter, the defects that language keeps producing, and its own debugging and review sections. Read the one for your stack before you touch the code — it costs less than a wrong fix.</p>
  <p class="lede"><a href="../docs/language-pack-inventory.html">Open the complete section-by-section language pack inventory →</a></p>
  <label class="sr-only" for="langFilter">Filter language references</label>
  <input class="filter" id="langFilter" type="search" aria-label="Filter language references" placeholder="Filter by language or section…" autocomplete="off">
</section>
<section class="wrap block">
  <div class="lang-grid" id="langGrid">{cards}</div>
  <p class="empty" id="langEmpty" hidden>No language matches that filter.</p>
</section>
"""
    return layout("Languages", body, root="..", section="/languages/",
                  description=f"{len(langs)} programming-language references: toolchain, idioms, top defects, debugging and review checklist.")


def strip_para(html_fragment: str) -> str:
    """A poster value is inline text: drop the paragraph wrapper markdown adds."""
    frag = html_fragment.strip()
    if frag.startswith("<p>") and frag.endswith("</p>") and frag.count("<p>") == 1:
        return frag[3:-4]
    return frag


def page_language(lang, langs) -> str:
    idx = [l["key"] for l in langs].index(lang["key"])
    prev_l = langs[idx - 1] if idx > 0 else None
    next_l = langs[idx + 1] if idx + 1 < len(langs) else None
    poster_rows, body_text = split_poster(strip_lead_heading(lang["text"]))
    if poster_rows:
        poster = ('<section class="wrap poster-wrap" id="poster"><div class="poster">' + "".join(
            f'<div class="poster-cell"><span>{esc(k)}</span><strong>{strip_para(markdown(v, heading_ids=False))}</strong></div>'
            for k, v in poster_rows) + "</div></section>")
    else:
        poster = ""
    toc = "".join(f'<a href="#{esc(slug(sec))}">{esc(sec)}</a>' for sec in lang["sections"] if sec.lower() != "poster")
    nav = ""
    if prev_l or next_l:
        nav = '<nav class="pager" aria-label="Previous and next language">' + (
            f'<a class="prev" href="{esc(prev_l["key"])}.html">← {esc(prev_l["title"])}</a>' if prev_l else "<span></span>"
        ) + (
            f'<a class="next" href="{esc(next_l["key"])}.html">{esc(next_l["title"])} →</a>' if next_l else "<span></span>"
        ) + "</nav>"
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../languages/">Languages</a> / <span>{esc(lang['title'])}</span></nav>
  <h1>{esc(lang['title'])}</h1>
  <p class="muted" style="font-size:14px">{esc(len(lang['sections']))} sections · <code>references/languages/{esc(lang['key'])}.md</code> · <a href="{REPO}/blob/main/skills/coding-master/references/languages/{esc(lang['key'])}.md">edit on GitHub</a></p>
  <p class="muted" style="font-size:14px;max-width:62ch">Version numbers and tool behaviour change. The sources this page was checked against are listed at the end; re-check anything version-specific against your own toolchain before you rely on it.</p>
</section>
{poster}
<section class="wrap block two-col">
  <div class="doc-body">{markdown(body_text)}</div>
  <aside class="toc" aria-label="On this page"><p class="toc-title">On this page</p>{toc or '<span class="muted">—</span>'}</aside>
</section>
<section class="wrap">{nav}</section>
"""
    return layout(lang["title"], body, root="..", section="/languages/",
                  description=f"{lang['title']} reference: toolchain, idioms, top defects, debugging and a review checklist.")


def clip(text: str, limit: int) -> str:
    """Trim to a word boundary so a card never ends mid-word."""
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:.-")
    return cut + "…"


def page_playbooks(playbooks) -> str:
    cards = "".join(
        f'<a class="doc-card" href="{esc(p["key"])}.html"><strong>{esc(p["title"])}</strong>'
        f'<span>{esc(len(p["sections"]))} sections</span>'
        f'<p>{esc(clip(p["lede"], 150))}</p></a>'
        for p in playbooks
    )
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../">Home</a> / <span>Playbooks</span></nav>
  <h1>Playbooks</h1>
  <p class="lede">{len(playbooks)} playbooks for the failures that are not about one language: debugging, defect classes, testing, profiling, concurrency, security, review, archives, porting, build systems and APK analysis.</p>
</section>
<section class="wrap block"><div class="doc-grid">{cards}</div></section>
"""
    return layout("Playbooks", body, root="..", section="/playbooks/")


def page_playbook(pb, playbooks) -> str:
    idx = [p["key"] for p in playbooks].index(pb["key"])
    prev_p = playbooks[idx - 1] if idx > 0 else None
    next_p = playbooks[idx + 1] if idx + 1 < len(playbooks) else None
    toc = "".join(f'<a href="#{esc(slug(s))}">{esc(s)}</a>' for s in pb["sections"])
    nav = ""
    if prev_p or next_p:
        nav = '<nav class="pager">' + (
            f'<a class="prev" href="{esc(prev_p["key"])}.html">← {esc(prev_p["title"])}</a>' if prev_p else "<span></span>"
        ) + (
            f'<a class="next" href="{esc(next_p["key"])}.html">{esc(next_p["title"])} →</a>' if next_p else "<span></span>"
        ) + "</nav>"
    body_text = strip_lead_heading(pb["text"])
    # The opening paragraph is shown as the lede, so drop it from the body.
    first_break = body_text.find("\n\n")
    if first_break != -1 and body_text[:first_break].strip() and not body_text[:first_break].lstrip().startswith(("#", "|", "```")):
        body_text = body_text[first_break + 2:]
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../playbooks/">Playbooks</a> / <span>{esc(pb['title'])}</span></nav>
  <h1>{esc(pb['title'])}</h1>
  <p class="lede">{esc(pb['lede'])}</p>
  <p class="muted" style="font-size:14px"><code>references/core/{esc(pb['key'])}.md</code> · <a href="{REPO}/blob/main/skills/coding-master/references/core/{esc(pb['key'])}.md">edit on GitHub</a></p>
</section>
<section class="wrap block two-col">
  <div class="doc-body">{markdown(body_text)}</div>
  <aside class="toc"><p class="toc-title">On this page</p>{toc or '<span class="muted">—</span>'}</aside>
</section>
<section class="wrap block">{nav}</section>
"""
    return layout(pb["title"], body, root="..", section="/playbooks/")


def demote_h1(text: str) -> str:
    """Shift a document's leading H1 down to H2 so a page keeps one H1."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        if line.startswith("# "):
            lines[i] = "#" + line
        break
    return "\n".join(lines)


def page_sutra(sutra, diffs) -> str:
    groups_html = []
    for g in sutra["groups"]:
        rows = "".join(
            f'<tr id="{esc(slug(r["name"]))}"><td><code>{esc(r["name"])}</code></td><td>{sev_chip(r["severity"])}</td>'
            f'<td>{esc(r["message"])}</td><td>{esc(r["fix"])}</td></tr>'
            for r in g["rules"]
        )
        groups_html.append(f"""
<article class="module">
  <header class="module-head">
    <h3>{esc(g["file"])}</h3>
    <span class="module-cat">{esc(g["language"] or "all languages")}</span>
    <span class="chip chip-low">{len(g["rules"])} rules</span>
  </header>
  <div class="table-wrap"><table class="grid rules">
    <thead><tr><th>Rule</th><th>Severity</th><th>What it catches</th><th>The fix</th></tr></thead>
    <tbody>{rows}</tbody>
  </table></div>
</article>""")
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../">Home</a> / <span>Sutra</span></nav>
  <h1>Sutra</h1>
  <p class="lede">A small declarative language for defects: conditions, negation, thresholds and a fix for every finding. {sutra["total"]} rules across {len(sutra["groups"])} files, checked by a grammar so a broken rule fails loudly instead of silently matching nothing.</p>
  <div class="stats stats-tight">
    {stat(sutra["total"], "rules")}
    {stat(len(sutra["groups"]), "rule files")}
    {stat(sum(1 for g in sutra["groups"] for r in g["rules"] if r["severity"] == "high"), "high severity")}
  </div>
</section>
<section class="wrap block doc-body">
  <h2>How a rule reads</h2>
  <pre><code>rule hardcoded_credential {{
  severity high
  message "A credential appears to be hardcoded."
  fix "Move it to an environment variable or a secret manager, and rotate whatever was committed."
  when line matches /(?i)(api[_-]?key|secret|password)\\s*[:=]\\s*["'][^"']{{8,}}["']/
  unless line matches /(getenv|process\\.env|ENV\\[|System\\.getenv|os\\.environ)/
}}</code></pre>
  <p>Every rule states three things: the shape of the defect, how bad it is, and the change that removes it. A finding nobody can act on is noise, so a rule without a fix is not a rule.</p>
</section>
<section class="wrap block">
  <div class="block-head"><h2>Before and after</h2><a class="more" href="diffs.html">All {len(diffs)} cards →</a></div>
  <p class="block-lede">A rule tells you what is wrong. These show the line that causes it and the line that removes it.</p>
</section>

<section class="wrap block">
  <h2>The rules</h2>
  <p class="block-lede">Filter by rule name, message or language.</p>
  <input class="filter" id="ruleFilter" type="search" aria-label="Filter Sutra rules" placeholder="Filter the {sutra['total']} rules…" autocomplete="off">
  <p class="empty" id="ruleEmpty" hidden>No rule matches that filter.</p>
  <div class="modules">{''.join(groups_html)}</div>
</section>
<section class="wrap block doc-body">
  <h2>Specification</h2>
  {markdown(demote_h1(strip_front_matter(sutra["spec"])))}
</section>
"""
    return layout("Sutra", body, root="..", section="/sutra/",
                  description=f"Sutra: {sutra['total']} defect rules with severity, message and fix.")



def page_diffs(diffs) -> str:
    cards = []
    for d in diffs:
        cards.append(f"""
<article class="diff-card">
  <header class="module-head">
    <h2>{esc(d.get('title'))}</h2>
    <span class="module-cat">{esc(d.get('lang'))}</span>
    <span class="chip chip-low">{esc(d.get('rule'))}</span>
  </header>
  <p class="module-purpose" style="font-family:inherit">{esc(d.get('why'))}</p>
  <div class="diff-cols">
    <div class="diff-side bad"><p class="diff-label">Before</p><pre><code>{esc(d.get('bad'))}</code></pre></div>
    <div class="diff-side good"><p class="diff-label">After</p><pre><code>{esc(d.get('good'))}</code></pre></div>
  </div>
</article>""")
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../sutra/">Sutra</a> / <span>Before and after</span></nav>
  <h1>Before and after</h1>
  <p class="lede">{len(diffs)} defects from the rule set, each with the code that causes it and the code that removes it. Every card names the rule that catches it, so you can run the scanner and see the same finding.</p>
</section>
<section class="wrap block"><div class="modules">{''.join(cards)}</div></section>
"""
    return layout("Before and after", body, root="..", section="/sutra/",
                  description="Defect and fix, side by side, for the most common Sutra findings.")



def page_playground(langs) -> str:
    lang_opts = "".join(f'<option value="{esc(l["key"])}">{esc(l["title"])}</option>' for l in langs)
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../">Home</a> / <span>Playground</span></nav>
  <h1>Try a rule on your own code</h1>
  <p class="lede">Paste code, pick a rule, edit the rule, watch the findings change. The engine runs in this page — no server, no upload, nothing leaves your machine.</p>
</section>
<section class="wrap block">
  <div class="play-grid">
    <div class="play-pane">
      <div class="pane-head">
        <label for="playCode">Code</label>
        <select id="playExample" aria-label="Load an example"></select>
      </div>
      <textarea id="playCode" aria-label="Sutra source code" spellcheck="false" placeholder="paste code here"></textarea>
      <div class="pane-foot">
        <label class="muted" for="playLang" style="font-size:12px">Language</label>
        <select id="playLang" aria-label="Language"><option value="">any</option>{lang_opts}</select>
      </div>
    </div>
    <div class="play-pane">
      <div class="pane-head">
        <label for="playRuleText">Rule</label>
        <select id="playRule" aria-label="Pick a rule"></select>
      </div>
      <textarea id="playRuleText" aria-label="Sutra rule definition" spellcheck="false" placeholder="rule name {{ … }}"></textarea>
      <p class="pane-foot muted" id="playRuleMeta" style="font-size:12.5px"></p>
    </div>
    <div class="play-pane">
      <div class="pane-head">
        <label>Findings</label>
        <span class="chip" id="playCount">—</span>
      </div>
      <div id="playFindings" class="play-findings"></div>
    </div>
  </div>
</section>
<section class="wrap block doc-body">
  <h2>What this proves</h2>
  <p>The same rule files the command line reads are parsed and evaluated here by <code>sutra.js</code>, a small port of the engine. It is checked against the Python engine on every case in <code>language/sutra/tests/cases.json</code>, so a rule cannot behave one way in the browser and another way in CI.</p>
  <p>Every rule carries a severity, a message and the fix. A rule that only says "this is bad" is not a rule — it is noise.</p>
</section>
<script src="../assets/sutra.js"></script>
<script src="../assets/playground.js" defer></script>
"""
    return layout("Playground", body, root="..", section="/playground/",
                  description="Run the Sutra defect rules on your own code, in the browser.")


def page_tools(tools, sutra) -> str:
    py_rows = "".join(
        f'<tr><td><code>scripts/py/{esc(t["name"])}</code></td><td>{esc(t["doc"])}</td><td class="num">{t["lines"]}</td></tr>'
        for t in tools["py"]
    )
    rust_rows = "".join(
        f'<tr><td><code>{esc(t["name"])}</code></td><td>{esc(t["doc"] or "—")}</td><td class="num">{t["lines"]}</td></tr>'
        for t in tools["rust"]
    )
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../">Home</a> / <span>Tools</span></nav>
  <h1>Tools</h1>
  <p class="lede">The skill ships its own instruments so a claim can be checked instead of believed: a scanner, a triage report, a repo map, an APK analyser and a grammar checker for the rule language.</p>
</section>
<section class="wrap block">
  <h2>Python scripts</h2>
  <p class="block-lede">Standard library only. Nothing to install.</p>
  <div class="table-wrap"><table class="grid">
    <thead><tr><th>Script</th><th>What it does</th><th>Lines</th></tr></thead>
    <tbody>{py_rows}</tbody>
  </table></div>
  <h2>Rust binaries</h2>
  <p class="block-lede">Built with no external crates, so <code>cargo build --release</code> works offline.</p>
  <div class="table-wrap"><table class="grid">
    <thead><tr><th>Binary</th><th>What it does</th><th>Lines</th></tr></thead>
    <tbody>{rust_rows}</tbody>
  </table></div>
  <h2>Pattern rules</h2>
  <p class="block-lede">{tools["defect_rules"]} defect patterns in <code>tools/rust/rules/defects.tsv</code> — a plain table, editable without rebuilding anything. The {sutra["total"]} Sutra rules are the richer form of the same idea.</p>
</section>
<section class="wrap block">
  <h2>Also in the toolkit</h2>
  <div class="doc-grid">
    <a class="doc-card" href="../playground/"><strong>Playground</strong><p>Paste code, pick a rule, edit the rule, watch the findings change. It runs in the page — nothing is uploaded.</p></a>
    <a class="doc-card" href="../evals/"><strong>Evals</strong><p>Worked cases with the evidence and checks a good answer should carry.</p></a>
    <a class="doc-card" href="../agent/"><strong>Agent context</strong><p>How the library is meant to be handed to a coding agent, and what it must not assume.</p></a>
    <a class="doc-card" href="../agent-rules.html"><strong>Export agent rules</strong><p>Build a rules file for the languages you actually use, and copy it out.</p></a>
  </div>
</section>
<section class="wrap block doc-body">
  <h2>Rust tooling notes</h2>
  {markdown(strip_front_matter(tools["rust_readme"]))}
</section>
"""
    return layout("Tools", body, root="..", section="/tools/")


def page_evals(evals, notes) -> str:
    cards = []
    for e in evals:
        cards.append(f"""
<article class="module">
  <header class="module-head">
    <h2>{esc(e.get('name') or e.get('id'))}</h2>
    <span class="chip chip-low">#{esc(e.get('id'))}</span>
  </header>
  <p class="module-purpose">{esc(e.get('prompt'))}</p>
  <p class="flag">What a good answer must contain</p>
  <p class="prose">{esc(e.get('expected_output'))}</p>
</article>""")
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../">Home</a> / <span>Evals</span></nav>
  <h1>Evals</h1>
  <p class="lede">{notes or 'Test prompts that ship with the skill.'}</p>
  <div class="stats stats-tight">{stat(len(evals), "prompts")}</div>
</section>
<section class="wrap block"><div class="modules">{''.join(cards)}</div></section>
"""
    return layout("Evals", body, root="..", section="/evals/")


def page_docs_index(skill_md, readme_md, manifest) -> str:
    cards = f"""
<a class="doc-card" href="skill.html"><strong>SKILL.md</strong><span>The entry point</span><p>Routing, the fix loop and the sweep — what the skill tells an agent to do, in order.</p></a>
<a class="doc-card" href="readme.html"><strong>The skill README</strong><span>How the pack is laid out</span><p>Inventory, the 60 languages, the 14 playbooks and the tooling.</p></a>
<a class="doc-card" href="manifest.html"><strong>Repository inventory</strong><span>manifest.json</span><p>Every file in the pack, with counts per folder.</p></a>
<a class="doc-card" href="language-pack-inventory.html"><strong>Language pack inventory</strong><span>60 references · section map</span><p>Section headings, source-text size and URL counts for every language pack, with direct links.</p></a>
<a class="doc-card" href="design-system-8.6.0.html"><strong>Visual design system</strong><span>8.6.0 · UI reconstruction</span><p>Grid measurements, spacing tokens, color roles, typography, icon rules and responsive breakpoints.</p></a>
<a class="doc-card" href="release-report-8.5.0.html"><strong>8.5.0 implementation report</strong><span>Changes · test results · boundaries</span><p>What changed in Doom, the language index and responsive interface, with explicit verification limits.</p></a>
<a class="doc-card" href="install.html"><strong>Install and use</strong><span>How to load it</span><p>Copy the folder, point an agent at SKILL.md, or run the scripts directly.</p></a>
<a class="doc-card" href="repository.html"><strong>The repository</strong><span>README.md</span><p>What is in this repository, how it builds, how it deploys and what its licence covers.</p></a>
<a class="doc-card" href="../agent-rules.html"><strong>Export agent rules</strong><span>Generator</span><p>Pick a stack, download an AGENTS.md tailored to it.</p></a>
<a class="doc-card" href="../agent/"><strong>Polyglotarium Agent</strong><span>The runtime</span><p>The loop, the tools, the modes, hooks, sessions and MCP.</p></a>
<a class="doc-card" href="agent.html"><strong>The agent runtime</strong><span>Design and boundaries</span><p>The loop, the tools, the permission modes, hooks, sessions and MCP.</p></a>
<a class="doc-card" href="roadmap.html"><strong>Roadmap</strong><span>What is next</span><p>What shipped, what is planned, and what is deliberately left out.</p></a>
<a class="doc-card" href="scanner-triage-7.10.0.html"><strong>Scanner finding review</strong><span>7.10.0 · individual records</span><p>Individual IDs, severity, source locations and contextual dispositions across all source roots.</p></a>
<a class="doc-card" href="seven-language-claim-audit-7.10.0.html"><strong>Seven-language claim audit</strong><span>Official sources · 2026-12-21</span><p>Claim-level evidence for the seven principal language references, with scope boundaries.</p></a>
<a class="doc-card" href="manual-accessibility-visual-qa-7.10.0.html"><strong>Manual accessibility and visual QA</strong><span>Static pass · manual NOT RUN</span><p>Static checks passed; device/browser and assistive-technology test matrix is recorded as outstanding.</p></a>
<a class="doc-card" href="language-reference-policy.html"><strong>Language reference policy</strong><span>Evidence and version checks</span><p>How language claims, official sources, examples and editorial review are verified.</p></a>
<a class="doc-card" href="ui-reconstruction-8.1.0.html"><strong>Interface reconstruction</strong><span>8.1.0 · design and search</span><p>Shared design system, responsive behavior, motion, accessibility and full-text search architecture.</p></a>
<a class="doc-card" href="trust-model.html"><strong>Runtime trust model</strong><span>Security boundaries</span><p>Permissions, sensitive paths, transcript handling, command execution and what is not sandboxed.</p></a>
<a class="doc-card" href="security-audit.html"><strong>Security review record</strong><span>What was checked</span><p>Scope, method, measured scan results, triaged findings and the checks that were not run.</p></a>
<a class="doc-card" href="independent-design-notes.html"><strong>Independent design notes</strong><span>Architecture research</span><p>High-level engineering principles considered from public projects, implemented independently here.</p></a>
<a class="doc-card" href="contributing.html"><strong>Contributing</strong><span>CONTRIBUTING.md</span><p>The reference contract, how to add a language or a rule, and the one command to run before a pull request.</p></a>
"""
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../">Home</a> / <span>Docs</span></nav>
  <h1>Docs</h1>
  <p class="lede">The skill's own documents, rendered.</p>
</section>
<section class="wrap block"><div class="doc-grid">{cards}</div></section>
"""
    return layout("Docs", body, root="..", section="/docs/")


def page_doc(title, text, root="..", section="/docs/", crumb=None, strip_h1=True) -> str:
    trail = crumb if crumb is not None else f'<a href="index.html">Docs</a> / '
    body_text = strip_lead_heading(text) if strip_h1 else strip_front_matter(text)
    # A repository file links to its siblings as docs/foo.md, which is correct on
    # GitHub and wrong once the file is rendered inside /docs/. Point those links
    # at the rendered page instead of the markdown source.
    body_text = re.sub(r"\]\((?:\.\./)?docs/([A-Za-z0-9._-]+)\.md\)", r"](\1.html)", body_text)
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs">{trail}<span>{esc(title)}</span></nav>
  <h1>{esc(title)}</h1>
</section>
<section class="wrap block doc-body">{markdown(body_text)}</section>
"""
    return layout(title, body, root=root, section=section)


def page_manifest(manifest, inv) -> str:
    langs = manifest.get("languages") or []
    rows = "".join(
        f"<tr><td><code>{esc(k)}</code></td><td class=\"num\">{esc(v)}</td></tr>"
        for k, v in sorted(inv.items())
    )
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="index.html">Docs</a> / <span>Inventory</span></nav>
  <h1>Inventory</h1>
  <p class="lede">{esc(manifest.get('description') or '')}</p>
  <div class="stats stats-tight">
    {stat(len(langs), "languages listed")}
    {stat(sum(inv.values()), "files in the pack")}
    {stat(esc(manifest.get('version') or VERSION), "manifest version")}
  </div>
</section>
<section class="wrap block">
  <h2>Files per folder</h2>
  <div class="table-wrap"><table class="grid">
    <thead><tr><th>Folder</th><th>Files</th></tr></thead><tbody>{rows}</tbody></table></div>
  <h2>Languages in the manifest</h2>
  <div class="chips">{''.join(f'<span class="chip chip-link">{esc(x)}</span>' for x in langs)}</div>
</section>
"""
    return layout("Inventory", body, root="..", section="/docs/")


def page_install() -> str:
    body = """
<section class="wrap page-head">
  <nav class="crumbs"><a href="index.html">Docs</a> / <span>Install and use</span></nav>
  <h1>Install and use</h1>
</section>
<section class="wrap block doc-body">
  <h2>As an agent skill</h2>
  <p>Copy <code>skills/coding-master/</code> into the skills folder your agent reads. The entry point is <code>SKILL.md</code>; everything else is a reference it opens on demand, so loading the skill costs one file, not the whole pack.</p>
  <pre><code>git clone https://github.com/galeoindus/polyglotarium.git
cp -r polyglotarium/skills/coding-master ~/.your-agent/skills/</code></pre>

  <h2>As a person reading it</h2>
  <p>Start at the language reference for whatever you are working in — <a href="../languages/">60 of them</a> — then open the playbook that matches the failure. Each language file has the same six sections, so you can jump straight to "Top defects" or "Debugging".</p>

  <h2>Give it to an agent (MCP)</h2>
  <p>The pack ships a Model Context Protocol server, so a coding agent can read the references and run the scanner itself. Standard library only, and nothing leaves the machine.</p>
  <pre><code>{
  "mcpServers": {
    "polyglotarium": {
      "command": "python3",
      "args": ["/absolute/path/to/skills/coding-master/scripts/py/cm_mcp.py"]
    }
  }
}</code></pre>
  <p>Seven tools: <code>list_languages</code>, <code>get_reference</code>, <code>list_playbooks</code>, <code>get_playbook</code>, <code>scan</code>, <code>sutra</code>, <code>repo_map</code>.</p>

  <h2>Run the tooling</h2>
  <pre><code># standard library only
python3 skills/coding-master/scripts/py/cm_scan.py .
python3 skills/coding-master/scripts/py/cm_triage.py .
python3 skills/coding-master/scripts/py/cm_apk.py app.apk
python3 skills/coding-master/scripts/py/sutra.py --check

# Rust, no external crates
cd skills/coding-master/tools/rust &amp;&amp; cargo build --release</code></pre>

  <h2>Rebuild this site</h2>
  <pre><code>python3 tools/build_site.py          # writes dist/
python3 -m http.server 8000 --directory dist</code></pre>
  <p>Every push to <code>main</code> rebuilds and republishes the site automatically. If a build fails, the previous deployment stays live.</p>
</section>
"""
    return layout("Install and use", body, root="..", section="/docs/")


def page_about(langs, playbooks, sutra) -> str:
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="./">Home</a> / <span>About</span></nav>
  <h1>What this is</h1>
  <p class="lede">{SITE} publishes <strong>Coding Master</strong>, a skill pack for coding work. This site is that pack in a readable form — the same files, rendered.</p>
</section>
<section class="wrap block doc-body">
  <h2>The idea</h2>
  <p>Most failed coding turns fail the same three ways: the code was written against an imagined API instead of the real one, the fix was verified by something that cannot see the problem, and the reply claimed more certainty than the work earned. Every part of this pack exists to prevent those three.</p>
  <h2>What is inside</h2>
  <ul>
    <li><strong>{len(langs)} language references</strong> — toolchain, idioms, top defects, debugging recipes and a review checklist for each.</li>
    <li><strong>{len(playbooks)} playbooks</strong> — the cross-cutting failures: debugging, testing, profiling, concurrency, security, review, archives, porting, builds and APKs.</li>
    <li><strong>{sutra['total']} defect rules</strong> in Sutra, each with severity, message and the exact fix.</li>
    <li><strong>Tooling</strong> — Python scripts and Rust binaries that check rather than assert.</li>
    <li><strong>Evals</strong> — prompts that say what a good answer must contain.</li>
  </ul>
  <h2>What it is not</h2>
  <p>It is not a framework, a linter you install, or a promise that every finding is right. It is judgement written down: what to look at first, what the failure usually means, and what the fix costs.</p>
  <h2>The repository</h2>
  <p>Source, history and issues live at <a href="{REPO}">github.com/galeoindus/polyglotarium</a>. The site is generated from the pack by <code>tools/build_site.py</code> — edit a reference, push, and the page follows.</p>
</section>
"""
    return layout("About", body, root=".", section="/about.html")



def page_agent_rules(langs) -> str:
    boxes = "".join(
        f'<label class="lang-check"><input type="checkbox" data-lang="{esc(l["key"])}"> {esc(l["title"])}</label>'
        for l in langs
    )
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="./">Home</a> / <span>Agent rules</span></nav>
  <h1>Export agent rules</h1>
  <p class="lede">Pick your stack and get one markdown file you can drop into a repository as <code>AGENTS.md</code> or <code>CLAUDE.md</code>. It is built in the browser — nothing is uploaded.</p>
</section>
<section class="wrap block two-col">
  <form id="exportForm" class="doc-body" onsubmit="return false">
    <h2 style="margin-top:0">Stack</h2>
    <p class="muted" style="font-size:14px">Select the languages this project actually uses.</p>
    <div class="lang-checks">{boxes}</div>
    <h2>Include</h2>
    <label class="lang-check"><input type="checkbox" data-opt="security" checked> Security rules</label>
    <label class="lang-check"><input type="checkbox" data-opt="review" checked> Review checklist</label>
    <label class="lang-check"><input type="checkbox" data-opt="tool" checked> The scanner commands</label>
  </form>
  <aside class="toc">
    <p class="toc-title">Output</p>
    <button class="btn primary" type="button" id="exportDownload">Download AGENTS.md</button>
    <p><button class="btn" type="button" id="exportCopy">Copy</button></p>
    <p class="muted" style="font-size:12.5px">Rename it to <code>CLAUDE.md</code>, <code>.cursorrules</code> or <code>AGENTS.md</code> — the content is plain markdown.</p>
  </aside>
</section>
<section class="wrap block">
  <h2>Preview</h2>
  <pre id="exportOut" class="export-out"></pre>
</section>
"""
    return layout("Export agent rules", body, root=".", section="/tools/")


def page_doom(langs, playbooks, sutra) -> str:
    """Doom — a working retrieval assistant over the library's own files."""
    suggestions = [
        "Why does Rust reject this borrow?",
        "EADDRINUSE when starting a server",
        "How do I read a stack trace?",
        "Which defects does the scanner catch?",
        "Zero-downtime database migration",
    ]
    chips = "".join(
        f'<button class="ask-chip" type="button" data-q="{esc(q)}">{esc(q)}</button>'
        for q in suggestions
    )
    rail_langs = "".join(
        f'<a class="rail-item" href="../languages/{esc(l["key"])}.html"><i></i><span>{esc(l["title"])}</span></a>'
        for l in langs
    )
    body = f"""
<main id="main" class="app doom" tabindex="-1">

  <div class="app-head">
    <div class="app-title">
      <span class="doom-mark">{icon_svg("spark")}</span>
      <div>
        <h1>Doom</h1>
        <p>The library's own local search assistant. Ask about a language, error or rule; it extracts relevant sentences and links every answer to the passages it used.</p>
      </div>
    </div>
    <div class="app-head-actions">
      <span class="status-dot" title="Ready"><i></i> Indexed: {len(langs)} languages</span>
      <button type="button" id="doomClear">{icon_svg("spark")} New question</button>
      <button type="button" id="doomSources" aria-pressed="true">{icon_svg("docs")} Sources</button>
    </div>
  </div>

  <aside class="app-rail" aria-label="Documents Doom can read">
    <div class="rail-head">
      <h2>Documents</h2>
      <p>v{VERSION} · {len(langs)} references · {len(playbooks)} playbooks · {sutra["total"]} rules</p>
    </div>
    <div class="rail-search">
      <label class="sr-only" for="railFilter">Filter languages</label>
      <input id="railFilter" type="search" placeholder="Filter languages…" autocomplete="off">
    </div>
    <div class="rail-group">
      <h3>Languages</h3>
      {rail_langs}
    </div>
    <p class="rail-foot">Doom reads the full index — every language, playbook, rule and doc page on this site. Nothing leaves your browser.</p>
  </aside>

  <section class="thread" id="thread" aria-label="Conversation" aria-live="polite">
    <div class="thread-inner" id="doomThread">
      <div class="doom-intro">
        <h2>Ask about anything in the library</h2>
        <p>Doom searches every section of all {len(langs)} language references, {len(playbooks)} playbooks, {sutra["total"]} defect rules and the docs. It can extract useful sentences from matching passages, but it is not a generative AI model.</p>
        <div class="ask-chips">{chips}</div>
      </div>
    </div>
  </section>

  <aside class="sources" id="doomSourcesPane" tabindex="-1" aria-label="Passages Doom used">
    <div class="sources-head">
      <h2>Passages</h2>
      <button class="sources-close" type="button" id="doomSourcesClose" aria-label="Close the passages panel">Close</button>
    </div>
    <div id="doomSourcesList">
      <p class="sources-empty">Ask a question and the passages behind the answer appear here.</p>
    </div>
  </aside>

  <div class="composer">
    <div class="composer-inner">
      <form class="composer-box" id="doomForm">
        <label class="sr-only" for="doomInput">Ask Doom about the library</label>
        <textarea id="doomInput" rows="1" placeholder="Ask about a language, an error message, a rule…"></textarea>
        <button class="composer-send" type="submit" aria-label="Send question">{icon_svg("send")}</button>
      </form>
      <p class="composer-note">Doom uses this site's own files only. It does not call an AI model or external API; answers are extractive and source-linked.</p>
    </div>
  </div>

</main>
<script src="../assets/doom.js?v={VERSION}" defer></script>
"""
    return app_layout("Doom — ask the library", body,
                      description="Doom searches the local Polyglotarium corpus and returns source-linked extracts without an external AI API.")


def page_frameworks(langs, playbooks) -> str:
    """A framework map: which frameworks the library covers, and where."""
    rows = []
    for name, items in FRAMEWORKS:
        cells = "".join(
            f'<li><b>{esc(fw)}</b><span>{esc(what)}</span></li>' for fw, what in items
        )
        rows.append(f'<article class="fw-group"><h2>{esc(name)}</h2><ul class="fw-list">{cells}</ul></article>')
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../">Home</a> / <span>Frameworks</span></nav>
  <p class="eyebrow">Coverage map</p>
  <h1>Frameworks, and where each one is covered</h1>
  <p class="lede">The library is organised by language, not by framework. This page maps the frameworks that matter in each ecosystem to the reference that covers them, so you know which page to open before you start.</p>
</section>
<section class="wrap block">
  <div class="fw-grid">{''.join(rows)}</div>
</section>
<section class="wrap block">
  <div class="closing-panel">
    <div>
      <p class="section-kicker">Looking for something else?</p>
      <h2>Ask Doom instead.</h2>
      <p>Describe the problem in your own words and Doom searches every reference, playbook and rule for the passage that answers it.</p>
    </div>
    <a class="btn primary" href="../doom/">Open Doom</a>
  </div>
</section>
"""
    return layout("Frameworks", body, root="..", section="/frameworks/",
                  description="Which frameworks the Polyglotarium library covers, and the language reference that covers each.")


def page_agent_redirect() -> str:
    """The old /agent/ address now points at Doom."""
    body = """
<section class="wrap page-head">
  <nav class="crumbs"><a href="../">Home</a> / <span>Agent</span></nav>
  <h1>This is now Doom</h1>
  <p class="lede">The agent has its own page. It is called Doom and it searches every file in this library to answer a question.</p>
  <p><a class="btn primary" href="../doom/">Open Doom</a></p>
  <p class="muted" style="font-size:var(--t1)">The design document for the agent runtime is at <a href="../docs/agent.html">docs/agent</a>; before enabling command execution, read the <a href="../docs/trust-model.html">trust model</a>.</p>
</section>
"""
    return layout("Doom", body, root="..", section="")


FRAMEWORKS = [
    ("JavaScript and TypeScript", [
        ("React", "Components, hooks, and where state belongs — in the JavaScript reference, Common tasks."),
        ("Next.js", "Routing and rendering modes; the reference covers the runtime split that decides them."),
        ("Node.js", "The event loop, streams and the ESM/CJS boundary."),
        ("Vue / Svelte", "Compared against React in the idioms section."),
        ("Express / Fastify", "Middleware order and error handling."),
    ]),
    ("Python", [
        ("Django", "Project layout, settings and the ORM, in the Python reference."),
        ("FastAPI", "Type-driven request models and the async boundary."),
        ("Flask", "Blueprints and the request context."),
        ("pytest", "Fixtures and parametrisation, under Testing and CI."),
        ("pandas / NumPy", "Copy-versus-view semantics and dtype traps, under Data and numerics."),
    ]),
    ("Java and the JVM", [
        ("Spring Boot", "Dependency injection and configuration; the Java reference covers the classpath and modules."),
        ("JUnit 5", "Lifecycle, extensions and parallel execution."),
        ("Maven / Gradle", "Build lifecycle, lockfiles and reproducible builds."),
        ("Kotlin coroutines", "Structured concurrency in the Kotlin reference."),
    ]),
    ("C# and .NET", [
        ("ASP.NET Core", "Middleware pipeline, DI lifetimes and configuration."),
        ("Entity Framework Core", "Change tracking, migrations and the N+1 shape."),
        ("xUnit", "Fixtures, theory data and parallelism."),
    ]),
    ("Ruby", [
        ("Rails", "Where Rails fits, in the Ruby reference — without becoming a Rails tutorial."),
        ("RSpec", "Matchers, let and the ordering traps."),
        ("Sidekiq", "Queues, retries and idempotency."),
    ]),
    ("PHP", [
        ("Laravel", "Container, Eloquent and the request lifecycle."),
        ("Symfony", "Bundles and the service container."),
        ("PHPUnit", "Data providers and the bootstrap file."),
    ]),
    ("Go", [
        ("net/http and chi", "Handlers, middleware and timeouts."),
        ("gRPC", "Code generation and the context deadline."),
        ("Testify", "Assertions and the table-driven test shape."),
    ]),
    ("Rust", [
        ("Tokio", "The runtime, tasks and cancellation safety."),
        ("Axum / Actix", "Extractors, state and error responses."),
        ("Serde", "Derive, attributes and the untagged enum trap."),
    ]),
    ("Elixir and Erlang", [
        ("Phoenix", "Contexts, channels and LiveView's double mount."),
        ("Ecto", "Changesets, constraints and multi-step transactions."),
        ("OTP", "Supervision trees and restart intensity, in both references."),
    ]),
    ("Mobile", [
        ("Flutter", "Widgets, state and release engineering, in the Dart reference."),
        ("SwiftUI", "Declarative view state and observation."),
        ("Kotlin Multiplatform", "Shared modules and the platform boundary."),
    ]),
    ("Data and scientific", [
        ("tidyverse / tidymodels", "In the R reference, with reproducibility notes."),
        ("PyTorch", "Tensors, autograd and the device boundary."),
        ("Spark", "Partitions, shuffles and skew."),
    ]),
]


def page_404() -> str:
    body = """
<section class="wrap page-head">
  <h1>Page not found</h1>
  <p class="lede">That page is not in the pack. Start from the language index instead.</p>
  <p><a class="btn primary" href="/languages/">Browse languages</a></p>
</section>
"""
    return layout("Not found", body, root="",
                  description="That page is not in this library. Start from the language index.",
                  noindex=True)


# ------------------------------------------------------------------- assets

CSS = read_text(os.path.join(os.path.dirname(os.path.abspath(__file__)), "site.css"))

JS = read_text(os.path.join(os.path.dirname(os.path.abspath(__file__)), "site.js"))


SERVICE_WORKER = """/* Polyglotarium service worker: precached shell, network-first pages,
   stale-while-revalidate for the stylesheet, script and search index. */
const CACHE = 'polyglotarium-__CACHE_VERSION__';
const PRECACHE = [
  '/',
  '/404.html',
  '/assets/style.css?v=__CACHE_VERSION__',
  '/assets/app.js?v=__CACHE_VERSION__',
  '/assets/mark.svg',
  '/manifest.webmanifest'
];
const NAV_TIMEOUT = 4000;

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE)
      .then(function (c) { return c.addAll(PRECACHE); })
      .catch(function () { /* a missing precache entry must not block install */ })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

function put(req, res) {
  // Cache writes are tied to the request lifetime, or the worker can be
  // stopped before the write commits.
  if (!res || !res.ok) return;
  const copy = res.clone();
  caches.open(CACHE).then(function (c) { return c.put(req, copy); });
}

self.addEventListener('fetch', function (event) {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;

  if (req.mode === 'navigate') {
    // Network first, but never wait longer than NAV_TIMEOUT for it: a captive
    // portal or a weak link must not leave the reader on a blank page.
    event.respondWith(new Promise(function (resolve) {
      let settled = false;
      const fallback = function () {
        if (settled) return;
        settled = true;
        caches.match(req).then(function (hit) {
          return hit || caches.match('/404.html') || caches.match('/');
        }).then(resolve);
      };
      const timer = setTimeout(fallback, NAV_TIMEOUT);
      fetch(req).then(function (res) {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        put(req, res);
        resolve(res);
      }).catch(function () { clearTimeout(timer); fallback(); });
    }));
    return;
  }

  event.respondWith(
    caches.match(req).then(function (hit) {
      const network = fetch(req).then(function (res) {
        put(req, res);
        return res;
      });
      // Stale-while-revalidate: return the cached copy at once and refresh it.
      return hit || network;
    })
  );
});
"""

MARK = read_text(os.path.join(ROOT, "assets", "mark.svg"))


def main() -> None:
    global VERSION, SKILL_VERSION
    langs = load_languages()
    playbooks = load_playbooks()
    sutra = load_sutra()
    tools = load_tools()
    evals, eval_notes = load_evals()
    manifest = load_manifest()
    inv = inventory()
    # VERSION is the repository release; SKILL_VERSION comes from the pack manifest,
    # so the two can move independently without one silently overwriting the other.
    SKILL_VERSION = str(manifest.get("version") or VERSION)

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)

    write("index.html", page_home(langs, playbooks, sutra, tools, evals))
    write("languages/index.html", page_languages(langs))
    for lang in langs:
        write(f"languages/{lang['key']}.html", page_language(lang, langs))
    write("playbooks/index.html", page_playbooks(playbooks))
    for pb in playbooks:
        write(f"playbooks/{pb['key']}.html", page_playbook(pb, playbooks))
    diffs = load_diffs()
    write("sutra/index.html", page_sutra(sutra, diffs))
    write("sutra/diffs.html", page_diffs(diffs))
    write("playground/index.html", page_playground(langs))
    write("data/rules.json", json.dumps(load_rule_blocks(), ensure_ascii=False))
    write("data/diffs.json", json.dumps(diffs, ensure_ascii=False))
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    for asset in ("sutra.js", "playground.js", "doom.js"):
        src = os.path.join(ROOT, "tools", asset)
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(OUT, "assets", asset))
    write("tools/index.html", page_tools(tools, sutra))
    write("evals/index.html", page_evals(evals, eval_notes))
    write("docs/language-pack-inventory.html", page_language_inventory(langs))
    write("docs/design-system-8.6.0.html", page_doc("Visual design system 8.6.0", read_text(os.path.join(ROOT, "docs", "design-system-8.6.0.md"))))
    write("docs/release-report-8.5.0.html", page_doc("8.5.0 implementation report", read_text(os.path.join(ROOT, "RELEASE-REPORT-8.5.0.md"))))
    release_pdf = os.path.join(ROOT, "release-report-8.5.0.pdf")
    if os.path.isfile(release_pdf):
        shutil.copyfile(release_pdf, os.path.join(OUT, "docs", "release-report-8.5.0.pdf"))
    write("docs/index.html", page_docs_index(read_text(os.path.join(SKILL, "SKILL.md")),
                                             read_text(os.path.join(SKILL, "README.md")), manifest))
    write("docs/skill.html", page_doc("SKILL.md", read_text(os.path.join(SKILL, "SKILL.md"))))
    write("docs/readme.html", page_doc("README.md", read_text(os.path.join(SKILL, "README.md"))))
    write("docs/manifest.html", page_manifest(manifest, inv))
    write("docs/install.html", page_install())
    write("docs/repository.html", page_doc("The repository", read_text(os.path.join(ROOT, "README.md"))))
    write("docs/contributing.html", page_doc("Contributing", read_text(os.path.join(ROOT, "CONTRIBUTING.md"))))
    write("docs/roadmap.html", page_doc("Roadmap", read_text(os.path.join(ROOT, "docs", "roadmap.md"))))
    write("docs/redesign-roadmap-8.5.0.html", page_doc("Redesign and quality roadmap 8.5.0", read_text(os.path.join(ROOT, "docs", "redesign-roadmap-8.5.0.md"))))
    write("docs/trust-model.html", page_doc("Runtime trust model", read_text(os.path.join(ROOT, "docs", "trust-model.md"))))
    write("docs/security-audit.html", page_doc("Security review record", read_text(os.path.join(ROOT, "docs", "security-audit.md"))))
    write("docs/independent-design-notes.html", page_doc("Independent design notes", read_text(os.path.join(ROOT, "docs", "independent-design-notes.md"))))
    write("docs/language-reference-policy.html", page_doc("Language reference policy", read_text(os.path.join(ROOT, "docs", "language-reference-policy.md"))))
    write("docs/ui-reconstruction-8.1.0.html", page_doc("Interface reconstruction 8.1.0", read_text(os.path.join(ROOT, "docs", "ui-reconstruction-8.1.0.md"))))
    write("docs/review-7.10.0.html", page_doc("Polyglotarium 7.10.0 review", read_text(os.path.join(ROOT, "docs", "review-7.10.0.md"))))
    write("docs/review-7.9.0.html", page_doc("Polyglotarium 7.9.0 review", read_text(os.path.join(ROOT, "docs", "review-7.9.0.md"))))
    write("docs/security-scan-triage-7.9.0.html", page_doc("Security scan triage 7.9.0", read_text(os.path.join(ROOT, "docs", "security-scan-triage-7.9.0.md"))))
    write("docs/scanner-triage-7.10.0.html", page_doc("Scanner finding review 7.10.0", read_text(os.path.join(ROOT, "docs", "scanner-triage-7.10.0.md"))))
    write("docs/seven-language-claim-audit-7.10.0.html", page_doc("Seven-language claim audit 7.10.0", read_text(os.path.join(ROOT, "docs", "seven-language-claim-audit-7.10.0.md"))))
    write("docs/manual-accessibility-visual-qa-7.10.0.html", page_doc("Manual accessibility and visual QA 7.10.0", read_text(os.path.join(ROOT, "docs", "manual-accessibility-visual-qa-7.10.0.md"))))
    write("agent-rules.html", page_agent_rules(langs))
    agent_doc = read_text(os.path.join(ROOT, "docs", "agent.md"))
    agent_doc = agent_doc.replace("../docs/trust-model.md", "../docs/trust-model.html")
    agent_doc = agent_doc.replace("../docs/independent-design-notes.md", "../docs/independent-design-notes.html")
    write("doom/index.html", page_doom(langs, playbooks, sutra))
    write("frameworks/index.html", page_frameworks(langs, playbooks))
    write("agent/index.html", page_agent_redirect())
    write("docs/agent.html", page_doc("The agent runtime", agent_doc))
    write("about.html", page_about(langs, playbooks, sutra))
    write("404.html", page_404())

    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    write("assets/style.css", CSS)
    write("assets/app.js", JS)
    write("assets/mark.svg", MARK)
    for icon in ("icon-192.png", "icon-512.png"):
        src = os.path.join(ROOT, "assets", icon)
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(OUT, "assets", icon))
    write("manifest.webmanifest", json.dumps({
        "name": "Polyglotarium",
        "short_name": "Polyglotarium",
        "description": "A practical coding reference: language guides, engineering playbooks, defect rules and developer tools.",
        "id": "/",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#070b14",
        "theme_color": "#070b14",
        "icons": [
            {"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            {"src": "/assets/mark.svg", "sizes": "any", "type": "image/svg+xml"},
        ],
    }, indent=2))
    write("sw.js", SERVICE_WORKER.replace("__CACHE_VERSION__", VERSION))

    # Build a deterministic section-level full-text index from approved sources.
    # The site remains fully static: the browser downloads this JSON and searches locally.
    items = search_index.build_index(Path(ROOT))
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    write("data/library.json", json.dumps({"version": 2, "items": items}, ensure_ascii=False, separators=(",", ":")))

    # The sitemap is generated from the files that were actually written, so a
    # new page cannot be left out of it. 404.html is excluded: it is not a page.
    urls = []
    for dirpath, _dirnames, filenames in os.walk(OUT):
        for name in sorted(filenames):
            if not name.endswith(".html") or name == "404.html":
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), OUT).replace(os.sep, "/")
            urls.append(page_url(rel))
    urls = sorted(set(urls))
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{SITE_URL}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: https://polyglotarium.pages.dev/sitemap.xml\n")

    pages = sum(len(files) for _, _, files in os.walk(OUT))
    print(f"built {pages} files · {len(langs)} languages · {len(playbooks)} playbooks · {sutra['total']} sutra rules · "
          f"{len(tools['py'])} scripts · {len(tools['rust'])} binaries · {len(evals)} evals")


if __name__ == "__main__":
    main()
