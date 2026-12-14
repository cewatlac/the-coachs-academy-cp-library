#!/usr/bin/env python3
"""Discover lessons, preserve their bytes, and generate the static library. No dependencies."""
import argparse
import hashlib
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / 'data/site.json').read_text())
BASE = SITE['baseUrl']
CATEGORIES = [
    ('Graphs', 'graphs', 'Connect the dots.', 'Traversals, shortest paths, spanning trees, and the structure behind networks.', 'graph'),
    ('Paradigms', 'paradigms', 'Find your approach.', 'Greedy choices, dynamic programming, divide and conquer, and search.', 'branch'),
    ('Data Structures', 'data-structures', 'Organize for efficiency.', 'From the C++ STL to segment trees, treaps, and advanced range queries.', 'layers'),
    ('Geometry', 'geometry', 'Think in coordinates.', 'Points, lines, intersections, polygons, and computational geometry.', 'triangle'),
    ('Flow', 'flow', 'Model the network.', 'Maximum flow, cuts, matching, assignment, and minimum-cost flow.', 'flow'),
    ('Number Theory', 'number-theory', 'Explore the integers.', 'Modular arithmetic, primes, factorization, and number-theoretic algorithms.', 'hash'),
    ('Combinatorics', 'combinatorics', 'Make every choice count.', 'Counting principles, combinations, and advanced combinatorial techniques.', 'grid'),
    ('Math Miscellaneous', 'math-miscellaneous', 'Expand your toolkit.', 'Linear algebra, transforms, polynomials, probability, and numerical methods.', 'function'),
]
NAV_RE = re.compile(rb'\n<!-- (?:coach|cp)-library-nav -->\n<script src="[^"]*assets/lesson-nav.js" defer></script>\n<!-- /(?:coach|cp)-library-nav -->\n')

class LessonParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.head = False
        self.capture = None
        self.parts = []
        self.title = ''
        self.h1 = ''
        self.headings = []
    def handle_starttag(self, tag, attrs):
        if tag == 'head': self.head = True
        if self.capture is None and ((tag == 'title' and self.head and not self.title) or tag in ('h1', 'h2', 'h3')):
            self.capture = tag
            self.parts = []
    def handle_endtag(self, tag):
        if tag == self.capture:
            value = re.sub(r'\s+', ' ', ''.join(self.parts)).strip()
            if tag == 'title': self.title = value
            elif tag == 'h1' and not self.h1: self.h1 = value
            elif tag in ('h2', 'h3') and value: self.headings.append(value)
            self.capture = None
        if tag == 'head': self.head = False
    def handle_data(self, data):
        if self.capture: self.parts.append(data)

def sha(data): return hashlib.sha256(data).hexdigest()
def original(data): return NAV_RE.sub(b'', data)
def natural(value): return [int(x) if x.isdigit() else x.casefold() for x in re.split(r'(\d+)', value)]
def esc(value): return html.escape(str(value), quote=True)
def icon(name): return f'<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#{name}"></use></svg>'

