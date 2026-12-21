#!/usr/bin/env python3
"""Build the Coding Master site — a static library rendered from the skill folder.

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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "coding-master")
OUT = os.path.join(ROOT, "dist")
SITE = "Coding Master"
TAGLINE = "One skill for every coding turn"
REPO = "https://github.com/galeoindus/polyglotarium"
VERSION = open(os.path.join(ROOT, "VERSION"), encoding="utf-8").read().strip() if os.path.exists(os.path.join(ROOT, "VERSION")) else "2.0.0"


# --------------------------------------------------------------------------- io

def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def read_text(path) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except Exception:
        return ""


def read_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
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
    return [m.group(1).strip() for m in re.finditer(r"^##\s+(.+)$", text, re.M)]


def _inline(text: str) -> str:
    text = esc(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    return text


def markdown(text: str, heading_ids: bool = True) -> str:
    out, lines, i = [], text.replace("\r\n", "\n").split("\n"), 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            i += 1
            block = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            cls = f' class="lang-{esc(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>" + esc("\n".join(block)) + "</code></pre>")
            continue
        if not stripped:
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            label = m.group(2)
            anchor = ""
            if heading_ids and level in (2, 3):
                anchor = f' id="{esc(slug(re.sub(r"[`*]", "", label)))}"'
            out.append(f"<h{level}{anchor}>{_inline(label)}</h{level}>")
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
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
            table = ['<div class="table-wrap"><table class="grid">']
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
                block.append(lines[i].strip().lstrip(">").strip())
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
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,6}\s|\||>|```|[-*+]\s|\d+\.\s|-{3,}$|_{-3,}$)", lines[i].strip()):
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
    ("/playbooks/", "Playbooks"),
    ("/sutra/", "Sutra"),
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
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-inner">
    <a class="brand" href="{root}/">
      <img src="{root}/assets/mark.svg" alt="" width="28" height="28">
      <span>{SITE}<em>{TAGLINE}</em></span>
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
    <p><strong>{SITE}</strong> v{VERSION} · {esc(TAGLINE)}. A skill pack for agents and people: language references, playbooks, defect rules and tooling. Source in <a href="{REPO}">the repository</a>.</p>
    <p class="foot-links"><a href="{root}/docs/">Docs</a> · <a href="{root}/about.html">About</a> · <a href="{root}/languages/">All languages</a></p>
  </div>
</footer>
<div class="search-panel" id="searchPanel" hidden>
  <div class="search-box">
    <input id="searchInput" type="search" placeholder="Search languages, playbooks, rules, tools…" autocomplete="off">
    <button type="button" class="search-close" aria-label="Close search">Esc</button>
  </div>
  <ul id="searchResults" class="search-results"></ul>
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
    body = f"""
