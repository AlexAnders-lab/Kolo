#!/usr/bin/env python3
"""Rebuild mobile.html: one self-contained file with the styles, translations and app inlined.

Run from the repository root after changing index.html, style.css, languages.js, topics.js, anims.js, guide.js, app.js or plan.md:
    python3 tools/build_mobile.py
"""
import re
import urllib.parse
from pathlib import Path

root = Path(__file__).resolve().parent.parent
index = (root / 'index.html').read_text(encoding='utf-8')
css = (root / 'style.css').read_text(encoding='utf-8')
langs = (root / 'languages.js').read_text(encoding='utf-8')
app = (root / 'app.js').read_text(encoding='utf-8')
guide = (root / 'guide.js').read_text(encoding='utf-8')
topics = (root / 'topics.js').read_text(encoding='utf-8')
anims = (root / 'anims.js').read_text(encoding='utf-8')
plan = (root / 'plan.md').read_text(encoding='utf-8')

for name, text in (('style.css', css), ('languages.js', langs), ('topics.js', topics), ('anims.js', anims), ('guide.js', guide), ('app.js', app)):
    if re.search(r'</(script|style)', text, re.I):
        raise SystemExit(f'{name} contains a closing script/style tag and cannot be inlined')

plan_url = 'data:text/plain;charset=utf-8,' + urllib.parse.quote(plan, safe='')
assert app.count('href="plan.md"') == 1, 'expected one plan.md link in app.js'
app = app.replace('href="plan.md"', f'href="{plan_url}"')

html = index
html = re.sub(r'<link rel="manifest"[^>]*>', '', html)
html = re.sub(r'<link rel="stylesheet" href="style\.css[^"]*">', lambda m: '<style>' + css + '</style>', html)
html = re.sub(r'<script src="languages\.js[^"]*"></script>', lambda m: '<script>' + langs + '</script>', html)
html = re.sub(r'<script src="topics\.js[^"]*"></script>', lambda m: '<script>' + topics + '</script>', html)
html = re.sub(r'<script src="anims\.js[^"]*"></script>', lambda m: '<script>' + anims + '</script>', html)
html = re.sub(r'<script src="guide\.js[^"]*"></script>', lambda m: '<script>' + guide + '</script>', html)
html = re.sub(r'<script src="app\.js[^"]*"></script>', lambda m: '<script id="portable-app">' + app + '</script>', html)
assert 'style.css' not in html and 'src="languages.js' not in html and 'src="app.js' not in html and 'src="guide.js' not in html and 'src="topics.js' not in html and 'src="anims.js' not in html
(root / 'mobile.html').write_text(html, encoding='utf-8')
print('mobile.html', len(html.encode('utf-8')), 'bytes')
