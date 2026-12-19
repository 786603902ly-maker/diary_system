"""把「00日记思维库2026」Google Doc（导出 HTML）并入 data/mind-os.json。

用法：python3 src/importers/import_siweiku.py <导出的.html>
每条 principle 写入 doc = {titleHtml, sections:[{label, html, items:[{lv, h, date}]}]}，
保留原文的加粗/颜色/高亮。已有的 core/action/cases/quotes 不删；页面渲染时以 doc 为主、
网页新增内容为补充（见 src/template.html 的 pcardDetailHTML）。
"""
import re, sys, json, os
sys.path.insert(0, os.path.dirname(__file__))
from gdoc_html import convert

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
ALIAS = {'DEO-D-37': 'DEO-D-45'}
LABEL_RE = re.compile(r'^\s*<b>([^<]{1,24})</b>\s*[：:]\s*(.*)$', re.S)
DATE_RE = re.compile(r'(?:Case Update:\s*|\(|（|Ref:\s*)(\d{4}(?:[/\-.]\d{1,2}){0,2}|\d{4}/Merged)')

def strip(h): return re.sub(r'<[^>]+>', '', h)

def item_date(h):
    m = DATE_RE.search(strip(h))
    return m.group(1).replace('.', '/') if m else ''

def parse(blocks):
    out = {}; cur = None; sec = None
    for b in blocks:
        txt = strip(b['h'])
        if b['t'] == 'h3':
            m = re.search(r'([A-Z]{3})-\s*([A-D])-(\d+)', txt)
            if not m: continue
            pid = '%s-%s-%s' % m.groups(); pid = ALIAS.get(pid, pid)
            title = re.sub(r'^[A-Z]{3}-\s*[A-D]-\d+\s*\.?\s*', '', txt)
            # 标题的高亮颜色（用户用来标优先级）
            mk = re.search(r'background:(#[0-9a-f]{3,6})', b['h'])
            cur = out[pid] = {'title': title.strip(' .'), 'mark': mk.group(1) if mk else '', 'sections': []}
            sec = None; continue
        if b['t'] in ('h1', 'h2'): cur = None; continue
        if cur is None: continue
        if b['t'] == 'li' and b['lv'] == 0:
            m = LABEL_RE.match(b['h'])
            label = strip(m.group(1)).strip() if m else ''
            rest = m.group(2) if m else b['h']
            if label and (sec is None or label in ('原始深度解析', '行动指南', '⏳ 历史回溯', '实战应用') or sec['label'] != '⏳ 历史回溯'):
                sec = {'label': label, 'html': rest.strip(), 'items': []}; cur['sections'].append(sec); continue
            if sec is None:
                sec = {'label': '', 'html': '', 'items': []}; cur['sections'].append(sec)
            sec['items'].append({'lv': 0, 'h': b['h'], 'date': item_date(b['h'])}); continue
        if sec is None:
            sec = {'label': '', 'html': '', 'items': []}; cur['sections'].append(sec)
        sec['items'].append({'lv': max(0, b['lv'] - 1) if b['t'] == 'li' else 0, 'h': b['h'], 'date': item_date(b['h'])})
    return out

def main(path):
    doc = parse(convert(path))
    mp = os.path.join(ROOT, 'data', 'mind-os.json')
    m = json.load(open(mp))
    P = {p['id']: p for p in m['principles']}
    for p in m['principles']:
        for old in p.get('mergedIds', []):
            P.setdefault(old, p)
    miss = []
    for pid, d in doc.items():
        p = P.get(pid)
        if not p: miss.append(pid); continue
        if p['id'] != pid:   # 已被合并进别的条目：作为附加原文挂上
            p.setdefault('docMerged', []).append(dict(d, id=pid)); continue
        p['doc'] = d
    m.setdefault('meta', {})['docSource'] = '00日记思维库2026（Google Doc，2026-12-19 全量导入）'
    json.dump(m, open(mp, 'w'), ensure_ascii=False, indent=2)
    print('imported', len(doc), 'missing', miss)

if __name__ == '__main__':
    main(sys.argv[1])
