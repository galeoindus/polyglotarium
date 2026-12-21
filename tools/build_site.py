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


def write(rel: str, body: str) -> None:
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


def strip_lead_heading(text: str) -> str:
    lines = strip_front_matter(text).split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and lines[0].startswith("# "):
        lines.pop(0)
    return "\n".join(lines).lstrip("\n")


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
    ("/playbooks/", "Playbooks"),
    ("/sutra/", "Sutra"),
    ("/playground/", "Playground"),
    ("/agent/", "Agent"),
    ("/tools/", "Tools"),
    ("/evals/", "Evals"),
    ("/docs/", "Docs"),
]


def layout(title: str, body: str, root: str = ".", description: str = "", section: str = "") -> str:
    nav = "".join(
        f'<a href="{root}{href}"{" class=\"on\"" if href == section else ""}>{esc(label)}</a>'
        for href, label in NAV
    )
    desc = esc(description or f"{SITE} v{VERSION} — {TAGLINE}. Language references, playbooks, defect rules and tooling for any coding turn.")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · {SITE}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{esc(title)} · {SITE}">
<meta property="og:description" content="{desc}">
<link rel="stylesheet" href="{root}/assets/style.css">
<link rel="icon" href="{root}/assets/mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}/assets/icon-192.png">
<link rel="manifest" href="{root}/manifest.webmanifest">
<meta name="theme-color" content="#4f46e5">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-inner">
    <a class="brand" href="{root}/">
      <img src="{root}/assets/mark.svg" alt="" width="30" height="30">
      <span>{SITE}<em>{TAGLINE}</em></span>
    </a>
    <nav class="site-nav" aria-label="Primary navigation">{nav}</nav>
    <div class="head-tools">
      <button class="search-open" type="button" aria-label="Search and commands" aria-haspopup="dialog" aria-expanded="false" aria-controls="searchPanel">Search <kbd>⌘K</kbd></button>
      <button class="theme-toggle" type="button" aria-label="Switch theme" aria-pressed="false">Theme</button>
    </div>
  </div>
</header>
<main id="main">{body}</main>
<footer class="site-foot">
  <div class="wrap foot-inner">
    <p><strong>{SITE}</strong> v{VERSION} · {esc(TAGLINE)}. Coding Master skill v{SKILL_VERSION} — language references, playbooks, defect rules and tooling for agents and people. Source in <a href="{REPO}">the repository</a>.</p>
    <p class="foot-links"><a href="{root}/docs/">Docs</a> · <a href="{root}/about.html">About</a> · <a href="{root}/languages/">All languages</a></p>
  </div>
</footer>
<div class="palette" id="searchPanel" hidden>
  <div class="palette-box" role="dialog" aria-modal="true" aria-labelledby="paletteTitle">
    <h2 id="paletteTitle" class="sr-only">Search Polyglotarium</h2>
    <input id="searchInput" type="text" aria-label="Search references, playbooks and tools" aria-controls="searchResults" aria-autocomplete="list" placeholder="Search, or type lang:rust · pb:security · rule:credential · tool:scan" autocomplete="off" spellcheck="false">
    <div class="palette-hint">↑↓ to move · Enter to open · Esc to close · Tab to move between controls</div>
    <ul id="searchResults" class="palette-results" aria-live="polite"></ul>
  </div>
</div>
<script src="{root}/assets/app.js" defer></script>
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
        f'<span class="lang-meta">{esc(len(l["sections"]))} sections · {esc(l["size"] // 1000)} KB</span></a>'
        for l in langs[:12]
    )
    play_cards = "".join(
        f'<a class="doc-card" href="playbooks/{esc(p["key"])}.html"><strong>{esc(p["title"])}</strong>'
        f'<p>{esc(p["lede"][:120])}{"…" if len(p["lede"]) > 120 else ""}</p></a>'
        for p in playbooks
    )
    pill_langs = ["python", "javascript-typescript", "rust", "java", "go", "c", "cpp", "csharp-dotnet"]
    lang_pills = "".join(
        f'<button class="pill" type="button" data-lang="/languages/{esc(k)}.html" aria-pressed="false">{esc(t)}</button>'
        for k, t in [(k, next((x["title"] for x in langs if x["key"] == k), k)) for k in pill_langs]
    )
    body = f"""
<section class="hero">
  <div class="wrap">
    <p class="eyebrow">Coding Master · skill v{SKILL_VERSION}</p>
    <h1>A practical reference for<br>building and fixing software.</h1>
    <p class="lede"><strong>Coding Master</strong> brings language references, debugging guides, review checklists and code-analysis tools into one place. Find the details for your stack, understand the failure, then verify the fix with the project's own tests and commands.</p>
    <div class="hero-actions">
      <a class="btn primary" href="languages/">Browse {len(langs)} languages</a>
      <a class="btn" href="docs/skill.html">Read the skill</a>
      <a class="btn" href="{REPO}">Get the repository</a>
    </div>
    <div class="stats">
      {stat(len(langs), "language references")}
      {stat(len(playbooks), "cross-cutting playbooks")}
      {stat(sutra["total"], "defect rules")}
      {stat(len(tools["py"]) + len(tools["rust"]), "tools and scripts")}
    </div>
  </div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Find the next useful step</h2></div>
  <p class="block-lede">Describe the error or task. The router suggests a relevant guide and language reference. Your text stays in this browser; it is not sent to a server.</p>
  <div class="router">
    <label class="skip" for="routerInput">Describe the problem</label>
    <textarea id="routerInput" aria-label="Describe the problem or coding task" placeholder="e.g. Segmentation fault in a C++ worker thread — or: audit this third-party APK — or: the test suite got slow after the cache change"></textarea>
    <div class="router-row">
      <button class="btn primary" id="routerGo" type="button">Find the route</button>
      <span class="muted" style="font-size:12.5px">Ctrl / ⌘ + Enter</span>
    </div>
    <div class="router-row">
      <span class="muted" style="font-size:11px;text-transform:uppercase;letter-spacing:.11em">Symptom</span>
      <button class="pill" type="button" data-symptom="error" aria-pressed="false">An error</button>
      <button class="pill" type="button" data-symptom="test" aria-pressed="false">A failing test</button>
      <button class="pill" type="button" data-symptom="slow" aria-pressed="false">Slow</button>
      <button class="pill" type="button" data-symptom="security" aria-pressed="false">Security</button>
      <button class="pill" type="button" data-symptom="review" aria-pressed="false">Review</button>
      <button class="pill" type="button" data-symptom="apk" aria-pressed="false">An APK</button>
    </div>
    <div class="router-row">
      <span class="muted" style="font-size:11px;text-transform:uppercase;letter-spacing:.11em">Language</span>
      {lang_pills}
    </div>
    <div class="router-out" id="routerOut"><p>Paste an error, a task, or a file name above — or pick a symptom.</p></div>
  </div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Start with the problem</h2></div>
  <p class="block-lede">Choose the closest match to what you are working on.</p>
  <div class="table-wrap"><table class="grid route">
    <thead><tr><th>What came in</th><th>Where it goes</th></tr></thead>
    <tbody>
      <tr><td>New feature, or code to write</td><td><a href="languages/">The language reference</a> for the project's language, then the project's own build and test commands.</td></tr>
      <tr><td>A stack trace or compiler error</td><td><a href="playbooks/debugging-playbook.html">debugging-playbook</a> + <a href="playbooks/error-message-decoder.html">error-message-decoder</a></td></tr>
      <tr><td>A failing test</td><td><a href="playbooks/testing-strategy.html">testing-strategy</a></td></tr>
      <tr><td>"Review this"</td><td><a href="playbooks/ai-era-code-review.html">ai-era-code-review</a> + <a href="playbooks/defect-taxonomy.html">defect-taxonomy</a></td></tr>
      <tr><td>Slow, hot, or memory-hungry</td><td><a href="playbooks/performance-profiling.html">performance-profiling</a> · <a href="playbooks/concurrency-and-memory.html">concurrency-and-memory</a></td></tr>
      <tr><td>Security question or leaked secret</td><td><a href="playbooks/security-and-secrets.html">security-and-secrets</a></td></tr>
      <tr><td>An unknown repo or ZIP</td><td><a href="playbooks/zip-and-repo-forensics.html">zip-and-repo-forensics</a> · <a href="playbooks/cloning-and-studying-codebase.html">cloning-and-studying-codebase</a></td></tr>
      <tr><td>An APK</td><td><a href="playbooks/apk-analysis.html">apk-analysis</a> + <code>scripts/py/cm_apk.py</code></td></tr>
      <tr><td>"Port this to X"</td><td><a href="playbooks/porting-between-languages.html">porting-between-languages</a></td></tr>
      <tr><td>A build that will not reproduce</td><td><a href="playbooks/build-systems-and-toolchains.html">build-systems-and-toolchains</a></td></tr>
    </tbody>
  </table></div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Languages</h2><a class="more" href="languages/">All {len(langs)} →</a></div>
  <p class="block-lede">Every reference carries the same six sections: snapshot · layout and commands · idioms that matter · top defects · debugging · review checklist.</p>
  <div class="lang-grid">{lang_cards}</div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Playbooks</h2><a class="more" href="playbooks/">All {len(playbooks)} →</a></div>
  <div class="doc-grid">{play_cards}</div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Defect rules</h2><a class="more" href="sutra/">Open Sutra →</a></div>
  <p class="block-lede">{sutra["total"]} rules in Sutra, a small declarative language for defects. Each finding carries what is wrong, where, and the exact fix — so the reader can fix it themselves.</p>
  <div class="cols">
    <article class="card"><h3>Conditions and negation</h3><p><code>when</code>, <code>and</code>, <code>unless</code>, thresholds and regex — a rule states the shape of the defect, not a substring guess.</p></article>
    <article class="card"><h3>A fix for every finding</h3><p>No rule ships without the change that removes it. A finding nobody can act on is noise.</p></article>
    <article class="card"><h3>Checked by grammar</h3><p><code>sutra_check</code> parses the rule files, so a broken rule fails loudly instead of silently matching nothing.</p></article>
  </div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Tooling</h2><a class="more" href="tools/">Open →</a></div>
  <div class="cols">
    <article class="card"><h3>{len(tools["py"])} Python scripts</h3><p>APK analysis, repo census, triage, safe unpacking, bundling and the Sutra runner — standard library only.</p></article>
    <article class="card"><h3>{len(tools["rust"])} Rust binaries</h3><p><code>cm-scan</code>, <code>cm-triage</code>, <code>cm-map</code> and <code>sutra-check</code>, built with no external crates.</p></article>
    <article class="card"><h3>{tools["defect_rules"]} pattern rules</h3><p>A plain TSV of defect patterns for the scanner, so the rules can be read and edited without rebuilding anything.</p></article>
  </div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Evaluation cases</h2><a class="more" href="evals/">View test cases →</a></div>
  <p class="block-lede">{len(evals)} evaluation prompts ship with the skill. Each case lists the evidence and checks expected from a useful result.</p>
</section>
"""
    return layout("Home", body, root=".", section="/")


