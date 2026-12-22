#!/usr/bin/env python3
"""Structural audit for all 60 language references; does not claim fact-checking."""
from __future__ import annotations
import json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/'skills/coding-master'
LANG=SKILL/'references/languages'
manifest=json.loads((SKILL/'manifest.json').read_text(encoding='utf-8'))
required={'Poster','Snapshot','Project structure','Toolchain','Idioms that matter','Top defects','Debugging','Error decoder','Review checklist','Primary sources and version checks'}
coverage={
 'language tour': {'Language tour','A complete kernel and its host code','The Dart language','The stack, precisely','Generics and type erasure in practice','Runtimes: Node, Deno, Bun, browsers','How a query executes','Tcl: the language','Verilog and SystemVerilog'},
 'testing and CI': {'Testing and CI','Verification and CI','Testing with ttester','Testing in depth','Testbenches'},
 'performance': {'Performance','Gas and performance'},
 'security': {'Security','Execution policy and security'},
}
# The order is part of the contract: a reader who learns the page shape on one
# reference must find the same shape on the next. Checked as a subsequence so
# optional sections between them are allowed.
ORDER=['Poster','Snapshot','Project structure','Toolchain','Idioms that matter','Top defects','Debugging','Error decoder','Review checklist','Primary sources and version checks']
errors=[]
for slug in manifest.get('languages',[]):
 p=LANG/f'{slug}.md'
 if not p.is_file(): errors.append(f'{slug}: missing file'); continue
 body=p.read_text(encoding='utf-8')
 heads=set(re.findall(r'^##\s+(.+?)\s*$',body,re.M))
 sequence=[h.strip() for h in re.findall(r'^##\s+(.+?)\s*$',body,re.M)]
 present=[h for h in sequence if h in ORDER]
 if present != ORDER:
  errors.append(f'{slug}: sections out of order: {", ".join(present)}')
 missing=required-heads
 if missing: errors.append(f'{slug}: missing sections: {", ".join(sorted(missing))}')
 for topic, aliases in coverage.items():
  if not (heads & aliases): errors.append(f'{slug}: missing {topic} coverage (accepted headings: {", ".join(sorted(aliases))})')
 links=re.findall(r'^- \[[^]]+\]\((https?://[^)]+)\)\s*$',body,re.M)
 if not links: errors.append(f'{slug}: no primary source URL')
 for url in links:
  if any(c.isspace() for c in url): errors.append(f'{slug}: malformed URL {url}')
print(f'Language references: {len(manifest.get("languages",[]))}')
print('Checks: core sections in the documented order, language-tour/testing/performance/security coverage, primary-source links, manifest coverage')
if errors:
 for e in errors: print('FAIL:',e)
 sys.exit(1)
print('PASS: all language pages satisfy structural checks')
print('NOTE: external links, version-sensitive claims and code examples still require versioned human verification.')
