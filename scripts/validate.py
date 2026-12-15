#!/usr/bin/env python3
"""Validate generated content and resources; optionally stage only deployable files."""
import argparse
import json
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse
import generate

ROOT = generate.ROOT
class References(HTMLParser):
    def __init__(self): super().__init__(); self.refs = []; self.ids = set()
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'): self.ids.add(attrs['id'])
        for key in ('src', 'href', 'poster'):
            if attrs.get(key): self.refs.append((tag, key, attrs[key]))

def validate():
    generate.generate(check=True)
    manifest = json.loads((ROOT / 'data/lessons.json').read_text())
    errors = []; checked = 0
    public_videos = json.loads((ROOT / 'data/videos.json').read_text())['videos']
    connected = [lesson for lesson in manifest['lessons'] if lesson.get('video')]
    if len(connected) != len(public_videos): errors.append('Public video mapping is incomplete')
    for path in [ROOT / 'index.html', ROOT / '404.html', *[ROOT / x['path'] for x in manifest['lessons']]]:
        parser = References(); parser.feed(path.read_text(encoding='utf-8-sig'))
        lesson = next((item for item in connected if ROOT / item['path'] == path), None)
        if lesson:
            markup = path.read_text()
            expected = 'https://www.youtube-nocookie.com/embed/' + lesson['video']['id']
            if markup.count('id="cp-lesson-video"') != 1 or markup.count(expected) != 1:
                errors.append('Missing or duplicate matching video player: ' + lesson['path'])
            if 'https://www.youtube.com/watch?v=' + lesson['video']['id'] not in markup:
                errors.append('Missing YouTube fallback: ' + lesson['path'])
        for tag, key, ref in parser.refs:
            parsed = urlparse(ref)
            if parsed.scheme or parsed.netloc or not parsed.path: continue
            url_path = unquote(parsed.path)
            if url_path.startswith(urlparse(generate.BASE).path):
                target = ROOT / url_path.removeprefix(urlparse(generate.BASE).path)
            elif url_path.startswith('/'):
                errors.append(f'Domain-root path in {path.relative_to(ROOT)}: {url_path}'); continue
            else: target = path.parent / url_path
            target = target.resolve()
            if not target.is_relative_to(ROOT): errors.append(f'Path escapes project: {path.relative_to(ROOT)}')
            if not target.exists(): errors.append(f'Missing local resource: {path.relative_to(ROOT)} → {url_path}')
            checked += 1
    # Ignore original historical addresses, but prevent tokens or keys in any publishable text.
    secret_patterns = [r'gh[pousr]_[A-Za-z0-9]{30,}', r'github_pat_[A-Za-z0-9_]{40,}', r'AKIA[0-9A-Z]{16}', r'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----']
    for path in ROOT.rglob('*'):
        rel = path.relative_to(ROOT)
        if not path.is_file() or any(part.startswith('.') for part in rel.parts) or rel.parts[0] in ('_site', 'node_modules'): continue
        if path.suffix in ('.html', '.js', '.json', '.md', '.py', '.css', '.txt', '.yml'):
            text = path.read_text(errors='replace')
            if any(re.search(pattern, text) for pattern in secret_patterns): errors.append(f'Possible secret in {rel}')
    homepage = (ROOT / 'index.html').read_text()
    for value in ('mailto:wahab@writeme.com', 'mailto:a.ahmed.aa.ashraf@gmail.com', generate.SITE['repositoryUrl'], generate.SITE['shortName'], 'rel="canonical"', 'og:image', 'name="viewport"'):
        if value not in homepage: errors.append('Missing homepage metadata/contact: ' + value)
    if not (ROOT / 'assets/social-card.png').exists(): errors.append('Social sharing PNG has not been generated')
    if errors: raise ValueError('\n'.join(errors))
    print(f'PASS: {len(manifest["lessons"])} lesson paths, {checked} local resource/link references, homepage metadata and public contacts, secret patterns')
    return manifest

def stage(destination, manifest):
    destination = Path(destination).resolve()
    if destination != ROOT / '_site': raise ValueError('Staging destination must be the project _site directory')
    if destination.exists(): shutil.rmtree(destination)
    destination.mkdir()
    for file in ['index.html', '404.html', '.nojekyll', 'robots.txt', 'sitemap.xml', 'data/lessons.json', *[lesson['path'] for lesson in manifest['lessons']]]:
        target = destination / file; target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(ROOT / file, target)
    shutil.copytree(ROOT / 'assets', destination / 'assets')
    print('Staged public site in _site; excluded source tooling, reports, archive, AI settings, and Git metadata')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--stage')
    args = parser.parse_args()
    try:
        result = validate()
        if args.stage: stage(args.stage, result)
    except (ValueError, OSError) as error: sys.exit(str(error))