def page_languages(langs) -> str:
    cards = "".join(
        f'<a class="lang-card" href="{esc(l["key"])}.html">'
        f'<strong>{esc(l["title"])}</strong>'
        f'<span class="lang-meta">{esc(len(l["sections"]))} sections</span>'
        f'<span class="lang-meta">{esc(", ".join(l["sections"][:3]))}</span></a>'
        for l in langs
    )
    body = f"""
<section class="wrap page-head">
  <p class="eyebrow">Reference library</p>
  <h1>Languages</h1>
  <p class="lede">{len(langs)} programming languages, each with the toolchain commands, the idioms that matter, the top defects for that language and its own error decoder. Read one before you touch the code — it costs less than a wrong fix.</p>
  <input class="filter" id="langFilter" type="search" aria-label="Filter language references" placeholder="Filter by language or section…" autocomplete="off">
</section>
<section class="wrap block">
  <div class="lang-grid" id="langGrid">{cards}</div>
  <p class="empty" id="langEmpty" hidden>No language matches that filter.</p>
</section>
"""
    return layout("Languages", body, root="..", section="/languages/")


def page_language(lang, langs) -> str:
    idx = [l["key"] for l in langs].index(lang["key"])
    prev_l = langs[idx - 1] if idx > 0 else None
    next_l = langs[idx + 1] if idx + 1 < len(langs) else None
    poster_rows, body_text = split_poster(strip_lead_heading(lang["text"]))
    if poster_rows:
        poster = ('<section class="wrap block poster-wrap"><div class="poster">' + "".join(
            f'<div class="poster-cell"><span>{esc(k)}</span><strong>{markdown(v, heading_ids=False)}</strong></div>'
            for k, v in poster_rows) + "</div></section>")
    else:
        poster = ""
    toc = "".join(f'<a href="#{esc(slug(sec))}">{esc(sec)}</a>' for sec in lang["sections"] if sec.lower() != "poster")
    nav = ""
    if prev_l or next_l:
        nav = '<nav class="pager">' + (
            f'<a class="prev" href="{esc(prev_l["key"])}.html">← {esc(prev_l["title"])}</a>' if prev_l else "<span></span>"
        ) + (
            f'<a class="next" href="{esc(next_l["key"])}.html">{esc(next_l["title"])} →</a>' if next_l else "<span></span>"
        ) + "</nav>"
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../languages/">Languages</a> / <span>{esc(lang['title'])}</span></nav>
  <h1>{esc(lang['title'])}</h1>
  <p class="muted">Reference · {esc(len(lang['sections']))} sections · <code>references/languages/{esc(lang['key'])}.md</code> · <a href="{REPO}/blob/main/skills/coding-master/references/languages/{esc(lang['key'])}.md">edit on GitHub</a></p>
</section>
{poster}
<section class="wrap block two-col">
  <div class="doc-body">{markdown(body_text)}</div>
  <aside class="toc"><p class="toc-title">On this page</p>{toc or '<span class="muted">—</span>'}</aside>
</section>
<section class="wrap block">{nav}</section>
"""
    return layout(lang["title"], body, root="..", section="/languages/",
                  description=f"{lang['title']} reference: toolchain, idioms, top defects, debugging and review checklist.")


def page_playbooks(playbooks) -> str:
    cards = "".join(
        f'<a class="doc-card" href="{esc(p["key"])}.html"><strong>{esc(p["title"])}</strong>'
        f'<span>{esc(len(p["sections"]))} sections</span>'
        f'<p>{esc(p["lede"][:150])}{"…" if len(p["lede"]) > 150 else ""}</p></a>'
        for p in playbooks
    )
    body = f"""
<section class="wrap page-head">
  <p class="eyebrow">Cross-cutting</p>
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
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="../playbooks/">Playbooks</a> / <span>{esc(pb['title'])}</span></nav>
  <h1>{esc(pb['title'])}</h1>
  <p class="lede">{esc(pb['lede'])}</p>
  <p class="muted"><code>references/core/{esc(pb['key'])}.md</code> · <a href="{REPO}/blob/main/skills/coding-master/references/core/{esc(pb['key'])}.md">edit on GitHub</a></p>
</section>
<section class="wrap block two-col">
  <div class="doc-body">{markdown(strip_lead_heading(pb['text']))}</div>
  <aside class="toc"><p class="toc-title">On this page</p>{toc or '<span class="muted">—</span>'}</aside>