<section class="hero">
  <div class="wrap">
    <p class="eyebrow">Skill pack · v{VERSION}</p>
    <h1>Write it, read it, break it,<br>fix it, review it, port it.</h1>
    <p class="lede">{SITE} is one skill for every coding turn: new features, bug reports, build and runtime errors, stack traces, failing tests, code review, refactors, performance, security, an unfamiliar repository — or a stranger's APK. It routes to a deep reference for the language actually in play, then to the playbook the failure belongs to.</p>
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
  <div class="block-head"><h2>Route the turn before you type</h2></div>
  <p class="block-lede">The skill opens with a map, not a keyboard. One minute on the map is cheaper than a wrong fix.</p>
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
  <div class="block-head"><h2>Tested, not asserted</h2><a class="more" href="evals/">See the evals →</a></div>
  <p class="block-lede">{len(evals)} evaluation prompts ship with the skill. Each one names what a good answer must contain, so a regression is visible instead of felt.</p>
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
  <input class="filter" id="langFilter" type="search" placeholder="Filter by language or section…" autocomplete="off">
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
    toc = "".join(f'<a href="#{esc(slug(s))}">{esc(s)}</a>' for s in lang["sections"])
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
  <p class="muted">Reference · {esc(len(lang['sections']))} sections · {esc(lang['size'] // 1000)} KB · <code>references/languages/{esc(lang['key'])}.md</code></p>
</section>
<section class="wrap block two-col">
  <div class="doc-body">{markdown(strip_lead_heading(lang['text']))}</div>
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
  <p class="muted"><code>references/core/{esc(pb['key'])}.md</code></p>
</section>
<section class="wrap block two-col">
  <div class="doc-body">{markdown(strip_lead_heading(pb['text']))}</div>
  <aside class="toc"><p class="toc-title">On this page</p>{toc or '<span class="muted">—</span>'}</aside>
</section>
<section class="wrap block">{nav}</section>
"""
    return layout(pb["title"], body, root="..", section="/playbooks/")


def page_sutra(sutra) -> str:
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
  <h2>The rules</h2>
  <div class="modules">{''.join(groups_html)}</div>
</section>
<section class="wrap block doc-body">
  <h2>Specification</h2>
  {markdown(strip_front_matter(sutra["spec"]))}
</section>
"""
    return layout("Sutra", body, root="..", section="/sutra/",
                  description=f"Sutra: {sutra['total']} defect rules with severity, message and fix.")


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
    <h3>{esc(e.get('name') or e.get('id'))}</h3>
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


def page_doc(title, text, root="..", section="/docs/") -> str:
    body = f"""
<section class="wrap page-head">
  <nav class="crumbs"><a href="index.html">Docs</a> / <span>{esc(title)}</span></nav>
  <h1>{esc(title)}</h1>
</section>
<section class="wrap block doc-body">{markdown(strip_front_matter(text))}</section>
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
  <p class="lede">{SITE} is a skill pack for coding work, and this site is the same pack in a readable form.</p>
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
:root{--bg:#fbfbfd;--panel:#fff;--ink:#151726;--muted:#5f6478;--line:#e4e6ef;--indigo:#4f46e5;--teal:#0d9488;--coral:#f97316;--good:#0f766e;--mid:#b45309;--low:#5f6478;--radius:14px}
@media (prefers-color-scheme:dark){:root{--bg:#0d0f1a;--panel:#141728;--ink:#eef0f8;--muted:#9aa1bb;--line:#262a40;--indigo:#8b87ff;--teal:#2dd4bf;--coral:#fb923c;--good:#2dd4bf;--mid:#fbbf24;--low:#9aa1bb}}
:root[data-theme="dark"]{--bg:#0d0f1a;--panel:#141728;--ink:#eef0f8;--muted:#9aa1bb;--line:#262a40;--indigo:#8b87ff;--teal:#2dd4bf;--coral:#fb923c;--good:#2dd4bf;--mid:#fbbf24;--low:#9aa1bb}
:root[data-theme="light"]{--bg:#fbfbfd;--panel:#fff;--ink:#151726;--muted:#5f6478;--line:#e4e6ef;--indigo:#4f46e5;--teal:#0d9488;--coral:#f97316;--good:#0f766e;--mid:#b45309;--low:#5f6478}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif}
a{color:var(--indigo);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1140px;margin:0 auto;padding:0 24px}
.skip{position:absolute;left:-999px}
.skip:focus{left:12px;top:12px;background:var(--panel);padding:8px 12px;z-index:9}
.site-head{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.head-inner{display:flex;align-items:center;gap:24px;height:64px}
.brand{display:flex;align-items:center;gap:10px;color:var(--ink);font-weight:700;letter-spacing:-.01em}
.brand em{display:block;font:400 11px/1.2 ui-sans-serif,system-ui;color:var(--muted);font-style:normal;letter-spacing:.02em}
.site-nav{display:flex;gap:16px;margin-left:auto;font-size:14px}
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
.lede{font-size:17px;color:var(--muted);max-width:72ch;margin:0 0 22px}
.hero-actions{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 30px}
.btn{display:inline-block;border:1px solid var(--line);border-radius:10px;padding:10px 16px;background:var(--panel);color:var(--ink);font-weight:600;font-size:14px}
.btn.primary{background:var(--indigo);border-color:var(--indigo);color:#fff}
.btn:hover{text-decoration:none;transform:translateY(-1px)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:8px 0 0}
.stats-tight{grid-template-columns:repeat(auto-fit,minmax(120px,220px));margin-top:20px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:14px 16px}
.stat strong{display:block;font-size:24px;letter-spacing:-.02em}
.stat span{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}
.block{padding:44px 0}
.block-head{display:flex;align-items:baseline;justify-content:space-between;gap:16px}
.block-head h2{margin:0 0 16px}
.block-lede{color:var(--muted);margin:0 0 18px;max-width:72ch}
.more{font-size:14px}
.lang-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.lang-card{display:flex;flex-direction:column;gap:4px;background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px;color:var(--ink);transition:.15s}
.lang-card:hover{text-decoration:none;border-color:color-mix(in srgb,var(--indigo) 45%,var(--line));transform:translateY(-2px)}
.lang-card strong{font-size:17px}
.lang-meta{font-size:12px;color:var(--muted)}
.chip{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;border-radius:999px;padding:3px 9px;border:1px solid var(--line);color:var(--low);background:color-mix(in srgb,var(--low) 8%,transparent)}
.chip-high{color:#b91c1c;border-color:color-mix(in srgb,#b91c1c 35%,var(--line));background:color-mix(in srgb,#b91c1c 10%,transparent)}
.chip-mid{color:var(--mid);border-color:color-mix(in srgb,var(--mid) 35%,var(--line));background:color-mix(in srgb,var(--mid) 10%,transparent)}
.chip-link{text-transform:none;letter-spacing:0;font-weight:600;font-size:13px;color:var(--ink);margin:0 6px 6px 0}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:18px}
.card p{margin:0;color:var(--muted);font-size:14px}
.page-head{padding:44px 0 10px}
.crumbs{font-size:13px;color:var(--muted);margin-bottom:14px}
.two-col{display:grid;grid-template-columns:minmax(0,1fr) 250px;gap:44px;align-items:start}
.toc{position:sticky;top:88px;border-left:1px solid var(--line);padding-left:16px;font-size:13px;max-height:70vh;overflow:auto}
.toc-title{font-size:11px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);margin:0 0 8px}
.toc a{display:block;padding:3px 0;color:var(--muted)}
.toc a:hover{color:var(--ink)}
.table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--panel);margin:0 0 14px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:9px 13px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child th,tr:last-child td{border-bottom:0}
table.grid thead th{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
table.route td:first-child{font-weight:600;width:34%}
table.rules td:nth-child(3){min-width:220px}
table.rules td:nth-child(4){min-width:260px;color:var(--muted)}
td.num{text-align:right;font-variant-numeric:tabular-nums}
.modules{display:grid;gap:14px}
.module{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:18px}
.module-head{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:6px}
.module-head h3{margin:0}
.module-cat{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.module-purpose{color:var(--muted);margin:0 0 12px;font-size:14px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.flag{font-size:12px;text-transform:uppercase;letter-spacing:.1em;color:var(--mid);margin:8px 0 4px}
.muted{color:var(--muted)}
.prose{max-width:78ch}
.filter{width:100%;max-width:460px;padding:10px 14px;border-radius:10px;border:1px solid var(--line);background:var(--panel);color:var(--ink);font:inherit}
.empty{color:var(--muted);padding:20px 0}
.doc-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.doc-card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px;color:var(--ink);display:flex;flex-direction:column;gap:4px}
.doc-card:hover{text-decoration:none;border-color:color-mix(in srgb,var(--indigo) 45%,var(--line))}
.doc-card span{font-size:12px;color:var(--muted)}
.doc-card p{font-size:13px;color:var(--muted);margin:6px 0 0}
.doc-body h1,.doc-body h2,.doc-body h3{letter-spacing:-.015em}
.doc-body pre{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px;overflow:auto;font-size:13px;line-height:1.5}
.doc-body code{background:color-mix(in srgb,var(--line) 45%,transparent);padding:1px 5px;border-radius:4px;font-size:.92em;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.doc-body pre code{background:none;padding:0}
.doc-body blockquote{border-left:3px solid var(--indigo);margin:14px 0;padding:2px 16px;color:var(--muted)}
.pager{display:flex;justify-content:space-between;gap:16px;font-size:14px;border-top:1px solid var(--line);padding-top:18px}
.site-foot{border-top:1px solid var(--line);margin-top:40px;padding:28px 0;font-size:13px;color:var(--muted)}
.foot-inner{display:flex;justify-content:space-between;gap:24px;flex-wrap:wrap}
.foot-inner p{max-width:62ch;margin:0}
.search-panel{position:fixed;inset:0;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(6px);z-index:50;padding:10vh 24px}
.search-box{display:flex;gap:8px;max-width:660px;margin:0 auto}
.search-box input{flex:1;padding:14px 16px;border-radius:12px;border:1px solid var(--line);background:var(--panel);color:var(--ink);font:inherit}
.search-results{list-style:none;max-width:660px;margin:12px auto;padding:0}
.search-results li a{display:block;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:11px 14px;margin-bottom:6px;color:var(--ink)}
.search-results small{color:var(--muted);display:block}
@media (max-width:900px){.site-nav{display:none}}
@media (max-width:820px){.two-col{grid-template-columns:1fr}.toc{display:none}}
"""

JS = """
(function(){
  var root=document.documentElement;
  var saved=localStorage.getItem('cm-theme');
  if(saved){root.setAttribute('data-theme',saved);}
  document.querySelectorAll('.theme-toggle').forEach(function(b){
    b.addEventListener('click',function(){
      var now=root.getAttribute('data-theme');
      var next=now==='dark'?'light':(now==='light'?'dark':(window.matchMedia('(prefers-color-scheme: dark)').matches?'light':'dark'));
      root.setAttribute('data-theme',next);
      localStorage.setItem('cm-theme',next);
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
  var depth=(location.pathname.match(/\\//g)||[]).length;
  var prefix=location.pathname.indexOf('/',1)===-1?'.':'..';
  function open(){ if(!panel)return; panel.hidden=false; input.focus(); load(); }
  function close(){ if(panel)panel.hidden=true; }
  function load(){
    if(index)return;
    fetch(prefix+'/data/library.json').then(function(r){return r.json()}).then(function(d){index=d.items||[]}).catch(function(){index=[]});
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
        a.href=prefix+it.href;
        a.innerHTML='<strong>'+it.t+'</strong><small>'+it.d+'</small>';
        li.appendChild(a);list.appendChild(li);
      });
    });
  }
})();
"""

MARK = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32">
<rect width="32" height="32" rx="8" fill="#4f46e5"/>
<path d="M8.5 21.5 12 10.5h2.4l3.5 11h-2.3l-.8-2.9h-3.3l-.8 2.9zm3.5-4.8h2.4l-1.2-4.2z" fill="#fff"/>
<path d="M19.5 21.5v-11h2.2v9.1h3.3v1.9z" fill="#f97316"/>
</svg>"""


def main() -> None:
    global VERSION
    langs = load_languages()
    playbooks = load_playbooks()
    sutra = load_sutra()
    tools = load_tools()
    evals, eval_notes = load_evals()
    manifest = load_manifest()
    inv = inventory()
    VERSION = str(manifest.get("version") or VERSION)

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
    write("sutra/index.html", page_sutra(sutra))
    write("tools/index.html", page_tools(tools, sutra))
    write("evals/index.html", page_evals(evals, eval_notes))
    write("docs/index.html", page_docs_index(read_text(os.path.join(SKILL, "SKILL.md")),
                                             read_text(os.path.join(SKILL, "README.md")), manifest))
    write("docs/skill.html", page_doc("SKILL.md", read_text(os.path.join(SKILL, "SKILL.md"))))
    write("docs/readme.html", page_doc("README.md", read_text(os.path.join(SKILL, "README.md"))))
    write("docs/manifest.html", page_manifest(manifest, inv))
    write("docs/install.html", page_install())
    write("about.html", page_about(langs, playbooks, sutra))
    write("404.html", page_404())

    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    write("assets/style.css", CSS)
    write("assets/app.js", JS)
    write("assets/mark.svg", MARK)

    items = [{"t": l["title"], "d": f"Language reference · {len(l['sections'])} sections", "href": f"/languages/{l['key']}.html"} for l in langs]
    items += [{"t": p["title"], "d": f"Playbook · {p['key']}", "href": f"/playbooks/{p['key']}.html"} for p in playbooks]
    for g in sutra["groups"]:
        for r in g["rules"]:
            items.append({"t": r["name"], "d": f"Sutra rule · {r['severity']} · {g['file']}", "href": "/sutra/index.html"})
    items += [{"t": t["name"], "d": "Python script", "href": "/tools/index.html"} for t in tools["py"]]
    items += [{"t": t["name"], "d": "Rust binary", "href": "/tools/index.html"} for t in tools["rust"]]
    items += [{"t": e.get("name") or f"eval {e.get('id')}", "d": "Evaluation prompt", "href": "/evals/index.html"} for e in evals]
    items += [
        {"t": "SKILL.md", "d": "Document", "href": "/docs/skill.html"},
        {"t": "README.md", "d": "Document", "href": "/docs/readme.html"},
        {"t": "Inventory", "d": "Document", "href": "/docs/manifest.html"},
        {"t": "Install and use", "d": "Document", "href": "/docs/install.html"},
    ]
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    write("data/library.json", json.dumps({"items": items}, ensure_ascii=False))

    urls = ["/", "/languages/", "/playbooks/", "/sutra/", "/tools/", "/evals/", "/docs/", "/about.html"]
    urls += [f"/languages/{l['key']}.html" for l in langs]
    urls += [f"/playbooks/{p['key']}.html" for p in playbooks]
    urls += ["/docs/skill.html", "/docs/readme.html", "/docs/manifest.html", "/docs/install.html"]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>https://polyglotarium.pages.dev{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: https://polyglotarium.pages.dev/sitemap.xml\n")

    pages = sum(len(files) for _, _, files in os.walk(OUT))
    print(f"built {pages} files · {len(langs)} languages · {len(playbooks)} playbooks · {sutra['total']} sutra rules · "
          f"{len(tools['py'])} scripts · {len(tools['rust'])} binaries · {len(evals)} evals")


if __name__ == "__main__":
    main()
