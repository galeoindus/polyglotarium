#!/usr/bin/env python3
"""Static structural, link and accessibility smoke QA for the generated site.

This is not a substitute for browser rendering, manual keyboard tests or
screen-reader/device testing; those require an interactive browser and real AT.
"""
from __future__ import annotations
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

class Node:
    __slots__ = ("tag", "attrs", "children", "text", "parent")
    def __init__(self, tag: str, attrs: dict[str, str | None], parent=None):
        self.tag, self.attrs, self.children, self.text, self.parent = tag, attrs, [], [], parent

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {})
        self.stack = [self.root]
        self.links: list[tuple[str, str]] = []
        self.ids: dict[str, Node] = {}
        self.errors: list[str] = []
        self.viewport = self.lang = self.title = False
        self.nav_nodes: list[Node] = []
        self.controls: list[Node] = []
        self.images: list[Node] = []
        self.anchors: list[Node] = []
        self.headings: list[tuple[int, Node]] = []
        self.mains: list[Node] = []
        self.skip_links: list[Node] = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); node = Node(tag, a, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag == "meta" and (a.get("name") or "").lower() == "viewport": self.viewport = True
        if tag == "html" and a.get("lang"): self.lang = True
        if tag == "title": self.title = True
        if a.get("id"):
            if a["id"] in self.ids: self.errors.append(f"duplicate id #{a['id']}")
            self.ids[a["id"]] = node
        for k in ("href", "src"):
            if a.get(k): self.links.append((k, str(a[k])))
        if tag == "nav": self.nav_nodes.append(node)
        if tag in {"button", "input", "select", "textarea"}: self.controls.append(node)
        if tag == "img": self.images.append(node)
        if tag == "a":
            self.anchors.append(node)
            if "skip" in (a.get("class") or "").split(): self.skip_links.append(node)
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}: self.headings.append((int(tag[1]), node))
        if tag == "main": self.mains.append(node)
        if tag not in VOID: self.stack.append(node)
    def handle_startendtag(self, tag, attrs): self.handle_starttag(tag, attrs); self.handle_endtag(tag)
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return
    def handle_data(self, data): self.stack[-1].text.append(data)

def text_content(node: Node) -> str:
    return " ".join([*node.text, *(text_content(c) for c in node.children)]).strip()

def walk(node: Node):
    yield node
    for child in node.children: yield from walk(child)

def has_accessible_name(node: Node, parser: Page) -> bool:
    a = node.attrs
    if (a.get("aria-label") or "").strip() or (a.get("title") or "").strip(): return True
    refs = (a.get("aria-labelledby") or "").split()
    if refs and all(ref in parser.ids and text_content(parser.ids[ref]) for ref in refs): return True
    if text_content(node): return True
    return any((c.attrs.get("alt") or "").strip() for c in node.children if c.tag == "img")

def parse_css_colors(css: str, selector: str) -> dict[str, str]:
    m = re.search(re.escape(selector) + r"\s*\{([^}]+)\}", css)
    if not m: return {}
    return {k.lower(): v.lower() for k, v in re.findall(r"--([\w-]+)\s*:\s*(#[0-9a-fA-F]{3,8})", m.group(1))}

def luminance(hex_color: str) -> float:
    value = hex_color.lstrip("#")
    if len(value) == 3: value = "".join(ch*2 for ch in value)
    rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
    channels = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    return .2126*channels[0] + .7152*channels[1] + .0722*channels[2]

def contrast(fg: str, bg: str) -> float:
    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + .05) / (lo + .05)