</section>
<section class="wrap block">{nav}</section>
"""
    return layout(pb["title"], body, root="..", section="/playbooks/")


def page_sutra(sutra, diffs) -> str:
    groups_html = []
    for g in sutra["groups"]:
        rows = "".join(
            f'<tr><td><code>{esc(r["name"])}</code></td><td>{sev_chip(r["severity"])}</td>'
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
  <p class="eyebrow">Rule language</p>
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
  <input class="filter" id="ruleFilter" type="search" aria-label="Filter Sutra rules" placeholder="Filter the 89 rules…" autocomplete="off">
  <p class="empty" id="ruleEmpty" hidden>No rule matches that filter.</p>
  <div class="modules">{''.join(groups_html)}</div>
</section>
<section class="wrap block doc-body">
  <h2>Specification</h2>
  {markdown(strip_front_matter(sutra["spec"]))}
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
  <p class="eyebrow">Diff cards</p>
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
  <p class="eyebrow">Playground</p>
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
  <p class="eyebrow">Tooling</p>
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
  <p class="eyebrow">Evaluation</p>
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
<a class="doc-card" href="readme.html"><strong>README.md</strong><span>What changed in 2.0</span><p>Inventory, the 60 languages, the 14 playbooks and the tooling.</p></a>
<a class="doc-card" href="manifest.html"><strong>Inventory</strong><span>manifest.json</span><p>Every file in the pack, with counts per folder.</p></a>
<a class="doc-card" href="install.html"><strong>Install and use</strong><span>How to load it</span><p>Copy the folder, point an agent at SKILL.md, or run the scripts directly.</p></a>
<a class="doc-card" href="repository.html"><strong>The repository</strong><span>README.md</span><p>What is in this repository, how it builds, how it deploys and what its licence covers.</p></a>
<a class="doc-card" href="../agent-rules.html"><strong>Export agent rules</strong><span>Generator</span><p>Pick a stack, download an AGENTS.md tailored to it.</p></a>
<a class="doc-card" href="../agent/"><strong>Polyglotarium Agent</strong><span>The runtime</span><p>The loop, the tools, the modes, hooks, sessions and MCP.</p></a>
<a class="doc-card" href="roadmap.html"><strong>Roadmap</strong><span>What is next</span><p>What shipped, what is planned, and what is deliberately left out.</p></a>
<a class="doc-card" href="scanner-triage-7.10.0.html"><strong>Scanner finding review</strong><span>7.10.0 · 300 records</span><p>Individual IDs, severity, source locations and contextual dispositions across all source roots.</p></a>
<a class="doc-card" href="seven-language-claim-audit-7.10.0.html"><strong>Seven-language claim audit</strong><span>Official sources · 2026-12-21</span><p>Claim-level evidence for the seven principal language references, with scope boundaries.</p></a>
<a class="doc-card" href="manual-accessibility-visual-qa-7.10.0.html"><strong>Manual accessibility and visual QA</strong><span>Static pass · manual NOT RUN</span><p>Static checks passed; device/browser and assistive-technology test matrix is recorded as outstanding.</p></a>
<a class="doc-card" href="language-reference-policy.html"><strong>Language reference policy</strong><span>Evidence and version checks</span><p>How language claims, official sources, examples and editorial review are verified.</p></a>
<a class="doc-card" href="trust-model.html"><strong>Runtime trust model</strong><span>Security boundaries</span><p>Permissions, sensitive paths, transcript handling, command execution and what is not sandboxed.</p></a>
<a class="doc-card" href="security-audit.html"><strong>Security review record</strong><span>What was checked</span><p>Scope, method, measured scan results, triaged findings and the checks that were not run.</p></a>
<a class="doc-card" href="independent-design-notes.html"><strong>Independent design notes</strong><span>Architecture research</span><p>High-level engineering principles considered from public projects, implemented independently here.</p></a>
<a class="doc-card" href="contributing.html"><strong>Contributing</strong><span>CONTRIBUTING.md</span><p>The eleven-section contract, how to add a language or a rule, and the one command to run before a pull request.</p></a>
"""
    body = f"""
<section class="wrap page-head">
  <p class="eyebrow">Documentation</p>
  <h1>Docs</h1>
  <p class="lede">The skill's own documents, rendered.</p>
</section>
<section class="wrap block"><div class="doc-grid">{cards}</div></section>
"""
    return layout("Docs", body, root="..", section="/docs/")


def page_doc(title, text, root="..", section="/docs/", crumb=None, strip_h1=False) -> str:
    trail = crumb if crumb is not None else f'<a href="index.html">Docs</a> / '
    body_text = strip_lead_heading(text) if strip_h1 else strip_front_matter(text)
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
  <p class="eyebrow">About</p>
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
  <p class="eyebrow">Agent context</p>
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
    return layout("Export agent rules", body, root=".", section="/agent-rules.html")


def page_404() -> str:
    body = """
<section class="wrap page-head">
  <h1>Page not found</h1>
  <p class="lede">That page is not in the pack. Start from the language index instead.</p>
  <p><a class="btn primary" href="/languages/">Browse languages</a></p>
</section>
"""
    return layout("Not found", body, root="")


# ------------------------------------------------------------------- assets

