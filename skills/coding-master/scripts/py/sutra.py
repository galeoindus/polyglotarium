#!/usr/bin/env python3
"""sutra.py — the reference implementation of the Sutra defect-rule language.

Sutra lets you write down what a defect looks like, so a checker can find it and
tell the author what to change. The specification is language/sutra/SPEC.md.

    # rules/python.sutra
    severity high
    language python

    rule bare_except {
      message "A bare `except:` catches everything, including Ctrl-C."
      fix     "Catch Exception, or something narrower, and handle or re-raise."
      when line matches /^\\s*except\\s*:/
    }

Usage
  python3 sutra.py rules/*.sutra --root ./src            # report
  python3 sutra.py rules/*.sutra --root . --json         # machine-readable
  python3 sutra.py rules/*.sutra --check                 # parse only, no scan
  python3 sutra.py rules/*.sutra --root . --fail-on high  # exit 1 if any high finding

Exit codes: 0 ok, 1 findings at or above --fail-on, 2 rule or usage error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

SPEC_VERSION = "1.0"

SKIP_DIRS = {
    ".git", "node_modules", "target", "dist", "build", ".venv", "venv",
    "__pycache__", ".idea", ".gradle", "vendor", ".next", ".tox", "coverage",
}

EXT_LANG = {
    "py": "python", "pyi": "python", "rs": "rust", "js": "javascript",
    "mjs": "javascript", "cjs": "javascript", "jsx": "javascript",
    "ts": "typescript", "tsx": "typescript", "java": "java", "kt": "kotlin",
    "kts": "kotlin", "scala": "scala", "groovy": "groovy", "c": "c", "h": "c",
    "cc": "cpp", "cpp": "cpp", "cxx": "cpp", "hpp": "cpp", "cs": "csharp",
    "fs": "fsharp", "vb": "vbnet", "go": "go", "swift": "swift", "m": "objectivec",
    "rb": "ruby", "php": "php", "pl": "perl", "lua": "lua", "sh": "shell",
    "bash": "shell", "zsh": "shell", "ps1": "powershell", "sql": "sql", "r": "r",
    "jl": "julia", "dart": "dart", "ex": "elixir", "exs": "elixir",
    "erl": "erlang", "hs": "haskell", "ml": "ocaml", "clj": "clojure",
    "zig": "zig", "nim": "nim", "cr": "crystal", "sol": "solidity",
    "html": "html", "htm": "html", "css": "css", "scss": "css",
    "json": "json", "yaml": "yaml", "yml": "yaml", "toml": "toml",
    "xml": "xml", "md": "markdown", "tf": "terraform", "proto": "protobuf",
}

PROPERTIES = {"language", "severity", "message", "fix", "id", "cwe", "playbook", "category"}
SEVERITIES = ("high", "med", "low")
SUBJECTS = {"line", "code", "file", "path", "text"}


class SutraError(Exception):
    """A rule file is malformed. Always reports file, line and what was expected."""


# ---------------------------------------------------------------------------
# Lexer
# ---------------------------------------------------------------------------

class Tok:
    __slots__ = ("kind", "value", "line")

    def __init__(self, kind: str, value, line: int):
        self.kind = kind
        self.value = value
        self.line = line

    def __repr__(self) -> str:
        return f"{self.kind}({self.value!r})@{self.line}"


PUNCT = {"{": "LBRACE", "}": "RBRACE", "(": "LPAREN", ")": "RPAREN",
         "<": "LT", ">": "GT", "=": "EQ"}


def tokenize(src: str, filename: str = "<rule>") -> list[Tok]:
    toks: list[Tok] = []
    i, line, n = 0, 1, len(src)
    while i < n:
        c = src[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c in " \t\r":
            i += 1
            continue
        if c == "#":
            while i < n and src[i] != "\n":
                i += 1
            continue
        if c == '"':
            i += 1
            buf = []
            while True:
                if i >= n:
                    raise SutraError(f"{filename}:{line}: unterminated string")
                if src[i] == "\\" and i + 1 < n:
                    nxt = src[i + 1]
                    buf.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(nxt, nxt))
                    i += 2
                    continue
                if src[i] == '"':
                    i += 1
                    break
                if src[i] == "\n":
                    line += 1
                buf.append(src[i])
                i += 1
            toks.append(Tok("STRING", "".join(buf), line))
            continue
        if c == "/":
            i += 1
            buf = []
            while True:
                if i >= n:
                    raise SutraError(f"{filename}:{line}: unterminated regex")
                if src[i] == "\\" and i + 1 < n:
                    # keep the backslash for the regex engine, except an escaped slash
                    if src[i + 1] == "/":
                        buf.append("/")
                    else:
                        buf.append(src[i])
                        buf.append(src[i + 1])
                    i += 2
                    continue
                if src[i] == "/":
                    i += 1
                    break
                buf.append(src[i])
                i += 1
            flags = ""
            if i < n and src[i] == "i":
                flags = "i"
                i += 1
            toks.append(Tok("REGEX", ("".join(buf), flags), line))
            continue
        if c.isdigit():
            j = i
            while j < n and src[j].isdigit():
                j += 1
            toks.append(Tok("NUMBER", int(src[i:j]), line))
            i = j
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            toks.append(Tok("IDENT", src[i:j], line))
            i = j
            continue
        # two-character operators first
        two = src[i:i + 2]
        if two in ("<=", ">=", "==", "!="):
            toks.append(Tok({"<=": "LE", ">=": "GE", "==": "EQEQ", "!=": "NE"}[two], two, line))
            i += 2
            continue
        if c in PUNCT:
            toks.append(Tok(PUNCT[c], c, line))
            i += 1
            continue
        raise SutraError(f"{filename}:{line}: unexpected character {c!r}")
    toks.append(Tok("EOF", None, line))
    return toks


# ---------------------------------------------------------------------------
# AST + parser
# ---------------------------------------------------------------------------

class Node:
    pass


class Test(Node):
    def __init__(self, subject: str, op: str, operand, negate: bool = False):
        self.subject, self.op, self.operand, self.negate = subject, op, operand, negate


class CountTest(Node):
    def __init__(self, regex, flags: str, cmp: str, number: int):
        self.regex, self.flags, self.cmp, self.number = regex, flags, cmp, number


class BinOp(Node):
    def __init__(self, op: str, left: Node, right: Node):
        self.op, self.left, self.right = op, left, right


class NotOp(Node):
    def __init__(self, inner: Node):
        self.inner = inner


class Rule:
    def __init__(self, name: str, line: int, source: str):
        self.name = name
        self.line = line
        self.source = source
        self.language = "*"
        self.severity = "med"
        self.message = ""
        self.fix = ""
        self.id = name
        self.cwe = ""
        self.playbook = ""
        self.category = ""
        self.predicate: Node | None = None
        self.line_scoped = False
        self.compiled: list = []


class Parser:
    def __init__(self, toks: list[Tok], filename: str):
        self.toks = toks
        self.pos = 0
        self.filename = filename
        self.default_language = "*"
        self.default_severity = "med"

    # -- helpers
    def peek(self) -> Tok:
        return self.toks[self.pos]

    def next(self) -> Tok:
        t = self.toks[self.pos]
        self.pos += 1
        return t

    def expect(self, kind: str, what: str = "") -> Tok:
        t = self.peek()
        if t.kind != kind:
            raise SutraError(
                f"{self.filename}:{t.line}: expected {what or kind}, found {t.kind} {t.value!r}")
        return self.next()

    def error(self, msg: str):
        t = self.peek()
        raise SutraError(f"{self.filename}:{t.line}: {msg} (found {t.kind} {t.value!r})")

    # -- program
    def parse(self) -> list[Rule]:
        rules: list[Rule] = []
        while self.peek().kind != "EOF":
            t = self.peek()
            if t.kind != "IDENT":
                self.error("expected `rule` or a property")
            if t.value == "rule":
                rules.append(self.parse_rule())
            elif t.value in PROPERTIES:
                self.pos += 1
                value = self.parse_value()
                if t.value == "language":
                    self.default_language = value
                elif t.value == "severity":
                    if value not in SEVERITIES:
                        raise SutraError(
                            f"{self.filename}:{t.line}: severity must be one of {SEVERITIES}")
                    self.default_severity = value
                else:
                    raise SutraError(
                        f"{self.filename}:{t.line}: `{t.value}` is a rule property, not a "
                        f"file-level default")
            else:
                self.error(f"unknown top-level word `{t.value}`")
        return rules

    def parse_value(self):
        t = self.next()
        if t.kind in ("STRING", "IDENT", "NUMBER"):
            return t.value
        raise SutraError(f"{self.filename}:{t.line}: expected a value, found {t.kind}")

    def parse_rule(self) -> Rule:
        start = self.expect("IDENT")
        if start.value != "rule":
            raise SutraError(f"expected rule declaration, got {start.value!r}")
        name_tok = self.expect("IDENT", "a rule name")
        rule = Rule(name_tok.value, name_tok.line, self.filename)
        rule.language = self.default_language
        rule.severity = self.default_severity
        self.expect("LBRACE", "`{`")

        unless_expr: Node | None = None
        while True:
            t = self.peek()
            if t.kind == "RBRACE":
                self.next()
                break
            if t.kind == "EOF":
                raise SutraError(f"{self.filename}:{rule.line}: rule `{rule.name}` is not closed")
            if t.kind != "IDENT":
                self.error("expected a property or `when` inside the rule")
            if t.value == "when":
                self.next()
                rule.predicate = self.parse_expr()
            elif t.value == "unless":
                self.next()
                unless_expr = self.parse_expr()
            elif t.value in PROPERTIES:
                self.pos += 1
                value = self.parse_value()
                if t.value == "language":
                    rule.language = str(value)
                elif t.value == "severity":
                    if value not in SEVERITIES:
                        raise SutraError(
                            f"{self.filename}:{t.line}: severity must be one of {SEVERITIES}")
                    rule.severity = value
                elif t.value == "message":
                    rule.message = str(value)
                elif t.value == "fix":
                    rule.fix = str(value)
                elif t.value == "id":
                    rule.id = str(value)
                elif t.value == "cwe":
                    rule.cwe = str(value)
                elif t.value == "playbook":
                    rule.playbook = str(value)
                elif t.value == "category":
                    rule.category = str(value)
            else:
                self.error(f"unknown property `{t.value}`")

        if rule.predicate is None:
            raise SutraError(f"{self.filename}:{rule.line}: rule `{rule.name}` has no `when`")
        if unless_expr is not None:
            rule.predicate = BinOp("and", rule.predicate, NotOp(unless_expr))
        if not rule.message:
            raise SutraError(
                f"{self.filename}:{rule.line}: rule `{rule.name}` has no message — a finding "
                f"without a message is useless to the person reading it")

        rule.line_scoped = _mentions_line(rule.predicate)
        rule.compiled = _compile_regexes(rule.predicate, self.filename, rule.line)
        return rule

    # -- expressions
    def parse_expr(self) -> Node:
        node = self.parse_and()
        while self.peek().kind == "IDENT" and self.peek().value == "or":
            self.next()
            node = BinOp("or", node, self.parse_and())
        return node

    def parse_and(self) -> Node:
        node = self.parse_not()
        while self.peek().kind == "IDENT" and self.peek().value == "and":
            self.next()
            node = BinOp("and", node, self.parse_not())
        return node

    def parse_not(self) -> Node:
        if self.peek().kind == "IDENT" and self.peek().value == "not":
            self.next()
            return NotOp(self.parse_not())
        return self.parse_atom()

    def parse_atom(self) -> Node:
        t = self.peek()
        if t.kind == "LPAREN":
            self.next()
            node = self.parse_expr()
            self.expect("RPAREN", "`)`")
            return node
        if t.kind == "IDENT" and t.value == "count":
            self.next()
            if self.peek().kind != "IDENT" or self.peek().value != "matches":
                self.error("expected `matches` after `count`")
            self.next()
            regex_tok = self.expect("REGEX", "a /regex/")
            cmp_tok = self.peek()
            cmap = {"LT": "<", "GT": ">", "LE": "<=", "GE": ">=", "EQEQ": "==", "NE": "!="}
            if cmp_tok.kind not in cmap:
                self.error("expected a comparison after `count matches /re/`")
            self.next()
            num = self.expect("NUMBER", "a number")
            return CountTest(regex_tok.value[0], regex_tok.value[1], cmap[cmp_tok.kind], num.value)
        if t.kind == "IDENT" and t.value in SUBJECTS:
            subject = self.next().value
            negate = False
            if self.peek().kind == "IDENT" and self.peek().value == "not":
                self.next()
                negate = True
            op_tok = self.peek()
            if op_tok.kind != "IDENT" or op_tok.value not in ("contains", "matches", "starts", "ends"):
                self.error(f"expected contains / matches / starts with / ends with after `{subject}`")
            self.next()
            if op_tok.value in ("starts", "ends"):
                if self.peek().kind != "IDENT" or self.peek().value != "with":
                    self.error(f"expected `with` after `{op_tok.value}`")
                self.next()
            operand_tok = self.peek()
            if op_tok.value == "matches":
                if operand_tok.kind != "REGEX":
                    self.error("`matches` needs a /regex/")
                self.next()
                return Test(subject, "matches", operand_tok.value, negate)
            if operand_tok.kind != "STRING":
                self.error(f"`{op_tok.value}` needs a \"string\"")
            self.next()
            return Test(subject, op_tok.value, operand_tok.value, negate)
        self.error("expected a condition")


def _mentions_line(node: Node) -> bool:
    if isinstance(node, Test):
        return node.subject == "line"
    if isinstance(node, CountTest):
        return False
    if isinstance(node, BinOp):
        return _mentions_line(node.left) or _mentions_line(node.right)
    if isinstance(node, NotOp):
        return _mentions_line(node.inner)
    return False


def _compile_regexes(node: Node, filename: str, line: int) -> list:
    """Compile every regex once, at load time, so a bad pattern fails before any scan."""
    out = []
    def visit(n: Node):
        if isinstance(n, Test):
            if n.op == "matches":
                pattern, flags = n.operand
                try:
                    n.operand = re.compile(pattern, re.IGNORECASE if flags == "i" else 0)
                except re.error as exc:
                    raise SutraError(f"{filename}:{line}: bad regex /{pattern}/: {exc}") from None
                out.append(n.operand)
        elif isinstance(n, CountTest):
            try:
                n.regex = re.compile(n.regex, re.IGNORECASE if n.flags == "i" else 0)
            except re.error as exc:
                raise SutraError(f"{filename}:{line}: bad regex /{n.regex}/: {exc}") from None
            out.append(n.regex)
        elif isinstance(n, BinOp):
            visit(n.left); visit(n.right)
        elif isinstance(n, NotOp):
            visit(n.inner)
    visit(node)
    return out


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------


LINE_COMMENTS = {
    "python": ("#",), "ruby": ("#",), "shell": ("#",), "r": ("#",), "perl": ("#",),
    "powershell": ("#",), "elixir": ("#",), "yaml": ("#",), "toml": ("#",), "nim": ("#",),
    "c": ("//",), "cpp": ("//",), "csharp": ("//",), "java": ("//",), "javascript": ("//",),
    "typescript": ("//",), "go": ("//",), "rust": ("//",), "swift": ("//",), "kotlin": ("//",),
    "scala": ("//",), "dart": ("//",), "php": ("//", "#"), "objectivec": ("//",),
    "zig": ("//",), "crystal": ("#",), "groovy": ("//",), "solidity": ("//",), "vala": ("//",),
    "sql": ("--",), "lua": ("--",), "haskell": ("--",), "ada": ("--",), "vhdl": ("--",),
}
DEFAULT_COMMENTS = ("//", "#")


def mask_code(line: str, lang: str = "") -> str:
    """The line with string contents and trailing comments blanked out.

    `when code matches /…/` then only fires on real code: a password literal in a
    string is still visible as `password = ""`, while the same words in a comment
    or inside a longer string do not match.
    """
    markers = LINE_COMMENTS.get(lang, DEFAULT_COMMENTS)
    out = list(line)
    i, n, quote = 0, len(line), None
    while i < n:
        ch = line[i]
        if quote:
            if ch == "\\" and i + 1 < n:
                out[i] = out[i + 1] = " "
                i += 2
                continue
            if ch == quote:
                quote = None
                i += 1
                continue
            out[i] = " "
            i += 1
            continue
        if ch in "\"'`":
            quote = ch
            i += 1
            continue
        hit = next((m for m in markers if line.startswith(m, i)), None)
        if hit:
            for j in range(i, n):
                out[j] = " "
            break
        i += 1
    return "".join(out)


def evaluate(node: Node, env: dict) -> bool:
    if isinstance(node, Test):
        subject = env.get(node.subject, "")
        if node.op == "contains":
            result = node.operand in subject
        elif node.op == "starts":
            result = subject.startswith(node.operand)
        elif node.op == "ends":
            result = subject.endswith(node.operand)
        else:  # matches — already compiled
            result = node.operand.search(subject) is not None
        return (not result) if node.negate else result
    if isinstance(node, CountTest):
        count = sum(1 for _ in node.regex.finditer(env.get("text", "")))
        return {
            "<": count < node.number, ">": count > node.number,
            "<=": count <= node.number, ">=": count >= node.number,
            "==": count == node.number, "!=": count != node.number,
        }[node.cmp]
    if isinstance(node, BinOp):
        if node.op == "and":
            return evaluate(node.left, env) and evaluate(node.right, env)
        return evaluate(node.left, env) or evaluate(node.right, env)
    if isinstance(node, NotOp):
        return not evaluate(node.inner, env)
    raise SutraError("internal: unknown node in predicate")


def load_rules(paths: list[Path]) -> list[Rule]:
    rules: list[Rule] = []
    for path in paths:
        try:
            src = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise SutraError(f"{path}: {exc}") from None
        if "sutra:" in src.split("\n", 3)[0]:
            declared = re.search(r"sutra:\s*(\d+)", src.split("\n", 3)[0])
            if declared and declared.group(1) != "1":
                raise SutraError(
                    f"{path}: rule file targets Sutra {declared.group(1)}; "
                    f"this implementation speaks Sutra 1")
        rules.extend(Parser(tokenize(src, str(path)), str(path)).parse())
    return rules


def walk(root: Path):
    # Sorted traversal keeps a scan reproducible: os.walk order is filesystem
    # dependent, and the per-rule finding limit would otherwise cut a different
    # set of files on every machine.
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            yield Path(dirpath) / name


def scan(rules: list[Rule], root: Path, max_file_bytes: int = 8 * 1024 * 1024,
         limit_per_rule: int = 200) -> list[dict]:
    findings: list[dict] = []
    counts: dict[str, int] = defaultdict(int)
    for path in walk(root):
        ext = path.suffix.lower().lstrip(".")
        lang = EXT_LANG.get(ext, ext)
        try:
            if path.stat().st_size > max_file_bytes:
                continue
            data = path.read_bytes()
        except OSError:
            continue
        if b"\x00" in data[:2048]:
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = data.decode("utf-8", errors="replace")
        rel = path.relative_to(root).as_posix()
        lines = text.splitlines()
        env_file = {"path": rel, "file": path.name, "text": text, "line": ""}

        for rule in rules:
            if rule.language not in ("*", lang, ext):
                continue
            if counts[rule.id] >= limit_per_rule:
                continue
            if rule.line_scoped:
                for lineno, line_text in enumerate(lines, 1):
                    env = dict(env_file)
                    env["line"] = line_text
                    env["code"] = mask_code(line_text, lang)
                    if evaluate(rule.predicate, env):
                        findings.append(_finding(rule, rel, lineno, line_text))
                        counts[rule.id] += 1
                        if counts[rule.id] >= limit_per_rule:
                            break
            else:
                if evaluate(rule.predicate, env_file):
                    first = next((l for l in lines if l.strip()), "")
                    findings.append(_finding(rule, rel, 1, first))
                    counts[rule.id] += 1
    return findings


def _finding(rule: Rule, rel: str, line: int, snippet: str) -> dict:
    return {
        "rule": rule.id,
        "severity": rule.severity,
        "language": rule.language,
        "file": rel,
        "line": line,
        "message": rule.message,
        "fix": rule.fix,
        "snippet": snippet.strip()[:160],
        "cwe": rule.cwe,
        "playbook": rule.playbook,
        "category": rule.category,
        "source": f"{rule.source}:{rule.line}",
    }


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def render_md(findings: list[dict], rules: list[Rule], root: Path) -> str:
    order = {"high": 0, "med": 1, "low": 2}
    # Group by file (one heading per file), and put the files with the worst
    # findings first. Inside a file, worst first.
    worst: dict[str, int] = {}
    for f in findings:
        rank = order.get(f["severity"], 3)
        worst[f["file"]] = min(worst.get(f["file"], 3), rank)
    findings = sorted(findings, key=lambda f: (worst[f["file"]], f["file"],
                                               order.get(f["severity"], 3), f["line"]))
    out: list[str] = []
    add = out.append
    by_sev = defaultdict(int)
    for f in findings:
        by_sev[f["severity"]] += 1
    add(f"# Sutra report — `{root}`")
    add("")
    add(f"{len(rules)} rules, {len(findings)} findings"
        + (f" ({', '.join(f'{k}={by_sev[k]}' for k in ('high', 'med', 'low') if by_sev[k])})"
           if findings else ""))
    add("")
    if not findings:
        add("_Nothing matched. That means no rule described what is in this tree — not that the tree is clean._")
        return "\n".join(out)

    current_file = None
    for f in findings:
        if f["file"] != current_file:
            current_file = f["file"]
            add(f"## `{f['file']}`")
            add("")
        add(f"**[{f['severity'].upper()}] {f['rule']}** — line {f['line']}")
        add("")
        if f["snippet"]:
            add(f"```\n{f['snippet']}\n```")
            add("")
        add(f"- **What:** {f['message']}")
        if f["fix"]:
            add(f"- **Fix:** {f['fix']}")
        meta = []
        if f.get("category"):
            meta.append(f"category {f['category']}")
        if f.get("cwe"):
            meta.append(f["cwe"])
        if f.get("playbook"):
            meta.append(f"playbook {f['playbook']}")
        if meta:
            add("- **Meta:** " + " · ".join(meta))
        add(f"- **Rule:** `{f['source']}`")
        add("")
    add("---")
    add("_Every finding is a question. Read the code before changing it; a rule cannot see intent._")
    return "\n".join(out)



def run_cases(rules: list[Rule], cases_path: Path) -> int:
    """Every rule gets examples: a line it must catch, and one it must not.

    The cases file is JSON: [{rule, lang, line, expect: "match"|"clean"}, …].
    """
    try:
        cases = json.loads(cases_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"sutra: cannot read cases from {cases_path}: {exc}", file=sys.stderr)
        return 2
    by_name = {}
    for r in rules:
        by_name[r.name] = r
        by_name[r.id] = r

    failures = 0
    ran = 0
    for case in cases:
        rule = by_name.get(case.get("rule", ""))
        if rule is None:
            print(f"  MISSING RULE  {case.get('rule')}", file=sys.stderr)
            failures += 1
            continue
        line = case.get("line", "")
        env = {
            "path": "example." + str(case.get("ext", "txt")),
            "file": "example",
            "text": line,
            "line": line,
            "code": mask_code(line, case.get("lang", "")),
        }
        fired = evaluate(rule.predicate, env)
        want = case.get("expect", "match") == "match"
        ran += 1
        if fired != want:
            failures += 1
            print(f"  FAIL  {rule.id}: expected {'match' if want else 'clean'} for {line!r}")
    print(f"{ran} cases, {failures} failed")
    return 0 if failures == 0 else 1


def project_rules(root: Path) -> list[Path]:
    """A repository can keep its own rules in .polyglotarium/rules/."""
    folder = root / ".polyglotarium" / "rules"
    if not folder.is_dir():
        return []
    return sorted(folder.glob("*.sutra"))


def main() -> int:
    ap = argparse.ArgumentParser(description="Run Sutra defect rules over a source tree.")
    ap.add_argument("rules", nargs="+", help="one or more .sutra files")
    ap.add_argument("--root", default=".", help="directory to scan (default: .)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true", help="parse the rules and stop")
    ap.add_argument("--list", action="store_true", help="list the loaded rules and stop")
    ap.add_argument("--fail-on", choices=SEVERITIES, default=None,
                    help="exit 1 when a finding at this severity or above exists")
    ap.add_argument("--max-file-bytes", type=int, default=8 * 1024 * 1024)
    ap.add_argument("--test", metavar="CASES.json", default=None,
                    help="run the rule's example cases instead of scanning")
    ap.add_argument("--no-project-rules", action="store_true",
                    help="ignore .polyglotarium/rules/ in the scanned tree")
    args = ap.parse_args()

    rule_paths = [Path(p) for p in args.rules]
    missing = [str(p) for p in rule_paths if not p.is_file()]
    if missing:
        print(f"sutra: no such rule file: {', '.join(missing)}", file=sys.stderr)
        return 2

    try:
        rules = load_rules(rule_paths)
    except SutraError as exc:
        print(f"sutra: {exc}", file=sys.stderr)
        return 2

    if args.test:
        return run_cases(rules, Path(args.test))

    if args.check:
        print(f"ok: {len(rules)} rules parsed from {len(rule_paths)} file(s)")
        return 0

    if args.list:
        for r in rules:
            scope = "per line" if r.line_scoped else "per file"
            print(f"{r.severity:4} {r.language:12} {scope:9} {r.id}")
        return 0

    root = Path(args.root)
    if not root.is_dir():
        print(f"sutra: not a directory: {root}", file=sys.stderr)
        return 2

    if not args.no_project_rules:
        extra = project_rules(root)
        if extra:
            try:
                merged = load_rules(extra)
            except SutraError as exc:
                print(f"sutra: {exc}", file=sys.stderr)
                return 2
            print(f"loaded {len(merged)} project rule(s) from .polyglotarium/rules/", file=sys.stderr)
            rules = rules + merged

    findings = scan(rules, root, args.max_file_bytes)

    if args.json:
        print(json.dumps({"root": str(root), "rules": len(rules),
                          "findings": findings}, indent=2, ensure_ascii=False))
    else:
        print(render_md(findings, rules, root))

    if args.fail_on:
        threshold = SEVERITIES.index(args.fail_on)
        if any(SEVERITIES.index(f["severity"]) <= threshold for f in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
