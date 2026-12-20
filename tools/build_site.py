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
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "packs", "hi")


def load(rel):
    with open(os.path.join(PACK, rel), encoding="utf-8") as fh:
        return json.load(fh)


def bundle() -> dict:
    return {
        "meta": {"pack": "hi", "name": "Hindi", "script": "Devanagari", "version": "5.0.0"},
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


def load_root(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return json.load(fh)


def read(rel: str) -> str:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def main() -> None:
    data = bundle()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # keep the payload from closing the script tag early
    payload = payload.replace("</", "<\\/")

    registry = json.dumps(load_root("data/language-registry.json"), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    concepts = json.dumps(load_root("data/concept-bridge.seed.json"), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    template = read("site/template.html")
    html = (template
            .replace("/*__DATA__*/", payload)
            .replace("/*__LANGS__*/", registry)
            .replace("/*__CONCEPTS__*/", concepts)
            .replace("/*__ENGINE__*/", read("site/engine.js"))
            .replace("/*__APP__*/", read("site/app.js")))

    # the same bundle feeds the browser comparison harness
    with open(os.path.join(ROOT, "site", "bundle.json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)

    out = os.path.join(ROOT, "index.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(html)

    # Cloudflare Pages output directory: one HTML file plus the textless brand mark.
    dist = os.path.join(ROOT, "dist")
    shutil.copyfile(out, os.path.join(dist, "index.html"))

    rows = (sum(len(data["devanagari"][k]) for k in
                ("vowels", "matras", "consonants", "nukta", "signs", "conjuncts", "numerals", "punctuation"))
            + len(data["enHi"]["entries"]) + len(data["hiEn"]["entries"])
            + len(data["idioms"]["idioms"]) + len(data["names"]["flat"]) + len(data["phrases"]["phrases"]))
    print(f"wrote index.html and dist/ — {os.path.getsize(out) / 1024:.1f} KB; {rows} Hindi reference rows, {len(load_root('data/language-registry.json')['languages'])} registered language packs inlined")


if __name__ == "__main__":
    main()