html_files = sorted(DIST.rglob("*.html"))
errors: list[str] = []
pages: dict[Path, Page] = {}
for file in html_files:
    parser = Page()
    try: parser.feed(file.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(f"{file.relative_to(DIST)}: invalid HTML input: {exc}"); continue
    pages[file] = parser
    if not parser.viewport: errors.append(f"{file.relative_to(DIST)}: missing viewport meta")
    if not parser.lang: errors.append(f"{file.relative_to(DIST)}: missing html lang")
    if not parser.title: errors.append(f"{file.relative_to(DIST)}: missing title")
    if not parser.mains: errors.append(f"{file.relative_to(DIST)}: missing main landmark")
    for nav in parser.nav_nodes:
        if not has_accessible_name(nav, parser): errors.append(f"{file.relative_to(DIST)}: nav landmark has no accessible name")
    if not parser.skip_links: errors.append(f"{file.relative_to(DIST)}: missing skip-to-content link")
    for link in parser.skip_links:
        dest = (link.attrs.get("href") or "").lstrip("#")
        if not dest or dest not in parser.ids: errors.append(f"{file.relative_to(DIST)}: skip link target is missing")
    for img in parser.images:
        if "alt" not in img.attrs: errors.append(f"{file.relative_to(DIST)}: img missing alt attribute")
    for anchor in parser.anchors:
        if not has_accessible_name(anchor, parser): errors.append(f"{file.relative_to(DIST)}: link has no detectable accessible name")
    for node in parser.controls:
        a = node.attrs
        if node.tag == "input" and (a.get("type") or "").lower() in {"hidden", "submit", "button", "image"}: continue
        explicit = bool((a.get("aria-label") or "").strip() or (a.get("title") or "").strip())
        labelled = bool(a.get("aria-labelledby") and all(r in parser.ids for r in a["aria-labelledby"].split()))
        associated = any((n.tag == "label" and n.attrs.get("for") == a.get("id") and text_content(n)) for n in walk(parser.root))
        ancestor = node.parent
        wrapped = False
        while ancestor:
            if ancestor.tag == "label" and text_content(ancestor): wrapped = True; break
            ancestor = ancestor.parent
        if not (explicit or labelled or associated or wrapped or (node.tag == "button" and has_accessible_name(node, parser))):
            errors.append(f"{file.relative_to(DIST)}: {node.tag} control has no detectable accessible name")
    prev = 0
    for level, node in parser.headings:
        if prev and level > prev + 1: errors.append(f"{file.relative_to(DIST)}: heading jumps h{prev} to h{level}")
        prev = level

for file, parser in pages.items():
    for kind, raw in parser.links:
        url = urlsplit(raw)
        if url.scheme or url.netloc or raw.startswith(("data:", "mailto:", "tel:", "javascript:")): continue
        target = unquote(url.path)
        dest = (DIST / target.lstrip("/")) if target.startswith("/") else ((file.parent / target).resolve() if target else file)
        if dest.is_dir(): dest = dest / "index.html"
        if target and not dest.is_file(): errors.append(f"{file.relative_to(DIST)}: broken {kind} {raw}")
        if url.fragment and dest.is_file() and dest.suffix == ".html":
            target_parser = pages.get(dest)
            if target_parser is None:
                target_parser = Page()
                try: target_parser.feed(dest.read_text(encoding="utf-8"))
                except (OSError, UnicodeError, ValueError): continue
            if url.fragment not in target_parser.ids: errors.append(f"{file.relative_to(DIST)}: missing anchor {raw}")

css_path = DIST / "assets" / "style.css"
css = css_path.read_text(encoding="utf-8") if css_path.is_file() else ""
if not re.search(r":focus-visible\s*\{[^}]*outline", css): errors.append("CSS has no visible :focus-visible outline")
if "prefers-reduced-motion:reduce" not in css and "prefers-reduced-motion: reduce" not in css: errors.append("CSS has no reduced-motion override")
mobile_nav = re.search(r"@media\s*\(max-width\s*:\s*850px\)\s*\{([^}]*site-nav[^}]*)\}", css)
if not mobile_nav or "display:none" in mobile_nav.group(1).replace(" ", ""): errors.append("mobile primary navigation is missing or hidden at <=850px")
for theme, selector in (("light", ":root[data-theme=\"light\"]"), ("dark", ":root[data-theme=\"dark\"]")):
    colors = parse_css_colors(css, selector)
    for fg in ("ink", "muted", "indigo", "teal", "coral", "good", "mid", "low", "hi"):
        if fg not in colors: continue
        for bg in ("bg", "panel"):
            if bg in colors and contrast(colors[fg], colors[bg]) < 4.5:
                errors.append(f"{theme} theme contrast {fg} on {bg} is {contrast(colors[fg], colors[bg]):.2f}:1 (<4.5:1)")

# The document index is a first-class generated artifact. Validate its schema,
# stable identifiers and every in-site destination (including section anchors).
index_file = DIST / "data" / "library.json"
if not index_file.is_file():
    errors.append("search index is missing: data/library.json")
else:
    try:
        index_payload = json.loads(index_file.read_text(encoding="utf-8"))
        items = index_payload.get("items") if isinstance(index_payload, dict) else None
        if index_payload.get("version") != 2 or not isinstance(items, list):
            errors.append("search index has an unsupported version or invalid items array")
        else:
            seen_ids = set()
            for position, item in enumerate(items):
                if not isinstance(item, dict):
                    errors.append(f"search index item {position} is not an object")
                    continue
                required = ("id", "t", "d", "href", "k", "x")
                if any(not isinstance(item.get(key), str) or not item.get(key).strip() for key in required):
                    errors.append(f"search index item {position} is missing a required text field")
                    continue
                if item["id"] in seen_ids:
                    errors.append(f"search index contains duplicate id {item['id']}")
                seen_ids.add(item["id"])
                url = urlsplit(item["href"])
                if url.scheme or url.netloc or not url.path.startswith("/"):
                    errors.append(f"search index item {item['id']} has a non-local href")
                    continue
                destination = DIST / unquote(url.path.lstrip("/"))
                if destination.is_dir():
                    destination = destination / "index.html"
                if not destination.is_file():
                    errors.append(f"search index item {item['id']} has a missing destination {item['href']}")
                elif url.fragment and destination.suffix == ".html":
                    target_page = pages.get(destination)
                    if target_page is None:
                        target_page = Page()
                        try: target_page.feed(destination.read_text(encoding="utf-8"))
                        except (OSError, UnicodeError, ValueError):
                            errors.append(f"search index destination cannot be parsed: {item['href']}")
                            continue
                    if unquote(url.fragment) not in target_page.ids:
                        errors.append(f"search index item {item['id']} has a missing anchor {item['href']}")
    except (OSError, UnicodeError, json.JSONDecodeError, AttributeError) as exc:
        errors.append(f"search index is invalid: {exc}")

# Zero-dependency, viewport and layout guards. The site must ship with no
# external asset, no page without a viewport meta tag or a main landmark, and no
# stylesheet rule that locks the page shell to a fixed viewport height (that is
# what squeezes the lower bands on a short desktop screen).
ASSET_TAGS = ("script", "img", "source", "iframe", "video", "audio")
LINK_ASSET_RELS = {"stylesheet", "icon", "shortcut icon", "apple-touch-icon", "manifest",
                   "preload", "prefetch", "modulepreload"}
TAG_RE = re.compile(r"<(link|script|img|source|iframe|video|audio)\b([^>]*)>", re.I)
ATTR_RE = re.compile(r"""([a-zA-Z-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
for file in html_files:
    try:
        text = file.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        continue
    rel_name = file.relative_to(DIST)
    if not re.search(r'<meta[^>]+name="viewport"[^>]*content="[^"]*width=device-width', text, re.I):
        errors.append(f"{rel_name}: missing or incomplete viewport meta tag")
    if "<main" not in text or "</main>" not in text:
        errors.append(f"{rel_name}: missing <main> landmark")
    if 'assets/style.css' not in text:
        errors.append(f"{rel_name}: does not load the compiled stylesheet")
    for tag, attrs in TAG_RE.findall(text):
        values = {k.lower(): (a or b) for k, a, b in ATTR_RE.findall(attrs)}
        if tag.lower() == "link":
            rel = (values.get("rel") or "").lower().strip()
            if rel not in LINK_ASSET_RELS:
                continue
            target = values.get("href") or ""
        else:
            target = values.get("src") or ""
        if target.startswith("http://") or target.startswith("https://"):
            errors.append(f"{rel_name}: external asset dependency {target}")

if re.search(r"(?m)^\s*(?:html|body|\.shell|\.site-main|main|#main)\s*\{[^}]*\bheight\s*:\s*100vh", css):
    errors.append("CSS locks the page shell to height:100vh, which squeezes lower sections on short screens")

print(f"HTML pages inspected: {len(html_files)}")
print("Checks: document metadata, landmarks, accessible names, focus, headings, local links and section fragments")
print("Search index: schema, unique IDs, local destinations and section anchors")
print("CSS checks: visible focus, reduced motion, mobile nav availability, theme text contrast (4.5:1), no fixed viewport height")
print("Delivery checks: viewport meta, main landmark, compiled stylesheet, zero external assets")
if errors:
    for error in errors[:120]: print("FAIL:", error)
    if len(errors) > 120: print(f"... and {len(errors)-120} more")
    sys.exit(1)
print("PASS: generated-site static structure and accessibility smoke QA")
