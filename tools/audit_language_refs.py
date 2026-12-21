#!/usr/bin/env python3
"""Structural audit for all 60 language references; does not claim fact-checking."""
from __future__ import annotations
import json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/'skills/coding-master'
LANG=SKILL/'references/languages'
manifest=json.loads((SKILL/'manifest.json').read_text(encoding='utf-8'))
required={'Snapshot','Project structure','Toolchain','Idioms that matter','Top defects','Debugging','Review checklist','Primary sources and version checks'}
errors=[]
for slug in manifest.get('languages',[]):
 p=LANG/f'{slug}.md'
 if not p.is_file(): errors.append(f'{slug}: missing file'); continue
 body=p.read_text(encoding='utf-8')
 heads=set(re.findall(r'^##\s+(.+?)\s*$',body,re.M))
 missing=required-heads
 if missing: errors.append(f'{slug}: missing sections: {", ".join(sorted(missing))}')
 links=re.findall(r'^- \[[^]]+\]\((https?://[^)]+)\)\s*$',body,re.M)
 if not links: errors.append(f'{slug}: no primary source URL')
 for url in links:
  if any(c.isspace() for c in url): errors.append(f'{slug}: malformed URL {url}')
print(f'Language references: {len(manifest.get("languages",[]))}')
print('Checks: required sections, primary-source links, manifest coverage')
if errors:
 for e in errors: print('FAIL:',e)
 sys.exit(1)
print('PASS: all language pages satisfy structural checks')
print('NOTE: external links, version-sensitive claims and code examples still require versioned human verification.')
