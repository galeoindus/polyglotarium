#!/usr/bin/env python3
"""Static smoke QA for generated HTML, local links, assets and responsive hooks."""
from __future__ import annotations
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import sys
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
class Page(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]; self.ids=set(); self.viewport=False; self.lang=False; self.title=False; self._title=False; self.errors=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='meta' and a.get('name','').lower()=='viewport': self.viewport=True
        if tag=='html' and a.get('lang'): self.lang=True
        if tag=='title': self._title=True
        if a.get('id'): self.ids.add(a['id'])
        for key in ('href','src'):
            if a.get(key): self.links.append((key,a[key]))
    def handle_endtag(self,tag):
        if tag=='title': self._title=False; self.title=True
html_files=sorted(DIST.rglob('*.html'))
errors=[]; pages={}
for file in html_files:
    parser=Page()
    try: parser.feed(file.read_text(encoding='utf-8'))
    except Exception as exc: errors.append(f'{file.relative_to(DIST)}: invalid HTML input: {exc}'); continue
    pages[file]=parser
    if not parser.viewport: errors.append(f'{file.relative_to(DIST)}: missing viewport meta')
    if not parser.lang: errors.append(f'{file.relative_to(DIST)}: missing html lang')
    if not parser.title: errors.append(f'{file.relative_to(DIST)}: missing title')
for file, parser in pages.items():
    for kind, raw in parser.links:
        url=urlsplit(raw)
        if url.scheme or url.netloc or raw.startswith(('data:','mailto:','tel:','javascript:')): continue
        target=unquote(url.path)
        if target.startswith('/'):
            dest=DIST/target.lstrip('/')
        elif target:
            dest=(file.parent/target).resolve()
        else: dest=file
        if dest.is_dir(): dest=dest/'index.html'
        if target and not dest.is_file(): errors.append(f'{file.relative_to(DIST)}: broken {kind} {raw}')
        if url.fragment and dest.is_file() and dest.suffix=='.html':
            target_parser=pages.get(dest)
            if target_parser is None:
                target_parser=Page()
                try: target_parser.feed(dest.read_text(encoding='utf-8'))
                except OSError: continue
            if url.fragment not in target_parser.ids: errors.append(f'{file.relative_to(DIST)}: missing anchor {raw}')
print(f'HTML pages inspected: {len(html_files)}')
print('Checks: title, language, viewport, local href/src targets and fragment anchors')
if errors:
    for error in errors[:100]: print('FAIL:',error)
    if len(errors)>100: print(f'... and {len(errors)-100} more')
    sys.exit(1)
print('PASS: generated-site static smoke QA')