def discover():
    lessons = []
    seen_hashes = {}
    seen_paths = set()
    for name, slug, tagline, description, symbol in CATEGORIES:
        folder = ROOT / name
        for file in sorted(folder.rglob('*.html'), key=lambda p: natural(p.as_posix())):
            if any(p.startswith('.') for p in file.relative_to(ROOT).parts): continue
            path = file.relative_to(ROOT).as_posix()
            if path.casefold() in seen_paths: raise ValueError(f'Duplicate path: {path}')
            seen_paths.add(path.casefold())
            data = original(file.read_bytes())
            digest = sha(data)
            if digest in seen_hashes: raise ValueError(f'Duplicate lesson: {path} and {seen_hashes[digest]}')
            seen_hashes[digest] = path
            parser = LessonParser(); parser.feed(data.decode('utf-8-sig'))
            title = parser.h1 or re.sub(r'^(?:The Coach’s ACademy|Coach Academy|Senior Training)\s*[—–·:-]\s*', '', parser.title)
            if not title: raise ValueError(f'Missing title: {path}')
            match = re.match(r'(\d+)', file.name)
            if not match: raise ValueError(f'Lesson filename must start with a sequence number: {path}')
            lessons.append({'id': file.stem, 'number': int(match[1]), 'title': title, 'category': name, 'categoryId': slug,
                            'path': path, 'url': quote(path, safe='/'), 'keywords': list(dict.fromkeys(parser.headings))})
    lessons.sort(key=lambda lesson: (lesson['number'], natural(lesson['path'])))
    numbers = [x['number'] for x in lessons]
    if len(numbers) != len(set(numbers)): raise ValueError('Duplicate lesson sequence numbers')
    if not lessons: raise ValueError('No lessons discovered')
    known = {x['path'] for x in lessons}
    for file in ROOT.rglob('*.html'):
        rel = file.relative_to(ROOT)
        if rel.name in ('index.html', '404.html') or rel.parts[0] in ('scripts', 'docs', 'assets', '.git', '_site'): continue
        if not any(p.startswith('.') for p in rel.parts) and rel.as_posix() not in known:
            raise ValueError(f'Unclassified HTML file: {rel}; add its category or an explicit utility exclusion')
    return lessons

def verify_originals(lessons):
    baseline = json.loads((ROOT / 'data/original-lessons.json').read_text())
    known = {x['path'] for x in lessons}
    fixes_path = ROOT / 'data/verified-fixes.json'
    fixes = {x['path']: x for x in json.loads(fixes_path.read_text())['fixes']} if fixes_path.exists() else {}
    repaired = 0
    branding_path = ROOT / 'data/lesson-branding.json'
    brand_data = json.loads(branding_path.read_text()) if branding_path.exists() else {}
    if brand_data and brand_data.get('brand') != SITE['shortName']:
        raise ValueError('Reviewed lesson identity does not match data/site.json')
    branded = {x['path']: x for x in brand_data.get('lessons', [])}
    for entry in baseline['lessons']:
        path = entry['path']
        if path not in known: raise ValueError(f'Original lesson missing: {path}')
        digest = sha(original((ROOT / path).read_bytes()))
        approved = branded.get(path, {})
        if brand_data:
            if approved.get('originalSha256') != entry['sha256'] or approved.get('brandedSha256') != digest:
                raise ValueError(f'Reviewed lesson presentation or content changed: {path}')
            continue
        if digest != entry['sha256']:
            fix = fixes.get(path, {})
            if fix.get('originalSha256') != entry['sha256'] or fix.get('repairedSha256') != digest:
                raise ValueError(f'Original lesson content changed: {path}')
            if sha((ROOT / fix['asset']).read_bytes()) != fix['assetSha256']:
                raise ValueError(f'Verified repair asset changed: {path}')
            repaired += 1
    return len(baseline['lessons']), repaired

def nav_bytes(path):
    prefix = '../' * (len(Path(path).parts) - 1)
    return f'\n<!-- cp-library-nav -->\n<script src="{prefix}assets/lesson-nav.js" defer></script>\n<!-- /cp-library-nav -->\n'.encode()

