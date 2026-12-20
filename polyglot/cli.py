"""Command line interface: ``python -m polyglot …``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__, transliterate
from .bridge import ConceptBridge
from .engine import Translator
from .pack import PACK_ROOT, Pack
from .script import describe, script_of, to_devanagari_digits, from_devanagari_digits, normalize


def _print_translation(result, as_json: bool, roman: bool, show_notes: bool) -> None:
    if as_json:
        print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
        return
    print(result.text)
    if roman and result.roman:
        print(result.roman)
    if show_notes:
        for note in result.notes:
            print(f"  · {note}", file=sys.stderr)
        if result.unknowns:
            print(f"  · unknown: {', '.join(result.unknowns)}", file=sys.stderr)


def cmd_translate(args) -> int:
    translator = Translator(args.pack)
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    else:
        text = " ".join(args.text)
    if not text.strip():
        print("nothing to translate", file=sys.stderr)
        return 2
    result = translator.translate(
        text,
        src=args.src,
        tgt=args.tgt,
        gender=args.gender,
        honorific=args.honorific,
        roman=args.roman,
        devanagari_digits=args.devanagari_digits,
    )
    _print_translation(result, args.json, args.roman, args.notes)
    return 0


def cmd_detect(args) -> int:
    translator = Translator(args.pack)
    text = " ".join(args.text)
    info = {
        "language": translator.detect(text),
        "script": script_of(text),
        "devanagari_share": round(
            __import__("polyglot.script", fromlist=["devanagari_ratio"]).devanagari_ratio(text), 3
        ),
    }
    print(json.dumps(info, ensure_ascii=False, indent=2) if args.json else info["language"])
    return 0


def cmd_script(args) -> int:
    pack = Pack.load(args.pack)
    inv = pack.inventory
    if args.json:
        print(json.dumps(inv.data, ensure_ascii=False, indent=2))
        return 0
    if args.table == "varnamala":
        print(f"{inv.data['script']} ({inv.data['native_name']}) — {inv.data['type']}")
        print(f"inherent vowel: {inv.data['inherent_vowel']}\n")
        print("स्वर (vowels, independent → matra):")
        matra_by_vowel = {"अ": "—"}
        for m in inv.matras:
            for v in inv.vowels:
                if m.get("on_ka", "").endswith(v["char"]) and v["char"] not in matra_by_vowel:
                    matra_by_vowel[v["char"]] = m["char"]
        for v in inv.vowels:
            print(f"  {v['char']}  {v['iast']:<3} {v['name']:<14} matra: {matra_by_vowel.get(v['char'], '—'):<2}  {v['example']} ({v['meaning']})")
        print("\nव्यंजन (consonants, by varga):")
        for varga, letters in inv.vargas().items():
            row = "  ".join(f"{c['char']} {c['iast']}" for c in letters)
            print(f"  {varga:<8} {row}")
        print("\nनुक़्ता letters:")
        print("  " + "  ".join(f"{n['char']} {n['iast']}" for n in inv.nukta))
        print("\nसंकेत (signs):")
        for s in inv.signs:
            print(f"  {s['char']}  {s['name']:<22} {s['function']}")
        return 0
    if args.table == "matras":
        print(f"{'matra':<6} {'IAST':<5} {'on क':<6} name")
        for m in inv.matras:
            print(f"{m['char']:<6} {m['iast'] or '—':<5} {m['on_ka']:<6} {m['name']}")
        return 0
    if args.table == "conjuncts":
        print(f"{'cluster':<9} {'IAST':<9} example")
        for c in inv.conjuncts:
            print(f"{c['char']:<9} {c['iast']:<9} {c['example']} ({c['meaning']})")
        return 0
    if args.table == "numerals":
        for n in inv.numerals:
            print(f"{n['char']}  {n['value']}  {n['name_hi']:<8} {n['iast']:<8} {n['name_en']}")
        return 0
    print("unknown table; try varnamala, matras, conjuncts, numerals", file=sys.stderr)
    return 2


def cmd_translit(args) -> int:
    text = " ".join(args.text)
    if args.to == "iast":
        print(transliterate.to_iast(text))
    elif args.to == "itrans":
        print(transliterate.to_itrans(text))
    elif args.to == "iso":
        print(transliterate.to_iso15919(text))
    elif args.to == "deva":
        print(transliterate.from_iast(text))
    elif args.to == "english":
        print(transliterate.english_to_devanagari(text))
    else:
        print(f"unknown scheme: {args.to}", file=sys.stderr)
        return 2
    return 0


def cmd_analyze(args) -> int:
    pack = Pack.load(args.pack)
    text = normalize(" ".join(args.text))
    rows = describe(text, pack.inventory)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    print(f"{'akshara':<9} {'base':<5} {'cluster':<12} {'matra':<6} {'place':<22} syllable")
    for r in rows:
        print(
            f"{r['akshara']:<9} {r['base']:<5} {'+'.join(r['cluster']):<12} "
            f"{(r['matra'] or '—'):<6} {(r['place'] or '—'):<22} {'yes' if r['syllable'] else 'no'}"
        )
    return 0


def cmd_digits(args) -> int:
    text = " ".join(args.text)
    print(from_devanagari_digits(text) if args.to == "latin" else to_devanagari_digits(text))
    return 0


def cmd_stats(args) -> int:
    pack = Pack.load(args.pack)
    stats = pack.stats()
    if args.json:
        print(json.dumps(stats, ensure_ascii=False, indent=2))
        return 0
    print(f"pack:      {stats['pack']} — {stats['name']}")
    print(f"script:    {stats['script']}")
    print("script inventory:")
    for key, value in stats["script_counts"].items():
        print(f"  {key:<22} {value}")
    print("lexicon:")
    print(f"  {'entries':<22} {stats['lexicon']['entries']}")
    print(f"  {'phrases':<22} {stats['lexicon']['phrases']}")
    print(f"  {'verb forms indexed':<22} {stats['lexicon']['verb_forms']}")
    print("  by part of speech:")
    for pos, count in stats["lexicon"]["by_pos"].items():
        print(f"    {pos:<18} {count}")
    return 0


def cmd_validate(args) -> int:
    packs = [args.pack] if args.pack else [p.name for p in sorted(PACK_ROOT.iterdir()) if (p / "pack.json").exists()]
    failed = False
    skipped = []
    for code in packs:
        manifest_path = PACK_ROOT / code / "pack.json"
        manifest = {}
        if manifest_path.exists():
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                failed = True
                print(f"{code}: manifest is not valid JSON")
                continue
        status = manifest.get("status", "")
        # a research scaffold has no lexicon or script yet: it is a plan, not a pack
        if not manifest.get("script_file") or status in ("scaffold", "research_scaffold",
                                                         "template", "bridge"):
            skipped.append(code)
            continue
        pack = Pack.load(code)
        if pack.is_template:
            skipped.append(code)
            continue
        problems = pack.validate()
        if problems:
            failed = True
            print(f"{code}: {len(problems)} problem(s)")
            for problem in problems:
                print(f"  ✗ {problem}")
        else:
            print(f"{code}: ok — {pack.stats()['lexicon']['entries']} entries, "
                  f"{pack.inventory.counts()['consonants']} consonants")
    if skipped:
        print(f"{len(skipped)} scaffold(s) skipped (no lexicon yet): {', '.join(skipped)}")
    return 1 if failed else 0


def cmd_demo(args) -> int:
    translator = Translator(args.pack)
    samples = [
        "I am a teacher.",
        "She reads a book.",
        "They went to Delhi.",
        "I do not like tea.",
        "He gave me a pen.",
        "The book is on the table.",
        "Where are you?",
        "I can read Hindi.",
        "We will go tomorrow.",
        "This is my house.",
    ]
    for sentence in samples:
        result = translator.translate(sentence, gender=args.gender)
        print(f"EN  {sentence}")
        print(f"HI  {result.text}")
        back = translator.translate(result.text)
        print(f"EN↺ {back.text}")
        print()
    return 0


def cmd_bridge(args) -> int:
    bridge = ConceptBridge()
    result = bridge.translate(" ".join(args.text), args.src, args.tgt)
    if args.json:
        print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
        return 0
    print(result.text)
    if result.coverage < 1.0:
        print(f"  coverage {result.coverage:.0%} · unknown: {', '.join(result.unknown)}", file=sys.stderr)
    return 0


def cmd_languages(args) -> int:
    bridge = ConceptBridge()
    rows = bridge.languages
    if args.status:
        rows = [r for r in rows if r["status"] == args.status]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    print(f"{'code':<6}{'language':<22}{'script':<18}{'speakers':>10}  status")
    for row in rows:
        speakers = f"{row['native_speakers_millions']}M" if row.get("native_speakers_millions") else "—"
        print(f"{row['code']:<6}{row['name']:<22}{row['script']:<18}{speakers:>10}  {row['status']}")
    status = bridge.status()
    print(f"\n{status['languages']} languages · {status['with_pack']} with a pack · {status['concepts']} concepts")
    return 0


def cmd_concepts(args) -> int:
    bridge = ConceptBridge()
    query = " ".join(args.query).lower() if args.query else ""
    rows = [c for c in bridge.concepts.values()
            if not query or query in c["id"].lower() or query in c["gloss"].lower()]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    for row in rows[: args.limit]:
        forms = bridge.by_concept.get(row["id"], {})
        text = "  ".join(f"{code}:{(rows_[0].get('hi') or rows_[0].get('en'))}" for code, rows_ in forms.items())
        print(f"{row['id']:<24} {text}")
    print(f"\n{len(rows)} concepts")
    return 0


def cmd_graph(args) -> int:
    from .knowledge.graph import KnowledgeGraph
    graph = KnowledgeGraph()
    if args.stats:
        stats = graph.stats()
        print(f"nodes {stats['node_total']} · edges {stats['edge_total']} · "
              f"concepts {stats['concepts']} · languages {', '.join(stats['languages'])}")
        for kind, count in sorted(stats["nodes"].items()):
            print(f"  node {kind:<14} {count}")
        for kind, count in sorted(stats["edges"].items()):
            print(f"  edge {kind:<14} {count}")
        if graph.ungrounded_relations:
            print(f"  seed relations skipped (not in the packs): {graph.ungrounded_relations}")
        return 0
    if args.ambiguous:
        rows = graph.ambiguous_words()
        for row in rows[: args.limit]:
            print(f"{row['surface']:<16} {len(row['concepts'])} concepts: {', '.join(row['concepts'])}")
        print(f"\n{len(rows)} ambiguous surface forms")
        return 0
    node = " ".join(args.node) if args.node else ""
    if not node:
        print("usage: polyglot graph <node> | --stats | --ambiguous", file=sys.stderr)
        return 2
    result = graph.resolve(node)
    print(json.dumps(result, ensure_ascii=False, indent=2)[:4000])
    return 0


def cmd_completeness(args) -> int:
    from .knowledge.completeness import measure_all
    rows = measure_all()
    if args.pack:
        rows = [r for r in rows if r.code == args.pack]
    if args.json:
        print(json.dumps([r.as_dict() for r in rows], ensure_ascii=False, indent=2))
        return 0
    print(f"{'code':<8}{'language':<20}{'claimed':<16}{'measured':<12}{'score':>6}")
    for r in sorted(rows, key=lambda x: -x.score):
        flag = " !" if r.overclaims else ""
        print(f"{r.code:<8}{r.name[:19]:<20}{str(r.claimed_tier):<16}{r.measured_tier:<12}{r.score:6.1f}{flag}")
    bad = [r for r in rows if r.overclaims]
    if bad:
        print(f"\n{len(bad)} pack(s) claim more than they earn")
    return 1 if (bad and args.strict) else 0


def cmd_align(args) -> int:
    from .knowledge.alignment_graph import AlignmentGraph
    graph = AlignmentGraph()
    report = graph.report() if hasattr(graph, "report") else {}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2)[:8000])
        return 0
    for pair, data in (report.get("pairs") or {}).items():
        print(f"{pair:<10} aligned {data.get('aligned', 0):<5} mean {data.get('mean_confidence', 0):.3f}")
    return 0


def cmd_new_pack(args) -> int:
    from .pack import Pack

    target = Pack.scaffold(args.code, args.name, args.native,
                           script=args.script, script_source=args.from_pack)
    print(f"created {target}")
    print("next: fill lexicon/ and grammar/, then run `polyglot validate`")
    return 0


def cmd_packs(args) -> int:
    rows = []
    for path in sorted(PACK_ROOT.iterdir()):
        manifest = path / "pack.json"
        if not manifest.exists():
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        rows.append({"code": data["code"], "name": data["name"], "script": data["script"],
                     "pairs": list(data.get("lexicon", {}).keys())})
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        for row in rows:
            print(f"{row['code']}  {row['name']:<12} {row['script']:<12} {', '.join(row['pairs'])}")
    return 0


def cmd_set(args) -> int:
    translator = Translator(args.pack)
    data = translator.set_map()
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    print(f"pack: {translator.pack.name} ({translator.pack.code}) — the complete bilingual set\n")
    for layer, groups in data.items():
        print(f"{layer.upper()}")
        for name, value in groups.items():
            if isinstance(value, dict):
                count = value.get("entries") or value.get("layers") or value
                file = value.get("file", "")
                if isinstance(count, dict):
                    print(f"  {name:<12} {file}")
                    for k, v in count.items():
                        print(f"      {k:<16} {v}")
                else:
                    print(f"  {name:<12} {count:>5}  {file}")
            else:
                print(f"  {name:<12} {value:>5}")
        print()
    return 0


def cmd_idiom(args) -> int:
    translator = Translator(args.pack)
    rows = translator.idiom(" ".join(args.query) if args.query else None)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    if not rows:
        print("no idiom matched", file=sys.stderr)
        return 1
    for row in rows:
        print(f"{row['hi']}  ({row['roman']})  — {row['kind']}")
        print(f"  शब्दार्थ  {row['literal']}")
        print(f"  अर्थ      {row['meaning']}")
        print(f"  English   {row['english']}")
        print(f"  उदाहरण    {row['example_hi']}")
        print(f"            {row['example_en']}")
        print(f"  अनर्थ     {row['anarth']}")
        print()
    return 0


def cmd_meaning(args) -> int:
    translator = Translator(args.pack)
    data = translator.meaning(" ".join(args.word))
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    if not any(data.values()):
        print("no entry matched", file=sys.stderr)
        return 1
    for row in data.get("polysemy", []):
        print(f"{row['word']}  ({row['roman']}) — one word, several meanings")
        for sense in row["senses"]:
            print(f"  {sense['en']:<22} when {sense['when']}")
        print(f"  उदाहरण  {row['example_hi']}")
        print(f"          {row['example_en']}")
        print(f"  अनर्थ   {row['anarth']}\n")
    for row in data.get("kinship", []):
        print(f"{row['hi']}  ({row['roman']}) → English says '{row['english_collapse']}'")
        print(f"  precise  {row['precise']}")
        print(f"  अनर्थ    {row['anarth']}\n")
    for row in data.get("traps", []):
        print(f"{row['hi']}  ({row['roman']})")
        print(f"  wrong    {row['wrong']}")
        print(f"  right    {row['right']}")
        print(f"  why      {row['why']}\n")
    return 0


def cmd_names(args) -> int:
    translator = Translator(args.pack)
    table = translator.names(" ".join(args.query) if args.query else None)
    if args.json:
        print(json.dumps(table, ensure_ascii=False, indent=2))
        return 0
    for english, hindi in sorted(table.items()):
        print(f"{english:<28} {hindi}")
    print(f"\n{len(table)} names")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="polyglot",
        description="Polyglotarium — an offline, rule-based translation engine with self-contained language packs.",
    )
    parser.add_argument("--version", action="version", version=f"polyglot {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("translate", help="translate text between English and Hindi")
    p.add_argument("text", nargs="*", help="text to translate (quote it)")
    p.add_argument("--file", help="read the text from a file instead")
    p.add_argument("--from", dest="src", choices=["en", "hi"], help="source language (auto-detected)")
    p.add_argument("--to", dest="tgt", choices=["en", "hi"], help="target language")
    p.add_argument("--pack", default="hi", help="language pack code (default: hi)")
    p.add_argument("--gender", default="m", choices=["m", "f"], help="speaker gender for 'I' agreement")
    p.add_argument("--honorific", default="neutral", choices=["intimate", "neutral", "polite"])
    p.add_argument("--roman", action="store_true", help="also print IAST romanisation")
    p.add_argument("--devanagari-digits", action="store_true", help="write digits in Devanagari")
    p.add_argument("--notes", action="store_true", help="explain the rules that fired")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.set_defaults(func=cmd_translate)

    p = sub.add_parser("detect", help="detect the language of a string")
    p.add_argument("text", nargs="+")
    p.add_argument("--pack", default="hi")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_detect)

    p = sub.add_parser("script", help="print the script inventory")
    p.add_argument("--table", default="varnamala",
                   choices=["varnamala", "matras", "conjuncts", "numerals"])
    p.add_argument("--pack", default="hi")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_script)

    p = sub.add_parser("translit", help="transliterate between schemes")
    p.add_argument("text", nargs="+")
    p.add_argument("--to", default="iast", choices=["iast", "itrans", "iso", "deva", "english"])
    p.set_defaults(func=cmd_translit)

    p = sub.add_parser("analyze", help="break Devanagari into aksharas")
    p.add_argument("text", nargs="+")
    p.add_argument("--pack", default="hi")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_analyze)

    p = sub.add_parser("digits", help="convert digits to or from Devanagari")
    p.add_argument("text", nargs="+")
    p.add_argument("--to", default="deva", choices=["deva", "latin"])
    p.set_defaults(func=cmd_digits)

    p = sub.add_parser("stats", help="pack statistics")
    p.add_argument("--pack", default="hi")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_stats)

    p = sub.add_parser("validate", help="check every pack for internal consistency")
    p.add_argument("--pack", help="validate one pack only")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("demo", help="translate a fixed sample set, both directions")
    p.add_argument("--pack", default="hi")
    p.add_argument("--gender", default="m", choices=["m", "f"])
    p.set_defaults(func=cmd_demo)

    p = sub.add_parser("set", help="the complete bilingual set: every layer and its size")
    p.add_argument("--pack", default="hi")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_set)

    p = sub.add_parser("idiom", help="search मुहावरे: literal, meaning, English, अनर्थ")
    p.add_argument("query", nargs="*")
    p.add_argument("--pack", default="hi")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_idiom)

    p = sub.add_parser("meaning", help="अर्थ / अनर्थ: polysemy, kinship, traps")
    p.add_argument("word", nargs="+")
    p.add_argument("--pack", default="hi")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_meaning)

    p = sub.add_parser("names", help="bilingual names: places, people, festivals, months, days")
    p.add_argument("query", nargs="*")
    p.add_argument("--pack", default="hi")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_names)

    p = sub.add_parser("bridge", help="translate words through the shared concept layer")
    p.add_argument("text", nargs="+")
    p.add_argument("--from", dest="src", required=True)
    p.add_argument("--to", dest="tgt", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_bridge)

    p = sub.add_parser("languages", help="the language registry and its status")
    p.add_argument("--status", choices=["complete", "partial_curated", "scaffold", "research_scaffold", "planned"])
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_languages)

    p = sub.add_parser("concepts", help="browse the concept layer")
    p.add_argument("query", nargs="*")
    p.add_argument("--limit", type=int, default=40)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_concepts)

    p = sub.add_parser("graph", help="the knowledge graph: a node, its stats, or its ambiguities")
    p.add_argument("node", nargs="*")
    p.add_argument("--stats", action="store_true")
    p.add_argument("--ambiguous", action="store_true")
    p.add_argument("--limit", type=int, default=40)
    p.set_defaults(func=cmd_graph)

    p = sub.add_parser("completeness", help="measure every language's real completeness")
    p.add_argument("--pack")
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true")
    p.set_defaults(func=cmd_completeness)

    p = sub.add_parser("align", help="cross-language alignment report")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_align)

    p = sub.add_parser("new-pack", help="scaffold a language pack on the Hindi pattern")
    p.add_argument("code", help="ISO 639-1 code, e.g. mr")
    p.add_argument("--name", required=True, help="English name, e.g. Marathi")
    p.add_argument("--native", required=True, help="native name, e.g. मराठी")
    p.add_argument("--script", default="Devanagari")
    p.add_argument("--from-pack", default="hi", help="pack to copy the script inventory from")
    p.set_defaults(func=cmd_new_pack)

    p = sub.add_parser("packs", help="list installed packs")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_packs)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