CSS = """
:root{
  --bg:#fbfbfd;--panel:#ffffff;--ink:#12141f;--muted:#5b6178;--line:#e5e7f0;
  --indigo:#4f46e5;--teal:#0f766e;--coral:#c2410c;
  --good:#0f766e;--mid:#b45309;--low:#5b6178;--hi:#b91c1c;
  --radius:16px;--shadow:0 1px 2px rgba(16,18,32,.04),0 8px 24px -12px rgba(16,18,32,.18);
}
@media (prefers-color-scheme:dark){:root{
  --bg:#0b0d16;--panel:#131727;--ink:#eceef8;--muted:#98a0bb;--line:#242942;
  --indigo:#8f8bff;--teal:#2dd4bf;--coral:#fb923c;--good:#2dd4bf;--mid:#fbbf24;--low:#98a0bb;--hi:#f87171;
  --shadow:0 1px 2px rgba(0,0,0,.4),0 12px 32px -16px rgba(0,0,0,.8);
}}
:root[data-theme="dark"]{--bg:#0b0d16;--panel:#131727;--ink:#eceef8;--muted:#98a0bb;--line:#242942;--indigo:#8f8bff;--teal:#2dd4bf;--coral:#fb923c;--good:#2dd4bf;--mid:#fbbf24;--low:#98a0bb;--hi:#f87171}
:root[data-theme="light"]{--bg:#fbfbfd;--panel:#fff;--ink:#12141f;--muted:#5b6178;--line:#e5e7f0;--indigo:#4f46e5;--teal:#0f766e;--coral:#c2410c;--good:#0f766e;--mid:#b45309;--low:#5b6178;--hi:#b91c1c}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;overflow-x:hidden;background:var(--bg);color:var(--ink);font:16px/1.68 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--indigo);text-decoration:none}
a:hover{text-decoration:underline;text-underline-offset:2px}
.wrap{max-width:1160px;margin:0 auto;padding:0 24px}
.skip{position:absolute;left:-999px}
.skip:focus{left:12px;top:12px;background:var(--panel);padding:8px 12px;z-index:99}

/* header */
.site-head{position:sticky;top:0;z-index:30;background:color-mix(in srgb,var(--bg) 86%,transparent);backdrop-filter:blur(14px) saturate(140%);border-bottom:1px solid var(--line)}
.head-inner{display:flex;align-items:center;gap:22px;height:66px}
.brand{display:flex;align-items:center;gap:11px;color:var(--ink);font-weight:700;letter-spacing:-.02em;font-size:17px}
.brand em{display:block;font:400 11px/1.25 ui-sans-serif,system-ui;color:var(--muted);font-style:normal;letter-spacing:.03em}
.brand img{border-radius:9px}
.site-nav{display:flex;gap:4px;margin-left:auto;font-size:14px}
.site-nav a{color:var(--muted);padding:7px 11px;border-radius:9px}
.site-nav a:hover{background:color-mix(in srgb,var(--line) 45%,transparent);text-decoration:none}
.site-nav a.on{color:var(--ink);background:color-mix(in srgb,var(--line) 55%,transparent);font-weight:600}
.head-tools{display:flex;gap:8px;align-items:center}
button{font:inherit;cursor:pointer;border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:10px;padding:7px 11px;font-size:13px}
button:hover{border-color:color-mix(in srgb,var(--indigo) 40%,var(--line))}
kbd{border:1px solid var(--line);border-radius:5px;padding:1px 5px;font-size:11px;color:var(--muted);font-family:ui-monospace,monospace}

/* hero */
.hero{padding:84px 0 52px;border-bottom:1px solid var(--line);position:relative;overflow:hidden;
  background:
    radial-gradient(820px 320px at 8% -12%,color-mix(in srgb,var(--indigo) 18%,transparent),transparent 70%),
    radial-gradient(640px 300px at 92% -4%,color-mix(in srgb,var(--teal) 16%,transparent),transparent 70%)}
.eyebrow{margin:0 0 14px;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--coral);font-weight:700}
h1{font-size:clamp(32px,4.6vw,54px);line-height:1.05;letter-spacing:-.035em;margin:0 0 18px;font-weight:750}
h2{font-size:23px;letter-spacing:-.02em;margin:40px 0 14px;font-weight:700}
h3{font-size:17px;margin:0 0 8px;letter-spacing:-.01em}
.lede{font-size:17.5px;color:var(--muted);max-width:74ch;margin:0 0 24px}
.hero-actions{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 34px}
.btn{display:inline-block;border:1px solid var(--line);border-radius:11px;padding:11px 17px;background:var(--panel);color:var(--ink);font-weight:600;font-size:14px;transition:.15s}
.btn.primary{background:var(--indigo);border-color:var(--indigo);color:#fff}
.btn:hover{text-decoration:none;transform:translateY(-1px);box-shadow:var(--shadow)}

/* stats */
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.stats-tight{grid-template-columns:repeat(auto-fit,minmax(130px,210px));margin-top:22px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px 18px}
.stat strong{display:block;font-size:26px;letter-spacing:-.03em;font-weight:750}
.stat span{font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.1em}

/* blocks */
.block{padding-top:48px;padding-bottom:48px}
.block-head{display:flex;align-items:baseline;justify-content:space-between;gap:16px}
.block-head h2{margin:0 0 16px}
.block-lede{color:var(--muted);margin:0 0 20px;max-width:74ch}
.more{font-size:14px;white-space:nowrap}

/* cards */
.lang-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:12px}
.lang-card{display:flex;flex-direction:column;gap:5px;background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px 18px;color:var(--ink);transition:.16s}
.lang-card:hover{text-decoration:none;border-color:color-mix(in srgb,var(--indigo) 45%,var(--line));transform:translateY(-2px);box-shadow:var(--shadow)}
.lang-card strong{font-size:16.5px;letter-spacing:-.01em}
.lang-meta{font-size:12px;color:var(--muted);line-height:1.5}
.doc-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(268px,1fr));gap:12px}
.doc-card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:18px;color:var(--ink);display:flex;flex-direction:column;gap:5px;transition:.16s}
.doc-card:hover{text-decoration:none;border-color:color-mix(in srgb,var(--indigo) 45%,var(--line));transform:translateY(-2px);box-shadow:var(--shadow)}
.doc-card strong{font-size:16px;letter-spacing:-.01em}
.doc-card span{font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.09em}
.doc-card p{font-size:13.5px;color:var(--muted);margin:4px 0 0}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:20px}
.card p{margin:0;color:var(--muted);font-size:14px}

/* chips */
.chip{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;border-radius:999px;padding:3px 10px;border:1px solid var(--line);color:var(--low);background:color-mix(in srgb,var(--low) 7%,transparent)}
.chip-high{color:var(--hi);border-color:color-mix(in srgb,var(--hi) 35%,var(--line));background:color-mix(in srgb,var(--hi) 9%,transparent)}
.chip-mid{color:var(--mid);border-color:color-mix(in srgb,var(--mid) 35%,var(--line));background:color-mix(in srgb,var(--mid) 9%,transparent)}
.chip-link{text-transform:none;letter-spacing:0;font-weight:600;font-size:13px;color:var(--ink);margin:0 6px 6px 0}
.chips{display:flex;flex-wrap:wrap;gap:6px}

/* poster strip */
.poster-wrap{padding-top:34px}
.poster{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px}
.poster-cell{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--indigo);border-radius:12px;padding:12px 14px}
.poster-cell span{display:block;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.poster-cell strong{font-size:14px;font-weight:650;line-height:1.45}
.poster-cell code{background:none;padding:0;font-size:13px}

/* page furniture */
.page-head{padding-top:46px;padding-bottom:8px}
.crumbs{font-size:13px;color:var(--muted);margin-bottom:14px}
.two-col{display:grid;grid-template-columns:minmax(0,1fr) 252px;gap:48px;align-items:start}
.toc{position:sticky;top:92px;border-left:1px solid var(--line);padding-left:16px;font-size:13px;max-height:72vh;overflow:auto}
.toc-title{font-size:10.5px;text-transform:uppercase;letter-spacing:.13em;color:var(--muted);margin:0 0 8px}
.toc a{display:block;padding:3px 0;color:var(--muted)}
.toc a:hover{color:var(--ink);text-decoration:none}
.pager{display:flex;justify-content:space-between;gap:16px;font-size:14px;border-top:1px solid var(--line);padding-top:20px}
.muted{color:var(--muted)}
.filter{width:100%;max-width:470px;padding:11px 15px;border-radius:11px;border:1px solid var(--line);background:var(--panel);color:var(--ink);font:inherit}
.filter:focus{outline:2px solid color-mix(in srgb,var(--indigo) 40%,transparent);outline-offset:1px}
.empty{color:var(--muted);padding:20px 0}

/* tables */
.table-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:13px;background:var(--panel);margin:0 0 16px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child th,tr:last-child td{border-bottom:0}
tbody tr:hover{background:color-mix(in srgb,var(--line) 28%,transparent)}
table.grid thead th{font-size:10.5px;letter-spacing:.11em;text-transform:uppercase;color:var(--muted);font-weight:700;background:color-mix(in srgb,var(--line) 25%,transparent)}
table.route td:first-child{font-weight:600;width:34%}
table.rules td:nth-child(3){min-width:220px}
table.rules td:nth-child(4){min-width:260px;color:var(--muted)}
td.num{text-align:right;font-variant-numeric:tabular-nums}

/* module blocks */
.modules{display:grid;gap:14px}
.module{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:20px}
.module-head{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px}
.module-head h3{margin:0}
.module-cat{font-size:10.5px;letter-spacing:.11em;text-transform:uppercase;color:var(--muted)}
.module-purpose{color:var(--muted);margin:0 0 12px;font-size:14px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.flag{font-size:10.5px;text-transform:uppercase;letter-spacing:.11em;color:var(--mid);margin:10px 0 4px;font-weight:700}
.prose{max-width:78ch}

/* article body */
.doc-body{max-width:82ch}
.doc-body > *{max-width:82ch}
.doc-body h1{font-size:34px;margin:0 0 16px}
.doc-body h2{font-size:21px;margin:38px 0 12px;padding-top:18px;border-top:1px solid var(--line)}
.doc-body h3{font-size:16.5px;margin:24px 0 8px}
.doc-body p{margin:0 0 14px}
.doc-body ul,.doc-body ol{margin:0 0 16px;padding-left:22px}
.doc-body li{margin:5px 0}
.doc-body li > ul,.doc-body li > ol{margin:5px 0 5px}
.doc-body pre{background:#0e1220;color:#e7eaf6;border:1px solid #1e2438;border-radius:12px;padding:15px 17px;overflow:auto;font-size:13px;line-height:1.55;margin:0 0 16px}
:root[data-theme="light"] .doc-body pre{background:#0e1220}
.doc-body code{background:color-mix(in srgb,var(--line) 55%,transparent);padding:1px 5px;border-radius:5px;font-size:.9em;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.doc-body pre code{background:none;padding:0;color:inherit;font-size:13px}
.doc-body blockquote{border-left:3px solid var(--indigo);margin:16px 0;padding:4px 18px;color:var(--muted)}
.doc-body hr{border:0;border-top:1px solid var(--line);margin:28px 0}

/* command palette */
.palette{position:fixed;inset:0;z-index:80;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(10px);padding:9vh 20px}
.palette-box{max-width:680px;margin:0 auto;background:var(--panel);border:1px solid var(--line);border-radius:16px;box-shadow:0 24px 60px -20px rgba(16,18,32,.45);overflow:hidden}
.palette-box input{width:100%;border:0;border-bottom:1px solid var(--line);background:transparent;color:var(--ink);font:inherit;font-size:16px;padding:16px 18px;outline:none}
.palette-hint{font-size:11.5px;color:var(--muted);padding:8px 18px;border-bottom:1px solid var(--line);letter-spacing:.02em}
.palette-results{list-style:none;margin:0;padding:6px;max-height:58vh;overflow:auto}
.palette-results li{padding:0}
.palette-results a{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:10px;color:var(--ink)}
.palette-results a:hover,.palette-results li.is-active a{background:color-mix(in srgb,var(--indigo) 10%,transparent);text-decoration:none}
.palette-results .p-type{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);min-width:66px}
.palette-results .p-title{font-weight:600;font-size:14.5px}
.palette-results .p-sub{color:var(--muted);font-size:12px;margin-left:auto}
.palette-empty{padding:18px;color:var(--muted);font-size:14px}

/* copy button on code blocks */
.code-block{position:relative}
.code-block .copy{position:absolute;top:8px;right:8px;font-size:11px;padding:4px 9px;border-radius:7px;border:1px solid #2b3350;background:#161c2e;color:#c7cbe0;opacity:0;transition:opacity .15s}
.code-block:hover .copy,.code-block:focus-within .copy{opacity:1}
.code-block .copy.done{color:#5eead4;border-color:#2dd4bf}
@media (hover:none){.code-block .copy{opacity:1}}

/* router */
.router{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:22px;box-shadow:var(--shadow)}
.router textarea{width:100%;min-height:84px;resize:vertical;border:1px solid var(--line);border-radius:11px;background:var(--bg);color:var(--ink);font:inherit;font-size:14px;padding:12px 14px;outline:none}
.router textarea:focus{border-color:color-mix(in srgb,var(--indigo) 55%,var(--line))}
.router-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:12px}
.router-out{margin-top:16px;border-top:1px solid var(--line);padding-top:14px}
.router-out h3{margin:0 0 6px;font-size:16px}
.router-out p{margin:0 0 8px;color:var(--muted);font-size:14px}
.pill{display:inline-block;font-size:12.5px;padding:5px 11px;border-radius:999px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer;margin:0 6px 6px 0}
.pill:hover{border-color:color-mix(in srgb,var(--indigo) 50%,var(--line))}
.pill[aria-pressed="true"]{background:var(--indigo);border-color:var(--indigo);color:#fff}

/* playground */
.play-grid{display:grid;grid-template-columns:1.15fr 1fr 1fr;gap:14px;align-items:start}
.play-pane{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);display:flex;flex-direction:column;min-height:460px;overflow:hidden}
.pane-head{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 14px;border-bottom:1px solid var(--line);font-size:12px;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);font-weight:700}
.pane-head select{text-transform:none;letter-spacing:0;font-weight:400;font-size:12.5px;max-width:60%}
.pane-foot{display:flex;align-items:center;gap:8px;padding:8px 14px;border-top:1px solid var(--line);margin:0}
.play-pane textarea{flex:1;border:0;outline:none;resize:none;background:transparent;color:var(--ink);font:12.5px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;padding:12px 14px;min-height:220px}
.play-findings{padding:10px;overflow:auto;max-height:560px}
.play-finding{border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin-bottom:8px}
.play-finding-head{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12px}
.play-finding p{margin:6px 0 0;font-size:13px}
.play-fix{color:var(--muted)}
.play-finding pre{margin:8px 0 0;background:#0e1220;color:#e7eaf6;border-radius:8px;padding:8px 10px;font-size:12px;overflow:auto}
@media (max-width:1040px){.play-grid{grid-template-columns:1fr}}

/* before and after */
.diff-cols{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.diff-side{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--panel)}
.diff-label{margin:0;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;padding:8px 12px;border-bottom:1px solid var(--line)}
.diff-side.bad .diff-label{color:#b91c1c;background:color-mix(in srgb,#b91c1c 8%,transparent)}
.diff-side.good .diff-label{color:var(--good);background:color-mix(in srgb,var(--good) 8%,transparent)}
.diff-side pre{margin:0;border:0;border-radius:0;background:#0e1220;color:#e7eaf6;padding:14px;font-size:12.5px;line-height:1.55;overflow:auto}
.diff-side.bad pre{box-shadow:inset 3px 0 0 #b91c1c}
.diff-side.good pre{box-shadow:inset 3px 0 0 #0f766e}
@media (max-width:760px){.diff-cols{grid-template-columns:1fr}}

/* agent exporter */
.lang-checks{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:6px 14px;margin:0 0 20px;max-height:340px;overflow:auto;padding:4px 2px}
.lang-check{display:flex;align-items:center;gap:8px;font-size:14px;padding:3px 0}
.lang-check input{accent-color:var(--indigo)}
.export-out{background:#0e1220;color:#e7eaf6;border:1px solid #1e2438;border-radius:12px;padding:16px 18px;font-size:13px;line-height:1.55;overflow:auto;max-height:60vh;white-space:pre-wrap}

/* footer + search */
.site-foot{border-top:1px solid var(--line);margin-top:48px;padding-top:30px;padding-bottom:30px;font-size:13px;color:var(--muted)}
.foot-inner{display:flex;justify-content:space-between;gap:24px;flex-wrap:wrap}
.foot-inner p{max-width:64ch;margin:0}
.search-panel{position:fixed;inset:0;background:color-mix(in srgb,var(--bg) 93%,transparent);backdrop-filter:blur(8px);z-index:60;padding:9vh 24px}
.search-box{display:flex;gap:8px;max-width:680px;margin:0 auto}
.search-box input{flex:1;padding:15px 17px;border-radius:13px;border:1px solid var(--line);background:var(--panel);color:var(--ink);font:inherit;font-size:16px}
.search-results{list-style:none;max-width:680px;margin:12px auto;padding:0;max-height:64vh;overflow:auto}
.search-results li a{display:block;background:var(--panel);border:1px solid var(--line);border-radius:11px;padding:11px 15px;margin-bottom:6px;color:var(--ink)}
.search-results li a:hover{text-decoration:none;border-color:color-mix(in srgb,var(--indigo) 45%,var(--line))}
.search-results small{color:var(--muted);display:block;font-size:12px}

/* ---- colour and motion ---- */
.hero{position:relative;isolation:isolate}
.hero::before,.hero::after{content:"";position:absolute;z-index:-1;border-radius:50%;filter:blur(80px);opacity:.32;pointer-events:none}
.hero::before{width:520px;height:520px;left:-120px;top:-220px;background:radial-gradient(circle at 30% 30%,#6366f1,transparent 70%);animation:drift 18s ease-in-out infinite}
.hero::after{width:460px;height:460px;right:-140px;top:-160px;background:radial-gradient(circle at 60% 40%,#14b8a6,transparent 70%);animation:drift 22s ease-in-out infinite reverse}
@keyframes drift{0%,100%{transform:translate3d(0,0,0) scale(1)}50%{transform:translate3d(40px,30px,0) scale(1.12)}}

.eyebrow{background:linear-gradient(90deg,#f97316,#ec4899,#6366f1);-webkit-background-clip:text;background-clip:text;color:transparent;background-size:200% 100%;animation:slide 6s linear infinite}
@keyframes slide{to{background-position:200% 0}}

.btn.primary{background:linear-gradient(120deg,#4f46e5,#7c3aed 55%,#0d9488);background-size:160% 100%;transition:background-position .5s,transform .18s,box-shadow .18s}
.btn.primary:hover{background-position:100% 0;box-shadow:0 10px 28px -10px rgba(79,70,229,.7)}

.lang-card,.doc-card,.card,.module,.stat{position:relative;overflow:hidden}
.lang-card::before,.doc-card::before,.card::before{content:"";position:absolute;inset:0 0 auto 0;height:3px;background:linear-gradient(90deg,#6366f1,#14b8a6,#f97316);opacity:0;transition:opacity .25s}
.lang-card:hover::before,.doc-card:hover::before,.card:hover::before{opacity:1}
.lang-card:nth-child(3n+2)::before,.doc-card:nth-child(3n+2)::before{background:linear-gradient(90deg,#14b8a6,#6366f1)}
.lang-card:nth-child(3n+3)::before,.doc-card:nth-child(3n+3)::before{background:linear-gradient(90deg,#f97316,#ec4899)}

.poster-cell{transition:transform .25s ease,border-color .25s ease,box-shadow .25s ease}
.poster-cell:hover{transform:translateY(-3px);box-shadow:var(--shadow);border-left-color:var(--teal)}

.site-nav a{position:relative}
.site-nav a::after{content:"";position:absolute;left:11px;right:11px;bottom:4px;height:2px;border-radius:2px;background:linear-gradient(90deg,#6366f1,#14b8a6);transform:scaleX(0);transform-origin:left;transition:transform .25s ease}
.site-nav a:hover::after,.site-nav a.on::after{transform:scaleX(1)}

.toc a{transition:color .18s,transform .18s}
.toc a:hover{transform:translateX(3px)}

.js .rv{opacity:0;transform:translateY(14px);transition:opacity .45s cubic-bezier(.22,.7,.3,1),transform .45s cubic-bezier(.22,.7,.3,1)}
.js .rv.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){
  .hero::before,.hero::after,.eyebrow{animation:none}
  .js .rv{opacity:1;transform:none;transition:none}
  html{scroll-behavior:auto}
}

@media print{
  .site-head,.site-foot,.palette,.search-open,.theme-toggle,.toc,.pager,.hero::before,.hero::after,.copy{display:none!important}
  body{background:#fff;color:#000;font-size:11pt}
  .wrap{max-width:none;padding:0}
  .doc-body h2{page-break-after:avoid}
  .doc-body pre{background:#f4f4f4;color:#111;border:1px solid #ddd;white-space:pre-wrap}
  a{color:#000;text-decoration:underline}
  .two-col{display:block}
}
@media (max-width:980px){
  .head-inner{flex-wrap:wrap;height:auto;padding-top:10px;padding-bottom:8px;gap:8px}
  .brand{order:1}
  .head-tools{order:2;margin-left:auto}
  .site-nav{order:3;width:100%;display:flex;gap:2px;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch}
  .site-nav::-webkit-scrollbar{display:none}
  .site-nav a{white-space:nowrap;padding:6px 10px;font-size:13px}
  .stats-tight{grid-template-columns:repeat(2,minmax(0,1fr))}
  .stats{gap:10px}
  .stat{padding:13px 14px}
  .stat strong{font-size:22px}
}
@media (max-width:860px){.two-col{grid-template-columns:1fr}.toc{display:none}.hero{padding:60px 0 40px}}

/* ---- quiet polish, accessibility and touch ergonomics ---- */
:root{color-scheme:light dark;scroll-padding-top:88px}
html{scrollbar-gutter:stable}
body{background-image:radial-gradient(900px 520px at 50% -260px,color-mix(in srgb,var(--indigo) 6%,transparent),transparent 72%)}
.wrap{max-width:1220px}
.hero{padding-top:clamp(64px,8vw,104px);padding-bottom:clamp(44px,6vw,72px)}
.hero h1{max-width:19ch;text-wrap:balance}
.lede{line-height:1.72;text-wrap:pretty}
.block{padding-top:clamp(38px,5vw,60px);padding-bottom:clamp(38px,5vw,60px)}
.lang-card,.doc-card,.card,.module,.stat,.router,.play-pane,.diff-side{border-radius:18px}
.lang-card,.doc-card,.card,.module,.stat{box-shadow:0 1px 1px color-mix(in srgb,var(--ink) 3%,transparent),0 10px 26px -22px color-mix(in srgb,var(--ink) 35%,transparent)}
.lang-card:hover,.doc-card:hover,.card:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--indigo) 34%,var(--line));box-shadow:0 14px 30px -22px color-mix(in srgb,var(--indigo) 40%,transparent)}
button,.btn,.pill,.site-nav a,.palette-results a{min-height:40px}
button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible,[tabindex]:focus-visible{outline:3px solid color-mix(in srgb,var(--indigo) 72%,white);outline-offset:3px}
.skip:focus{left:16px;top:12px;border-radius:8px;box-shadow:var(--shadow)}
.site-nav a{padding:8px 11px}
.btn{padding:12px 18px}
.btn.primary{box-shadow:0 8px 20px -14px var(--indigo)}
.router{padding:clamp(18px,3vw,28px)}
.router textarea,.play-pane textarea,.palette-box input{border-radius:0}
.router textarea:focus{outline:3px solid color-mix(in srgb,var(--indigo) 35%,transparent);outline-offset:1px}
.palette{display:grid;place-items:start center;padding:clamp(16px,9vh,92px) 16px 16px}
/* The palette and other overlays set display in author CSS, which beats the UA
   rule for [hidden]; without this the dialog is visible on load. */
[hidden]{display:none!important}
.palette-box{width:min(100%,720px);border-radius:20px}
.palette-box input{padding:19px 20px;font-size:16px}
.palette-results a{min-height:44px}
.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.site-foot{line-height:1.8}
@media (max-width:640px){
  .wrap{padding-left:18px;padding-right:18px}
  .head-inner{gap:6px}
  .brand{font-size:15px}
  .head-tools{gap:6px}
  .head-tools button{min-height:38px;padding:6px 9px}
  .hero{padding-top:52px}
  h1{font-size:clamp(30px,10vw,44px)}
  .lede{font-size:16px}
  .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
  .stats-tight{grid-template-columns:repeat(2,minmax(0,1fr))}
  .block-head{display:block}
  .block-head .more{display:inline-block;margin-bottom:12px}
  .palette{padding-top:12px}
  .palette-results .p-sub{display:none}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{scroll-behavior:auto!important;animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}
}


/* 7.7 — editorial interface refresh: quiet surfaces, stronger hierarchy, less chrome. */
:root{
  color-scheme:light;
  --bg:#f5f6f8;--panel:#fff;--ink:#171a22;--muted:#667080;--line:#e2e6eb;
  --indigo:#3159d9;--teal:#087f78;--coral:#c65b35;--good:#087f78;--mid:#a65a12;--low:#667080;--hi:#b42318;
  --radius:12px;--shadow:0 1px 2px rgba(18,27,43,.04),0 10px 28px -20px rgba(18,27,43,.24);
}
:root[data-theme="dark"]{color-scheme:dark;--bg:#101419;--panel:#171e25;--ink:#edf1f5;--muted:#a1acb8;--line:#2a3540;--indigo:#91aaff;--teal:#5dd5c6;--coral:#ff9c78;--good:#5dd5c6;--mid:#f3bd70;--low:#a1acb8;--hi:#ff9389;--shadow:0 1px 2px rgba(0,0,0,.25),0 14px 34px -22px rgba(0,0,0,.7)}
:root[data-theme="light"]{color-scheme:light;--bg:#f5f6f8;--panel:#fff;--ink:#171a22;--muted:#667080;--line:#e2e6eb;--indigo:#3159d9;--teal:#087f78;--coral:#c65b35;--good:#087f78;--mid:#a65a12;--low:#667080;--hi:#b42318}
html{scroll-padding-top:88px}
body{font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif;line-height:1.65;letter-spacing:-.008em}
.wrap{max-width:1240px;padding-inline:clamp(18px,4vw,48px)}
.site-head{background:color-mix(in srgb,var(--panel) 92%,transparent);border-bottom:1px solid var(--line);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px)}
.head-inner{min-height:72px;gap:24px}.brand{font-size:17px;letter-spacing:-.035em}.brand img{width:34px;height:34px}.brand em{font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-style:normal}
.site-nav{gap:4px}.site-nav a{padding:8px 10px;border-radius:8px;color:var(--muted);font-size:13px;font-weight:600}.site-nav a:hover,.site-nav a.on{background:color-mix(in srgb,var(--indigo) 9%,var(--panel));color:var(--ink);text-decoration:none}
.head-tools button{border:1px solid var(--line);border-radius:9px;background:var(--panel);font-weight:600;color:var(--ink)}
.hero{position:relative;overflow:hidden;padding:clamp(66px,9vw,112px) 0 clamp(52px,7vw,82px);background:linear-gradient(180deg,color-mix(in srgb,var(--indigo) 5%,var(--bg)),var(--bg) 82%);border-bottom:1px solid var(--line)}
.hero:before{content:"";position:absolute;width:440px;height:440px;right:-180px;top:-230px;border:1px solid color-mix(in srgb,var(--indigo) 22%,transparent);border-radius:50%;box-shadow:0 0 0 42px color-mix(in srgb,var(--indigo) 3%,transparent),0 0 0 84px color-mix(in srgb,var(--indigo) 2%,transparent);pointer-events:none}
.hero .wrap{position:relative}.eyebrow{display:inline-flex;align-items:center;gap:9px;color:var(--teal);font-size:11px;font-weight:800;letter-spacing:.13em;text-transform:uppercase}.eyebrow:before{content:"";width:20px;height:2px;background:currentColor;border-radius:3px}
h1,h2,h3{letter-spacing:-.045em;line-height:1.13}h1{font-size:clamp(40px,6.2vw,76px);max-width:900px;font-weight:760;line-height:1.03;margin:18px 0 22px}h2{font-size:clamp(24px,3vw,34px);font-weight:720}h3{font-size:19px;font-weight:700}
.hero .lede{max-width:760px;font-size:clamp(16px,1.6vw,19px);line-height:1.7;color:var(--muted)}.hero .lede strong{color:var(--ink)}
.hero-actions{margin-top:30px;gap:10px}.btn{border-radius:9px;min-height:44px;padding:10px 16px;font-weight:650;box-shadow:none}.btn.primary{background:var(--indigo);border-color:var(--indigo);color:white}.btn:hover{transform:translateY(-1px);text-decoration:none;box-shadow:0 6px 18px -12px var(--indigo)}
.stats{max-width:900px;margin-top:52px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;border:1px solid var(--line);border-radius:12px;background:var(--panel);overflow:hidden;box-shadow:var(--shadow)}.stat{padding:19px 22px;border-right:1px solid var(--line);background:transparent}.stat:last-child{border:0}.stat strong{font-size:30px;line-height:1.1;letter-spacing:-.05em}.stat span{font-size:12px;color:var(--muted);font-weight:600}
.block{padding-top:clamp(42px,6vw,72px);padding-bottom:clamp(8px,2vw,18px)}.block-head{align-items:end;margin-bottom:12px}.block-head h2{margin:0}.block-lede{max-width:760px;color:var(--muted);font-size:15px;margin:8px 0 24px}.more{font-size:13px;font-weight:700}
.router,.card,.lang-card,.doc-card,.module,.poster-cell{border:1px solid var(--line);border-radius:12px;background:var(--panel);box-shadow:var(--shadow)}.router{padding:clamp(16px,3vw,26px)}.router textarea,.filter,.palette input{border:1px solid var(--line);border-radius:9px;background:var(--bg);color:var(--ink);outline:none}.router textarea:focus,.filter:focus,.palette input:focus{border-color:var(--indigo);box-shadow:0 0 0 3px color-mix(in srgb,var(--indigo) 16%,transparent)}
.pill{border:1px solid var(--line);background:var(--panel);border-radius:999px;padding:7px 12px;font-weight:600;color:var(--muted)}.pill[aria-pressed="true"],.pill:hover{background:color-mix(in srgb,var(--indigo) 9%,var(--panel));border-color:color-mix(in srgb,var(--indigo) 40%,var(--line));color:var(--ink)}
.lang-grid{grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px}.lang-card{padding:16px 17px;min-height:94px;display:flex;flex-direction:column;gap:5px;transition:border-color .16s,transform .16s,box-shadow .16s}.lang-card strong,.doc-card strong{font-size:15px;letter-spacing:-.02em}.lang-card:hover,.doc-card:hover{border-color:color-mix(in srgb,var(--indigo) 45%,var(--line));transform:translateY(-2px);box-shadow:0 10px 24px -18px var(--indigo);text-decoration:none}.lang-meta{font-size:11px;color:var(--muted);line-height:1.45}.doc-grid{grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}.doc-card{padding:18px 19px;transition:border-color .16s,transform .16s,box-shadow .16s}.doc-card p{font-size:13px;color:var(--muted);line-height:1.55;margin:8px 0 0}.cols{gap:12px}.card{padding:20px}.card p{color:var(--muted);font-size:14px}
.page-head{padding-top:58px;padding-bottom:28px}.page-head h1{font-size:clamp(36px,5vw,56px);margin:12px 0}.page-head .lede{max-width:780px;color:var(--muted);font-size:16px}.filter{width:min(100%,560px);padding:12px 14px}
.doc-body{max-width:850px;font-size:15px;line-height:1.78}.doc-body h2{margin-top:2.1em;padding-bottom:9px;border-bottom:1px solid var(--line)}.doc-body h3{margin-top:1.7em}.doc-body p,.doc-body li{color:var(--ink)}.doc-body blockquote{border-left:3px solid var(--teal);background:color-mix(in srgb,var(--teal) 6%,var(--panel));border-radius:0 9px 9px 0;padding:12px 16px;color:var(--muted)}
pre,code{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace}pre{font-size:12.5px;line-height:1.65;border:1px solid var(--line);border-radius:10px;background:color-mix(in srgb,var(--bg) 72%,var(--panel));padding:18px;max-width:100%;overflow:auto}.code-block{position:relative}.copy{border:1px solid var(--line);border-radius:7px;background:var(--panel);color:var(--muted);font-size:11px;font-weight:700;padding:5px 9px}.copy:hover,.copy.done{color:var(--teal);border-color:var(--teal)}
table{border-collapse:separate;border-spacing:0;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:var(--panel)}th{background:color-mix(in srgb,var(--bg) 80%,var(--panel));font-size:11px;text-transform:uppercase;letter-spacing:.07em;color:var(--muted)}td,th{padding:11px 13px;border-bottom:1px solid var(--line)}tr:last-child td{border-bottom:0}td{font-size:13px}tbody tr:hover{background:color-mix(in srgb,var(--indigo) 3%,var(--panel))}
.palette{background:rgba(9,14,22,.64);backdrop-filter:blur(8px)}.palette-box{border:1px solid var(--line);border-radius:14px;box-shadow:0 24px 90px rgba(0,0,0,.25);background:var(--panel)}.palette input{font-size:15px;padding:15px}.palette-results li a{border-radius:8px}.palette-results li.is-active a{background:color-mix(in srgb,var(--indigo) 10%,var(--panel))}
.site-foot{margin-top:70px;border-top:1px solid var(--line);background:color-mix(in srgb,var(--panel) 75%,var(--bg));color:var(--muted)}.site-foot strong{color:var(--ink)}
:focus-visible{outline:3px solid color-mix(in srgb,var(--indigo) 75%,white);outline-offset:3px}
@media(max-width:850px){.site-nav{display:flex;order:3;width:100%;overflow-x:auto;overflow-y:hidden;white-space:nowrap;scrollbar-width:none;-webkit-overflow-scrolling:touch}.site-nav::-webkit-scrollbar{display:none}.head-inner{min-height:64px;flex-wrap:wrap}.stats{margin-top:34px}}
@media(max-width:600px){.hero{padding-top:54px}.hero:before{right:-300px}.hero-actions{align-items:stretch}.hero-actions .btn{justify-content:center}.stats{grid-template-columns:repeat(2,minmax(0,1fr));margin-top:34px}.stat{padding:15px 16px}.stat:nth-child(2){border-right:0}.stat:nth-child(-n+2){border-bottom:1px solid var(--line)}.stat strong{font-size:25px}.block{padding-top:42px}.lang-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.lang-card{padding:13px;min-height:84px}.doc-grid{grid-template-columns:1fr}.page-head{padding-top:38px}}
"""