def generate(check=False):
    lessons = discover()
    preserved, repaired = verify_originals(lessons)
    categories = []
    cards = []; groups = []; options = []
    for name, slug, tagline, description, symbol in CATEGORIES:
        items = [x for x in lessons if x['categoryId'] == slug]
        categories.append({'id': slug, 'name': name, 'description': description, 'count': len(items)})
        options.append(f'<option value="{slug}">{esc(name)} ({len(items)})</option>')
        cards.append(f'''<a class="category-card" href="#category-{slug}" data-category-link="{slug}">
          <div class="card-top"><span class="category-symbol">{icon(symbol)}</span><span class="lesson-count">{len(items):02d} lessons</span></div>
          <h3>{esc(name)}</h3><p>{esc(description)}</p><span class="card-link">Explore lessons {icon('arrow-up-right')}</span></a>''')
        rows = []
        for lesson in items:
            search = ' '.join([lesson['title'], lesson['category'], *lesson['keywords']])
            rows.append(f'''<li data-search="{esc(search)}"><a class="lesson-row" href="{lesson['url']}"><span class="lesson-number">{lesson['number']:02d}</span><span class="lesson-title">{esc(lesson['title'])}</span>{icon('arrow-right')}</a></li>''')
        groups.append(f'''<details class="lesson-group" id="category-{slug}" data-category="{slug}" open><summary><span class="group-name">{icon(symbol)}<span>{esc(name)}</span></span><span class="group-end"><span class="group-count">{len(items)} lessons</span>{icon('chevron-down')}</span></summary><ol>{''.join(rows)}</ol></details>''')
    manifest = {'site': SITE['name'], 'shortName': SITE['shortName'], 'baseUrl': BASE, 'totalLessons': len(lessons), 'categories': categories, 'lessons': lessons}
    template = (ROOT / 'scripts/templates/index.html').read_text()
    replacements = {'{{SITE_NAME}}': esc(SITE['name']), '{{SHORT_NAME}}': esc(SITE['shortName']), '{{BASE_URL}}': BASE, '{{REPOSITORY_URL}}': SITE['repositoryUrl'], '{{BRAND_MARK}}': SITE['brandMark'], '{{TOTAL}}': str(len(lessons)), '{{CATEGORIES}}': str(len(categories)), '{{CATEGORY_CARDS}}': '\n'.join(cards),
                    '{{CATEGORY_OPTIONS}}': '\n'.join(options), '{{LESSON_GROUPS}}': '\n'.join(groups), '{{FIRST_LESSON}}': lessons[0]['url']}
    for key, value in replacements.items(): template = template.replace(key, value)
    if '{{' in template: raise ValueError('Unresolved template token')
    sitemap_urls = ['', *[x['url'] for x in lessons]]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{esc(BASE + url)}</loc></url>\n' for url in sitemap_urls) + '</urlset>\n'
    outputs = {ROOT / 'index.html': template.encode(), ROOT / 'data/lessons.json': (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), ROOT / 'sitemap.xml': sitemap.encode()}
    readme = (ROOT / 'README.md').read_text()
    table = '| Category | Lessons |\n|---|---:|\n' + ''.join(f'| {c["name"]} | {c["count"]} |\n' for c in categories) + f'| **Total** | **{len(lessons)}** |\n'
    readme = re.sub(r'(?s)(<!-- counts:start -->\n).*?(<!-- counts:end -->)', lambda m: m[1] + table + m[2], readme)
    outputs[ROOT / 'README.md'] = readme.encode()
    for lesson in lessons:
        path = ROOT / lesson['path']; data = original(path.read_bytes())
        endings = list(re.finditer(rb'</body\s*>', data, re.I))
        if not endings: raise ValueError(f'Missing closing body: {path}')
        pos = endings[-1].start()
        outputs[path] = data[:pos] + nav_bytes(lesson['path']) + data[pos:]
    stale = []
    for path, data in outputs.items():
        if not path.exists() or path.read_bytes() != data:
            if check: stale.append(path.relative_to(ROOT).as_posix())
            else: path.write_bytes(data)
    if stale: raise ValueError('Generated files need updating. Run python3 scripts/generate.py: ' + ', '.join(stale))
    print(f'{len(lessons)} lessons · {len(categories)} categories · {preserved} original lesson files retained with reviewed identity updates')
    for category in categories: print(f'  {category["name"]}: {category["count"]}')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--check', action='store_true')
    try: generate(parser.parse_args().check)
    except (ValueError, OSError) as error: raise SystemExit(str(error))
