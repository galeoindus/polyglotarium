#!/usr/bin/env python3
"""Build a deterministic, section-level full-text index for Polyglotarium.

The browser consumes static JSON; no server or external search API is required.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "coding-master"


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")


def strip_front_matter(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith("---\n"):
        end = re.search(r"\n---\s*(?:\n|$)", text[4:])
        if end:
            text = text[4 + end.end():]
    return text.lstrip("\n")


def plain_text(markdown: str) -> str:
    """Convert markdown to searchable plain text without discarding code tokens."""
    text = strip_front_matter(markdown)
    text = re.sub(r"(?m)^\s*```[^\n]*$", " ", text)
    text = re.sub(r"(?m)^\s*~~~[^\n]*$", " ", text)
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 \2", text)
    text = re.sub(r"<https?://([^>]+)>", r"\1", text)
    text = re.sub(r"(?m)^\s{0,3}#{1,6}\s+", "", text)
    text = re.sub(r"(?m)^\s{0,3}>\s?", "", text)
    text = re.sub(r"(?m)^\s*[-*+]\s+", "", text)
    text = re.sub(r"(?m)^\s*\d+[.)]\s+", "", text)
    text = re.sub(r"(?m)^\s*\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)+\|?\s*$", " ", text)
    text = text.replace("|", " ")
    text = re.sub(r"[`*~]", "", text)
    text = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"\1", text)
    text = re.sub(r"</?(?:a|p|br|code|pre|span|div|img|table|thead|tbody|tr|td|th|strong|em|section|article)\b[^>]*>", " ", text, flags=re.I)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def split_sections(markdown: str):
    """Yield (heading, markdown fragment); ignores heading-looking code examples."""
    lines = strip_front_matter(markdown).splitlines()
    sections = []
    heading = "Overview"
    buf = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in lines:
        fm = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fm:
            marker = fm.group(1)
            if not in_fence:
                in_fence, fence_char, fence_len = True, marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence, fence_char, fence_len = False, "", 0
            buf.append(line)
            continue
        hm = None if in_fence else re.match(r"^##\s+(.+?)\s*$", line)
        if hm:
            if any(x.strip() for x in buf):
                sections.append((heading, "\n".join(buf).strip()))
            heading = hm.group(1).strip().strip("# ")
            buf = []
        else:
            buf.append(line)
    if any(x.strip() for x in buf):
        sections.append((heading, "\n".join(buf).strip()))
    return sections


def make_record(title, description, href, kind, text, source, heading="", tags=None):
    searchable = plain_text(text)
    if not searchable:
        searchable = title
    stable_key = "\0".join((
        kind,
        str(source).replace("\\", "/"),
        href,
        heading or title,
        title,
        searchable,
    ))
    stable_id = hashlib.sha256(stable_key.encode("utf-8")).hexdigest()[:16]
    # Titles and headings are printed as plain text in the result list, so the
    # inline markdown that authors use in headings must not survive into the UI.
    def inline(value: str) -> str:
        value = re.sub(r"`([^`]*)`", r"\1", value or "")
        return re.sub(r"[*_~]{1,2}([^*_~]+)[*_~]{1,2}", r"\1", value).strip()

    return {
        "id": stable_id,
        "t": inline(title),
        "d": description,
        "href": href,
        "k": kind,
        "x": searchable[:50000],
        "h": inline(heading),
        "s": str(source).replace("\\", "/"),
        "tags": tags or [],
    }


def _markdown_records(base: Path, kind: str, href_prefix: str, label: str, exclude=()):
    records = []
    if not base.is_dir():
        return records
    for path in sorted(base.glob("*.md"), key=lambda p: p.name.casefold()):
        if path.name in exclude or path.name.startswith("00-"):
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        key = path.stem
        title_match = re.search(r"(?m)^#\s+(.+)$", strip_front_matter(raw))
        doc_title = title_match.group(1).strip() if title_match else key.replace("-", " ").title()
        page_href = f"{href_prefix}{key}.html"
        # docs/agent.md renders as a normal docs page; /agent/ is the workspace UI.
        if base.resolve() == (ROOT / "docs").resolve() and key == "agent":
            page_href = "/docs/agent.html"
        sections = split_sections(raw)
        # A compact document-level record supports language detection and broad queries;
        # the section records below carry the actual searchable body text.
        intro = plain_text(raw.split("## ", 1)[0])
        outline = " ".join(heading for heading, _ in sections)
        records.append(make_record(doc_title, f"{label} · {doc_title}", page_href,
                                   kind, f"{doc_title} {intro} {outline}",
                                   path.relative_to(ROOT), heading="Overview", tags=[key, doc_title] + [h for h, _ in sections]))
        for heading, fragment in sections:
            body = plain_text(fragment)
            if not body:
                continue
            is_overview = heading == "Overview"
            display_title = doc_title if is_overview else f"{doc_title} — {heading}"
            anchor = "" if is_overview else "#" + slug(heading)
            section_desc = f"{label} · {doc_title}" if is_overview else f"{label} · {doc_title} · {heading}"
            tags = [key, doc_title, heading]
            records.append(make_record(display_title, section_desc, page_href + anchor, kind, fragment,
                                       path.relative_to(ROOT), heading=heading, tags=tags))
    return records


def parse_sutra_rules():
    records = []
    base = SKILL / "language" / "sutra" / "rules"
    for path in sorted(base.glob("*.sutra"), key=lambda p: p.name.casefold()):
        raw = path.read_text(encoding="utf-8", errors="replace")
        lang_match = re.search(r'^language\s+"?([^"\n]+)', raw, re.M)
        language = lang_match.group(1).strip() if lang_match else "all languages"
        for match in re.finditer(r"rule\s+([A-Za-z0-9_]+)\s*\{(.*?)\n\}", raw, re.S):
            name, body = match.group(1), match.group(2)
            severity = re.search(r"\bseverity\s+([A-Za-z]+)", body)
            message = re.search(r'\bmessage\s+"([^"]*)"', body)
            fix = re.search(r'\bfix\s+"([^"]*)"', body)
            title = name.replace("_", " ")
            desc = f"Sutra rule · {language} · {(severity.group(1) if severity else 'medium').lower()} severity"
            records.append(make_record(
                title, desc, f"/sutra/index.html#{slug(name)}", "rule",
                f"{name}\n{body}", path.relative_to(ROOT), heading=name,
                tags=[name, language, severity.group(1) if severity else "medium",
                      message.group(1) if message else "", fix.group(1) if fix else ""],
            ))
    return records


def build_index(root: Path | None = None):
    """Return sorted index records from approved, first-party source roots."""
    global ROOT, SKILL
    if root is not None:
        ROOT = Path(root).resolve()
        SKILL = ROOT / "skills" / "coding-master"
    records = []
    lang_dir = SKILL / "references" / "languages"
    pb_dir = SKILL / "references" / "core"
    records += _markdown_records(lang_dir, "lang", "/languages/", "Language reference",
                                 exclude=("ALL-LANGUAGES.md",))
    records += _markdown_records(pb_dir, "pb", "/playbooks/", "Engineering playbook")
    records += _markdown_records(SKILL / "docs", "doc", "/docs/", "Project documentation")
    records += _markdown_records(ROOT / "docs", "doc", "/docs/", "Project documentation",
                                 exclude=("review-7.8.0.md",))
    records += parse_sutra_rules()

    # Stable navigation records for first-party tools and generated site sections.
    scripts = SKILL / "scripts" / "py"
    for path in sorted(scripts.glob("*.py"), key=lambda p: p.name.casefold()):
        raw = path.read_text(encoding="utf-8", errors="replace")
        doc = re.search(r'"""(.*?)"""', raw, re.S)
        doc_text = doc.group(1) if doc else ""
        records.append(make_record(path.stem, "Python utility · Coding Master", "/tools/index.html", "tool",
                                   path.stem + "\n" + doc_text, path.relative_to(ROOT), tags=[path.stem, "python", "script"]))
    rust_bins = SKILL / "tools" / "rust" / "src" / "bin"
    for path in sorted(rust_bins.glob("*.rs"), key=lambda p: p.name.casefold()):
        raw = path.read_text(encoding="utf-8", errors="replace")
        docs = " ".join(re.findall(r"(?m)^//!\s*(.*)$", raw))
        records.append(make_record(path.stem, "Rust binary · Coding Master", "/tools/index.html", "tool",
                                   path.stem + "\n" + docs, path.relative_to(ROOT), tags=[path.stem, "rust", "binary"]))

    eval_file = SKILL / "evals" / "evals.json"
    if eval_file.is_file():
        payload = json.loads(eval_file.read_text(encoding="utf-8"))
        for entry in payload.get("evals", []):
            title = entry.get("name") or f"eval-{entry.get('id')}"
            records.append(make_record(title, "Evaluation prompt · expected answer criteria", "/evals/index.html", "eval",
                                       json.dumps(entry, ensure_ascii=False), eval_file.relative_to(ROOT),
                                       heading=title, tags=["evaluation", str(entry.get("id", ""))]))

    fixed_docs = [
        ("SKILL.md", "/docs/skill.html", "Skill entry point"),
        ("README.md", "/docs/readme.html", "Coding Master README"),
        ("manifest.json", "/docs/manifest.html", "Skill inventory"),
    ]
    for name, href, desc in fixed_docs:
        path = SKILL / name
        if path.is_file():
            raw = path.read_text(encoding="utf-8", errors="replace")
            records.append(make_record(name, desc, href, "doc", raw, path.relative_to(ROOT), heading=name, tags=[name, "coding master"]))
    for name, href, desc in [
        ("README.md", "/docs/repository.html", "Repository documentation"),
        ("CONTRIBUTING.md", "/docs/contributing.html", "Contribution guide"),
    ]:
        path = ROOT / name
        if path.is_file():
            raw = path.read_text(encoding="utf-8", errors="replace")
            records.append(make_record(name, desc, href, "doc", raw, path.relative_to(ROOT), heading=name, tags=[name]))
    records.sort(key=lambda r: (r["k"], r["t"].casefold(), r["href"]))
    return records