JS = read_text(os.path.join(os.path.dirname(os.path.abspath(__file__)), "site.js"))


SERVICE_WORKER = """/* Polyglotarium service worker: network-first for pages, cache-first for assets. */
const CACHE = 'polyglotarium-v6';

self.addEventListener('install', function () { self.skipWaiting(); });

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('fetch', function (event) {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;

  if (req.mode === 'navigate') {
    event.respondWith(
      fetch(req).then(function (res) {
        const copy = res.clone();
        caches.open(CACHE).then(function (c) { c.put(req, copy); });
        return res;
      }).catch(function () {
        return caches.match(req).then(function (hit) { return hit || caches.match('/404.html'); });
      })
    );
    return;
  }

  event.respondWith(
    caches.match(req).then(function (hit) {
      if (hit) return hit;
      return fetch(req).then(function (res) {
        if (res.ok && (url.pathname.indexOf('/assets/') === 0 || url.pathname.indexOf('/data/') === 0)) {
          const copy = res.clone();
          caches.open(CACHE).then(function (c) { c.put(req, copy); });
        }
        return res;
      });
    })
  );
});
"""

MARK = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" role="img" aria-label="Polyglotarium">
  <rect width="64" height="64" rx="16" fill="#17243b"/>
  <path d="M17 17v30M17 17h17a11 11 0 0 1 0 22H17" fill="none" stroke="#f5f7fb" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M42 19l7 13-7 13" fill="none" stroke="#65d8c7" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="49" cy="13" r="3" fill="#91aaff"/>
