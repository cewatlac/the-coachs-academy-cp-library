"""Apply only approved presentation changes; never serialize or rewrite lesson content."""
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / 'data/site.json').read_text())
NAME = SITE['shortName']
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
LOGOS = {'logoBox', 'logo-box', 'footer-logo', 'sf-logo', 'brand-icon'}
RIGHTS = re.compile(r'©|&copy;|copyright|all rights reserved|intellectual property|property of|redistribution|prepared by|by the coach', re.I)

class PresentationParser(HTMLParser):
    def __init__(self, source, path):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.prefix = '../' * (len(Path(path).parts) - 1)
        self.lines = [0]
        for match in re.finditer('\n', source): self.lines.append(match.end())
        self.stack = []
        self.nodes = []
        self.edits = []
    def position(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column
    def handle_starttag(self, tag, attributes):
        start = self.position()
        node = {'tag': tag, 'attrs': dict(attributes), 'start': start, 'inner': start + len(self.get_starttag_text()), 'parent': self.stack[-1] if self.stack else None}
        self.nodes.append(node)
        if tag not in VOID: self.stack.append(node)
    def handle_startendtag(self, tag, attributes):
        self.handle_starttag(tag, attributes)
        if tag not in VOID: self.stack.pop()
    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]['tag'] == tag:
                self.stack[index]['end'] = self.position()
                self.stack = self.stack[:index]
                break
    def handle_data(self, data):
        if not self.stack: return
        if any(n['tag'] in ('script', 'style') for n in self.stack): return
        if self.stack[-1]['tag'] == 'title' and any(n['tag'] == 'head' for n in self.stack):
            clean = re.sub(r'^(?:Coach Academy|Senior Training)\s*[—–·:-]\s*', '', data)
            if not clean.startswith(NAME):
                self.edits.append((self.position(), self.position() + len(data), NAME + ' — ' + clean))
            return
        classes = set(self.stack[-1]['attrs'].get('class', '').split())
        plain = data.strip()
        is_brand = plain == 'Coach Academy' or plain.startswith(('Coach Academy ·', 'Coach Academy —')) or bool(classes & {'footer-brand', 'cb-brand'})
        is_contact = plain.startswith(('📬 Contact Coach Academy', 'Contact Coach Academy', 'Get in Touch — Coach Academy', 'Coach Academy: competitive programming'))
        is_header = plain == 'Senior Training' and 't1' in classes
        if not (is_brand or is_contact or is_header) or RIGHTS.search(data): return
        # An isolated organisation name in an original author/copyright block stays attribution.
        parent = self.stack[-1]
        if parent['attrs'].get('class') in ('sf-text', 'sft'):
            return
        changed = data.replace('Coach Academy', NAME)
        if is_header: changed = data.replace('Senior Training', NAME)
        if changed != data: self.edits.append((self.position(), self.position() + len(data), changed))
    def finish(self):
        logo_ranges = []
        image = '<img src="' + self.prefix + SITE['brandMark'] + '" alt="' + html.escape(NAME, quote=True) + '" style="width:100%;height:100%;object-fit:contain;border-radius:inherit;display:block">'
        for node in self.nodes:
            if set(node['attrs'].get('class', '').split()) & LOGOS and 'end' in node:
                logo_ranges.append((node['inner'], node['end']))
                self.edits.append((node['inner'], node['end'], image))
        # All source <img> elements are identity marks, not teaching illustrations.
        for node in self.nodes:
            if node['tag'] == 'img' and node['attrs'].get('alt') in ('Coach Academy', 'Coach Academy Logo', 'CA'):
                if not any(a <= node['start'] < b for a, b in logo_ranges):
                    self.edits.append((node['start'], node['inner'], image))
        edits = [edit for edit in self.edits if not any(a < edit[0] < b for a, b in logo_ranges)]
        edits.sort(reverse=True)
        result = self.source
        previous = len(result) + 1
        for start, end, replacement in edits:
            if end > previous: raise ValueError('Overlapping presentation edits')
            result = result[:start] + replacement + result[end:]
            previous = start
        return result.encode('utf-8')

def apply(data, path):
    parser = PresentationParser(data.decode('utf-8'), path)
    parser.feed(parser.source)
    return parser.finish()
