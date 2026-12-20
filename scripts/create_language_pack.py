#!/usr/bin/env python3
"""Create a schema-complete but explicitly uncurated language-pack scaffold."""
from __future__ import annotations
import argparse, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'packs' / '_template'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--code', required=True, help='ISO 639-1/3 style language code, e.g. fr')
    parser.add_argument('--name', required=True, help='English display name')
    parser.add_argument('--native-name', required=True, help='Endonym in the language')
    parser.add_argument('--iso-639-3')
    parser.add_argument('--script', default='Latn', help='ISO 15924 script code, e.g. Latn or Deva')
    parser.add_argument('--direction', choices=['ltr','rtl'], default='ltr')
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()

    code = args.code.lower()
    if not re.fullmatch(r'[a-z]{2,3}', code):
        parser.error('--code must be a two- or three-letter language code')
    destination = ROOT / 'packs' / code
    if destination.exists() and not args.force:
        parser.error(f'{destination.relative_to(ROOT)} already exists (use --force to replace)')
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(TEMPLATE, destination)

    manifest = read(destination / 'pack.json')
    manifest.update({
        'code': code, 'name': args.name, 'native_name': args.native_name,
        'iso_639_1': code if len(code) == 2 else None,
        'iso_639_3': args.iso_639_3,
        'bcp47': code,
        'external_links': {
            'wikipedia': f'https://{code}.wikipedia.org/',
            'wiktionary': f'https://{code}.wiktionary.org/',
            'wikidata': 'https://www.wikidata.org/',
            'cldr': 'https://www.unicode.org/cldr/'
        }
    })
    write(destination / 'pack.json', manifest)

    profile = read(destination / 'language-profile.json')
    profile['identity'] = {
        'language_code': code, 'name': args.name, 'native_name': args.native_name,
        'iso_639_1': code if len(code) == 2 else None, 'iso_639_3': args.iso_639_3,
        'script_code': args.script,
        'variety': 'Declare standard, regional and domain-specific varieties before curation.'
    }
    profile['orthography'] = {
        'scripts': [{'id': args.script, 'name': args.script, 'type': 'to_be_curated'}],
        'direction': args.direction,
        'normalization': {'unicode': 'NFC', 'notes': ['Add language-specific normalization rules; preserve meaningful distinctions.']}
    }
    profile['provenance']['licensing_notes'].append('No lexical or grammatical data has been populated by the scaffold generator.')
    write(destination / 'language-profile.json', profile)
    print(f'Created scaffold: packs/{code}/')
    print('Status remains scaffold; validate and review all data before enabling as a curated pack.')

if __name__ == '__main__':
    main()