</svg>"""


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
    for asset in ("sutra.js", "playground.js"):
        src = os.path.join(ROOT, "tools", asset)
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(OUT, "assets", asset))
    write("tools/index.html", page_tools(tools, sutra))
    write("evals/index.html", page_evals(evals, eval_notes))
    write("docs/index.html", page_docs_index(read_text(os.path.join(SKILL, "SKILL.md")),
                                             read_text(os.path.join(SKILL, "README.md")), manifest))
    write("docs/skill.html", page_doc("SKILL.md", read_text(os.path.join(SKILL, "SKILL.md"))))
    write("docs/readme.html", page_doc("README.md", read_text(os.path.join(SKILL, "README.md"))))
    write("docs/manifest.html", page_manifest(manifest, inv))
    write("docs/install.html", page_install())
    write("docs/repository.html", page_doc("The repository", read_text(os.path.join(ROOT, "README.md"))))
    write("docs/contributing.html", page_doc("Contributing", read_text(os.path.join(ROOT, "CONTRIBUTING.md"))))
    write("docs/roadmap.html", page_doc("Roadmap", read_text(os.path.join(ROOT, "docs", "roadmap.md"))))
    write("docs/trust-model.html", page_doc("Runtime trust model", read_text(os.path.join(ROOT, "docs", "trust-model.md"))))
    write("docs/security-audit.html", page_doc("Security review record", read_text(os.path.join(ROOT, "docs", "security-audit.md"))))
    write("docs/independent-design-notes.html", page_doc("Independent design notes", read_text(os.path.join(ROOT, "docs", "independent-design-notes.md"))))
    write("docs/language-reference-policy.html", page_doc("Language reference policy", read_text(os.path.join(ROOT, "docs", "language-reference-policy.md"))))
    write("docs/review-7.9.0.html", page_doc("Polyglotarium 7.9.0 review", read_text(os.path.join(ROOT, "docs", "review-7.9.0.md"))))
    write("docs/security-scan-triage-7.9.0.html", page_doc("Security scan triage 7.9.0", read_text(os.path.join(ROOT, "docs", "security-scan-triage-7.9.0.md"))))
    write("docs/scanner-triage-7.10.0.html", page_doc("Scanner finding review 7.10.0", read_text(os.path.join(ROOT, "docs", "scanner-triage-7.10.0.md"))))
    write("docs/seven-language-claim-audit-7.10.0.html", page_doc("Seven-language claim audit 7.10.0", read_text(os.path.join(ROOT, "docs", "seven-language-claim-audit-7.10.0.md"))))
    write("docs/manual-accessibility-visual-qa-7.10.0.html", page_doc("Manual accessibility and visual QA 7.10.0", read_text(os.path.join(ROOT, "docs", "manual-accessibility-visual-qa-7.10.0.md"))))
    write("agent-rules.html", page_agent_rules(langs))
    agent_doc = read_text(os.path.join(ROOT, "docs", "agent.md"))
    agent_doc = agent_doc.replace("../docs/trust-model.md", "../docs/trust-model.html")
    agent_doc = agent_doc.replace("../docs/independent-design-notes.md", "../docs/independent-design-notes.html")
    write("agent/index.html", page_doc("Polyglotarium Agent", agent_doc,
                                       root="..", section="/agent/", crumb="", strip_h1=True))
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
        "description": "A practical coding reference: 60 language guides, 14 engineering playbooks and 91 defect rules.",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#fbfbfd",
        "theme_color": "#4f46e5",
        "icons": [
            {"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "/assets/mark.svg", "sizes": "any", "type": "image/svg+xml"},
        ],
    }, indent=2))
    write("sw.js", SERVICE_WORKER)

    items = [{"t": l["title"], "d": f"Language reference · {len(l['sections'])} sections", "href": f"/languages/{l['key']}.html", "k": "lang"} for l in langs]
    for l in langs:
        for sec in l["sections"]:
            if sec.lower() == "poster":
                continue
            items.append({"t": f"{l['title']} · {sec}", "d": "Section", "href": f"/languages/{l['key']}.html#{slug(sec)}", "k": "lang"})
    items += [{"t": p["title"], "d": f"Playbook · {p['key']}", "href": f"/playbooks/{p['key']}.html", "k": "pb"} for p in playbooks]
    for g in sutra["groups"]:
        for r in g["rules"]:
            items.append({"t": r["name"], "d": f"Sutra rule · {r['severity']} · {g['file']}", "href": "/sutra/index.html", "k": "rule"})
    items.append({"t": "Playground", "d": "Tool · run a rule on your code", "href": "/playground/", "k": "tool"})
    items.append({"t": "Polyglotarium Agent", "d": "The agent runtime", "href": "/agent/", "k": "doc"})
    items.append({"t": "Playground", "d": "Tool · run a rule on your code", "href": "/playground/", "k": "tool"})
    items.append({"t": "Polyglotarium Agent", "d": "The agent runtime", "href": "/agent/", "k": "doc"})
    for d in diffs:
        items.append({"t": d.get("title"), "d": f"Before and after · {d.get('rule')}", "href": "/sutra/diffs.html", "k": "rule"})
    items += [{"t": t["name"], "d": "Python script", "href": "/tools/index.html", "k": "tool"} for t in tools["py"]]
    items += [{"t": t["name"], "d": "Rust binary", "href": "/tools/index.html", "k": "tool"} for t in tools["rust"]]
    items += [{"t": e.get("name") or f"eval {e.get('id')}", "d": "Evaluation prompt", "href": "/evals/index.html", "k": "eval"} for e in evals]
    items += [
        {"t": "SKILL.md", "d": "Document", "href": "/docs/skill.html", "k": "doc"},
        {"t": "README.md", "d": "Document", "href": "/docs/readme.html", "k": "doc"},
        {"t": "Inventory", "d": "Document", "href": "/docs/manifest.html", "k": "doc"},
        {"t": "Install and use", "d": "Document", "href": "/docs/install.html", "k": "doc"},
        {"t": "The repository", "d": "Document", "href": "/docs/repository.html", "k": "doc"},
        {"t": "Contributing", "d": "Document", "href": "/docs/contributing.html", "k": "doc"},
        {"t": "Roadmap", "d": "Document", "href": "/docs/roadmap.html", "k": "doc"},
        {"t": "Runtime trust model", "d": "Security boundaries", "href": "/docs/trust-model.html", "k": "doc"},
        {"t": "Security review record", "d": "What was checked", "href": "/docs/security-audit.html", "k": "doc"},
        {"t": "Independent design notes", "d": "Architecture research", "href": "/docs/independent-design-notes.html", "k": "doc"},
        {"t": "Export agent rules", "d": "Tool", "href": "/agent-rules.html", "k": "tool"},
    ]
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    write("data/library.json", json.dumps({"items": items}, ensure_ascii=False))

    urls = ["/", "/languages/", "/playbooks/", "/sutra/", "/tools/", "/evals/", "/docs/", "/agent-rules.html", "/about.html"]
    urls += [f"/languages/{l['key']}.html" for l in langs]
    urls += [f"/playbooks/{p['key']}.html" for p in playbooks]
    urls += ["/sutra/diffs.html", "/playground/", "/agent/", "/docs/skill.html", "/docs/readme.html", "/docs/manifest.html", "/docs/install.html",
             "/docs/repository.html", "/docs/contributing.html", "/docs/roadmap.html",
             "/docs/trust-model.html", "/docs/security-audit.html", "/docs/independent-design-notes.html",
             "/docs/scanner-triage-7.10.0.html", "/docs/seven-language-claim-audit-7.10.0.html",
             "/docs/manual-accessibility-visual-qa-7.10.0.html"]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>https://polyglotarium.pages.dev{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: https://polyglotarium.pages.dev/sitemap.xml\n")

    pages = sum(len(files) for _, _, files in os.walk(OUT))
    print(f"built {pages} files · {len(langs)} languages · {len(playbooks)} playbooks · {sutra['total']} sutra rules · "
          f"{len(tools['py'])} scripts · {len(tools['rust'])} binaries · {len(evals)} evals")


if __name__ == "__main__":
    main()
