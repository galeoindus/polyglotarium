"""Build index.html — a self-contained site from the pack, the engine and the UI.

    python3 tools/build_site.py

Reads   packs/hi/**            (the pack)
        site/engine.js         (browser port of the transfer layer)
        site/app.js            (the interface)
        site/template.html     (the shell)
Writes  index.html             (one file, no network calls)

Cloudflare Pages, GitHub Pages and `python3 -m http.server` all serve it with no
build step and no configuration.
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "packs", "hi")


def load(rel):
    with open(os.path.join(PACK, rel), encoding="utf-8") as fh:
        return json.load(fh)


def load_data(rel):
    with open(os.path.join(ROOT, "data", rel), encoding="utf-8") as fh:
        return json.load(fh)


def bundle() -> dict:
    return {
        "concepts": load_data("concepts.json"),
        "languages": load_data("languages.json"),
        "enConcepts": json.load(open(os.path.join(ROOT, "packs", "en", "lexicon", "en-concepts.json"), encoding="utf-8")),
        "hiConcepts": json.load(open(os.path.join(PACK, "lexicon", "hi-concepts.json"), encoding="utf-8")),
        "meta": {"pack": "hi", "name": "Hindi", "script": "Devanagari", "version": "3.1.0"},
        "devanagari": load("script/devanagari.json"),
        "enHi": load("lexicon/en-hi.json"),
        "hiEn": load("lexicon/hi-en.json"),
        "idioms": load("lexicon/idioms.json"),
        "meanings": load("lexicon/meanings.json"),
        "names": load("lexicon/proper-nouns.json"),
        "phrases": load("lexicon/phrases.json"),
        "pronouns": load("grammar/pronouns.json")["pronouns"],
        "rules": load("grammar/rules.json"),
    }


def read(rel: str) -> str:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def main() -> None:
    data = bundle()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # keep the payload from closing the script tag early
    payload = payload.replace("</", "<\\/")

    template = read("site/template.html")
    html = (template
            .replace("/*__DATA__*/", payload)
            .replace("/*__ENGINE__*/", read("site/engine.js"))
            .replace("/*__APP__*/", read("site/app.js")))

    # the same bundle feeds the browser comparison harness
    with open(os.path.join(ROOT, "site", "bundle.json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)

    out = os.path.join(ROOT, "index.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(html)

    rows = (sum(len(data["devanagari"][k]) for k in
                ("vowels", "matras", "consonants", "nukta", "signs", "conjuncts", "numerals", "punctuation"))
            + len(data["enHi"]["entries"]) + len(data["hiEn"]["entries"])
            + len(data["idioms"]["idioms"]) + len(data["names"]["flat"]) + len(data["phrases"]["phrases"])
            + len(data["concepts"]["concepts"]) + len(data["languages"]["languages"]))
    print(f"wrote index.html — {os.path.getsize(out) / 1024:.1f} KB, {rows} rows of pack data inlined")


if __name__ == "__main__":
    main()
