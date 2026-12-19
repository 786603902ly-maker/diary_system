"""把 Google Docs 导出的 HTML 转成扁平 block 列表，保留层级与格式。

每个 block: {"t": "h1"|"h2"|"h3"|"h4"|"p"|"li", "lv": 列表层级(0 起), "h": 安全 HTML}
h 里只会出现 <b> <i> <u> <span style="color"> <mark style="background"> <a href> 这些标签，
文本全部转义——所以前端可以直接插入。被 Docs 视为"默认黑色/白底"的颜色不保留。
"""
import re, html, sys, json
from html.parser import HTMLParser
from urllib.parse import urlparse, parse_qs

PLAIN_INK = {'#000000', '#222222', '#333333', '#1f1f1f', '#0e101a', '#202124', '#212121',
             '#262626', '#111111', '#3c4043', '#444444', '#434343', '#000'}

def _fmt(style):
    f = {}
    if re.search(r'font-weight:\s*(700|bold)', style): f['b'] = 1
    if re.search(r'font-style:\s*italic', style): f['i'] = 1
    if 'underline' in style: f['u'] = 1
    c = re.search(r'(?:^|;)\s*color:\s*(#[0-9a-fA-F]{3,6})', style)
    if c and c.group(1).lower() not in PLAIN_INK: f['c'] = c.group(1).lower()
    bg = re.search(r'background-color:\s*(#[0-9a-fA-F]{3,6})', style)
    if bg and bg.group(1).lower() not in ('#ffffff', '#fff', 'transparent'): f['bg'] = bg.group(1).lower()
    return f

def _wrap(text, f, href=None):
    s = html.escape(text, quote=False)
    if f.get('b'): s = '<b>' + s + '</b>'
    if f.get('i'): s = '<i>' + s + '</i>'
    if f.get('u') and not href: s = '<u>' + s + '</u>'
    if f.get('c'): s = '<span style="color:' + f['c'] + '">' + s + '</span>'
    if f.get('bg'): s = '<mark style="background:' + f['bg'] + '">' + s + '</mark>'
    if href: s = '<a href="' + html.escape(href) + '">' + s + '</a>'
    return s

def _clean_href(h):
    if not h: return None
    if 'google.com/url' in h:
        q = parse_qs(urlparse(h).query).get('q')
        if q: h = q[0]
    if not re.match(r'https?://', h): return None
    return h

class _P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []; self.cur = None; self.skip = 0
        self.fstack = []; self.href = None; self.level = 0
    def _open(self, t, lv=0):
        self._close(); self.cur = {'t': t, 'lv': lv, 'h': ''}
    def _close(self):
        if self.cur is not None:
            self.cur['h'] = re.sub(r'(</(b|i|u|span|mark)>)(<\2(?: style="[^"]*")?>)', lambda m: '' if m.group(3) == ('<'+m.group(2)+'>') else m.group(0), self.cur['h'])
            if self.cur['h'].strip() or self.cur['t'].startswith('h'):
                if self.cur['h'].strip(): self.blocks.append(self.cur)
        self.cur = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('style', 'script', 'head', 'title'): self.skip += 1; return
        if tag == 'ul' or tag == 'ol':
            m = re.search(r'lst-kix_\w+-(\d+)', a.get('class', ''))
            self.level = int(m.group(1)) if m else 0
        elif tag == 'li': self._open('li', self.level)
        elif tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'): self._open('h' + str(min(int(tag[1]), 4)))
        elif tag == 'p': self._open('p')
        elif tag == 'br':
            if self.cur: self.cur['h'] += '<br>'
        elif tag == 'span': self.fstack.append(_fmt(a.get('style', '')))
        elif tag == 'a': self.href = _clean_href(a.get('href'))
    def handle_endtag(self, tag):
        if tag in ('style', 'script', 'head', 'title'): self.skip -= 1; return
        if tag in ('li', 'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'): self._close()
        elif tag == 'span' and self.fstack: self.fstack.pop()
        elif tag == 'a': self.href = None
    def handle_data(self, d):
        if self.skip or self.cur is None or not d: return
        f = self.fstack[-1] if self.fstack else {}
        self.cur['h'] += _wrap(d, f, self.href)

def convert(path):
    p = _P(); p.feed(open(path, encoding='utf8').read()); p._close()
    return p.blocks

if __name__ == '__main__':
    print(json.dumps(convert(sys.argv[1])[:40], ensure_ascii=False, indent=0))
