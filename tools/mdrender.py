"""A small, dependency-free markdown renderer for the site.

Handles headings, fenced code, tables, nested lists, blockquotes, rules and the
inline set the reference files actually use (code, bold, italic, links).
"""

import html
import re


def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")


def inline(text: str) -> str:
    # code spans first, parked so their contents are never re-processed
    parked = []

    def park(m):
        parked.append(m.group(1))
        return f"\x00{len(parked) - 1}\x00"

    text = re.sub(r"`([^`]+)`", park, text)
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"(?<![\w_])_([^_\n]+)_(?![\w_])", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"(?<![\"'>])\b(https?://[^\s<)]+)", r'<a href="\1" rel="nofollow noopener">\1</a>', text)
    for i, code in enumerate(parked):
        text = text.replace(f"\x00{i}\x00", f"<code>{esc(code)}</code>")
    return text



def split_cells(row: str):
    """Split a table row on pipes, but never inside a code span."""
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    cells, buf, in_code = [], [], False
    for ch in row:
        if ch == "`":
            in_code = not in_code
            buf.append(ch)
        elif ch == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _is_block_start(stripped: str) -> bool:
    return bool(
        re.match(r"^(#{1,6}\s|```|\||>|[-*+]\s|\d+[.)]\s|(-{3,}|\*{3,}|_{3,})$)", stripped)
    )


def _table(lines, i):
    rows = []
    while i < len(lines) and lines[i].strip().startswith("|"):
        rows.append(lines[i].strip())
        i += 1
    cells = [split_cells(r) for r in rows]
    if len(cells) >= 2 and all(re.match(r"^:?-{2,}:?$", c or "--") for c in cells[1]):
        head, body = cells[0], cells[2:]
    else:
        head, body = None, cells
    out = ['<div class="table-wrap"><table class="grid">']
    if head:
        out.append("<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead>")
    out.append("<tbody>")
    for r in body:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out), i


def _list(lines, i, base_indent, heading_ids):
    ordered = bool(re.match(r"^\s*\d+[.)]\s", lines[i]))
    items = []
    while i < len(lines):
        line = lines[i]
        m = LIST_RE.match(line)
        if not m:
            break
        ind = len(m.group(1))
        if ind < base_indent:
            break
        if ind > base_indent:
            # a deeper item belongs to the previous one
            child, i = _list(lines, i, ind, heading_ids)
            if items:
                items[-1]["html"] += child
            continue
        if bool(re.match(r"^\s*\d+[.)]\s", line)) != ordered:
            break
        items.append({"text": m.group(3).strip(), "html": ""})
        i += 1
        # continuation lines (indented text under the item)
        while i < len(lines) and lines[i].strip() and _indent(lines[i]) > base_indent and not LIST_RE.match(lines[i]):
            items[-1]["text"] += " " + lines[i].strip()
            i += 1
        # nested block right after the item
        if i < len(lines) and LIST_RE.match(lines[i]) and len(LIST_RE.match(lines[i]).group(1)) > base_indent:
            child, i = _list(lines, i, len(LIST_RE.match(lines[i]).group(1)), heading_ids)
            items[-1]["html"] += child
    tag = "ol" if ordered else "ul"
    body = "".join(f"<li>{inline(it['text'])}{it['html']}</li>" for it in items)
    return f"<{tag}>{body}</{tag}>", i


def render(text: str, heading_ids: bool = True) -> str:
    text = text.replace("\r\n", "\n")
    lines = text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith("```"):
            i += 1
            block = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>" + esc("\n".join(block)) + "</code></pre>")
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            label = m.group(2)
            anchor = ""
            if heading_ids and level in (2, 3):
                anchor = f' id="{esc(slug(re.sub(r"[`*_]", "", label)))}"'
            out.append(f"<h{level}{anchor}>{inline(label)}</h{level}>")
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith("|"):
            block, i = _table(lines, i)
            out.append(block)
            continue
        if stripped.startswith(">"):
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("<blockquote>" + inline(" ".join(block)) + "</blockquote>")
            continue
        if LIST_RE.match(raw):
            block, i = _list(lines, i, _indent(raw), heading_ids)
            out.append(block)
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not _is_block_start(lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
        else:
            i += 1
    return "\n".join(out)
